"""Private, evidence-bound K.5C view. Supersedes older snapshots without changing them."""
from datetime import datetime,timezone
from uuid import uuid4
from statistics import median
import json,re,platform
from evaluate_system import BASE,ROOT,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot
C=BASE/'phase-k5c'
B=BASE/'phase-k5b'
D=C/'patched'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def hashed(p):return digest(p.read_bytes())
def project(pointer):
    name=(D/(pointer+'.txt')).read_text().strip()
    assert re.fullmatch('km5cp[a-f0-9]{12}',name)
    return D/name
def checks():
    tests=(C/'native.log').read_text('utf-8-sig')
    assert '384 passed in ' in tests and re.findall(r'^\s*(\d+) passed \(',tests,re.M)==['54','54','3']
    codes=json.loads(re.search(r'Regression exit codes (.+)',tests)[1])
    assert len(codes)==4 and not any(codes.values()) and 'server stopped' in tests
    assert '66 passed' in (C/'unit.log').read_text('utf-8-sig')
    counts=list(map(int,re.findall(r'(\d+) passed',(C/'operators.log').read_text('utf-8-sig'))))
    assert len(counts)==20 and sum(counts)==251 and counts[-1]==22
    integrity=read(C/'baseline-integrity.json')
    assert (integrity['development'],integrity['paths'],integrity['archive'],integrity['official_published'])==('0004',91,35479,0)
    assert integrity['ordered_md5']=='6ef06048a74737cec0942db073f1e28f'
    return 384+54+54+3+66+sum(counts)
def stats():
    lines=[x.split() for x in (D/'stats.txt').read_text('utf-8-sig').splitlines() if x.strip()]
    assert len(lines)==45
    rows=[]
    for i in range(0,45,3):
        group=lines[i:i+3]
        assert {x[0] for x in group}=={project('active').name+'-'+s+'-1' for s in ['api','database','gateway']}
        assert all(x[2].endswith('MiB') for x in group)
        rows.append((sum(float(x[1][:-1]) for x in group),sum(float(x[2][:-3]) for x in group)))
    return [round(max(v),2) for v in zip(*rows)]
