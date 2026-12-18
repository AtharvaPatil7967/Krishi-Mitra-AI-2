"""Previous application smoke on the recovery copy only. No schema changes."""
import json,shutil,hashlib
import k5b_runtime as r
from release_guard import BASE,prior_package
from k5b_package import before
from k5b_tunnel import tunnel

def main():
    r.init(recovery=True)
    assert r.data['restore'] and r.data['recovered_owner']
    r.identity()
    old=prior_package(BASE,before,'0008')
    release=r.verify_manifest(old)
    candidate=r.work/'prior'
    if not candidate.exists():
        shutil.copytree(old,candidate,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        name='data/knowledge/review.json'
        shutil.copyfile(r.SOURCE/name,candidate/name)
        release['files'][name]=r.sha(candidate/name)
        release['source_state_sha256']=hashlib.sha256(json.dumps(release['files'],sort_keys=True).encode()).hexdigest()
        r.save(candidate/'release.json',release)
    verified=r.verify_manifest(candidate)
    current=r.verify_manifest(r.SOURCE)
    assert {k for k in current['files'].keys() | verified['files'].keys() if current['files'].get(k)!=verified['files'].get(k)}=={'serve.py'}
    assert verified['files']['serve.py']==r.sha(old/'serve.py')
    baseline=r.snapshot()
    db=r.container('database')
    r.compose('stop','gateway','api')
    try:
        cmd=['run','--rm','--pull','never','--network','container:'+db,'--cap-drop','ALL','--security-opt','no-new-privileges',
            '--read-only','--memory','2200m','--cpus','2','--tmpfs','/tmp:rw,nosuid,noexec,size=64m','--entrypoint','python',
            '--mount',f'type=bind,src={candidate},dst=/package,readonly','--mount',f'type=bind,src={r.work/"runtime"},dst=/run/secrets/runtime,readonly']
        for k,v in json.loads(r.compose('config','--format','json'))['services']['api']['environment'].items():
            cmd+=['-e',k+'='+v]
        code="""import subprocess,os,time,urllib.request,hashlib
from pathlib import Path
assert hashlib.sha256(Path('release.json').read_bytes()).hexdigest()==sys.argv[1]
secret=Path('/run/secrets/runtime').read_text().strip()
os.environ.update(KM_DATABASE_URL=secret,KM_FARM_DATABASE_URL=secret,KM_FARM_SECURE_COOKIE='true',
  KM_CORS_ORIGINS='["http://127.0.0.1:18130"]',KM_RUN_MODE='evaluation')
app=subprocess.Popen(['python','serve.py'])
try:
 for i in range(100):
  assert app.poll() is None
  try:
   with urllib.request.urlopen('http://127.0.0.1:18130/api/v1/health/database',timeout=4) as response:
    assert response.status==200
    break
  except OSError:time.sleep(.5)
 else:raise RuntimeError('prior health deadline')
finally:
 app.terminate()
 app.wait(timeout=20)
"""
        r.docker(*cmd,r.api['id'],'-c','import sys\n'+code,r.sha(candidate/'release.json'))
    finally:
        r.compose('start','api','gateway')
        r.wait('api')
        r.wait('gateway')
    assert baseline==r.snapshot() and r.curl('/api/v1/health/database')==200
    with tunnel(r.CLI,r.ENV,r.container('api')):r.compare()
    r.record(compatible_rollback=True)
if __name__=='__main__':main()

