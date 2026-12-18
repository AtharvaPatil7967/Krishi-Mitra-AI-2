"""Private evidence-gated review. Never served by the farmer application."""
from datetime import datetime,timezone
from uuid import uuid4
from statistics import median
from collections import Counter
import json,platform,re
from evaluate_system import BASE,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot

K=BASE/'phase-k6'
C=BASE/'phase-k5c'


def read(path):
    return json.loads(path.read_text('utf-8-sig'))


def inventory(folder):
    native=(folder/'native.log').read_text('utf-8-sig')
    assert '384 passed in ' in native and 'server stopped' in native
    codes=json.loads(re.search(r'Regression exit codes (.+)',native)[1])
    assert len(codes)==4 and not any(codes.values())
    backend=set(re.findall(r'^backend\\tests\\(.*?::.+?) PASSED',native,re.M))
    assert len(backend)==384
    browsers=Counter(re.findall(r' tests\\([\w-]+\.spec.ts:\d+:\d+ › [^\n]+?) \([\d.]+m?s\)',native))
    assert set(browsers.values())=={2} and len(browsers)==(54 if folder==C else 55)
    titles=set()
    for f in folder.glob('operator-*.log'):
        # K6 acceptance runs after the pre-viewer snapshot. Its own test is separate.
        if folder==K and f.name=='operator-final.log':
            continue
        titles.update(re.findall(r'report.spec.ts:\d+:\d+ › (.*?) \([\d.]+m?s\)',f.read_text('utf-8-sig')))
    assert len(titles)==24
    assert '66 passed' in (folder/'unit.log').read_text('utf-8-sig')
    inherited=sum(map(int,re.findall(r'(\d+) passed',(folder/'operators.log').read_text('utf-8-sig'))))
    assert inherited==(251 if folder==C else 274)
    return backend,set(browsers),titles


