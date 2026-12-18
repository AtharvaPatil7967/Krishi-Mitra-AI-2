import json,hashlib
from pathlib import Path
from datetime import date
from decimal import Decimal
from uuid import UUID,uuid5,NAMESPACE_URL
import numpy as np
from fastapi import HTTPException
from app.forecasting.features import features,baseline
from app.schemas.contracts import ForecastResponse,Provenance
ROOT=Path(__file__).resolve().parents[3]/'models/forecasting'

def checked(folder,name,checksums):
    path=(folder/name).resolve()
    if path.parent!=folder.resolve() or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=checksums.get(name):raise HTTPException(503,'Artifact integrity check failed.')
    return path

def registry():
    try:
        pointer=json.loads((ROOT/'active.json').read_text());folder=(ROOT/pointer['run']).resolve()
        if folder.parent!=ROOT.resolve():raise ValueError()
        path=folder/'registry.json'
        if hashlib.sha256(path.read_bytes()).hexdigest()!=pointer['registry_sha256']:raise ValueError()
        return folder,json.loads(path.read_text())
    except (OSError,ValueError,KeyError):raise HTTPException(503,'Historical forecasting registry unavailable.') from None

def infer(folder,reg,entry,series,origin):
    name=entry['selected'];path=checked(folder,entry['artifacts'][name],reg['checksums'])
    x=features(series,origin,entry['horizon'])
    if name in ['last','mean7','seasonal365']:value=baseline(series,origin,entry['horizon'],name)
    elif name=='ridge':
        model=json.loads(path.read_text());value=float(((x-np.array(model['mean']))/np.array(model['scale']))@np.array(model['coef'])+model['intercept'])
    elif name=='xgboost':
        from xgboost import XGBRegressor
        model=XGBRegressor();model.load_model(path);value=float(model.predict(x.reshape(1,-1))[0])
    elif name=='catboost':
        from catboost import CatBoostRegressor
        model=CatBoostRegressor();model.load_model(str(path));value=float(model.predict(x.reshape(1,-1))[0])
    else:raise HTTPException(503,'Unsupported saved artifact type.')
    if value is None or not np.isfinite(value):raise HTTPException(503,'No valid prediction available.')
    return max(0,value)

def forecast(body):
    result, _ = forecast_with_origin(body)
    return result


def forecast_with_origin(body):
    if body.mode!='historical':raise HTTPException(503,'Live forecasts unavailable: current official prices are not connected.')
    folder,reg=registry()
    matching=[e for e in reg['entries'] if e['commodity_id']==body.commodity_id and e['market_id']==body.market_id and e['variety_id']==body.variety_id and e['grade']==body.grade]
    if not matching:raise HTTPException(422,'Unsupported exact commodity/market/variety/grade. Select a registered series.')
    horizon=body.horizon_days or (body.target_date-body.origin_date).days
    entry=next((e for e in matching if e['horizon']==horizon and e['supported']),None)
    if not entry:raise HTTPException(422,'Unsupported evaluated horizon.')
    record=next((r for r in entry['backtest'] if r['origin']==str(body.origin_date)),None)
    if record is None:raise HTTPException(422,'Historical mode only supports recorded held-out origins with observed targets.')
    snapshot=json.loads(checked(folder,entry['snapshot'],reg['checksums']).read_text());series={date.fromisoformat(r['observed_on']):float(r['modal']) for r in snapshot}
    if body.origin_date<date.fromisoformat(entry['boundaries']['test_start']):raise HTTPException(422,'Origin precedes fitted model cutoff.')
    try:value=infer(folder,reg,entry,series,body.origin_date)
    except HTTPException:raise
    except (ValueError,OSError,KeyError):raise HTTPException(503,'Saved model cannot be loaded.') from None
    if not np.isclose(value,record['predictions'][entry['selected']],rtol=1e-5,atol=.001):raise HTTPException(503,'Saved inference differs from backtest record.')
    source=next(r for r in snapshot if r['observed_on']==str(body.origin_date))
    result = ForecastResponse(forecast_id=uuid5(NAMESPACE_URL,str(folder)+str(body.model_dump())),request=body,predicted_modal=Decimal(str(round(value,4))),model_version=folder.name+':'+entry['selected'],evaluation_id=entry['evaluation_id'],interval=None,uncertainty_status='unavailable',mode='historical',origin_date=body.origin_date,target_date=record['target'],horizon_days=horizon,evaluation_metrics=entry['test_metrics'][entry['selected']],target_coverage=entry['coverage']['fraction'],sources=[Provenance(source_id=source['source_id'],source_url=source['url'],license=source['license'],collected_at=source['collected_at'],observed_on=body.origin_date,freshness='stale',freshness_policy='Historical archive; not live')],warnings=['Historical held-out replay only; no current-price forecast.','No calibrated prediction interval.','Source revisions/publication availability at each historic origin cannot be reconstructed.'])
    return result, source
