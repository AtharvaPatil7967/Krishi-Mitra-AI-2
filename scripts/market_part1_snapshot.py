"""Build the protected market research view without exposing artifacts to the farmer API."""
import csv
from datetime import UTC, datetime
import json
from pathlib import Path
import platform
import subprocess
from uuid import UUID, uuid4

from evaluate_system import BASE, ROOT, render, verified
from evaluation.evidence import derived, digest
from evaluation.schema import Section, Snapshot

PARENT = UUID("da501ce0-1bef-47cc-b14a-b5ddefcb3fc4")


def table_rows(score):
    return [score[key] for key in ("n","mae","rmse","mase","wape","bias","directional_accuracy")]


def capture():
    parent = verified(BASE/str(PARENT))
    phase = BASE/"phase-g-part1"
    run = phase/(phase/"latest.txt").read_text().strip()
    study = json.loads((run/"study.json").read_bytes())
    profile = json.loads((run/"profile.json").read_bytes())
    legacy = json.loads((run/"legacy.json").read_bytes())
    candidate = run/"final_predictions.csv"
    if digest(candidate.read_bytes()) != study["predictions_sha256"]:
        raise ValueError("Prediction file changed since evaluation")
    now = datetime.now(UTC)
    section = Section(
        name="Phase G market research",
        notes="Private historical evaluation of archived prices. Issuance-day availability is assumed from the reporting date. Prospective pairs and promoted challengers both remain at zero.")
    archive = derived(section,"phase-g-archive",profile,now.date(),"Archive cohort inventory","Pinned AGMARKNET mirror","data coverage")
    evidence = derived(section,"phase-g-paired-evaluation",study,now.date(),"CPU direct-horizon candidates","38 exact FAQ series","predictive accuracy")
    prior = derived(section,"phase-g-champion-reproduction",legacy,now.date(),legacy["run"],"Original recorded replay origins","predictive accuracy")
    section.table("Archive and source readiness",["Check","Result"],[
        ["Archive rows",profile["rows"]],["Exact series",len(profile["series"])],["Research eligible",study["evaluated_series"]],
        ["Markets",profile["markets"]],["Original observation unit","INR per quintal"],["Archive checksum",study["archive"]["ordered_md5"]],
        ["FAQ and Local grade cohorts","Kept distinct"],["Historical arrivals","No eligible acquired series"],
        ["As-issued historical weather","No eligible acquired series"],["Official publication count",study["archive"]["published"]],
        ["Prospective minimum","7 available reports, at least 90 days and 30 exact paired targets per series/horizon"],
        ["Promoted research challengers",0],
    ],archive)
    section.table("Exact series eligibility",["Crop","Market","Variety","Grade","Records","First","Last","Missing calendar days","Eligibility"],[
        [s["crop"],s["market"],s["variety"],s["grade"],s["n"],s["first"],s["last"],s["missing_calendar_days"],
         "Eligible" if s["eligible"] else "; ".join(s["reasons"])] for s in profile["series"]
    ],archive)
    section.table("Frozen champion check",["Measure","Result"],[
        ["Reproduced saved predictions",legacy["compared_predictions"]],
        ["Maximum numerical difference",legacy["maximum_absolute_delta"]],
        ["Registered combinations",legacy["registered"]],["Published historical replay combinations",legacy["supported"]],
    ],prior)
    section.table("Horizon results and interval coverage",[
        "Days","Development selection","Paired targets","Missing targets","MAE","Last MAE","Mean 7 MAE",
        "Calibration pairs","Measured coverage","Mean width INR/q","Volatile coverage","Research gate"],[
        [int(h),r["selected"],r["test_n"],r["missing"],r["final"][r["selected"]]["mae"],r["final"]["last"]["mae"],
         r["final"]["mean7"]["mae"],r["calibration_n"],100*r["interval"]["empirical"],r["interval"]["width"],
         100*r["volatile_interval"]["empirical"],"Passed" if r["historical_gate"] else "Failed"]
        for h,r in study["horizons"].items()
    ],evidence)
    section.table("Paired models and feature variants",["Days","Variant","N","MAE","RMSE","MASE","WAPE %","Bias","Directional match"],[
        [int(h),name,*table_rows(score)] for h,r in study["horizons"].items() for name,score in r["final"].items()
        if name!="seasonal365"
    ],evidence)
    section.table("Exact series final performance",["Days","Series","Pairs","Missing","Selected MAE","Last MAE","Coverage %"],[
        [int(h),name,s["evaluated"],s["missing"],s["metrics"][r["selected"]]["mae"],s["metrics"]["last"]["mae"],
         100*s["interval"]["empirical"] if s["interval"]["empirical"] is not None else None]
        for h,r in study["horizons"].items() for name,s in r["by_series"].items()
    ],evidence)
    section.table("Performance and model artifacts",["Measure","Value"],[
        ["Study seconds",study["runtime"]["wall_s"]],["CPU seconds",study["runtime"]["cpu_s"]],
        ["Mean logical cores",study["runtime"]["average_logical_cores"]],["Peak working set bytes",study["runtime"]["peak_working_set"]],
        ["Private artifact bytes",study["runtime"]["model_bytes"]],["Trained candidate artifact groups",len(study["packaged_artifacts"])],
    ],evidence)
    with candidate.open(encoding="utf-8", newline="") as file:
        choices = (row for row in csv.DictReader(file) if row["horizon"]=="7" and row.get("lower"))
        lead = next(choices)
        sample = [lead]
        for row in choices:
            if row["series"]==lead["series"]:
                sample.append(row)
                if len(sample)==12:
                    break
    section.table("Private historical range demonstration",["Series","Origin","Target","Actual","Prediction","Lower","Upper"],[
        [row["series"],row["origin"],row["target"],float(row["actual"]),float(row[row["selected"]]),
         float(row["lower"]),float(row["upper"])] for row in sample
    ],evidence)

    subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass","-File",
                    str(ROOT/"scripts/evaluation/protect_report.ps1")],check=True)
    identifier = uuid4()
    payload = parent.model_dump()
    payload.update(run_id=identifier,captured_at=now,inherited_from=parent.run_id,
        generated_with={"Python":platform.python_version()},sections=[*payload["sections"],section])
    result = Snapshot.model_validate(payload)
    folder = BASE/str(identifier)
    folder.mkdir()
    raw = result.model_dump_json(indent=2).encode()
    (folder/"snapshot.json").write_bytes(raw)
    (folder/"snapshot.sha256").write_text(digest(raw),encoding="ascii")
    render(folder,verified(folder))
    (phase/"operator-run.txt").write_text(str(identifier),encoding="ascii")
    print(identifier)


if __name__ == "__main__":
    capture()
