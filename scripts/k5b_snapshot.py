"""Aggregate container evidence. No owner records, keys or operational identifiers in dashboard."""
from datetime import datetime,timezone
from uuid import uuid4
from statistics import median
import json,re,platform
from evaluate_system import BASE,ROOT,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot
LAB=BASE/'phase-k5b'
def read(p):return json.loads(p.read_bytes())
def collect():
    parent=verified(BASE/'4dc03e46-9624-41d2-818d-a3aeb3f5204d')
    primary=LAB/(LAB/'active.txt').read_text().strip()
    restore=LAB/(LAB/'restore.txt').read_text().strip()
    p=read(primary/'results.json')
    r=read(restore/'results.json')
    proof=read(LAB/'baseline-integrity.json')
    assert p['identity']!=r['identity'] and p['revision']==r['revision']=='0008'
    assert p['persisted_tables']==r['restored_tables']==18 and p['archive']['negative_checks']==3
    assert p['default_gateway'] and p['nginx_syntax'] and p['ownership'] and p['lifecycle']==25
    assert r['recovered_owner'] and r['compatible_rollback']
    assert p['upstream_timeout']==504 and p['upstream_offline']==502 and p['database_offline']==503
    assert p['failed_candidates_rejected']==6 and p['no_default_route'] and p['security']
    assert proof['archive']==35479 and proof['development']=='0004' and proof['paths']==91
    assert p['browser'] and p['forecast_gate'] and p['vision_inference'] and p['manager']
    rows=[x.split() for x in (LAB/'stats.txt').read_text('utf-8-sig').splitlines()]
    samples=[]
    for s in ('api','gateway','database'):
        group=[row for row in rows if row[0]==primary.name+'-'+s+'-1']
        assert len(group)==15
        cpu=[float(t[1].rstrip('%')) for t in group]
        samples.append([s,len(group),median(cpu),max(cpu),max(float(t[2].removesuffix('MiB')) for t in group)])
    tests=(LAB/'native.log').read_text('utf-8-sig')
    assert re.search(r'384 passed in ',tests) and re.findall(r'^\s*(\d+) passed \(',tests,re.M)==['54','54','3']
    exits=json.loads(re.search(r'Regression exit codes (.+)',tests)[1])
    assert len(exits)==4 and not any(exits.values()) and 'server stopped' in tests
    assert '66 passed' in (LAB/'unit.log').read_text('utf-8-sig')
    totals=[int(i) for i in re.findall(r'(\d+) passed',(LAB/'operators.log').read_text('utf-8-sig'))]
    assert len(totals)==19 and sum(totals)==229
    now=datetime.now(timezone.utc)
    images=[read(LAB/(part+'-image.json')) for part in ('api','web')]
    audit=read(LAB/'audit.json')
    native=read(BASE/'phase-k5/verification.json')['performance']['gzip']
    details=dict(images=images,metrics=samples,lifecycle=p['lifecycle'],load=read(primary/'readiness-load.json'),
        audit=digest((LAB/'audit.json').read_bytes()),primary=digest((primary/'results.json').read_bytes()),
        recovery=digest((restore/'results.json').read_bytes()),mobile=p['mobile'],native=native,
        plan=digest((LAB/'plan.json').read_bytes()),status='blocked')
    section=Section(name='Container verification',notes='K.5B supersedes earlier build status. Windows Docker Desktop with synthetic records and an encrypted loopback tunnel. No remote deployment.')
    src=derived(section,'phase-k5b',details,now.date(),'Linux CPU deployment','Isolated synthetic rehearsal','security/readiness')
    section.table('Runtime decision',['Boundary','Outcome'],[
        ['Remote staging','Blocked'],['Public production','Blocked'],['Docker Desktop','Linux AMD64 engine 29.10.2, Compose 5.8.1'],
        ['Local stack','Three healthy services, isolated network'],['NGINX','1.30.9 verified with local TLS'],
        ['Database','Original 0004, two isolated 0008 clusters'],['Owner isolation','Two owners, private photos and exports'],
        ['Synthetic lifecycle','25 steps verified'],['Regression baseline','790 checks passed']],src)
    section.table('Build and startup',['Measure','Result'],[
        ['Downloaded bases',len(read(LAB/'bases.json'))],['Verified Linux wheels',len(read(LAB/'resolved.json'))],
        ['Linux npm install','48 packages'],['API build seconds',round(images[0]['seconds'],2)],
        ['API bytes',images[0]['size']],['Final cached gateway build seconds',round(images[1]['seconds'],2)],
        ['Gateway bytes',images[1]['size']],['Database readiness seconds',round(p['database_seconds'],2)],
        ['Compose after database seconds',round(p['stack_after_database_seconds'],2)]],src)
    section.table('Matched mobile median (ms)',['Location','Home','Market','LCP','CLS'],[
        ['Native gzip']+[native[k]['median'] for k in ('overviewMs','marketReadyMs','lcpMs','cls')],
        ['NGINX HTTPS']+[p['mobile'][k][0] for k in ('overviewMs','marketReadyMs','lcpMs','cls')]],src)
    section.table('Container resources',['Service','Samples','Median CPU %','Peak CPU %','Peak MiB'],samples,src)
    section.table('Recovery and security',['Check','Outcome'],[
        ['Persisted tables',p['persisted_tables']],['Restored tables',r['restored_tables']],
        ['Authenticated payloads',p['archive']['files']],['Recovered sign-in','Verified'],
        ['Application rollback','K4 and K5 on compatible 0008'],['Failed starts rejected',p['failed_candidates_rejected']],
        ['Advisory coordinates',len(audit['queries'])],['Advisory review','Open filelock and OS findings, older development pin'],
        ['Required before staging','Independent security, infrastructure, key custody and access approval']],src)
    section.table('HTTPS latency',['Workload','n','Median ms','P95 ms'],[
        [k,v['n'],round(v['median'],2),v['p95']] for k,v in details['load'].items() if 'n' in v],src)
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
    (LAB/'operator-run.txt').write_text(str(run))
    (LAB/'readiness.json').write_text(json.dumps(details,indent=2))
    print(run)
if __name__=='__main__':collect()

