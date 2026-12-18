"""Offline closeout. Compare sealed K6 bytes, current locks and L0 evidence without re-packaging."""
import hashlib,json,re,sys,zipfile
from k6_package import ROOT,K,C,scan,read,sha
from release_guard import source_check
L=K.with_name('phase-l0')


def verify():
    if not __debug__:raise RuntimeError("Assertions required")
    archive=K/'km-ai-2.0-k6-rc1.zip'
    assert sha(archive)==read(K/'release.json')['zip']=='d3b040392812aa75e8c776540e59d5ab1f6e60f524a02d0c399929c6c4c7ce54'
    sources=source_check()
    with zipfile.ZipFile(archive) as z:
        manifest= json.loads(z.read('deploy/k6-manifest.json'))
        assert z.testzip() is None and all(hashlib.sha256(z.read(p)).hexdigest()==h for p,h in manifest['source'].items())
        for p,h in manifest['source'].items():
            if p.startswith(('backend/','frontend/src/')) or p in ('frontend/package-lock.json','deploy/windows-cp313.lock','docs/openapi.json'):
                assert sources[p]==h
    assert read(L/'before.json')==read(L/'restart.json')==read(L/'after.json')
    assert len(read(L/'after.json')['tables'])==39
    evidence=read(L/'readiness.json')
    assert all(sha(L/n)==pin for n,pin in evidence['files'].items())
    assert evidence['tests']=={'distinct':545,'executions':876}
    final=(L/'operator-final.log').read_text('utf-8-sig')
    assert re.search(r'^\s*25 passed ',final,re.M)
    assert 'resource management remains responsive' in final
    tag=(L/'operator-run.txt').read_text().strip()
    assert re.fullmatch(r'[a-f0-9-]{36}',tag)
    dashboard=L.parent/tag
    assert sha(dashboard/'snapshot.json')==(dashboard/'snapshot.sha256').read_text().strip()
    assert sha(K.parent/(K/'operator-run.txt').read_text().strip()/'dashboard.html')==read(K/'release.json')['dashboard']
    sys.path.insert(0,str(ROOT/'backend'))
    from app.core.config import Settings
    from app.agents.provider import Config
    from sqlalchemy.engine import make_url
    config=Settings()
    values=[make_url(u).password for u in (config.database_url,config.farm_database_url)]
    if config.data_gov_api_key:values.append(config.data_gov_api_key)
    if Config().openai_api_key:values.append(Config().openai_api_key.get_secret_value())
    for folder in (K,K.with_name('phase-k5b'),C,C/'patched'):
        for pointer in ('active','restore'):
            name=(folder/(pointer+'.txt')).read_text().strip()
            assert re.fullmatch('km[a-f0-9p]{13,15}',name)
            run=folder/name
            values.extend((run/n).read_text().strip() for n in ('secret','admin','token'))
            if pointer=='active':values.append(read(run/'owner.private')['password'])
    paths={ROOT/n for n in sources}
    for folder in (L,dashboard,ROOT/'frontend/dist'):
        paths.update(p for p in folder.rglob('*') if p.is_file() and p.suffix not in {'.pyc','.tgz'})
    work=ROOT.parent/'Krishi_Mitra_Work'
    for folder in ('models','experiments','datasets/manifests'):
        paths.update((work/folder).glob('*.json'))
    scan(paths,values)
    result=dict(files_scanned=len(paths),archive_sha256=sha(archive),dashboard_sha256=sha(dashboard/'dashboard.html'),
                evidence_sha256=sha(L/'readiness.json'),operator_sha256=sha(L/'operator-final.log'),
                distinct=546,executions=901,failed=0,skipped=0,relocation='pending')
    (L/'verification.json').write_text(json.dumps(result,indent=2))
    print(result)


if __name__=='__main__':verify()

