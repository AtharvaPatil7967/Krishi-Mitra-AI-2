"""Protected offline aggregate report for the deterministic farm manager."""
from datetime import UTC, datetime
import json
import platform
import subprocess
from uuid import UUID, uuid4

from evaluate_system import BASE, ROOT, render, verified
from evaluation.evidence import derived, digest
from evaluation.schema import Section, Snapshot

PARENT=UUID("165b067c-b07e-45dd-a7f7-8c796f920879")


def capture():
    parent=verified(BASE/str(PARENT))
    phase=BASE/"phase-d-part3"
    verification=json.loads((phase/"verification.json").read_bytes())
    package=UUID(verification["package"]).hex
    study=json.loads((ROOT/".local/staging"/package/"manager-benchmark.json").read_bytes())
    now=datetime.now(UTC)
    section=Section(name="Phase D farm action reviews",
        notes="Offline aggregate engineering evidence from synthetic workflows. The manager used deterministic local tools and no model provider.")
    result=derived(section,"phase-d3-benchmark",study,now.date(),"Deterministic local manager",
                   "Shared development-authored assistant cases and synthetic workflow probes","service reliability")
    integrity=derived(section,"phase-d3-verification",verification,now.date(),"Loopback PostgreSQL and packaged FastAPI",
                      "Read-only original database and archived artifact verification","security/readiness")
    compare=study["comparison"]
    section.table("Matched baseline comparison",["Workflow","Cases","Exact routing","Tool precision","Tool recall","Completed","Abstained correctly","Redundant calls"],[
        [label,score["cases"],score["exact_route"],score["precision"],score["recall"],score["task_completion"],
         score["correct_abstention"],score["redundant_calls"]]
        for label,score in [("Existing scoped assistant",compare["scoped_assistant"]),("Deterministic farm manager",compare["farm_manager"])]
    ],result)
    section.table("Sanitized development traces",["Fixture","Category","Requested tools","Manager tools","Completed manager checks","Expected behavior"],[
        [row["id"],row["category"],", ".join(row["requested"]) or "None",", ".join(row["farm_manager"]["tools"]) or "None",
         ", ".join(row["farm_manager"]["completed"]) or "None",row["expected"]]
        for row in compare["cases"]
    ],result)
    section.table("Workflow limits and cancellation",["Check","Result"],[
        ["Read-only specialists",9],["Max concurrent tools per workflow",3],["Workflow deadline","10 seconds"],
        ["Stream cancellation",study["stream_cancellation"]],
        ["Future weather and irrigation","Reserved interfaces"],
        ["Owner selection","Two synthetic accounts checked in the isolated restore"],
        ["Financial records","Unchanged across preview and cancellation workflows"],
        ["Market publication and evidence","Dated archive, approved research, verified scheme directory"],
    ],integrity)
    section.table("Loopback workload comparison",["Workload","N","Median ms","P95 ms","Maximum ms"],[
        [label.replace("_"," "),row["n"],row["median_ms"],row["p95_ms"],row["max_ms"]]
        for label,row in study["workloads"].items()
    ],result)
    section.table("Archive and release boundaries",["Check","Result"],[
        ["Original database",verification["development"]],["Preserved archive",verification["archive"]],
        ["Official published prices",verification["official_published"]],["Previous API paths",verification["previous_paths"]],
        ["API peak working set (bytes)",verification["api_peak"]],["Provider for this workflow","Disabled"],
        ["Independent agronomic evaluation","Pending"],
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
