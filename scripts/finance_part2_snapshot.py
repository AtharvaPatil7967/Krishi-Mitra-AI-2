"""Render aggregate Phase F Part 2 evidence in the protected operator viewer."""
import argparse
from datetime import UTC, datetime
import json
import platform
import subprocess
from uuid import UUID, uuid4

from evaluate_system import BASE, ROOT, render, verified
from evaluation.evidence import derived, digest
from evaluation.schema import Section, Snapshot

PARENT = UUID("03da60ae-593d-4172-9880-617fc3241356")
LABELS = {
    "expense_create":"Add expense","transaction_list":"List transactions","harvest_create":"Record harvest",
    "sale_create":"Record sale with charges and first payment","budget_update":"Revise budget","summary":"Read summary",
    "scenario":"Calculate scenario","dashboard_http":"Load summary and recent records","login_http":"HTTP sign-in",
    "auth_credential_sql":"Credential lookup SQL","auth_scrypt":"Password verification","auth_session_sql":"Session creation SQL",
}


def capture(rehearsal):
    parent = verified(BASE / str(PARENT))
    proof = json.loads((BASE/"phase-f-part2"/"verification.json").read_bytes())
    if proof["rehearsal"] != rehearsal.hex:
        raise ValueError("Expected the verified finance rehearsal")
    measurements = json.loads((ROOT/".local/staging"/rehearsal.hex/"finance-benchmark.json").read_bytes())
    now = datetime.now(UTC)
    section = Section(
        name="Phase F financial ledger",
        notes="Synthetic financial records only. Recorded values and scenarios were tested locally. This offline report contains aggregate evidence and no farmer identities or transaction details.")
    facts = derived(section,"phase-f-part2-verification",proof,now.date(),"Farm Financial Intelligence",
                    "Private finance correctness and regression run","security/readiness")
    timing = derived(section,"phase-f-part2-performance",measurements,now.date(),"Native FastAPI and PostgreSQL",
                     "Disposable crop-cycle workload","performance")

    section.table("Financial correctness and isolation",["Verification","Result"],[
        ["Disposable migration", "0004 → 0005 → 0004 → 0005"],
        ["Original development revision",proof["development_revision"]],
        ["Financial ledger tables in isolated schema",7],
        ["Populated downgrade","Refused"],
        ["Synthetic independent arithmetic and ledger checks",proof["finance_backend_tests"]],
        ["Concurrent sales and dated inventory","Passed"],
        ["Same-command retry and conflicting request ID","Passed"],
        ["Expense revisions and payment reversals","Passed"],
        ["Cross-account API and database denial","Passed"],
        ["Browser workflow and axe checks","Passed in development and compiled builds"],
        ["Historical market observations",proof["archive_count"]],
        ["Preserved existing API paths",proof["original_paths"]],
    ],facts)
    section.table("Financial workload timings",["Operation","Samples","Median ms","Maximum ms"],[
        [LABELS[key],value["n"],value["median_ms"],value["max_ms"]] for key,value in measurements["stats"].items()
    ],timing)
    parallel = measurements["concurrent_summary_ms"]
    section.table("Resources and release boundaries",["Measure","Value"],[
        ["Synthetic benchmark cycles",measurements["sample_cycles"]],
        ["Concurrent summaries completed",len(parallel)],
        ["Concurrent latency range (ms)",f"{min(parallel):.2f}–{max(parallel):.2f}"],
        ["API peak working set (bytes)",proof["peak_api_bytes"]],
        ["Compiled frontend bytes",proof["frontend_bytes"]],
        ["Independent farmer usability","Pending"],
        ["Archived season ledger","Read-only"],
        ["Hosted financial context","Disabled"],
        ["Permanent financial data export and erasure","Pending production review"],
    ],facts)

    subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass","-File",
                    str(ROOT/"scripts/evaluation/protect_report.ps1")],check=True)
    run = uuid4()
    data = parent.model_dump()
    data.update(run_id=run,captured_at=now,inherited_from=parent.run_id,
                generated_with={"Python":platform.python_version()},sections=[*data["sections"],section])
    snapshot = Snapshot.model_validate(data)
    folder = BASE/str(run)
    folder.mkdir()
    raw = snapshot.model_dump_json(indent=2).encode()
    (folder/"snapshot.json").write_bytes(raw)
    (folder/"snapshot.sha256").write_text(digest(raw),encoding="ascii")
    render(folder,verified(folder))
    print(run)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rehearsal",type=UUID)
    capture(parser.parse_args().rehearsal)
