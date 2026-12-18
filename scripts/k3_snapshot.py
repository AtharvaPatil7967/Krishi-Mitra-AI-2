"""Append aggregate-only study readiness to the verified K2 operator snapshot."""
from datetime import UTC,datetime
import json
import platform
import re
import subprocess
from uuid import UUID,uuid4
from evaluate_system import BASE,ROOT,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot
from k3_study import TASKS,LAB,export

PARENT=UUID('aea6228d-c746-440b-83e5-c4db649f340c')


def read(path):
    return json.loads(path.read_bytes())


def reconcile(parent):
    k2=BASE/'phase-k2'
    raw={name:read(k2/(name+'.json')) for name in ('data','vision','forecast','ledger','rag','agents','candidates')}
    pin=parent.sections[-1].evidence['phase-k2'].sha256
    if digest(json.dumps(raw,sort_keys=True,default=str).encode())!=pin:
        raise ValueError('K2 evidence drift')
    proof=read(k2/'verification.json')
    assert [proof[k] for k in ('backend','development_browser','compiled_browser','private_operator','total',
        'paths','archive','scanned_artifacts','lifecycle_steps')]==[368,52,52,172,644,90,35479,1545,25]
    vision=raw['vision']
    for split,n,hits,accepted,correct in [('test',344,316,278,275),('external',44,18,22,13)]:
        q=vision[split]['quality_policy']
        assert [q['accuracy']['n'],q['accuracy']['hits'],q['coverage']['hits'],q['selective_accuracy']['hits']]==[n,hits,accepted,correct]
    assert q['coverage']['rate']==.5 and round(vision['inference_ms']['median'],2)==29.08
    assert vision['test']['quality_policy']['unknown_acceptance']['unknown_crop']['rate']==.25
    forecast=raw['forecast']
    assert forecast['legacy']==10787 and sum(x['n'] for x in forecast['horizons'].values())==9825
    for h,last,selected in [(1,277.53,278.31),(3,340.74,349.76),(7,458.53,448.02),(14,575.83,529.92),(28,856.90,629.11)]:
        item=forecast['horizons'][str(h)]
        assert len(item['groups']['series'])==38
        assert [round(item['metrics'][key]['mae'],2) for key in ('last',item['selected'])]==[last,selected]
        if h in (1,3):
            bands=item['groups']['volatile']['True']['intervals']
            assert [round(bands[k]['coverage']*100,1) for k in ('fixed','conditional')]==([30.7,43.1] if h==1 else [28.2,43.2])
    r=raw['rag']
    assert r['identifiers']==20 and r['tamper_rejected']==3 and len(r['chunking'])==4
    for key,n in [('scoped_dense',6),('scoped_bm25',7)]:
        rank=r['rankings'][key]
        assert rank['metrics']['3']['direct_passage_hits']==n and rank['metrics']['3']['document_hits']==8 and rank['abstained']==16
    a=raw['agents']
    assert len(a['registered'])==11 and sum(a['contracts'].values())==21 and not any(a['genuine'].values())
    for arm,name,extra in [('A','scoped_assistant',6),('B','farm_manager',11)]:
        assert a['comparison'][name]['exact_route']==8 and a['comparison'][name]['correct_abstention']==4
        assert a['extended'][arm]['exact']==extra and a['extended'][arm]['withheld']==12
    return pin


def capture():
    subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',
                    str(ROOT/'scripts/evaluation/protect_report.ps1')],check=True)
    parent=verified(BASE/str(PARENT))
    pin=reconcile(parent)
    now=datetime.now(UTC)
    aggregate=export(LAB/'synthetic')
    if aggregate!=read(LAB/'export.json'):
        raise ValueError('Refresh synthetic export')
    locales={k:json.JSONDecoder().raw_decode((ROOT/'frontend/src/locales'/f'{k}-IN.ts').read_text('utf8').removeprefix('export default '))[0] for k in ['en','hi','mr']}
    assert all(set(v)==set(locales['en']) for v in locales.values())
    tests=(LAB/'study-tests.log').read_text('utf-8-sig')
    count=int(re.search(r'(\d+) passed',tests)[1])
    comparison=read(LAB/'comparison.json')
    assert [x['arm'] for x in comparison]==['A','B'] and all(x['stage_retained'] and x['external']==0 for x in comparison)
    log=(ROOT/'.local/k3-full.log').read_text('utf-8-sig')
    assert 'Synthetic study account verified' in log and comparison[1]['id'] in log
    files=['FARMER_EVALUATION_TASK_REGISTRY','PARTICIPANT_INFORMATION_AND_CONSENT_DRAFT',
           'FARMER_EVALUATION_QUESTIONNAIRE','FINANCIAL_COMPREHENSION_EVALUATION',
           'AGRICULTURAL_UNCERTAINTY_EVALUATION','INDEPENDENT_AGRICULTURAL_EXPERT_REVIEW',
           'REGIONAL_LANGUAGE_REVIEW_PROTOCOL','PHYSICAL_DEVICE_ACCESSIBILITY_PROTOCOL',
           'FARMER_USABILITY_EVALUATION_PLAN','INDEPENDENT_EVALUATION_DATA_DICTIONARY',
           'FARMER_FEEDBACK_AND_REMEDIATION','SUPERVISED_PILOT_APPROVAL_REQUEST']
    materials={f:digest((ROOT/'docs'/(f+'.md')).read_bytes()) for f in files}
    evidence=dict(k2=pin,materials=materials,comparison=comparison,tests=count,
        recorder=digest((ROOT/'scripts/k3_study.py').read_bytes()),practice=aggregate,
        catalogues={k:len(v) for k,v in locales.items()},genuine_collection=False)
    section=Section(name='Independent study preparation',notes='K3-v1 · Synthetic verification only. No recruitment, genuine records, expert opinions or physical-device results.')
    src=derived(section,'phase-k3',evidence,now.date(),'Local study tools','Practice and engineering checks','security/readiness')
    section.table('Independent evidence',['Study measure','Status'],[
        ['Recruitment','Closed pending separate approval'],['Genuine farmers',0],['Completed genuine sessions',0],
        ['Independent expert reviews',0],['Task success and assistance','Unavailable'],
        ['Financial and uncertainty comprehension','Unavailable'],['Satisfaction and reviewer agreement','Unavailable'],
        ['Genuine issues by severity','No submissions'],['Native review','Pending Hindi, Marathi and English'],
        ['Physical devices and screen readers','Pending supervised review'],
        ['Next decision','Approve ethics, privacy, materials and supervised pilot separately']],src)
    stats=aggregate['overall']
    section.table('Synthetic practice only',['Measure','Value'],[
        ['Task cards',len(TASKS)],['Practice sessions',aggregate['sessions']],['Closed',aggregate['closed']],
        ['Completion',stats['completion']['rate']],['Assistance',stats['assistance']['rate']],
        ['Finance comprehension',aggregate['finance']['correct']['rate']],
        ['Uncertainty comprehension',aggregate['uncertainty']['correct']['rate']],
        *[[severity,aggregate['issues']['severity'].get(severity,0)] for severity in ('critical','major','moderate','minor')]
    ],src)
    section.table('Automated study checks',['Check','Evidence'],[
        ['Recorder and analysis',count],['Seeded farm and finances','Disposable 0007 verified'],
        *[[k+'-IN message keys',len(v)] for k,v in locales.items()],
        ['Accessibility comparison','Keyboard retry and retained stage in both packages'],
        ['Remediation','Practice replay identified and budget wording clarified'],
        ['Release','Restricted pending separate evaluation and deployment approval']],src)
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

