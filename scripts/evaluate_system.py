"""Capture and verify local operator evidence. No training or hosted provider calls."""
import argparse
import base64
from datetime import UTC, datetime
import hashlib
from importlib.metadata import version
import json
import logging
import os
from pathlib import Path
import platform
import subprocess
import sys
from uuid import UUID, uuid4

from evaluation.evidence import ROOT, digest, PINS, source_file
from evaluation.schema import Section, Snapshot
from evaluation import models, operations, workflows

sys.path[:0]=[str(ROOT/'backend'),str(ROOT/'backend/tests')]
BASE=ROOT/'.local/evaluations'
DECISIONS={'Local research/demo':'Conditionally ready','Controlled staging':'Blocked','Public deployment':'Blocked'}
COLLECTORS=[
    ('Forecasting','Frozen models and chronological targets. The replay gate was chosen after exploratory test evaluation. Future reliability and calibrated intervals are unverified.',models.forecasts),
    ('Disease screening','RESEARCH/DEMO ONLY — FIELD DIAGNOSTIC PERFORMANCE IS INSUFFICIENT. PlantDoc covers five reference labels across seven outputs. Raw softmax scores are uncalibrated. Selective accuracy uses accepted images only.',models.disease),
    ('Weather rules','Tomato exposure implementation checks use deterministic fixtures. Only the cited thresholds have agricultural source support. Other crops receive forecasts only.',workflows.weather),
    ('Selling simulator','Hypothetical case: 100 quintals at 2,000 or 2,200 INR/quintal, 5% loss, 10,000 INR storage and 4,000/5,000 INR transport. User assumptions; future prices, realized profit and storage loss have no field validation.',workflows.selling),
    ('Retrieval','English, collection-derived labels across ten licensed abstracts. Direct passage support was reviewed separately. No independent farmer-traffic or expert evaluation.',workflows.held_out),
    ('Assistant','Historical local tool-assisted run on curated English cases. Synthetic provider transport tests cover protocol behavior. Actual hosted and multilingual performance remain unmeasured.',workflows.assistant),
    ('Data quality','As of snapshot capture. Acquisition time and observation time have distinct meanings. Calendar gaps include possible non-trading days. The weather inventory reads stored forecasts without contacting the provider.',operations.inventory),
    ('Reliability','Recorded Stage 11 benchmark: one first use and twelve warm calls per operation; twelve additional calls across four concurrent readers. Process-local diagnostic counters expire with their process.',operations.reliability),
    ('Release readiness','Reviewer decisions apply to the trusted single-worker configuration. Test success cannot promote a deployment.',operations.readiness),
]
def verified(folder):
    raw=(folder/'snapshot.json').read_bytes()
    if digest(raw)!=(folder/'snapshot.sha256').read_text().strip(): raise ValueError('Snapshot checksum mismatch')
    result=Snapshot.model_validate_json(raw)
    if str(result.run_id)!=folder.name: raise ValueError('Snapshot run identity mismatch')
    for section in result.sections:
        for key,src in section.evidence.items():
            if key.startswith(('docs/','models/','data/')):
                pins=json.loads(PINS.read_bytes())
                if key not in pins or pins[key]!=src.sha256 or digest(source_file(key).read_bytes())!=src.sha256:
                    raise ValueError('Source identity mismatch')
    return result

def render(folder,snapshot,*,viewer=None):
    bundle=viewer if viewer is not None else BASE/'viewer.js'
    script=bundle.read_text(encoding='utf-8')
    style=(ROOT/'frontend/operator/report.css').read_text(encoding='utf-8')
    def csp(code):
        return "'sha256-"+base64.b64encode(hashlib.sha256(code.encode()).digest()).decode()+"'"
    payload=snapshot.model_dump_json().replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    if '</script' in script.lower(): raise ValueError('Unsafe bundle boundary')
    html=f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src {csp(script)}; style-src {csp(style)}; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Evaluation report | Krishi Mitra AI</title>
<style>{style}</style></head><body><div id="root"></div><script type="application/json" id="evidence">{payload}</script><script>{script}</script></body></html>"""
    (folder/'dashboard.html').write_bytes(html.encode())

def capture():
    os.environ.update(LLM_PROVIDER='disabled',LLM_DAILY_REQUESTS='0')
    run=uuid4(); folder=BASE/str(run); folder.mkdir(parents=True,exist_ok=False)
    sections=[]
    for name,note,collect in COLLECTORS:
        section=Section(name=name,notes=note)
        try: collect(section)
        except Exception as error:
            # Drop partial measurements and retain a safe failure category.
            section=Section(name=name,notes=note,failure=type(error).__name__+' during evidence verification')
            print(name,section.failure,file=sys.stderr)
        sections.append(section)
    git=subprocess.run(['git','rev-parse','--verify','HEAD'],cwd=ROOT,capture_output=True,text=True)
    snap=Snapshot(run_id=run,captured_at=datetime.now(UTC),git_revision=git.stdout.strip() if git.returncode==0 else None,
        versions={'Python':platform.python_version(),**{name:version(name) for name in ('torch','numpy','scikit-learn','faiss-cpu','fastapi')}},
        generated_with={'Python':platform.python_version()},readiness=DECISIONS,sections=sections)
    if len(sections)!=len(COLLECTORS): raise ValueError('Incomplete section inventory')
    raw=snap.model_dump_json(indent=2).encode()
    (folder/'snapshot.json').write_bytes(raw)
    (folder/'snapshot.sha256').write_text(digest(raw))
    return folder

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',type=UUID,help='Check a saved snapshot and its pinned inputs')
    parser.add_argument('--no-viewer',action='store_true',help='Generate JSON without the offline HTML')
    args=parser.parse_args()
    if os.name=='nt':
        subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass',
                        '-File',str(ROOT/'scripts/evaluation/protect_report.ps1')],check=True)
    else:
        BASE.mkdir(parents=True,exist_ok=True)
        BASE.chmod(0o700)
    folder=BASE/str(args.verify) if args.verify else capture()
    result=verified(folder)
    if not args.no_viewer: render(folder,result)
    for section in result.sections:
        print(section.name,section.failure or f'{len(section.metrics)} metrics; {len(section.tables)} tables')
    print('Private run:',folder.name)
    return int(any(s.failure for s in result.sections))

if __name__=='__main__': raise SystemExit(main())
