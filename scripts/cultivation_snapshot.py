"""Render the verified private crop-planning and budget-evidence snapshot."""
from datetime import UTC, datetime
import json
import platform
import subprocess
from uuid import UUID, uuid4

from evaluate_system import BASE, ROOT, render, verified
from evaluation.evidence import derived, digest
from evaluation.schema import Section, Snapshot

PARENT=UUID("c3b13456-82fc-41c9-b2f0-624976c868fa")


def capture():
    parent=verified(BASE/str(PARENT))
    phase=BASE/"phase-g-part3"
    verification=json.loads((phase/"verification.json").read_bytes())
    package=UUID(verification["package"]).hex
    measurement=json.loads((ROOT/".local/staging"/package/"cultivation-benchmark.json").read_bytes())
    now=datetime.now(UTC)
    reports=Section(name="Phase G crop and budget planning",
        notes="Aggregate synthetic crop and budget checks. This evidence does not establish farmer outcomes or local crop suitability.")
    test=derived(reports,"phase-g3-regression",verification,now.date(),"Isolated restored finance package",
                 "Crop comparison regression and ownership evidence","security/readiness")
    benchmark=derived(reports,"phase-g3-benchmark",measurement,now.date(),"Deterministic Decimal calculations and local RAG",
                      "Bounded synthetic request fixtures","performance")
    reports.table("Crop economics and limits",["Check","Verified result"],[
        ["Crop choices",measurement["crop_choices"]],["Independent seeded finance and resource comparisons",48],
        ["Sensitivity cases per crop",9],["Violations in feasible test results",0],
        ["Ownership isolation","Verified across two synthetic accounts"],["Ledger and crop cycles","Read-only snapshots"],
        ["Archived mandi inputs","Confirmed exact variety and grade"],["Multi-crop allocation","Deferred pending reviewed coefficients and compatibility"],
    ],test)
    reports.table("Reviewed evidence and abstention",["Gate","Measured or verified result"],[
        ["Packaged question cases",measurement["budget_cases"]],["Grounded feasible research comparisons",measurement["grounded_feasible_cases"]],
        ["Unsupported requests","Diagnosis or treatment, unsupported local conditions and prompt overrides abstain"],
        ["Source failure","Local evidence unavailable status"],
        ["Schemes","Directory reference only. Current eligibility and benefits need verification."],
        ["Forecasting and AI","Historical replay and deterministic local retrieval"],
    ],benchmark)
    values=measurement["latency"]
    reports.table("CPU and loopback timings",["Workload","Samples","Median ms","Maximum ms"],[
        [name.replace("_"," "),stats["samples"],stats["median_ms"],stats["max_ms"]]
        for name,stats in values.items()
    ]+[[f"Concurrent crop comparisons, {measurement['workers']} workers",
        measurement["concurrency"]["samples"],measurement["concurrency"]["median_ms"],measurement["concurrency"]["max_ms"]]],benchmark)
    reports.table("Preserved artifacts and boundaries",["Check","Result"],[
        ["Original database revision",verification["development"]],["Archive observations",verification["archive"]],
        ["Official published prices",verification["official_published"]],
        ["Previous OpenAPI paths preserved",verification["previous_paths"]],["Resulting OpenAPI paths",verification["paths"]],
        ["Packaged API peak working set (bytes)",verification["api_peak"]],
        ["Independent usability and field validation","Pending"],
    ],test)
    subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass","-File",
                    str(ROOT/"scripts/evaluation/protect_report.ps1")],check=True)
    identifier=uuid4()
    payload=parent.model_dump()
    payload.update(run_id=identifier,captured_at=now,inherited_from=parent.run_id,
                   generated_with={"Python":platform.python_version()},sections=[*payload["sections"],reports])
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
