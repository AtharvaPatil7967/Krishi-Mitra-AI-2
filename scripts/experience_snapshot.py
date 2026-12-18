"""Build the private, offline farmer experience evaluation from measured results."""
from datetime import UTC,datetime
import json
import platform
from statistics import median
import subprocess
from uuid import UUID,uuid4

from evaluate_system import BASE,ROOT,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot

PARENT=UUID("31bee89b-2dc7-4447-9a60-84f32ab7a14f")
LABEL="Phase I farmer experience"


def capture():
    parent=verified(BASE/str(PARENT))
    folder=BASE/"phase-i"
    totals=json.loads((folder/"verification.json").read_bytes())
    lab={mode:json.loads((folder/f"performance-{mode}.json").read_bytes()) for mode in ("before","after")}
    now=datetime.now(UTC)
    section=Section(name=LABEL,notes=(
        "Aggregate offline engineering checks with synthetic owner records. Design, accessibility and localization tests "
        "do not provide independent farmer feedback or field advice. Audio recognition remains unavailable."))
    measurement=derived(section,"phase-i-edge-lab",lab,now.date(),"Local Edge, two Vite packages",
        "Matched mobile viewport, emulated network and synthetic route fixtures","performance")
    verification=derived(section,"phase-i-verification",totals,now.date(),"Local farmer UI and unchanged FastAPI",
        "Disposable 0006 database and read-only original integrity checks","security/readiness")
    section.table("Farmer workflows and localization",["Check","Phase I result"],[
        ["Entry points","Home, My Farm, Market, Ask AI and More"],
        ["Owner context","Selected farm, plot and crop held in memory"],
        ["Retained agricultural modules",7],
        ["Interface languages","English, Hindi and Marathi"],
        ["Catalogue keys per locale",totals["locale_keys"]],
        ["Missing catalogue keys",totals["missing_locale_keys"]],
        ["Regional-language crop advice","Independent native and agronomic review pending"],
        ["Microphone and speech providers","Disabled. Manual text available."],
        ["Example selected-cycle expense route","Two navigation actions from Home after sign-in on the one-farm test fixture"],
    ],verification)
    section.table("Matched Edge performance",["Metric","Phase H","Phase I"],[
        [label,*[round(median(sample[key] for sample in lab[mode]["samples"]),2) for mode in ("before","after")]]
        for label,key in (("Home readiness (ms)","overviewMs"),("LCP (ms)","lcpMs"),("Layout shift","cls"),
                          ("Market ready (ms)","marketReadyMs"),("Price chart (ms)","chartMs"),
                          ("JS heap bytes","browserHeapBytes"),("Renderer task duration (ms)","rendererTaskMs"))
    ],measurement)
    section.table("Responsive accessibility and release boundaries",["Check","Result"],[
        ["Automated browser widths (CSS px)","320, 360, 390, 768, 1024 and 1440"],
        ["Network isolation","Loopback verification and offline operator rendering"],
        ["Original database",totals["development"]],
        ["Disposable package migration","0006"],
        ["Preserved API paths",totals["paths"]],
        ["Preserved archived mandi rows",totals["archive"]],
        ["Application assets, bytes",totals["frontend_bundle"]["compiled_bytes"]],
        ["Remaining release work","Independent farmer usability, assistive-technology and language review"],
    ],verification)
    subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass","-File",
                    str(ROOT/"scripts/evaluation/protect_report.ps1")],check=True)
    identifier=uuid4()
    payload=parent.model_dump()
    payload.update(run_id=identifier,captured_at=now,inherited_from=parent.run_id,
                   generated_with={"Python":platform.python_version()},sections=[*payload["sections"],section])
    output=BASE/str(identifier)
    output.mkdir()
    raw=Snapshot.model_validate(payload).model_dump_json(indent=2).encode()
    (output/"snapshot.json").write_bytes(raw)
    (output/"snapshot.sha256").write_text(digest(raw),encoding="ascii")
    render(output,verified(output))
    (folder/"operator-run.txt").write_text(str(identifier),encoding="ascii")
    print(identifier)


if __name__=="__main__":
    capture()
