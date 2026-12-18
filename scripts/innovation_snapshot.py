"""Build the private, offline Phase J evaluation from measured results."""
from datetime import UTC,datetime
import json
import platform
from statistics import median
import subprocess
from uuid import UUID,uuid4

from evaluate_system import BASE,ROOT,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot

PARENT=UUID("8365e02d-c4af-43e5-8124-caa8989fc582")
LABEL="Phase J local innovations"


def capture():
    parent=verified(BASE/str(PARENT))
    folder=BASE/"phase-j"
    totals=json.loads((folder/"verification.json").read_bytes())
    lab={mode:json.loads((folder/f"performance-{mode}.json").read_bytes()) for mode in ("before","final")}
    now=datetime.now(UTC)
    section=Section(name=LABEL,notes="Synthetic accounts and local engineering measurements. Independent policy, logistics and longitudinal field validation remain pending.")
    verification=derived(section,"phase-j-verification",totals,now.date(),"Offline local application",
        "Owner isolation, report, transport, image and migration tests","security/readiness")
    measurement=derived(section,"phase-j-mobile",lab,now.date(),"Edge mobile lab",
        "Five fresh contexts per release with synthetic API responses","performance")
    section.table("Private workflows and integrity",["Check","Result"],[
        ["Damage evidence","Four synthetic backend cases including cross-account denial"],
        ["Reviewed export","HTML attachment, selected financial excerpt, SHA-256 and stale digest rejection"],
        ["Transport reference cases",150],
        ["Vehicle and allocation checks","Per-lot conservation, trip limits and paise reconciliation"],
        ["Longitudinal comparison","Tag filtering, date ordering, duplicate images and unknown identity"],
        ["Image privacy and abstention","Second account denied, diagnosis field rejected"],
        ["Agent checks","Read-only service review, cancellation and partial results"],
        ["Unique specialist keys",11],
        ["Original migration",totals["development"]],
        ["Disposable migration",totals["isolated_migration"]],
        ["Preserved historical rows",totals["archive"]],
        ["Remaining validation","Independent field, language, accessibility and policy review"],
    ],verification)
    section.table("Mobile recovery",["Metric","Phase I rerun","Phase J"],[
        [label,*[round(median(sample[key] for sample in lab[mode]["samples"]),2) for mode in ("before","final")]]
        for label,key in (("Home readiness (ms)","overviewMs"),("LCP (ms)","lcpMs"),("Layout shift","cls"),
                          ("Market ready (ms)","marketReadyMs"),("Initial bytes","initialAssetBytes"),
                          ("JS heap bytes","browserHeapBytes"))
    ],measurement)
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
