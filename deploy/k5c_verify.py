"""Local-only pre-release assurance. Generates a blocked release, never deploys."""
from k5c_prepare import C,B,ROOT,sha,dest
from k5b_runtime import read,save
from release_guard import source_check,verify_manifest
from k5c_resolution import resolve,D
import base64,hashlib,json,re,sys,subprocess
def verify():
    if not __debug__:raise RuntimeError('Assertions required')
    resolve()
    proof=read(C/'readiness.json')
    assert proof['status']=='blocked' and proof['tests']==812
    assert all(sha(C/key)==v for key,v in proof['hashes'].items())
    ident=(C/'operator-run.txt').read_text().strip()
    assert re.fullmatch(r'[0-9a-f-]{36}',ident)
    dashboard=C.parent/ident
    snapshot=dashboard/'snapshot.json'
    assert sha(snapshot)==(dashboard/'snapshot.sha256').read_text().strip()
    source=read(snapshot)['sections'][-1]['evidence']['phase-k5c']['sha256']
    assert source==hashlib.sha256(json.dumps(proof,sort_keys=True,default=str).encode()).hexdigest()
    assert re.search(r'^\s*23 passed', (C/'operator-final.log').read_text('utf-8-sig'),re.M)
    primary=D/(D/'active.txt').read_text().strip()
    p=read(primary/'results.json')
    archive=primary/(p['archive']['backup_id']+'.kmbackup')
    assert sha(archive)==p['archive']['archive_sha256']
    plan=read(C/'plan.json')
    assert all(sha(ROOT/name)==pin for name,pin in plan['locks'].items())
    wheels={sha(f) for f in dest.glob('*.whl')}
    assert len(wheels)==74 and wheels=={line.split('sha256:')[1] for line in (dest/'linux-cpu.lock').read_text().splitlines()}
    for dist in ['bookworm','trixie']:
        for file,pin in read(D/(dist+'.json')).items():assert sha(D/('public-'+dist)/file)==pin
    allowed={x.get('integrity') for x in plan['npm'].values()}
    objects=[f for f in (ROOT/'.local/build-inputs/k5b/npmcache/_cacache/content-v2').rglob('*') if f.is_file()]
    assert len(objects)==54 and all('sha512-'+base64.b64encode(hashlib.sha512(f.read_bytes()).digest()).decode() in allowed for f in objects)
    package=C/'package'
    assert sha(package/'release.json')==(C/'pin').read_text().strip()
    meta=verify_manifest(package)
    old=verify_manifest(B/'package')
    for rel,pin in old['files'].items():
        if not rel.startswith('web/'):assert meta['files'][rel]==pin
    for name in ('api','web','database'):
        assert read(D/(name+'-image.json'))==proof['images'][('api','web','database').index(name)]
    assert sha(ROOT/'deploy/nginx.staging.conf.example')==read(D/'mtls.json')['template']==read(C/'ingress.json')['template']
    sources=source_check()
    sys.path.insert(0,str(ROOT/'backend'))
    from app.core.config import Settings
    from app.agents.provider import Config
    from sqlalchemy.engine import make_url
    config=Settings()
    values=[make_url(url).password for url in (config.database_url,config.farm_database_url)]
    if config.data_gov_api_key:values.append(config.data_gov_api_key)
    if Config().openai_api_key:values.append(Config().openai_api_key.get_secret_value())
    paths={ROOT/name for name in sources}
    for result in [B,C,D]:
        for ptr in ('active','restore'):
            project=result/(result/(ptr+'.txt')).read_text().strip()
            assert project.parent==result and project.resolve()==project
            values.extend((project/name).read_text().strip() for name in ['admin','secret','token'])
            if ptr=='active':values.append(read(project/'owner.private')['password'])
            paths.update(project.glob('*.json'))
    for folder in (C,D):
        paths.update(folder.glob('*.log'))
        paths.update(x for x in folder.glob('*.json') if x.name!='debian.json')
    for folder in (dashboard,package,primary/'dist',ROOT/'frontend/dist'):
        paths.update(x for x in folder.rglob('*') if x.is_file())
    needles=[v.encode() for v in values if v]+[b'-----BEGIN '+b'PRIVATE KEY-----']
    for f in paths:
        raw=f.read_bytes()
        if any(n in raw for n in needles):raise RuntimeError('Potential credential detected')
    assert not any(f.name in ('snapshot.json','dashboard.html') for f in (primary/'dist').rglob('*'))
    web={x.relative_to(primary/'dist').as_posix():sha(x) for x in (primary/'dist').rglob('*') if x.is_file()}
    assert len(web)>5
    save(C/'sources.json',sources)
    save(C/'nginx-assets.json',web)
    release=dict(source=sha(C/'sources.json'),dashboard=sha(snapshot),dashboard_html=sha(dashboard/'dashboard.html'),
        evidence=sha(C/'readiness.json'),api_package=sha(package/'release.json'),gateway_assets=sha(C/'nginx-assets.json'),
        base_plan=sha(C/'bases.json'),linux_lock=sha(dest/'linux-cpu.lock'),images=proof['images'],
        scan=sha(D/'audit.json'),priority=sha(D/'priority.json'),patches=sha(D/'resolution.json'),
        backup=sha(archive),verified_files=len(paths),regression=812,dashboard_checks=23,
        migration='0008',original='0004',remote='blocked',public='blocked',model_promotion=False)
    save(C/'release.json',release)
    (C/'release.sha256').write_text(sha(C/'release.json'))
    print('Verified',len(sources),'source files and',len(paths),'credential scan targets. Release blocked.',sha(C/'release.json'))
if __name__=='__main__':verify()

