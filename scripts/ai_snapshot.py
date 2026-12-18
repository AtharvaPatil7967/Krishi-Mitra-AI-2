"""Append protected Phase K2 evidence to the immutable K1 snapshot."""
from datetime import UTC,datetime
import json
import platform
import subprocess
from uuid import UUID,uuid4
from evaluate_system import BASE,ROOT,render,verified
from evaluation.evidence import derived,digest
from evaluation.schema import Section,Snapshot

PARENT=UUID('bf22f220-8736-4e5a-b49c-29c0ba0a13ea')


def capture():
    folder=BASE/'phase-k2'
    parent=verified(BASE/str(PARENT))
    now=datetime.now(UTC)
    section=Section(name='Phase K2 AI validation',notes='Historical replay and development evidence only. No independent field, farmer or generative results. All release gates retained.')
    raw={}
    for name in ['data','vision','forecast','ledger','rag','agents','candidates']:
        content=(folder/(name+'.json')).read_bytes()
        obj=json.loads(content)
        if obj['execution']['code_sha256']!=digest((ROOT/'scripts'/('k2_'+name+'.py')).read_bytes()):
            raise ValueError('Experiment code changed')
        raw[name]=obj
    data,v,f,l,r,a,c=raw.values()
    src=derived(section,'phase-k2',raw,now.date(),'Frozen offline evaluation','Development, synthetic and historical replay','security/readiness')
    def table(title,headers,rows):
        section.table(title,headers,[[round(x,4) if isinstance(x,float) else x for x in row] for row in rows],src)
    table('Data and release decisions',['Capability','Evidence','Restriction'],[
        ['Images',data['images'],'Research only. Independent sites and negatives required'],
        ['Historical prices',data['archive']['rows'],'Replay only. Prospective collection pending'],
        ['Approved passages',r['identifiers'],'Regional and language review pending'],
        ['Genuine inference','Unavailable','No approved local generator. Hosted disabled'],
        ['Independent validation','Unavailable','Consent and blinded review required'],
        ['Promotion','Blocked','No activation or publication']])
    table('Image screening',['Split','Forced correct','Supported','Accepted','Correct accepted','ECE','Scaled ECE','Brier','Scaled Brier'],
        [[s,q['accuracy']['hits'],q['accuracy']['n'],q['coverage']['hits'],q['selective_accuracy']['hits'],
          q['ece10'],v[s]['temperature']['ece10'],q['brier'],v[s]['temperature']['brier']]
         for s in ('test','external') for q in [v[s]['quality_policy']]])
    unknown=v['test']['quality_policy']['unknown_acceptance']['unknown_crop']
    table('Unknown crop rejection',['Rejected','False accepts','Total','False acceptance'],
        [[unknown['n']-unknown['hits'],unknown['hits'],unknown['n'],unknown['rate']]])
    for s in ('test','external'):
        q=v[s]['quality_policy']
        labels=list(q['classes'])
        table(s+' confusion',['Actual / predicted',*labels],[[label,*row] for label,row in zip(labels,q['confusion'])])
        table(s+' classes',['Class','N','Precision','Recall','F1','Coverage'],
            [[label,x['support'],x['precision'],x['recall'],x['f1'],v[s]['class_coverage'].get(label)] for label,x in q['classes'].items()])
        table(s+' risk curve',['Softmax cutoff','Coverage','Error among retained','Unsupported retained'],v[s]['risk_coverage'])
        table(s+' reliability',['Calibration','Decile from zero','N','Mean score','Accuracy'],
            [[name,*row] for name,bins in v[s]['reliability'].items() for row in bins])
    hs=f['horizons']
    table('Paired historical errors',['Days','Pairs','Missing','Last MAE','Mean MAE','Selected','Selected MAE','Last wins'],
        [[h,x['n'],x['missing'],x['metrics']['last']['mae'],x['metrics']['mean7']['mae'],x['selected'],
          x['metrics'][x['selected']]['mae'],x['last_wins']] for h,x in hs.items()])
    table('Interval tradeoffs',['Days','Method','Coverage','Volatile coverage','Width INR/q','Interval score'],
        [[h,n,z['coverage'],x['groups']['volatile']['True']['intervals'][n]['coverage'],z['width'],z['score']]
         for h,x in hs.items() for n,z in x['intervals'].items()])
    table('Exact series',['Days','Series','N','Last MAE','Selected MAE','Conditional coverage'],
        [[h,n,z['n'],z['metrics']['last']['mae'],z['metrics'][x['selected']]['mae'],z['intervals']['conditional']['coverage']]
         for h,x in hs.items() for n,z in x['groups']['series'].items()])
    table('Retrieval development',['Method','Document R@3','Passage R@3','MRR','Abstained of 16','Median ms','Numeric hits of 2'],
        [[k,x['metrics']['3']['recall'],x['metrics']['3']['passage_recall'],x['mrr'],x['abstained'],x['median_ms'],
          r['extra'][k]['metrics']['3']['direct_passage_hits']] for k,x in r['rankings'].items()])
    table('Citation checks',['Resolved','Tampering rejected','Scoped numeric support of 2'],[[r['identifiers'],r['tamper_rejected'],r['numeric_at3']]])
    table('Deterministic assistants',['Arm','Original routes of 8','Correct abstentions','Median ms','P95 ms','Extra routes of 12','Results withheld'],
        [[name,x['exact_route'],x['correct_abstention'],x['latency']['median_ms'],x['latency']['p95_ms'],
          a['extended'][arm]['exact'],a['extended'][arm]['withheld']]
         for arm,name in [('A','scoped_assistant'),('B','farm_manager')] for x in [a['comparison'][name]]])
    table('Runner resources',['Experiment','Seconds','CPU seconds','Peak MiB'],
        [[key,e['seconds'],e['cpu_seconds'],e['peak_rss']/1048576] for key,obj in raw.items() for e in [obj['execution']]])
    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',
                    str(ROOT/'scripts/evaluation/protect_report.ps1')],check=True)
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
    (folder/'operator-run.txt').write_text(str(identifier),encoding='ascii')
    (folder/'aggregate.json').write_text(json.dumps(section.model_dump(mode='json'),indent=2),encoding='utf8')
    print(identifier)


if __name__=='__main__':
    capture()

