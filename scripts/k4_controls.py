"""Offline self-checks against a completed local rehearsal, without a DB connection."""
from hashlib import sha256
from io import BytesIO
import json
from math import ceil
import os
from pathlib import Path
import re
import secrets
from statistics import median
import sys
from time import perf_counter
from unittest.mock import patch
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'.local/evaluations/phase-k4'
sys.path[:0]=[str(ROOT/'deploy'),str(ROOT/'backend')]
from app.core.loopback import install
install()
from app.farm import auth
from app.repositories import database
from fastapi import HTTPException
import serve
from secure_backup import transform,LIMIT


def run_checks(name,lab=LAB):
    if not re.fullmatch('[a-f0-9]{32}',name) or not __debug__:
        raise ValueError('Use a local package ID in normal Python mode')
    root=ROOT/'.local/staging'/name
    package=root/'package'
    release=serve.verify_manifest(package)
    stats={}
    def timing(label,n,fn):
        values=[]
        for _ in range(n):
            start=perf_counter()
            fn()
            values.append(round((perf_counter()-start)*1000,5))
        stats[label]=dict(n=n,median_ms=median(values),p95_ms=sorted(values)[ceil(.95*n)-1],max_ms=max(values))
    password=secrets.token_urlsafe(24)
    stored=auth.password_hash(password)
    def verify():
        assert auth.matches(password,stored)
    timing('password',3,verify)
    for _ in range(12):
        auth.rate_limit(None,'fixture')
    def deny():
        try:
            auth.rate_limit(None,'fixture')
        except HTTPException as exc:
            assert exc.status_code==429
            return
        raise AssertionError
    timing('blocked',20,deny)
    auth.ATTEMPTS.clear()
    # Failure injection uses in-memory overrides. No fixture is edited and no real server is contacted.
    flags=[]
    url='postgresql+psycopg://km_runtime:'+secrets.token_hex(32)+'@127.0.0.1:55439/km_rehearsal'
    env=dict(KM_DATABASE_URL=url,KM_FARM_DATABASE_URL=url,KM_RUN_MODE='evaluation',
             KM_DOCS_ENABLED='false',KM_TRUSTED_HOSTS='["127.0.0.1"]',KM_CORS_ORIGINS='["http://127.0.0.1:18130"]',
             KM_LOG_LEVEL='INFO',KM_DEBUG='false',KM_WEATHER_PROVIDER='disabled',LLM_PROVIDER='disabled',
             KM_DATA_GOV_API_KEY='',LLM_ALLOW_NETWORK='false',LLM_DAILY_REQUESTS='0',WEB_CONCURRENCY='1')
    changes={'debug':{'KM_DEBUG':'true'},'production':{'KM_RUN_MODE':'production'},
        'role':{'KM_DATABASE_URL':url.replace('km_runtime','wrong')},'weak':{'KM_DATABASE_URL':'postgresql+psycopg://km_runtime@127.0.0.1:55439/km_rehearsal'},
        'weather':{'KM_WEATHER_PROVIDER':'live'},'network':{'LLM_ALLOW_NETWORK':'true'},
        'host':{'KM_TRUSTED_HOSTS':'["localhost"]'},'origin':{'KM_CORS_ORIGINS':'[]'},'revision':{},'storage':{}}
    with patch.object(database,'engine',side_effect=ConnectionError('synthetic offline failure')):
        for label,change in changes.items():
            version='0007' if label=='revision' else '0008'
            with patch.dict(os.environ,{**env,**change}),patch.object(serve,'verify_manifest',return_value={**release,'migration':version}):
                try:
                    serve.ready()
                except (RuntimeError,ConnectionError) as exc:
                    assert isinstance(exc,ConnectionError)==(label=='storage')
                    flags.append(label)
                else:
                    raise AssertionError(label)
    real=Path.read_bytes
    for label,target in [('missing','models/vision/active.json'),('corrupt','models/forecasting/active.json')]:
        def simulated(p):
            if p==package/target:
                if label=='missing':
                    raise FileNotFoundError
                return b'invalid'
            return real(p)
        with patch.object(Path,'read_bytes',simulated):
            try:
                serve.verify_manifest(package)
            except (ValueError,FileNotFoundError):
                flags.append(label)
            else:
                raise AssertionError(label)
    recovery=json.loads((root/'recovery.json').read_bytes())
    key=recovery['backup_id']
    assert re.fullmatch('[0-9a-f]{32}',key)
    path=root/(key+'.kmbackup')
    assert path.stat().st_size==recovery['encrypted_bytes']<=LIMIT and path.resolve()==path
    blob=path.read_bytes()
    assert sha256(blob).hexdigest()==recovery['archive_sha256']
    with ZipFile(BytesIO(transform('open',key,blob))) as z:
        manifest=json.loads(z.read('manifest.json'))
        assert manifest['id']==key and manifest['revision']==release['migration']=='0008'
        assert manifest['application']==release['source_state_sha256']
        assert sorted(z.namelist())==sorted([*manifest['files'],'manifest.json'])
        assert len(manifest['files'])==recovery['files']
        assert z.read('package/release.json')==(package/'release.json').read_bytes()
        assert manifest['files']['database.dump']['sha256']==recovery['sha256']
        for member,entry in manifest['files'].items():
            data=z.read(member)
            assert len(data)==entry['bytes'] and sha256(data).hexdigest()==entry['sha256']
            if member.startswith('package/') and member!='package/release.json':
                assert release['files'][member.removeprefix('package/')]==entry['sha256']
    result=dict(package=name,failures_rejected=flags,timings=stats,authenticated_files=recovery['files'])
    (lab/'controls.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result))


if __name__=='__main__':
    run_checks(sys.argv[1])

