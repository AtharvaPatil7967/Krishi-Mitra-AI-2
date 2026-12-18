"""Aggregate resource snapshot. Inherit the approved K6 viewer evidence offline."""
from collections import Counter
from datetime import datetime,timezone
import json,platform,re
from uuid import uuid4
from evaluate_system import BASE,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot
from k6_snapshot import inventory

L=BASE/'phase-l0'
K=BASE/'phase-k6'
def read(name):
    return json.loads((L/(name+'.json')).read_text('utf-8-sig'))


def check_tests():
    old=inventory(K)
    native=(L/'native.log').read_text('utf-8-sig')
    assert '384 passed in ' in native and 'server stopped' in native
    codes=json.loads(re.search(r'Regression exit codes (.+)',native)[1])
    assert len(codes)==4 and not any(codes.values())
    assert set(re.findall(r'^backend\\tests\\(.*?::.+?) PASSED',native,re.M))==old[0]
    browser=Counter(re.findall(r' tests\\([\w-]+\.spec.ts:\d+:\d+ › [^\n]+?) \([\d.]+m?s\)',native))
    assert set(browser.values())=={2} and set(browser)==old[1]
    assert re.findall(r'^\s*(\d+) passed \(',native,re.M)==['55','55','3']
    ops=set()
    for f in L.glob('operator-????????-*.log'):
        ops.update(re.findall(r'report.spec.ts:\d+:\d+ › (.*?) \([\d.]+m?s\)',f.read_text('utf-8-sig')))
    k6_final=set(re.findall(r'report.spec.ts:\d+:\d+ › (.*?) \([\d.]+m?s\)',(K/'operator-final.log').read_text('utf-8-sig')))
    assert len(k6_final)==24 and ops==old[2]|k6_final and len(ops)==25
    n=sum(map(int,re.findall(r'(\d+) passed',(L/'operators.log').read_text('utf-8-sig'))))
    assert n==298 and '71 passed' in (L/'unit.log').read_text()
    assert '10 passed' in (L/'storage-tests.log').read_text()
    return dict(distinct=len(old[0])+len(browser)+len(ops)+81,executions=384+110+3+n+81)


def collect():
    if not __debug__ or (L/'operator-run.txt').exists():
        raise RuntimeError('Check assertions and preserve the previous report')
    tests=check_tests()
    parent=verified(BASE/(K/'operator-run.txt').read_text().strip())
    assert digest((K/'km-ai-2.0-k6-rc1.zip').read_bytes())=='d3b040392812aa75e8c776540e59d5ab1f6e60f524a02d0c399929c6c4c7ce54'
    assert read('before')==read('restart')==read('after')
    assert read('restore')['verified_tables']==39 and read('smoke')['browser']
    baseline=read('baseline-integrity')
    assert [baseline[x] for x in ('development','archive','paths','official_published')]==['0004',35479,91,0]
    assert len(read('verified-backups'))==10
    start=read('drives')
    close=read('closing')
    hw=read('hardware')
    drives=[]
    gib=lambda v:round(v/2**30,2)
    for row in start:
        name=row['Name']
        end=close['drives'][name]
        drives.extend([[name+' before',gib(row['Used']),gib(row['Free'])],[name+' after',gib(end['used']),gib(end['free'])]])
    disk,=[x for x in close['docker']['disks'] if x['name']=='docker_data.vhdx']
    assert disk['drive']=='C:' and close['docker']['status']=='available'
    assert (L/'manifests.log').read_bytes()==(L/'manifest-repeat.log').read_bytes()
    for name in ('ids','layers','volumes'):
        lines=lambda name:sorted((L/name).read_text('utf-8-sig').splitlines())
        assert lines(name+'.txt')==lines('after-'+name+'.txt')
    proofs={f.name:digest(f.read_bytes()) for f in L.iterdir() if f.is_file() and
        f.suffix in ('.json','.log','.txt','.js') and f.name not in ('operator-run.txt','readiness.json')}
    details=dict(files=proofs,tests=tests,relocation='pending',clearance=False)
    now=datetime.now(timezone.utc)
    s=Section(name='Resources',notes='L.0 · Local measurements on 18 December 2026. Docker remains on C. No shared caches removed. The chart compares snapshots, including background activity.')
    source=derived(s,'phase-l0',details,now.date(),'Local workstation','Storage and integrity checks','security/readiness')
    s.table('Workstation summary',['Measure','Recorded','Scope'],[
        ['C free',str(drives[1][2])+' GiB','15 GiB warning'],
        ['D free',str(drives[3][2])+' GiB','25 GiB warning'],
        ['Docker data disk',str(gib(disk['bytes']))+' GiB','C · WSL 2'],
        ['Available RAM',str(round(hw['ram']['FreePhysicalMemory']/2**20,2))+' GiB','Opening sample']],source)
    s.table('Drive capacity',['Sample','Used GiB','Free GiB'],drives,source)
    s.table('Storage inventory',['Resource','Logical MiB'],[
        [label,round(close['logical'][key]['bytes']/2**20,2)] for key,label in [
            ('sharedNpm','C · npm cache'),('sharedPip','C · pip cache'),('npm','D · npm cache'),('pip','D · pip cache'),
            ('projectData','Active datasets'),('projectModels','Active models'),('inputs','Offline build inputs'),
            ('encryptedArchives','Local encrypted archives'),('temporary','Project temporary files')]],source)
    s.table('Local assurance',['Area','Result'],[
        ['Hardware','Core i5-12500H · 12 cores / 16 threads · 15.70 GiB usable · AVX2'],
        ['Docker','Three K.6 services healthy · relocation requires a separate decision'],
        ['Backups','Ten opening archives authenticated · isolated restore matched 39 tables'],
        ['Regression',str(tests['distinct'])+' distinct cases before this viewer · see the execution report for viewer acceptance'],
        ['Integrity','Original 0004 · isolated 0008 · 91 paths · 35,479 observations'],
        ['CPU workloads','Current vision research, XGBoost, FAISS and read-only orchestration verified locally'],
        ['Local generation','Small Q4 trials require memory headroom and acquisition approval. No LLM benchmark.'],
        ['Remaining issues','Shared caches retained · C usage varies under load · external release blocked']],source)
    run=uuid4()
    payload=parent.model_dump()
    payload.update(run_id=run,captured_at=now,inherited_from=parent.run_id,
                   generated_with={'Python':platform.python_version()},sections=[*payload['sections'],s])
    output=BASE/str(run)
    output.mkdir()
    blob=Snapshot.model_validate(payload).model_dump_json(indent=2).encode()
    (output/'snapshot.json').write_bytes(blob)
    (output/'snapshot.sha256').write_text(digest(blob))
    render(output,verified(output),viewer=L/'viewer.js')
    (L/'operator-run.txt').write_text(str(run))
    (L/'readiness.json').write_text(json.dumps(details,indent=2))
    print(run)


if __name__=='__main__':
    collect()

