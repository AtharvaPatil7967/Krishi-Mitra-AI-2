"""K3 operator practice recorder. No production ingestion or database connection."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import re
from statistics import median,mean
import subprocess
import sys
from typing import Literal,Annotated
from pydantic import BaseModel,ConfigDict,Field,AwareDatetime,model_validator

ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'.local/evaluations/phase-k3'
VERSION='K3-v1'
TASKS={line.split('|')[1]:line.split('|')[2:-1] for line in
       (ROOT/'docs/FARMER_EVALUATION_TASK_REGISTRY.md').read_text('utf8').splitlines() if line.startswith('|T')}
SCORED={'completed','partial','failed'}
Language=Literal['en-IN','hi-IN','mr-IN']
Rating=Annotated[int,Field(ge=1,le=5,strict=True)]
Count=Annotated[int,Field(ge=0,le=9999,strict=True)]
Answer=Literal['correct','incorrect','uncertain']
Note=Annotated[str,Field(max_length=300)]
Verdict=Literal['supported','partial','unsupported','incorrect','harmful','unassessable']


class Strict(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True,allow_inf_nan=False)

    @model_validator(mode='after')
    def privacy(self):
        for value in self.__dict__.values():
            if isinstance(value,str) and re.search(r'@|https?://|(?:\d[\s-]*){7}|[+\-]?\d{1,3}\.\d{4,}|[\x00-\x1f]',value):
                raise ValueError('Private or unsafe text')
        return self


class Issue(Strict):
    category:Literal['navigation','terminology','finance','agriculture','evidence','language','accessibility',
                     'performance','entry','recovery','trust','privacy','missing']
    severity:Literal['critical','major','moderate','minor']
    interpretation:Note
    state:Literal['open','reviewed','fixed','retested']='open'


class Task(Strict):
    task:str
    arm:Literal['A','B','C','D']
    status:Literal['completed','partial','failed','declined','interrupted','not_attempted']
    start:AwareDatetime|None=None
    end:AwareDatetime|None=None
    interactions:Count|None=None
    errors:Count|None=None
    assistance:Literal['none','repeat','hint','takeover']|None=None
    comprehension:Answer|None=None
    critical:bool|None=Field(None,strict=True)
    satisfaction:Rating|None=None
    feedback:Note=''
    notes:Note=''
    issues:list[Issue]=Field(default_factory=list,max_length=10)

    @model_validator(mode='after')
    def check(self):
        if self.task not in TASKS or (self.arm in ('C','D') and self.task not in ('T20','T21')):
            raise ValueError('Invalid task')
        if (self.start is None)!=(self.end is None) or self.start and self.end<self.start:
            raise ValueError('Invalid time')
        if self.status in SCORED:
            if None in (self.start,self.interactions,self.errors,self.assistance,self.critical):
                raise ValueError('Incomplete attempt')
            if self.assistance=='takeover' and self.status=='completed':
                raise ValueError('Moderator completion')
        elif self.satisfaction is not None or self.comprehension is not None:
            raise ValueError('Unscored task')
        return self


class Session(Strict):
    version:Literal['K3-v1']
    origin:Literal['synthetic']
    participant:str=Field(pattern=r'^SIM-[A-Z]{4,10}$')
    session:str=Field(pattern=r'^RUN-[A-Z]{4,10}$')
    language:Language
    device:Literal['phone','tablet','desktop']
    consent:Literal['granted','declined','withdrawn']
    state:Literal['closed','stopped']
    tasks:list[Task]=Field(max_length=50)
    questionnaire:dict[str,Rating]=Field(default_factory=dict)
    probes:dict[str,Answer]=Field(default_factory=dict)

    @model_validator(mode='after')
    def valid(self):
        if self.consent!='granted' and (self.tasks or self.questionnaire or self.probes or self.state!='stopped'):
            raise ValueError('Consent required')
        if self.consent=='granted' and not self.tasks:
            raise ValueError('Record task dispositions')
        if len({(t.arm,t.task) for t in self.tasks})!=len(self.tasks):
            raise ValueError('Duplicate task')
        if any(not re.fullmatch(r'Q(?:[1-9]|10)',k) for k in self.questionnaire):
            raise ValueError('Unknown item')
        if any(not re.fullmatch(r'F[1-3]|U[1-8]',k) for k in self.probes):
            raise ValueError('Unknown probe')
        return self


class Review(Strict):
    origin:Literal['synthetic']
    reviewer:str=Field(pattern=r'^REV-[A-Z]{4,10}$')
    case:str=Field(pattern=r'^E(?:0[1-9]|10)$')
    decision:Verdict
    rationale:Note
    source:Note


def ratio(a,b):
    return dict(numerator=a,denominator=b,rate=a/b if b else None)


def distribution(values):
    v=sorted(values)
    return dict(n=len(v),median=median(v) if v else None,min=v[0] if v else None,
                max=v[-1] if v else None,p90=v[(9*len(v)-1)//10] if v else None)


def summarize(tasks):
    scored=[t for t in tasks if t.status in SCORED]
    n=len(scored)
    def rate(condition):
        return ratio(sum(condition(t) for t in scored),n)
    return dict(dispositions=dict(Counter(t.status for t in tasks)),completion=rate(lambda t:t.status=='completed'),
        unassisted=rate(lambda t:t.status=='completed' and t.assistance=='none'),
        partial=rate(lambda t:t.status=='partial'),critical=rate(lambda t:t.critical),
        assistance=rate(lambda t:t.assistance!='none'),
        comprehension=ratio(sum(t.comprehension=='correct' for t in scored),sum(t.comprehension is not None for t in scored)),
        comprehension_missing=sum(t.comprehension is None for t in scored),
        seconds=distribution([(t.end-t.start).total_seconds() for t in scored]),
        interaction_counts=distribution([t.interactions for t in scored]),errors=sum(t.errors for t in scored),
        satisfaction=distribution([t.satisfaction for t in scored if t.satisfaction is not None]),
        missing_satisfaction=sum(t.satisfaction is None for t in scored))


def analyze(records,reviews=()):
    if len({s.session for s in records})!=len(records):
        raise ValueError('Duplicate session')
    withdrawn={s.participant for s in records if s.consent=='withdrawn'}
    eligible=[s for s in records if s.consent=='granted' and s.participant not in withdrawn]
    tasks=[t for s in eligible for t in s.tasks]
    people=defaultdict(list)
    pairs=defaultdict(dict)
    for s in eligible:
        people[s.participant].extend(s.tasks)
        for t in s.tasks:
            if t.status in SCORED:
                arms=pairs[s.participant,s.language,s.device,t.task]
                arms.setdefault(t.arm,[]).append((t.start,t.status=='completed'))
    paired={}
    for a,b in ('AB','CD'):
        differences=defaultdict(list)
        for (pid,_,_,_),arms in pairs.items():
            if a in arms and b in arms:
                first=[]
                for arm in (a,b):
                    earliest=min(start for start,_ in arms[arm])
                    outcomes={ok for start,ok in arms[arm] if start==earliest}
                    if len(outcomes)==1:
                        first.append(outcomes.pop())
                if len(first)==2:
                    differences[pid].append(int(first[1])-int(first[0]))
        paired[a+b]=distribution([mean(d) for d in differences.values()])
    expert=defaultdict(dict)
    for r in reviews:
        if r.reviewer in expert[r.case]:
            raise ValueError('Duplicate reviewer')
        expert[r.case][r.reviewer]=r.decision
    comparable=[v for v in expert.values() if len(v)>1]
    issues=[i for t in tasks for i in t.issues]
    def probes(prefix):
        answers=[v for s in eligible for k,v in s.probes.items() if k.startswith(prefix)]
        return dict(correct=ratio(answers.count('correct'),len(answers)),uncertain=answers.count('uncertain'),
                    unrecorded=len(eligible)*(3 if prefix=='F' else 8)-len(answers))
    return dict(origin='synthetic',version=VERSION,participants=len(people),sessions=len(eligible),
        closed=sum(s.state=='closed' for s in eligible),excluded=len(records)-len(eligible),
        overall=summarize(tasks),by_task={k:summarize([t for t in tasks if t.task==k]) for k in sorted({t.task for t in tasks})},
        by_language={lang:dict(people=len({s.participant for s in eligible if s.language==lang}),
                tasks=summarize([t for s in eligible if s.language==lang for t in s.tasks]))
                for lang in sorted({s.language for s in eligible})},
        person_completion=distribution([v for ts in people.values() if (v:=summarize(ts)['completion']['rate']) is not None]),
        paired_differences=paired,finance=probes('F'),uncertainty=probes('U'),
        questionnaire={k:dict(ratings=distribution([s.questionnaire[k] for s in eligible if k in s.questionnaire]),
            missing=sum(k not in s.questionnaire for s in eligible)) for k in (f'Q{i}' for i in range(1,11))},
        expert_agreement=ratio(sum(len(set(v.values()))==1 for v in comparable),len(comparable)),
        issues={k:dict(Counter(getattr(i,k) for i in issues)) for k in ('severity','category','state')})


def write_record(folder,record):
    key=record.session if isinstance(record,Session) else record.reviewer+'-'+record.case
    with (folder/(key+'.json')).open('x',encoding='utf8') as f:
        f.write(record.model_dump_json(indent=2))


def export(folder):
    sessions=[]
    reviews=[]
    for p in sorted(folder.glob('*.json')):
        if p.is_symlink() or p.stat().st_size>262144:
            raise ValueError('Invalid record')
        if p.name.startswith('RUN-'):
            sessions.append(Session.model_validate_json(p.read_bytes()))
        elif p.name.startswith('REV-'):
            reviews.append(Review.model_validate_json(p.read_bytes()))
        else:
            raise ValueError('Unexpected file')
    return analyze(sessions,reviews)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['session','review','export','schema'])
    action=parser.parse_args().action
    subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',
                    str(ROOT/'scripts/evaluation/protect_report.ps1')],check=True)
    folder=LAB/'synthetic'
    for p in (LAB,folder):
        if p.is_symlink() or p.is_junction():
            raise ValueError('Unexpected link')
        p.mkdir(exist_ok=True)
    if action in ('session','review'):
        raw=sys.stdin.buffer.read(262145)
        if len(raw)>262144:
            raise ValueError('Input limit')
        write_record(folder,(Session if action=='session' else Review).model_validate_json(raw))
    else:
        obj=export(folder) if action=='export' else {m.__name__:m.model_json_schema() for m in (Session,Review)}
        target=LAB/(action+'.json')
        with target.with_suffix('.tmp').open('x',encoding='utf8') as f:
            json.dump(obj,f,indent=2,allow_nan=False)
        target.with_suffix('.tmp').replace(target)
    print('Synthetic practice only. No genuine records accepted.')


if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,subprocess.CalledProcessError):
        raise SystemExit('Operation refused. Check consent, record schema, duplicate IDs and protected storage.') from None