def collect():
    assert __debug__
    now=datetime.now(timezone.utc)
    parent=verified(BASE/(B/'operator-run.txt').read_text().strip())
    a,r=project('active'),project('restore')
    p,q=read(a/'results.json'),read(r/'results.json')
    assert p['revision']==q['revision']=='0008' and p['identity']!=q['identity']
    assert p['persisted_tables']==q['restored_tables']==18 and q['recovered_owner']
    assert p['archive']['negative_checks']==3 and p['lifecycle']==25 and p['ownership'] and p['security']
    assert p['default_gateway'] and p['nginx_syntax'] and p['browser'] and p['forecast_gate'] and p['vision_inference']
    assert p['upstream_offline']==502 and p['upstream_timeout']==504 and p['database_offline']==503
    assert p['failed_candidates_rejected']==6 and p['no_default_route'] and p['manager']
    assert read(a/'scope.json')==read(r/'scope.json') and len(read(a/'scope.json')['fingerprints'])==39
    assert read(D/'mtls.json')['checks'][-1]==429 and read(C/'ingress.json')['missing_ca_rejected']
    tri=read(D/'triage.json')['candidate']
    fixes=read(D/'resolution.json')
    assert tri['kev']==[] and len(fixes['fixed'])==26 and fixes['inventory']==hashed(D/'candidate-triage.json')
    images=[read(D/(name+'-image.json')) for name in ('api','web','database')]
    assert [p['runtime'][s]['image'] for s in ('api','gateway','database')]==[i['id'] for i in images]
    native=read(C/'native-http.json')
    service=read(D/'docker-http.json')
    browser=read(D/'native-mobile.json')['samples']
    assert len(browser)==len(read(a/'mobile.json')['samples'])==5
    sizes=[(read(B/(x+'-image.json'))['size'] if x!='database' else 674051514) for x in ('api','web','database')]
    assert read(C/'matched-bind.json')['citations']==read(C/'matched-linux.json')['citations']
    paths=[a/'results.json',r/'results.json',a/'scope.json',r/'scope.json',D/'audit.json',D/'triage.json',D/'resolution.json',
           D/'mtls.json',C/'ingress.json',C/'native-http.json',D/'docker-http.json',C/'matched-bind.json',C/'matched-linux.json',
           C/'native-derive.json',a/'mobile.json',D/'native-mobile.json',C/'baseline-integrity.json',D/'stats.txt',
           a/'manager-benchmark.json',C/'native.log',C/'operators.log',C/'unit.log',C/'pin',C/'linux.yaml',D/'plan.json']
    details=dict(hashes={f.relative_to(C).as_posix():hashed(f) for f in paths},tests=checks(),images=images,
                 status='blocked',peak=stats(),counts=tri['scored_ids'],fixed=len(fixes['fixed']))
    assert details['tests']==812
    section=Section(name='Restricted staging',notes='K.5C supersedes earlier local measurements. Synthetic records only. Private Linux container verification on Windows. External admission remains blocked.')
    src=derived(section,'phase-k5c',details,now.date(),'Patched CPU candidate','Isolated Docker rehearsal','security/readiness')
    section.table('Release decision',['Control','Evidence'],[
        ['Cloud authorization','Blocked'],['Public access','Blocked'],['Regression baseline',details['tests']],
        ['Ingress','Isolated mutual TLS tested. External MFA and trusted hostname pending.'],
        ['Recovery','39 tables matched locally. Off-host restore and independent keys pending.'],
        ['Account protection','Same scrypt work factors, owner isolation and revocation tested'],
        ['Pilot sizing','4 vCPU, 8 GiB RAM and 80 GiB SSD proposed. No purchase.'],
        ['Peak sample',str(details['peak'][0])+'% CPU and '+str(details['peak'][1])+' MiB across services'],
        ['Release gates','Independent security, privacy, distribution rights and incident readiness pending']],src)
    section.table('Advisory review',['Finding','Result'],[
        ['Original rows','4088 raw, 4040 normalized'],['Filelock','4.3.0 in Linux. 30 earlier matches removed. Native pin pending.'],
        ['Debian fixes','26 applicable version matches removed, including nine high rows'],
        ['Patched inventory',f"{tri['raw']} raw, {tri['unique']} normalized, {tri['open']} runtime rows"],
        ['Priority review',f"{tri['scored_ids']['CRITICAL']} critical and {tri['scored_ids']['HIGH']} high upstream IDs. Exploitability unconfirmed."],
        ['Known exploited catalog','No matched runtime ID in final scan']],src)
    section.table('Container sizes',['Service','Previous bytes','Patched bytes'],[
        [name,old,im['size']] for name,old,im in zip(('API','Gateway','PostgreSQL'),sizes,images)],src)
    section.table('Matched HTTP requests',['Operation','Native median ms','Docker median ms','Docker P95 ms'],[
        [name,native[name]['warm']['median_ms'],service[name]['warm']['median_ms'],service[name]['warm']['p95_ms']]
        for name in ('login','rag','manager','stream','prices','overview')],src)
    section.table('Mobile rendering',['Measure','Native median ms','NGINX median ms','Target ms'],[
        [title,median(row[name] for row in browser),p['mobile'][name][0],target]
        for name,title,target in [('overviewMs','Home',3630),('marketReadyMs','Market',1022)]],src)
    payload=parent.model_dump()
    run=uuid4()
    payload.update(run_id=run,captured_at=now,inherited_from=parent.run_id,generated_with={'Python':platform.python_version()},
                   sections=[*payload['sections'],section])
    output=BASE/str(run)
    output.mkdir()
    blob=Snapshot.model_validate(payload).model_dump_json(indent=2).encode()
    (output/'snapshot.json').write_bytes(blob)
    (output/'snapshot.sha256').write_text(digest(blob))
    render(output,verified(output))
    (C/'operator-run.txt').write_text(str(run))
    (C/'readiness.json').write_text(json.dumps(details,indent=2))
    print(run)
if __name__=='__main__':collect()

