"""Append aggregate-only deployment evidence to the verified K4 operator snapshot."""
from datetime import UTC,datetime
import json
import platform
from uuid import UUID,uuid4
from evaluate_system import BASE,ROOT,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot
LAB=BASE/'phase-k5'
PARENT=UUID('889065c7-dc9a-4ea4-979a-5112f2bb773d')


def read(path):
    return json.loads(path.read_bytes())


def capture():
    parent=verified(BASE/str(PARENT))
    now=datetime.now(UTC)
    proof=read(LAB/'verification.json')
    controls=read(LAB/'controls.json')
    inventory=read(LAB/'inventory.json')['summary']
    assert proof['package']==controls['package'] and proof['release_status']=='blocked'
    assert proof['paths']==91 and proof['previous_paths']==91 and proof['development']=='0004'
    assert proof['backend']>=384 and min(proof[k] for k in ('development_browser','compiled_browser'))>=54
    recovery=proof['recovery']
    assert recovery['files']==controls['authenticated_files'] and recovery['negative_checks']==3
    assert len(controls['failures_rejected'])==12
    docker=read(LAB/'docker.json')
    runtime=read(LAB/'preflight.json')
    candidate=read(LAB/'candidate.json')
    assert not candidate['staging_approved'] and not candidate['public_approved']
    assert proof['combined_total']>=755 and docker['config_verified']
    observed=read(LAB/'metrics.json')
    assert observed['release']==proof['package'] and observed['recovery']==recovery
    assert observed['tls']==proof['tls'] and observed['workloads']==proof['readiness-load']
    evidence=dict(recovery=recovery,controls=controls,inventory=inventory,observed=observed,
        host={k:runtime[k] for k in ('os','logical','ramMiB','freeGiB')},
        docker=docker,latency=proof['performance'],tls=proof['tls'],load=proof['readiness-load'],
        artifacts=candidate['version'],status='blocked')
    section=Section(name='Deployment readiness',notes='K5 · Local Windows rehearsal. The native TLS adapter is separate from the proposed NGINX gateway. No external deployment.')
    src=derived(section,'phase-k5',evidence,now.date(),'Deployment verification','Disposable synthetic records','security/readiness')
    section.table('Infrastructure and authorization',['Boundary','Result'],[
        ['Public release','Blocked'],['Remote staging','Awaiting server, controlled access, DNS and TLS'],
        ['CI and delivery','Local checks, manual approval required'],
        ['Container builds','Blocked pending reviewed Linux images and caches'],
        ['Container startup','Unverified'],['NGINX','Configuration only, no runtime'],
        ['Local HTTPS','Verified with ephemeral certificate and native proxy']],src)
    section.table('Runtime preflight',['Workstation','Result'],[
        ['Host',runtime['os']],['Logical processors',runtime['logical']],['RAM (MiB)',runtime['ramMiB']],
        ['Free disk (GiB)',runtime['freeGiB']],['Cached images at last check',docker['image_count']],['Engine and client',docker['versions']],['Compose',docker['compose']],
        ['Compose structure','CLI validated, isolated namespace and loopback ports']],src)
    section.table('Native verification',['Scope','Evidence'],[
        ['Database','Original 0004, isolated 0008 upgrade and rollback guards'],
        ['Persistence','18 table fingerprints, private photos and pending review restored'],
        ['Verified artifacts','Vision, 125 forecast checksums and FAISS'],
        ['Lifecycle','Synthetic farm, market, report and financial checks'],
        ['Security','Two owners, Secure cookies, password change, export'],
        ['Isolation','Loopback guard, browser proxy and disabled providers'],
        ['Rollback','Compatible K4 package and K5 return on 0008'],
        ['Authenticated entries',recovery['files']],['Restore seconds',recovery['restore_seconds']],
        ['Off-host restore','Pending independent key custody and drill']],src)
    section.table('Packaged service observations',['Measure','Value'],[
        ['API paths retained',proof['paths']],['Historical observations',proof['archive']],
        ['Backend tests',proof['backend']],['Development browser',proof['development_browser']],
        ['Compiled browser',proof['compiled_browser']],['Infrastructure checks',proof['infra_tests']],
        ['HTTP responses including denials',observed['totals']['n']],
        ['5xx including unavailable features',observed['server_errors']],
        ['Planner throttles',observed['planner'].get('429',0)],
        ['Peak API working set (MiB)',round(observed['api_peak_bytes']/1048576,1)],
        ['Farm probe CPU (% of one logical core)',observed['resources']['api_core_percent']],
        ['Peak database sessions',observed['resources']['runtime_sessions_peak']],
        ['Container resource use','Unmeasured']],src)
    section.table('Matched browser laboratory',['Encoding','Contexts','Home median ms','Market median ms','Median layout shift'],[
        [name,5,v['overviewMs']['median'],v['marketReadyMs']['median'],v['cls']['median']]
        for name,v in proof['performance'].items()],src)
    section.table('Local TLS workloads',['Workload','Samples','Median ms','P95 ms','Maximum ms','Errors'],[
        [name,v['n'],v['median'],v['p95'],v['maximum'],v['errors']]
        for name,v in proof['readiness-load'].items() if 'n' in v],src)
    identifier=uuid4()
    payload=parent.model_dump()
    payload.update(run_id=identifier,captured_at=now,inherited_from=parent.run_id,
                   generated_with={'Python':platform.python_version()},sections=[*payload['sections'],section])
    output=BASE/str(identifier)
    output.mkdir()
    content=Snapshot.model_validate(payload).model_dump_json(indent=2).encode()
    (output/'snapshot.json').write_bytes(content)
    (output/'snapshot.sha256').write_text(digest(content),encoding='ascii')
    render(output,verified(output))
    (LAB/'operator-run.txt').write_text(str(identifier),encoding='ascii')
    (LAB/'readiness.json').write_text(json.dumps(evidence,indent=2),encoding='utf8')
    print(identifier)


if __name__=='__main__':
    capture()

