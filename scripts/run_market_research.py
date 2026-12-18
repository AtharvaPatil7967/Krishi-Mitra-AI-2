"""Run the preregistered historical experiment. No writes to PostgreSQL or active models."""
import argparse
import ctypes
from ctypes import wintypes
from datetime import date, datetime, timezone
from hashlib import sha256
import importlib.metadata
import json
import math
import os
from pathlib import Path
from time import perf_counter, process_time
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits
from xgboost import XGBRegressor
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"backend"))
from app.forecasting import research_data as data
from app.forecasting.features import features as legacy_features, baseline as legacy_baseline
from app.forecasting.service import registry, checked

PRIVATE = ROOT/".local/evaluations/phase-g-part1"
PROTOCOL = ROOT/"docs/FORECAST_G_PART1_PROTOCOL.json"
BASELINES = ("last", "mean7", "seasonal365")
CONFIGS = {
    "pooled_xgb_price": ("xgb", data.PRICE),
    "pooled_xgb_calendar": ("xgb", data.PRICE+data.CALENDAR),
    "pooled_xgb_cross_market": ("xgb", data.PRICE+data.PEERS),
    "pooled_xgb_combined": ("xgb", data.PRICE+data.CALENDAR+data.PEERS),
    "individual_xgb_calendar": ("xgb", data.PRICE+data.CALENDAR),
    "pooled_random_forest": ("forest", data.PRICE+data.CALENDAR),
    "pooled_ridge": ("ridge", data.PRICE+data.CALENDAR),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, default=str, allow_nan=False)+"\n", encoding="utf-8")


def make_model(name):
    family, columns = CONFIGS[name]
    individual = name.startswith("individual")
    numeric = [("fill", SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True))]
    if family == "ridge":
        numeric.append(("scale", StandardScaler()))
    from sklearn.pipeline import Pipeline
    transforms = [("number", Pipeline(numeric), columns)]
    if not individual:
        transforms.append(("identity", OneHotEncoder(handle_unknown="ignore", sparse_output=False), data.IDENTITY))
    preprocess = ColumnTransformer(transforms)
    if family == "xgb":
        model = XGBRegressor(n_estimators=55,max_depth=3,learning_rate=.065,random_state=42,n_jobs=4,tree_method="hist")
    elif family == "forest":
        model = RandomForestRegressor(n_estimators=56,max_depth=9,min_samples_leaf=5,random_state=42,n_jobs=4)
    else:
        model = Ridge(alpha=25)
    return make_pipeline(preprocess, model)


def train(name, rows):
    if name in BASELINES:
        return None
    if name.startswith("individual"):
        return {key:make_model(name).fit(group,group.actual) for key,group in rows.groupby("series")}
    return make_model(name).fit(rows,rows.actual)


def predict(name, model, rows):
    if name in BASELINES:
        return rows[name if name != "mean7" else "mean_7"].to_numpy()
    if name.startswith("individual"):
        result = pd.Series(index=rows.index,dtype=float)
        for key, values in rows.groupby("series"):
            result.loc[values.index] = model[key].predict(values)
        return np.maximum(0,result.to_numpy())
    return np.maximum(0,model.predict(rows))


def metrics(rows, predicted, scales):
    eligible = np.isfinite(predicted)
    values = rows[eligible]
    if values.empty:
        return {"n":0,"mae":None,"rmse":None,"wape":None,"mase":None,"bias":None,"directional_accuracy":None}
    actual = values.actual.to_numpy()
    last = values["last"].to_numpy()
    estimate = predicted[eligible]
    error = estimate-actual
    denominator = values["train_scale"].to_numpy() if "train_scale" in values else values.series.map(scales).to_numpy()
    mask = denominator > 0
    return {
        "n":len(actual), "mae":float(np.abs(error).mean()), "rmse":float(np.sqrt(np.mean(error**2))),
        "wape":float(100*np.abs(error).sum()/np.abs(actual).sum()) if np.abs(actual).sum() else None,
        "mase":float(np.mean(np.abs(error[mask])/denominator[mask])) if mask.any() else None,
        "bias":float(error.mean()), "directional_accuracy":float(np.mean(np.sign(estimate-last)==np.sign(actual-last))),
    }


