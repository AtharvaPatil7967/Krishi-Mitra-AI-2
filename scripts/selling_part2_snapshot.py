"""Render copied aggregate evidence as a protected, offline operator snapshot."""
from datetime import UTC, datetime
import json
from pathlib import Path
import platform
import subprocess
from uuid import UUID, uuid4

from evaluate_system import BASE, ROOT, render, verified
from evaluation.evidence import derived, digest
from evaluation.schema import Section, Snapshot

PARENT = UUID("d702a4dc-5647-44b7-aa31-6ff7f0452ca0")


def capture():
    parent = verified(BASE/str(PARENT))
    phase = BASE/"phase-g-part2"
    benchmark = json.loads((phase/"benchmark.json").read_bytes())
    verification = json.loads((phase/"verification.json").read_bytes())
    rehearsal = (phase/"rehearsal.log").read_text(encoding="utf-8-sig")
    checks = {
        "owned_planner": "test_owner_financial_snapshot_insufficient_inventory_and_no_writes PASSED" in rehearsal,
        "package_reference": "Verified packaged selling planner" in rehearsal,
        "full_browser_coverage": all(verification.get(key,0)>0 for key in ("development_browser","compiled_browser")),
    }
    if not all(checks.values()):
        raise ValueError("The completed rehearsal and owner-isolation results are required for this dashboard.")
    verification["planner_checks"] = checks
    package_id = UUID(verification["package"]).hex
    http = json.loads((ROOT/".local/staging"/package_id/"planner-http-benchmark.json").read_bytes())
    now = datetime.now(UTC)
    section = Section(name="Phase G selling optimization",notes=(
        "Synthetic price, farm and constraint results. A timed-out plan is displayed only if its constraints were verified. "
        "The operator report contains aggregate evidence and is available offline."))
    verified_read = derived(section,"phase-g2-verification",verification,now.date(),
        "Isolated restored financial package","Protected verification and regression evidence","security/readiness")
    cpu = derived(section,"phase-g2-cpu",benchmark,now.date(),
        "Deterministic Decimal enumeration","Synthetic lot-grid workloads","rule correctness")
    loopback = derived(section,"phase-g2-loopback",http,now.date(),
        "Verified native package","Synthetic bounded concurrent requests","service reliability")
    section.table("Correctness and isolation",["Scenario","Verified result"],[
        ["Archive observations",verification["archive"]],
        ["Official published observations",verification["official_published"]],
        ["Original database revision",verification["development"]],
        ["Existing API paths preserved",verification["previous_paths"]],
        ["Owned context","Two isolated synthetic accounts"],
        ["Inventory and ledger","No writes from scenario calculation"],
        ["Cash and stock cases","Payment timing, lot conservation, storage and trip limits, fixed and variable fees"],
        ["Arithmetic cases","Single loss calculation, zero quotes, negative profit, quintal conversion and half-up rounding"],
    ],verified_read)
    comparison=benchmark["comparison"]
    section.table("Independent solver comparisons",["Check","Cases"],[
        ["Exhaustive reference agreements",comparison["exhaustive_agreements"]],
        ["Independent MILP agreements",comparison["milp_agreements"]],
        ["Feasible solutions",comparison["feasible"]],
        ["Infeasible scenarios",comparison["infeasible"]],
        ["Verified constraints in feasible benchmark plans",comparison["selected_constraints_checked"]],
    ],cpu)
    section.table("CPU calculation timings",["Markets","Dates","Samples","Median total ms","Median search ms","Optimal"],[
        [row["markets"],row["sale_dates"],row["samples"],row["calculation_median_ms"],row["solver_median_ms"],row["optimal"]]
        for row in benchmark["timings"]
    ],cpu)
    timeout=benchmark["timeout"]
    section.table("Timeouts and memory",["Measure","Value"],[
        ["Timeout fixture status",timeout["status"]],["Configured search limit (ms)",timeout["limit_ms"]],
        ["Observed search time (ms)",timeout["measured_ms"]],["Feasible incumbent", "Verified" if timeout["incumbent_verified"] else "Unavailable"],
        ["Planner benchmark peak working set (bytes)",benchmark["performance_process_peak_bytes"]],
        ["Packaged API peak working set (bytes)",verification["api_peak"]],
    ],cpu)
    section.table("Concurrent loopback requests",["Measure","Value"],[
        ["Workers",http["workers"]],["Requests",len(http["requests"])],
        ["Checked results",sum(row["http_status"]==200 for row in http["requests"])],
        ["Busy rejections",sum(row["http_status"]==429 for row in http["requests"])],
        ["Retry with a smaller case",http["successful_retry"]],
    ],loopback)
    section.table("Remaining limits",["Workstream","Gate"],[
        ["Official mandi prices","Publication view empty"],["Farmer deployment","Separate database authorization and independent usability"],
        ["Optimization scope","Bounded whole lots and explicitly supplied costs, losses and payment dates"],
        ["Future price performance","Prospective evaluation required before automated price use"],
    ],verified_read)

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
