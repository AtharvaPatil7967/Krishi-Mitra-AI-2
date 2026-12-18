"""Build the private, offline Phase K evaluation from measured results."""
from datetime import UTC,datetime
import json
import platform
from statistics import median
import subprocess
from uuid import UUID,uuid4

from evaluate_system import BASE,ROOT,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot

PARENT=UUID("66719ef9-da61-4a87-897b-db4dcc02a0ce")
LABEL="Phase K system readiness"


def capture():
    parent=verified(BASE/str(PARENT))
    folder=BASE/"phase-k1"
    totals=json.loads((folder/"verification.json").read_bytes())
    lab={mode:json.loads((folder/f"quiet-{mode}.json").read_bytes()) for mode in ("before","final")}
    now=datetime.now(UTC)
    section=Section(name=LABEL,notes="Synthetic accounts and local engineering measurements. Independent policy, logistics and longitudinal field validation remain pending.")
    verification=derived(section,"phase-k1-verification",totals,now.date(),"Offline local application",
        "Owner isolation, report, transport, image and migration tests","security/readiness")
    measurement=derived(section,"phase-k1-mobile",lab,now.date(),"Edge mobile lab",
        "Five fresh contexts per release with synthetic API responses","performance")
    if any(totals["regression_exit_codes"].values()) or totals["paths"]!=90:
        raise ValueError("Release evidence incomplete")
    section.table("Release review",["Capability","Local state"],[
        ["Production decision","Blocked pending independent validation and deployment approval"],
        ["Farm, finance, water and evidence","Verified in disposable owner workflows"],
        ["Planning and transport","Bounded simulations only"],
        ["Crop health","Private observations and research-only classification"],
        ["Market and knowledge","Historical archive and approved index only"],
        ["Hosted AI, live weather and voice","Disabled"],
        ["Official publications",totals["official_published"]],
        ["Future forecasts and progression","Deferred pending prospective and field evidence"],
        ["Deployment","Native rehearsal verified. Container execution unverified."],
        ["Privacy","Manual rights process, retention and legal review outstanding"],
    ],verification)
    section.table("Integrated verification",["Check","Observed"],[
        ["Lifecycle steps",totals["lifecycle_steps"]],
        ["Backend",totals["backend"]],
        ["Development browser",totals["development_browser"]],
        ["Compiled browser",totals["compiled_browser"]],
        ["Prior protected suites",totals["private_base"]+sum(v for key,v in totals["private_derived"].items() if key!=totals["operator_id"])],
        ["API contracts",totals["paths"]],
        ["Owner isolation","Forged references and logout denied"],
        ["Startup gates","Unsafe providers, extra assets and mismatched database rejected"],
        ["Original revision",totals["development"]],
        ["Disposable revision",totals["isolated_migration"]],
        ["Restored tables compared",totals["recovery"]["tables"]],
        ["Populated restore seconds",totals["recovery"]["restore_seconds"]],
        ["Historical rows",totals["archive"]],
        ["Remaining validation","Independent farmer, language, rights, model, host and security assessment"],
    ],verification)
    section.table("Local HTTP workloads",["Workload","Samples","Median ms","P95 ms","Maximum ms"],
        [[k,v["n"],v["median"],v["p95"],v["maximum"]] for k,v in totals["readiness-load"].items() if "n" in v],verification)
    section.table("Mobile recovery",["Metric","Phase J rerun","Phase K"],[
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