def compare_legacy(folder):
    legacy_folder, reg = registry()
    outputs, by_series = 0, []
    worst = 0.0
    for entry in reg["entries"]:
        origin_data = json.loads(checked(legacy_folder,entry["snapshot"],reg["checksums"]).read_bytes())
        series = {date.fromisoformat(row["observed_on"]):float(row["modal"]) for row in origin_data}
        records = entry["backtest"]
        horizon = entry["horizon"]
        origins = [date.fromisoformat(row["origin"]) for row in records]
        samples = np.array([legacy_features(series,origin,horizon) for origin in origins])
        all_actuals = np.array([row["actual"] for row in records])
        scores = {}
        for method, artifact in entry["artifacts"].items():
            file = checked(legacy_folder,artifact,reg["checksums"])
            if method in BASELINES:
                actual = [legacy_baseline(series,origin,horizon,method) for origin in origins]
            elif method == "ridge":
                ridge = json.loads(file.read_bytes())
                actual = np.maximum(0,((samples-np.asarray(ridge["mean"]))/np.asarray(ridge["scale"]))@ridge["coef"]+ridge["intercept"])
            elif method == "xgboost":
                model = XGBRegressor(n_jobs=4)
                model.load_model(file)
                model.set_params(n_jobs=4)
                actual = np.maximum(0,model.predict(samples))
            else:
                model = CatBoostRegressor()
                model.load_model(str(file))
                actual = np.maximum(0,model.predict(samples,thread_count=4))
            predicted = np.array(actual,dtype=float)
            recorded = np.array([row["predictions"][method] for row in records],dtype=float)
            if not np.allclose(predicted,recorded,rtol=1e-5,atol=.001,equal_nan=True):
                raise ValueError(f"Saved model mismatch in {entry['identity']} {horizon} {method}")
            accepted = np.isfinite(predicted)
            outputs += int(accepted.sum())
            worst = max(worst,float(np.abs(predicted[accepted]-recorded[accepted]).max(initial=0)))
            if accepted.any():
                mae = float(np.abs(predicted[accepted]-all_actuals[accepted]).mean())
                scores[method] = {"n":int(accepted.sum()),"mae":mae,
                                  "published_mae":entry["test_metrics"][method]["mae"]}
        by_series.append(dict(identity=entry["identity"],horizon=horizon,selected=entry["selected"],scores=scores))
    result = dict(run=legacy_folder.name,columns=by_series,compared_predictions=outputs,
                  maximum_absolute_delta=worst,registered=len(by_series),
                  supported=sum(entry["supported"] for entry in reg["entries"]))
    save_json(folder/"legacy.json", result)
    return result


def interval(radius, rows, prediction):
    if radius is None or rows.empty:
        return {"n":len(rows), "empirical":None, "width":None}
    left = np.maximum(0,prediction-radius)
    right = prediction+radius
    actual = rows.actual.to_numpy()
    return {"n":len(actual), "empirical":float(np.mean((left<=actual)&(actual<=right))),
            "width":float(np.mean(right-left))}


def peak_rss():
    if os.name != "nt":
        import resource
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)*1024
    class Counters(ctypes.Structure):
        _fields_ = [("cb",wintypes.DWORD),("faults",wintypes.DWORD),("peak",ctypes.c_size_t),
                    *[(name,ctypes.c_size_t) for name in ("current","peak_pool","pool","peak_nonpaged","nonpaged","page","peak_page")]]
    counters = Counters()
    counters.cb = ctypes.sizeof(counters)
    process = ctypes.windll.kernel32.GetCurrentProcess
    process.restype = wintypes.HANDLE
    memory = ctypes.windll.psapi.GetProcessMemoryInfo
    memory.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    if not memory(process(),ctypes.byref(counters),counters.cb):
        return None
    return counters.peak


