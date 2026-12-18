"""Local package inventory. No registry access or environment dump."""
from hashlib import sha256
from importlib.metadata import distributions
import json
from pathlib import Path
import platform
import re
import subprocess
from packaging.requirements import Requirement
from readiness_inventory import inspect
from packaging.utils import canonicalize_name

ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'.local/evaluations/phase-k4'


def inventory(lab=LAB):
    inputs=['backend/requirements.in','backend/requirements.lock','deploy/windows-cp313.lock',
            'frontend/package.json','frontend/package-lock.json','models/vision/active.json','models/forecasting/active.json']
    local=inspect()
    hashes={path:sha256((ROOT/path).read_bytes()).hexdigest() for path in inputs}
    installed={canonicalize_name(d.name):d.version for d in distributions()}
    declarations={}
    for file in inputs[:2]:
        lines=(ROOT/file).read_text().splitlines()
        rules=[Requirement(s) for s in lines if s.strip() and not s.startswith(('#','-'))]
        declarations[file]={'count':len(rules),'unmatched':[r.name for r in rules if
            (r.marker is None or r.marker.evaluate()) and
            (canonicalize_name(r.name) not in installed or installed[canonicalize_name(r.name)] not in r.specifier)]}
    wheels=[s for s in (ROOT/inputs[2]).read_text().splitlines() if s.strip() and not s.startswith('#')]
    assert wheels and all(re.search(r'--hash=sha256:[0-9a-f]{64}',s) for s in wheels)
    meta,lock=[json.loads((ROOT/name).read_bytes()) for name in inputs[3:5]]
    packages=lock['packages']
    deps={k:v for group in ('dependencies','devDependencies') for k,v in meta[group].items()}
    assert all(meta[k]==packages[''][k] for k in ('dependencies','devDependencies'))
    nodes={k:{field:v.get(field) for field in ('version','integrity','dev','optional')} for k,v in packages.items() if k}
    for name in deps:
        observed=json.loads((ROOT/'frontend/node_modules'/name/'package.json').read_bytes())
        assert observed['version']==nodes['node_modules/'+name]['version']
    summary=dict(python=platform.python_version(),node=subprocess.check_output(['node','--version'],text=True).strip(),
        npm=subprocess.check_output(['npm.cmd','--offline','--version'],text=True).strip(),installed_python=len(installed),
        wheel_hashes=len(wheels),direct_frontend=len(deps),locked_frontend=len(nodes),
        missing_integrity=sum(not x['integrity'] for x in nodes.values()),advisory_review='unavailable offline')
    summary.update(postgres=local['postgres'],installed_frontend=local['frontend_packages'],
        verified_wheel_versions=len(local['candidate']),bundled=sum(v.get('inBundle',False) for v in packages.values()))
    lab.mkdir(exist_ok=True,parents=True)
    (lab/'inventory.json').write_text(json.dumps(dict(summary=summary,declarations=declarations,
        hashes=hashes,python_packages=installed,frontend_packages=nodes),indent=2,sort_keys=True))
    print(summary,declarations)


if __name__=='__main__':
    inventory()

