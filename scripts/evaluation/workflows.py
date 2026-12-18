from datetime import datetime, UTC
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from .evidence import ROOT, derived, source

def held_out(s):
    import evaluate_knowledge
    day='2026-11-18'; path='docs/RAG_HELD_OUT.json'
    import json
    model=json.loads((ROOT/path).read_bytes())['model']
    args=(day,model,'Curated English abstract questions','retrieval quality')
    report=source(s,path,*args)
    actual=evaluate_knowledge.evaluate(persist=False)
    for key in ('index_version','held_out','metrics','citations_resolved','citations_checked'):
        if actual[key]!=report[key]: raise ValueError('Held-out retrieval changed')
    cases=report['held_out']; positive=[r for r in cases if r['expected']]; negative=[r for r in cases if not r['expected']]
    scope='held-out retrieval'
    for name,k in [('Recall@3','recall_at_3'),('Precision@3','precision_at_3'),('MRR','mrr')]:
        s.metric(name,report['metrics'][k],scope,path,len(positive))
    s.ratio('abstention',sum(not r['returned'] for r in negative),len(negative),scope,path)
    s.ratio('citation resolution',report['citations_resolved'],report['citations_checked'],scope,path)
    review='docs/RAG_RETRIEVAL_EVALUATION.md'
    review_text=source(s,review,*args)
    matched=re.search(r'Passage directly supports the requested detail \| (\d+)/(\d+)',review_text)
    s.ratio('direct excerpt support',*map(int,matched.groups()),scope,review)
    for k in ('median','p95'):
        s.metric(k+' latency',report[k+'_service_ms'],scope,path,len(cases),'Stage 8 recorded')
    s.metric('hosted faithfulness',None,'actual hosted',path,status='not evaluated')
    s.table('Held-out questions',['Curated question','Expected article','Retrieved article'],
        [[r['query'],', '.join(r['expected']) or 'No evidence',', '.join(r['returned']) or 'Abstained'] for r in cases],path)

def assistant(s):
    from app.agents.tools import REGISTRY
    path='docs/AGENT_EVAL_RESULTS.json'; scope='local deterministic'
    report=source(s,path,'2026-11-19','Stage 9 local router','27 curated English cases','tool orchestration')
    m=report['metrics']; rows=report['cases']
    if len(rows)!=m['cases'] or sum(r['selected_correct'] for r in rows)!=m['selection_correct']:
        raise ValueError('Routing counts disagree')
    for name,a,b in [('routing','selection_correct','cases'),('status correctness','status_correct','cases'),
        ('valid arguments','valid_arguments','executions'),('evidence returned','evidence_returning_calls','executions'),
        ('clarification','correct_clarifications','expected_clarifications'),('provenance','citations_and_sources_correct','citations_and_sources_checked'),
        ('fact checks','factual_checks_passed','factual_checks')]:
        s.ratio(name,m[a],m[b],scope,path)
    s.ratio('no evidence',sum(status=='no_evidence' for r in rows for status in r['tool_statuses']),m['executions'],scope,path)
    for k in ('median','p95'):
        s.metric(k+' latency',m[k+'_ms'],scope,path,len(rows))
    s.metric('hosted routing',None,'actual hosted',path,status='not evaluated')
    s.table('Local case outcomes',['Case ID','Tools','Status','Tool outcomes','ms'],
        [[r['id'],', '.join(r['tools']),r['status'],', '.join(r['tool_statuses']),r['latency_ms']] for r in rows],path)
    fixture_checks(s,'test_agent.py','synthetic transport','mock_provider or mock_bad or mock_invalid or mock_multitool or mock_abstention or budget_rate')
    fixture_checks(s,'test_agent.py','local deterministic','session_isolation or expiry_capacity')
    s.notes+=' Available adapters: '+', '.join(REGISTRY)+'.'

def fixture_checks(s,file,scope,expression=None):
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'checks.xml'
        run=subprocess.run([sys.executable,'-m','pytest','-q','-c','backend/pytest.ini','backend/tests/'+file,
            '--junitxml',str(path),*(['-k',expression] if expression else [])],cwd=ROOT,capture_output=True,timeout=150)
        if run.returncode: raise ValueError('Deterministic regression failed')
        cases=ET.parse(path).findall('.//testcase')
        if not cases or any(any(x.tag in ('failure','error','skipped') for x in case) for case in cases):
            raise ValueError('Incomplete regression')
    ids=[r.attrib['name'] for r in cases]
    key=derived(s,file+' '+scope,ids,datetime.now(UTC).date(),'Stage 12 regression',file,'tool orchestration' if file=='test_agent.py' else 'rule correctness')
    s.metric('checks passed',len(ids),scope,key,len(ids))
    s.table(scope+' verified checks',['Passed check'],[[i] for i in ids],key)
    return key

def weather(s):
    from app.services.risk_service import RULES
    path='docs/CROP_WEATHER_RULE_SOURCES.md'
    source(s,path,'2026-11-18','1.0.0','NHB tomato exposure guidance','rule correctness')
    fixture_checks(s,'test_weather_risk.py','rule fixtures')
    s.table('Reviewed exposure rules',['Rule','Temperature °C','Condition','Stages','Source'],
        [[r['title'],r['threshold'],'Above' if r['above'] else 'Below',', '.join(r['stages'] or ['Any']),str(r['citations'][0].url)] for r in RULES],path)
    s.metric('crop-loss accuracy',None,'rule fixtures',path,status='not evaluated')

def selling(s):
    from app.services.selling_service import compare
    from app.schemas.selling import ManualSelling
    from test_selling import MANUAL
    key=fixture_checks(s,'test_selling.py','hypothetical arithmetic')
    result=compare(ManualSelling.model_validate(MANUAL))
    fields={'remaining quantity':result.later.quantity_quintals,'sell now':result.now.net_inr,
            'sell later':result.later.net_inr,'difference':result.difference_inr,'break-even':result.break_even_future_price}
    calculation=derived(s,'selling-reference-case',{'inputs':MANUAL,'outputs':fields},datetime.now(UTC).date(),
                       'Stage 7 decimal engine','100 hypothetical quintals','rule correctness')
    for name,value in fields.items(): s.metric(name,float(value),'hypothetical arithmetic',calculation,1)
    s.metric('realized profit',None,'hypothetical arithmetic',key,status='not evaluated')
