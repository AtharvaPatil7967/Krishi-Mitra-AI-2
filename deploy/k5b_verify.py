"""Final local admission record. No provisioning or deployment."""
import json,hashlib,base64,sys,re
from pathlib import Path
from release_guard import ROOT,sha,source_check,verify_manifest
from k5b_package import derive
from k5b_runtime import LAB,PIN,SOURCE,read,save

def verify():
    assert __debug__ and derive()==PIN
    lab=LAB
    p=lab/(lab/'active.txt').read_text().strip()
    r=lab/(lab/'restore.txt').read_text().strip()
    dashboard=lab.parent/(lab/'operator-run.txt').read_text().strip()
    assert sha(dashboard/'snapshot.json')==(dashboard/'snapshot.sha256').read_text().strip()
    evidence=read(lab/'readiness.json')
    assert evidence['primary']==sha(p/'results.json') and evidence['recovery']==sha(r/'results.json')
    assert evidence['audit']==sha(lab/'audit.json') and evidence['status']=='blocked'
    assert read(dashboard/'snapshot.json')['sections'][-1]['evidence']['phase-k5b']['sha256']==hashlib.sha256(json.dumps(evidence,sort_keys=True,default=str).encode()).hexdigest()
    current=read(p/'results.json')
    archive=current['archive']
    assert sha(p/(archive['backup_id']+'.kmbackup'))==archive['archive_sha256']
    assert current['default_gateway'] and read(r/'results.json')['compatible_rollback']
    assert read(p/'quiet.json')['missing_storage'] and read(p/'quiet.json')['missing_secret']
    assert re.search(r'^\s*22 passed',(lab/'operator-final.log').read_text('utf-8-sig'),re.M)
    plan=read(lab/'plan.json')
    assert all(sha(ROOT/name)==v for name,v in plan['locks'].items())
    inputs=ROOT/'.local/build-inputs/k5b'
    files=read(lab/'resolved.json')
    assert len(files)==77 and set(files)==set(plan['python'])
    for name,detail in files.items():
        assert detail['version']==plan['python'][name]
        assert sha(inputs/'wheelhouse'/detail['filename'])==detail['sha256']
    allowed={x.get('integrity') for x in plan['npm'].values()}
    objects=[f for f in (inputs/'npmcache/_cacache/content-v2').rglob('*') if f.is_file()]
    assert len(objects)==54
    assert all('sha512-'+base64.b64encode(hashlib.sha512(f.read_bytes()).digest()).decode() in allowed for f in objects)
    sys.path.insert(0,str(ROOT/'backend'))
    from app.core.config import Settings
    from app.agents.provider import Config
    from sqlalchemy.engine import make_url
    cfg=Settings()
    values=[make_url(v).password for v in (cfg.database_url,cfg.farm_database_url)]
    if cfg.data_gov_api_key:values.append(cfg.data_gov_api_key)
    if Config().openai_api_key:values.append(Config().openai_api_key.get_secret_value())
    for folder in (p,r):
        values.extend((folder/k).read_text().strip() for k in ('admin','secret','token'))
    values.append(read(p/'owner.private')['password'])
    sources=source_check()
    public={ROOT/name for name in sources}
    for folder in (p/'dist',ROOT/'frontend/dist',dashboard,SOURCE):
        public.update(f for f in folder.rglob('*') if f.is_file())
    public.update(lab.glob('*.log'))
    public.update(lab.glob('*.json'))
    public.update(p.glob('*.json'))
    public.update(r.glob('*.json'))
    secrets=[v.encode() for v in values if v]+[b'-----BEGIN '+b'PRIVATE KEY-----']
    for f in public:
        raw=f.read_bytes()
        assert not any(v in raw for v in secrets),'Potential credential match in review scope'
    assert not any(f.name in ('dashboard.html','snapshot.json') for f in (p/'dist').rglob('*'))
    baseline=read(lab/'baseline-integrity.json')
    assert (baseline['paths'],baseline['development'],baseline['archive'])==(91,'0004',35479)
    assert baseline['combined_total']==790
    inventory=dict(package=PIN,source=hashlib.sha256(json.dumps(sources,sort_keys=True).encode()).hexdigest(),
        images={s:read(lab/(s+'-image.json'))['id'] for s in ('api','web')},
        bases=read(lab/'bases.json'),python=sha(inputs/'wheelhouse/linux-cpu.lock'),locks=plan['locks'],
        dashboard=sha(dashboard/'snapshot.json'),dashboard_tests=22,baseline=790,total=812,
        assets={f.relative_to(p/'dist').as_posix():sha(f) for f in (p/'dist').rglob('*') if f.is_file()},
        credential_scan_files=len(public),source_files=len(sources),release='blocked',staging_approved=False)
    save(lab/'release.json',inventory)
    save(lab/'sources.json',sources)
    print('Verified source files',len(sources),'credential scan',len(public),'dashboard and release hashes validated')
if __name__=='__main__':verify()

