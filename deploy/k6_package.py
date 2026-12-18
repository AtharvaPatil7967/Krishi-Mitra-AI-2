"""Deterministic private source handover. Never include credentials, data or weights."""
import hashlib, io, json, os, re, shutil, sys, zipfile
from pathlib import Path, PurePosixPath
from release_guard import ROOT, sha, source_check, verify_manifest

K=ROOT/'.local/evaluations/phase-k6'
C=K.with_name('phase-k5c')
VERSION='km-ai-2.0-k6-rc1'


def preflight(space=shutil.disk_usage):
    if not __debug__ or any(space(d).free<10*2**30 for d in ('C:/','D:/')):
        raise RuntimeError('Check disk space and assertions')


def allowed(name):
    p=PurePosixPath(name)
    if p.is_absolute() or '..' in p.parts or ':' in name or chr(92) in name or str(p)!=name:
        return False
    if name in {'.env.example','frontend/.env.example','.dockerignore','.gitattributes',
                '.gitignore','AGENTS.md','README.md','deploy/compose.empty.env'}:
        return True
    return (p.parts[0] in {'frontend','backend','deploy','scripts','docs'} and
        not set(p.parts)&{'.local','node_modules','dist','__pycache__','data','models'} and
        p.suffix in ('.md','.py','.ts','.tsx','.json','.ps1','.css','.mjs','.example','.Dockerfile',
                     '.ini','.lock','.yaml','.csv','.in','.conf','.html','') and
        p.name not in {'snapshot.json','dashboard.html','.env','owner.private','secret','token','runtime','admin'})


def encode(entries):
    output=io.BytesIO()
    with zipfile.ZipFile(output,'w') as z:
        for name,content in sorted(entries.items()):
            if not allowed(name):
                raise ValueError('Unapproved archive entry')
            info=zipfile.ZipInfo(name,(2026,12,18,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,content,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return output.getvalue()


def read(p):
    return json.loads(p.read_bytes())


def scan(paths, values):
    needles=[v.encode() for v in values if v]
    for path in paths:
        data=path.read_bytes()
        if any(n in data for n in needles) or re.search(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|sk-proj-[A-Za-z0-9_-]{48,}',data):
            raise RuntimeError('Potential credential in scan target')


def package():
    preflight()
    assert sha(C/'release.json')==read(K/'start.json')['manifest']
    proof=read(K/'readiness.json')
    assert all(sha(K/n)==pin for n,pin in proof['hashes'].items())
    assert re.search(r'^\s*24 passed ',(K/'operator-final.log').read_text('utf-8-sig'),re.M)
    assert proof['unique_before_dashboard']==534
    inventory=source_check()
    source={n:(ROOT/n).read_bytes() for n in inventory if allowed(n)}
    skipped=[n for n in inventory if n not in source]
    assert all(n.endswith(('.gitkeep','.png')) for n in skipped),skipped
    meta=verify_manifest(C/'package')
    assert sha(C/'package/release.json')==read(C/'release.json')['api_package']
    for name,digest in meta['files'].items():
        if name.startswith('backend/'):
            assert inventory[name]==digest
    assert all(inventory[n]==h for n,h in meta['locks'].items())
    wheels=ROOT/'.local/build-inputs/k5c/wheelhouse'
    lock=wheels/'linux-cpu.lock'
    assert sha(lock)==read(C/'release.json')['linux_lock']
    hashes={s.split('sha256:')[1] for s in lock.read_text().splitlines()}
    assert len(hashes)==74 and hashes=={sha(f) for f in wheels.glob('*.whl')}
    source['deploy/linux-cpu.lock']=lock.read_bytes()
    sys.path.insert(0,str(ROOT/'backend'))
    from app.core.config import Settings
    from app.agents.provider import Config
    from sqlalchemy.engine import make_url
    config=Settings()
    values=[make_url(url).password for url in (config.database_url,config.farm_database_url)]
    if config.data_gov_api_key:values.append(config.data_gov_api_key)
    if Config().openai_api_key:values.append(Config().openai_api_key.get_secret_value())
    paths={ROOT/n for n in inventory}|{lock}
    assert all(sha(ROOT/n)==h for n,h in inventory.items())
    assert all(hashlib.sha256(data).hexdigest()==inventory[n] for n,data in source.items() if n in inventory)
    for folder in (K,K.with_name('phase-k5b'),C,C/'patched'):
        for pointer in ('active','restore'):
            name=(folder/(pointer+'.txt')).read_text().strip()
            assert re.fullmatch('km[a-f0-9p]{13,15}',name)
            run=folder/name
            assert run.resolve()==run
            values.extend((run/n).read_text().strip() for n in ('secret','admin','token'))
            if pointer=='active':values.append(read(run/'owner.private')['password'])
            if folder==K:paths.update(run.glob('*.json'))
    dashboard=K.parent/(K/'operator-run.txt').read_text().strip()
    active=K/(K/'active.txt').read_text().strip()
    paths.update(f for f in K.glob('*') if f.suffix in {'.log','.json','.txt'} and f.name!='debian.json')
    for base in (dashboard,active/'dist',ROOT/'frontend/dist',K/'ai'):
        paths.update(f for f in base.rglob('*') if f.is_file())
    scan(paths,values)
    assets={f.relative_to(active/'dist').as_posix():sha(f) for f in (active/'dist').rglob('*') if f.is_file()}
    assert len(assets)>5 and not {'dashboard.html','snapshot.json'}&assets.keys()
    native=re.search(r'Verified native rehearsal: ([a-f0-9]{32})',(K/'native.log').read_text('utf-8-sig'))[1]
    web=ROOT/'.local/staging'/native/'package/web'
    assert assets=={f.relative_to(web).as_posix():sha(f) for f in web.rglob('*') if f.is_file()}
    assert sha(dashboard/'snapshot.json')==(dashboard/'snapshot.sha256').read_text().strip()
    manifest=dict(version=VERSION,source={n:hashlib.sha256(b).hexdigest() for n,b in sorted(source.items())},
        api_package=sha(C/'package/release.json'),migration='0008',original='0004',remote='blocked',
        models=meta['model_versions'],index=meta['index_version'],assets=assets,
        artifacts={n:h for n,h in meta['files'].items() if n.startswith(('models/','data/'))},
        images={p:read(K/(p+'-image.json'))['id'] for p in ('api','web','database')})
    source['deploy/k6-manifest.json']=json.dumps(manifest,sort_keys=True,indent=2).encode()
    blob=encode(source)
    assert blob==encode(dict(reversed(list(source.items()))))
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        assert z.testzip() is None and set(z.namelist())==set(source)
        assert all(z.read(n)==b for n,b in source.items())
    output=K/(VERSION+'.zip')
    if output.exists():
        assert output.read_bytes()==blob
    else:
        with output.open('xb') as f:f.write(blob)
    evidence=dict(zip=sha(output),bytes=len(blob),sources=len(source)-1,scanned=len(paths),web=len(assets),
        dashboard=sha(dashboard/'dashboard.html'),evidence=sha(K/'readiness.json'),status='local only',
        final_operator=sha(K/'operator-final.log'),unique=535,executions=866)
    (K/'release.json').write_text(json.dumps(evidence,indent=2))
    print(json.dumps(evidence))


if __name__=='__main__':package()