def study(folder, profile, eligible, archive):
    start, cpu_start = perf_counter(), process_time()
    records, gaps = data.make_rows(eligible)
    frame = pd.DataFrame(records)
    missing = pd.DataFrame(gaps)
    if frame.empty or missing.empty:
        raise ValueError("Expected a nonempty study with represented target gaps")
    profiles = {}
    all_predictions = []
    methods = (*BASELINES, *CONFIGS)
    scales = data.scale_by_series(eligible,data.CALIBRATION_START)
    fitted_artifacts = {}
    for horizon in data.HORIZONS:
        prediction_rows = frame[frame.horizon==horizon]
        absent = missing[missing.horizon==horizon]
        predictions_by_fold = {method:[] for method in methods}
        observed_folds = []
        fold_records = []
        for first, end in data.FOLDS:
            training, evaluation = data.partition(prediction_rows,first,end)
            observed_folds.append(evaluation.assign(train_scale=evaluation.series.map(data.scale_by_series(eligible,first))))
            fold_records.append(dict(start=str(first),end_exclusive=str(end), train_n=len(training),
                last_train_target=str(training.target.max()), evaluated=len(evaluation),
                missing=int(((absent.origin>=first)&(absent.target<end)).sum())))
            for method in methods:
                model = train(method,training)
                predictions_by_fold[method].append(predict(method,model,evaluation))
        dev = pd.concat(observed_folds)
        dev_scores = {name:metrics(dev,np.concatenate(predictions_by_fold[name]),scales)
                      for name in methods}
        selected = min((name for name in methods if dev_scores[name]["n"]==len(dev)),
                       key=lambda name:dev_scores[name]["mae"])
        train_rows, calibration = data.partition(prediction_rows,data.CALIBRATION_START,data.FINAL_START)
        _, final = data.partition(prediction_rows,data.FINAL_START,data.FINAL_END)
        missing_final = absent[(absent.origin>=data.FINAL_START)&(absent.target<data.FINAL_END)]
        outputs = {}
        performance = {}
        radius, volatile = None, None
        for name in methods:
            beginning = perf_counter()
            model = train(name, train_rows)
            training_ms = (perf_counter()-beginning)*1000
            beginning = perf_counter()
            outputs[name] = predict(name,model,final)
            inference_ms = (perf_counter()-beginning)*1000
            performance[name] = dict(final_fit_ms=training_ms,test_batch_ms=inference_ms,
                                     batch_n=len(final),ms_per_row=inference_ms/len(final))
            if name == selected:
                residuals = np.abs(calibration.actual.to_numpy()-predict(name,model,calibration))
                if len(residuals) >= 75:
                    rank = min(len(residuals),math.ceil(.90*(len(residuals)+1)))
                    radius = float(np.partition(residuals,rank-1)[rank-1])
                volatile = float(np.quantile(np.abs(calibration.actual-calibration["last"]),.9))
            if model is not None:
                path = folder/f"{name}-{horizon}d.joblib"
                joblib.dump(model,path,compress=3)
                fitted_artifacts[path.name] = dict(sha256=digest(path),bytes=path.stat().st_size)
        final_scores = {name:metrics(final,values,scales) for name,values in outputs.items()}
        annual = np.isfinite(outputs["seasonal365"])
        year_common = {name:metrics(final[annual],values[annual],scales) for name,values in outputs.items()}
        span = np.abs(final.actual-final["last"]).to_numpy()
        series_scores = {}
        for name in final.series.unique():
            subset = (final.series==name).to_numpy()
            series_rows = final[subset]
            missed = int((missing_final.series==name).sum())
            series_scores[name] = dict(
                evaluated=len(series_rows), missing=missed, coverage=len(series_rows)/(len(series_rows)+missed),
                metrics={method:metrics(series_rows,values[subset],scales) for method,values in outputs.items()},
                interval=interval(radius,series_rows,outputs[selected][subset]),
            )
        grouped = {}
        for field in ("crop","market"):
            for value in final[field].unique():
                subset = (final[field]==value).to_numpy()
                grouped[f"{field}:{value}"] = dict(metrics=metrics(final[subset],outputs[selected][subset],scales),
                    interval=interval(radius,final[subset],outputs[selected][subset]))
        gate = all(final_scores[selected]["mae"] <= .97*final_scores[name]["mae"] for name in ("last","mean7"))
        gate = gate and all(entry["coverage"]>=.6 and entry["evaluated"]>=30 and
                            entry["metrics"][selected]["mae"]<=1.10*entry["metrics"]["last"]["mae"]
                            for entry in series_scores.values())
        profiles[horizon] = dict(development_folds=fold_records, development=dev_scores, final=final_scores,
            common_seasonal_subset=year_common, selected=selected, historical_gate=gate, test_n=len(final),
            missing=len(missing_final), calibration_n=len(calibration), radius=radius, nominal=.90,
            interval=interval(radius,final,outputs[selected]), volatility_threshold=volatile,
            volatile_interval=interval(radius,final[span>=volatile],outputs[selected][span>=volatile]),
            by_series=series_scores, groups=grouped, performance=performance,
            peer_available=int((final.peer_count>0).sum()))
        detail = final[["series","origin","target","horizon","actual","last"]].copy()
        for method, values in outputs.items():
            detail[method] = values
        if radius is not None:
            detail["lower"] = np.maximum(0,outputs[selected]-radius)
            detail["upper"] = outputs[selected]+radius
        detail["selected"] = selected
        all_predictions.append(detail)
        print(f"{horizon}d {selected}: {len(final)} final pairs, {len(missing_final)} missing, MAE {final_scores[selected]['mae']:.2f}",flush=True)

    forecasts = folder/"final_predictions.csv"
    pd.concat(all_predictions).to_csv(forecasts,index=False)
    wall, cpu = perf_counter()-start, process_time()-cpu_start
    manifest = dict(archive=archive, protocol_sha256=digest(PROTOCOL),
        code_sha256=digest(Path(__file__)), features_sha256=digest(Path(data.__file__)),
        packages={name:importlib.metadata.version(name) for name in ("numpy","pandas","scikit-learn","xgboost","catboost")},
        features=dict(price=data.PRICE, calendar=data.CALENDAR, peers=data.PEERS, identity=data.IDENTITY),
        models={name:{"family":family,"features":features,"fit_scope":"individual" if name.startswith("individual") else "pooled"}
                for name,(family,features) in CONFIGS.items()},
        parameters={"seed":42,"threads":4,"xgb_estimators":55,"forest_estimators":56,
                    "ridge_alpha":25,"xgb_depth":3,"xgb_learning_rate":.065,"forest_depth":9,"forest_min_leaf":5},
        evaluated_series=len(eligible), packaged_artifacts=fitted_artifacts,
        predictions_sha256=digest(forecasts), runtime=dict(wall_s=wall,cpu_s=cpu,average_logical_cores=cpu/wall,
           logical_cores=os.cpu_count(),peak_working_set=peak_rss(),model_bytes=sum(item["bytes"] for item in fitted_artifacts.values())),
        horizons=profiles)
    save_json(folder/"study.json",manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile-only",action="store_true")
    args=parser.parse_args()
    PRIVATE.mkdir(exist_ok=True)
    folder=PRIVATE/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    folder.mkdir()
    original, allowed = registry()
    before=digest(original/"registry.json")
    rows, archive = data.read_archive()
    audit, eligible = data.profile(rows)
    save_json(folder/"profile.json",audit)
    print(f"Archive {archive['count']} rows, {len(audit['series'])} exact series, {len(eligible)} preregistered research series",flush=True)
    if not args.profile_only:
        with threadpool_limits(limits=4):
            legacy=compare_legacy(folder)
            print(f"Reproduced {legacy['compared_predictions']} saved predictions",flush=True)
            study(folder,audit,eligible,archive)
        assert registry()[0]==original and digest(original/"registry.json")==before
        (PRIVATE/"latest.txt").write_text(folder.name,encoding="ascii")
    print(folder.name,flush=True)


if __name__=="__main__":
    main()
