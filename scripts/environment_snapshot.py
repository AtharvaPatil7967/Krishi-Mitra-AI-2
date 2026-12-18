"""Capture a protected aggregate Phase H report from the verified offline run."""
from datetime import UTC,datetime
import json
import platform
import subprocess
from uuid import UUID,uuid4

from evaluate_system import BASE,ROOT,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot

PARENT=UUID("3b7ac4ad-f75c-4865-8f01-2ea412d14bab")


def capture():
    parent=verified(BASE/str(PARENT))
    phase=BASE/"phase-h"
    verification=json.loads((phase/"verification.json").read_bytes())
    package=UUID(verification["package"]).hex
    study=json.loads((ROOT/".local/staging"/package/"environment-benchmark.json").read_bytes())
    now=datetime.now(UTC)
    section=Section(name="Phase H weather and water",notes=(
        "Offline engineering results from synthetic farm workflows and the dated public Pune weather replay. "
        "Field measurements, an independently evaluated irrigation policy and live provider verification remain unavailable."))
    source=derived(section,"phase-h-environment-benchmark",study,now.date(),"Decimal plans and local weather replay",
        "Synthetic farms and one dated Pune archive response","service reliability")
    integrity=derived(section,"phase-h-verification",verification,now.date(),"Offline Windows PostgreSQL and Edge",
        "Read-only original database and isolated package verification","security/readiness")
    results=study["review_development"]
    reference=study["numerical_reference"]
    section.table("Weather and calculation evidence",["Check","Result"],[
        ["Weather provider","Disabled"],
        ["Historical Pune model replay",str(study["historical_hours"])+" dated hourly model values"],
        ["Weather data checks","Units, order, completeness, UTC timestamps and unavailable inputs"],
        ["Gross volume, independent calculation (litres)",reference["expected_gross_l"]],
        ["Gross volume, API (litres)",reference["model_gross_l"]],
        ["Reviewed crop thresholds","Existing tomato temperature references. Replay supports descriptive review."],
        ["Crop coefficients and soil data","Manual assumptions. Field validation pending."],
    ],source)
    section.table("Environmental specialists and private records",["Check","Result"],[
        ["Read-only specialists in environment catalogue",study["specialists"]],
        ["Weather Agent","Dated local weather and explicit unavailable states"],
        ["Irrigation Agent","Explicit Decimal plan inputs with owned scope and optional budget"],
        ["Exact development tool and status cases",str(results["exact_tool_status"])+"/"+str(results["cases"])],
        ["Matched expected tools",str(results["matched_tools"])+"/"+str(results["expected_tools"])],
        ["Duplicate tool calls",results["duplicate_calls"]],
        ["Privacy","Verified owner isolation, EXIF stripping and authenticated image retrieval"],
        ["Record and financial integrity","Preview leaves operational records and finance unchanged"],
        ["Runtime bounds","Shared cancellation, three concurrent tools and ten-second deadline"],
    ],source)
    section.table("CPU and loopback timing",["Workload","Samples","Median ms","Maximum ms"],[
        [label.replace("_"," "),entry["samples"],entry["median_ms"],entry["max_ms"]]
        for label,entry in study["workloads"].items()
    ]+[[ "Private image upload",1,study["image_upload_ms"],study["image_upload_ms"]]],source)
    section.table("Isolation and release boundaries",["Check","Result"],[
        ["Original database revision",verification["development"]],
        ["Isolated database revision","0006"],
        ["Historical mandi observations",verification["archive"]],
        ["Approved official publications",verification["official_published"]],
        ["API peak working set (bytes)",verification["api_peak"]],
        ["External verification traffic","Python loopback guard and Chromium deny proxy exercised"],
        ["Real farmer and independent agronomic validation","Pending"],
    ],integrity)
    subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass","-File",
                    str(ROOT/"scripts/evaluation/protect_report.ps1")],check=True)
    identifier=uuid4()
    payload=parent.model_dump()
    payload.update(run_id=identifier,captured_at=now,inherited_from=parent.run_id,
                   generated_with={"Python":platform.python_version()},sections=[*payload["sections"],section])
    folder=BASE/str(identifier)
    folder.mkdir()
    raw=Snapshot.model_validate(payload).model_dump_json(indent=2).encode()
    (folder/"snapshot.json").write_bytes(raw)
    (folder/"snapshot.sha256").write_text(digest(raw),encoding="ascii")
    render(folder,verified(folder))
    (phase/"operator-run.txt").write_text(str(identifier),encoding="ascii")
    print(identifier)


if __name__=="__main__":
    capture()