def collect():
    if not __debug__ or (K/'operator-run.txt').exists():
        raise RuntimeError('Preserve previous snapshot')
    prior=inventory(C)
    current=inventory(K)
    assert all(a<=b for a,b in zip(prior,current))
    assert '5 passed' in (K/'package-tests.log').read_text('utf-8-sig')
    assert '23 passed' in (C/'operator-final.log').read_text('utf-8-sig')
    parent=verified(BASE/(C/'operator-run.txt').read_text().strip())
    name=lambda ptr:(K/(ptr+'.txt')).read_text().strip()
    assert all(re.fullmatch('km6[a-f0-9]{12}',name(ptr)) for ptr in ('active','restore'))
    first,second=[K/name(ptr) for ptr in ('active','restore')]
    p,q=[read(x/'results.json') for x in (first,second)]
    scope=read(first/'scope.json')
    assert scope==read(second/'scope.json') and len(scope['fingerprints'])==39
    assert p['identity']!=q['identity'] and q['recovered_owner'] and p['default_gateway']
    assert p['lifecycle']==25 and p['security'] and p['ownership'] and p['manager']
    assert p['restored_base']=='0004' and p['revision']==q['revision']=='0008'
    assert [p[x] for x in ('upstream_offline','database_offline','upstream_timeout')]==[502,503,504]
    assert p['failed_candidates_rejected']==6 and p['archive']['negative_checks']==3
    assert digest((first/(p['archive']['backup_id']+'.kmbackup')).read_bytes())==p['archive']['archive_sha256']
    assert all(p['runtime'][service]['image']==read(K/(part+'-image.json'))['id'] for service,part in [('api','api'),('gateway','web'),('database','database')])
    db=read(K/'baseline-integrity.json')
    assert (db['development'],db['paths'],db['archive'],db['official_published'])==('0004',91,35479,0)
    v,r,a,f=[read(K/'ai'/(n+'.json')) for n in ('vision','rag','agents','forecast')]
    assert v['external']['quality_policy']['selective_accuracy']['hits']==13
    assert v['test']['raw']['accuracy']['hits']==316 and r['identifiers']==20 and r['tamper_rejected']==3
    assert len(set(a['registered']))==11 and f['legacy']==10787 and f['max_delta']==0
    tri=read(K/'triage.json')['candidate']
    assert tri['open']==445 and tri['raw']==509
    sets=[]
    for paths in [(K/'base-mobile.json',K/'base-second.json'),(first/'mobile.json',K/'candidate-second.json')]:
        batches=[read(path) for path in paths]
        assert all(x['gateway']=='nginx-https' and x['compression'] and len(x['samples'])==5 for x in batches)
        samples=sum((x['samples'] for x in batches),[])
        assert all(x['priceRequests']==1 for x in samples)
        sets.append(samples)
    mobile=[[name,*[median(row[key] for row in samples) for samples in sets],limit]
            for key,name,limit in [('overviewMs','Home',3630),('marketReadyMs','Market',1022)]]
    http=read(K/'k6-http.json')
    inputs=[*K.glob('operator-*.log'),*(K/n for n in ['start.json','native.log','unit.log','package-tests.log','operators.log',
        'baseline-integrity.json','triage.json','audit.json','drives.json','stats.txt','k6-http.json','base-mobile.json',
        'base-second.json','candidate-second.json','profile-cpu.json','profile-database.json','viewer.js']),
        *[x/n for x in (first,second) for n in ('results.json','scope.json')],first/'mobile.json',*list((K/'ai').glob('*.json'))]
    details=dict(hashes={path.relative_to(K).as_posix():digest(path.read_bytes()) for path in inputs},
                 unique_before_dashboard=sum(map(len,current))+71,observed=384+110+3+274+71,
                 remote='blocked',mobile=mobile,previous=sum(map(len,prior))+66)
    assert details['previous']==528 and details['unique_before_dashboard']==534
    now=datetime.now(timezone.utc)
    section=Section(name='Release review',notes='K.6 · Synthetic engineering evidence. Earlier sections remain historical. No live prices, hosted model or external deployment.')
    src=derived(section,'phase-k6',details,now.date(),'Local release candidate','Isolated Windows and Docker checks','security/readiness')
    section.table('Matched mobile medians',['Screen','K.5C ms','K.6 ms','Target ms'],mobile,src)
    section.table('Admission checks',['Control','Result'],[
        ['Regression inventory','534 distinct cases passed before this snapshot. Viewer acceptance is recorded separately.'],
        ['API and storage','91 paths unchanged · 35,479 historical observations · original 0004'],
        ['Docker','Three healthy services · isolated 0008 · default registration closed'],
        ['Recovery','39 tables equal · encrypted same-host restore · rollback exercised'],
        ['Security','445 runtime rows unresolved · 21 critical and 101 high upstream IDs'],
        ['Deployment approval','Blocked · no farmer pilot, cloud staging or public access'],
        ['Independent work','Farmers, agronomists, native speakers, field images and prospective prices'],
        ['Operations','Independent security and privacy review, trusted ingress, keys and off-host restore']],src)
    section.table('Capability boundaries',['Workspace','Evidence'],[
        ['Farm and finances','Owner-scoped plots, cycles, budgets, corrections, stock, payments and cash flow'],
        ['Selling','Historical scenarios, allocation, crop planning and transport comparisons'],
        ['Water and health','Weather replay, irrigation, longitudinal photos and private evidence export'],
        ['Vision research','316/344 internal · 18/44 external · 13/22 accepted correct · 12/48 unknown accepted'],
        ['Price research','125 artifacts · 10,787 legacy predictions reproduced · live blocked'],
        ['Knowledge','20 passages × 256 · scoped dense 16/16 unsupported refusals on fixtures'],
        ['Farm Action Center','11 read-only tools · deterministic · genuine LLM untested'],
        ['Farmer interface','English, Hindi and Marathi navigation · offline retry · native review pending']],src)
    section.table('Local storage at entry',['Drive','Used GiB','Free GiB'],[
        [d['Name'],round(d['Used']/2**30,2),round(d['Free']/2**30,2)] for d in read(K/'drives.json')],src)
    section.table('Warm HTTPS',['Operation','Median ms','P95 ms','Samples'],[
        [name,y['warm']['median_ms'],y['warm']['p95_ms'],y['warm']['n']] for name,y in http.items()],src)
    payload=parent.model_dump()
    run=uuid4()
    payload.update(run_id=run,captured_at=now,inherited_from=parent.run_id,generated_with={'Python':platform.python_version()},
                   sections=[*payload['sections'],section])
    output=BASE/str(run)
    output.mkdir()
    blob=Snapshot.model_validate(payload).model_dump_json(indent=2).encode()
    (output/'snapshot.json').write_bytes(blob)
    (output/'snapshot.sha256').write_text(digest(blob))
    render(output,verified(output),viewer=K/'viewer.js')
    (K/'operator-run.txt').write_text(str(run))
    (K/'readiness.json').write_text(json.dumps(details,indent=2))
    print(run)


if __name__=='__main__':collect()

