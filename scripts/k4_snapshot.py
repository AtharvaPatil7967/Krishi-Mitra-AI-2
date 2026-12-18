"""Append aggregate-only security results to the verified K3 operator snapshot."""
from datetime import UTC,datetime
import json
import platform
import re
from uuid import UUID,uuid4
from evaluate_system import BASE,ROOT,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot
LAB=BASE/'phase-k4'
PARENT=UUID('f11fdb58-098f-4c38-be24-7a04a0f737ee')


def read(path):
    return json.loads(path.read_bytes())


def capture():
    parent=verified(BASE/str(PARENT))
    now=datetime.now(UTC)
    proof=read(LAB/'verification.json')
    controls=read(LAB/'controls.json')
    inventory=read(LAB/'inventory.json')['summary']
    assert proof['package']==controls['package'] and proof['release_status']=='blocked'
    assert proof['paths']==91 and proof['previous_paths']==90 and proof['development']=='0004'
    assert proof['backend']>=384 and min(proof[k] for k in ('development_browser','compiled_browser'))>=54
    recovery=proof['recovery']
    assert recovery['files']==controls['authenticated_files'] and recovery['negative_checks']==3
    assert len(controls['failures_rejected'])==12
    tests=(ROOT/'.local/k4-full.log').read_text('utf-8-sig')
    assert len(re.findall(r'test_manager_denial.*? PASSED',tests))==12
    manager=read(ROOT/'.local/staging'/proof['package']/'manager-benchmark.json')['comparison']['farm_manager']
    assert manager['correct_abstention']==4 and manager['structured_success_cases']==4
    evidence=dict(recovery=recovery,security=proof['security'],controls=controls,inventory=inventory,
        backend=proof['backend'],manager=manager,paths=proof['paths'],status=proof['release_status'])
    section=Section(name='Security and recovery',notes='K4 · Synthetic accounts and local restore only. No production certification or independent assessment.')
    src=derived(section,'phase-k4',evidence,now.date(),'Offline security assessment','Disposable rehearsal','security/readiness')
    section.table('Account and data protection',['Control','Local evidence'],[
        ['Authentication','Password change with reauthentication and revocation'],
        ['Session expiry','30 min idle and 8 h absolute on 0008'],
        ['Authorization','Two-owner and private export checks'],
        ['API contracts','90 retained plus 1 account path'],
        ['Private files','Owner-only photos and reviewed reports'],
        ['Privacy requests','Bounded JSON, deletion pending review'],
        ['AI security','12 deterministic denials, 4 completions and 4 abstentions in matched set'],
        ['Providers','Live and hosted access disabled'],
        ['Schema','Original 0004, disposable 0008']],src)
    section.table('Encrypted restore',['Measure','Result'],[
        ['Protection','AES-256-GCM and separate Windows user key protection'],
        ['Authenticated files',recovery['files']],['Compared tables',recovery['tables']],
        ['Rejected invalid archives',recovery['negative_checks']],['Encrypted bytes',recovery['encrypted_bytes']],
        ['Encryption seconds',recovery['encryption_seconds']],['Restore seconds',recovery['restore_seconds']],
        ['Recovery readback','Sign-in, farm and pending request verified']],src)
    section.table('Local security performance',['Operation','Samples','Median ms','P95 ms','Max ms'],[
        [k,v['n'],v['median_ms'],v['p95_ms'],v['max_ms']] for k,v in {**proof['security'],**controls['timings']}.items()],src)
    section.table('Outstanding release controls',['Area','Decision'],[
        ['Findings addressed locally','Session idle limit, revocation, owner export, archive integrity'],
        ['Failure checks',len(controls['failures_rejected'])],
        ['Installed Python distributions',inventory['installed_python']],['Frontend lock entries',inventory['locked_frontend']],
        ['Supply chain','Current advisories and native binary review pending'],
        ['External controls','Recovery delivery, admin MFA, TLS, off-host restore pending'],
        ['Independent assessment','Privacy and security review required'],
        ['Production release','Blocked']],src)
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

