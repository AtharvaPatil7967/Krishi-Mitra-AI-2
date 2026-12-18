"""Private snapshot contract. Every measurement retains a scope, unit and evidence identity."""
from datetime import date, datetime
from math import isclose
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

Scope = Literal['historical replay','internal PlantVillage','external PlantDoc','unsupported crops',
                'validation diagnostic','rule fixtures','hypothetical arithmetic','held-out retrieval',
                'local deterministic','synthetic transport','actual hosted','archive inventory',
                'historical benchmark','runner process','release review']
Status = Literal['measured','unavailable','not evaluated','not applicable','failed verification']
UNITS = {
    'MAE':'INR/quintal','RMSE':'INR/quintal','sMAPE':'%', 'accuracy':'fraction',
    'macro precision':'fraction','macro recall':'fraction','macro F1':'fraction',
    'coverage':'fraction','selective accuracy':'fraction','false acceptance':'fraction',
    'ECE':'fraction','Brier':'score','median latency':'ms','p95 latency':'ms',
    'Recall@3':'fraction','Precision@3':'fraction','MRR':'fraction','abstention':'fraction',
    'citation resolution':'fraction','direct excerpt support':'fraction','routing':'fraction',
    'status correctness':'fraction','valid arguments':'fraction','evidence returned':'fraction',
    'no evidence':'fraction','clarification':'fraction','provenance':'fraction','fact checks':'fraction',
    'checks passed':'count','remaining quantity':'quintals','sell now':'INR','sell later':'INR',
    'difference':'INR','break-even':'INR/quintal','observations':'count','markets':'count',
    'commodities':'count','series':'count','observation age':'days','approved documents':'count',
    'indexed passages':'count','requests':'count','errors':'count','timeouts':'count',
    'capacity rejections':'count','provider errors':'count','realized profit':'INR',
    'field diagnostic accuracy':'fraction','live forecast accuracy':'fraction','crop-loss accuracy':'fraction',
    'hosted faithfulness':'fraction','hosted routing':'fraction','trading-day gaps':'count',
    'database available':'count','deployment-wide requests':'count',
}
UNMEASURED = {'field diagnostic accuracy','live forecast accuracy','crop-loss accuracy','hosted faithfulness',
              'hosted routing','realized profit','trading-day gaps','deployment-wide requests'}

class Contract(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)

class Metric(Contract):
    metric_id: str
    name: str
    value: float | None
    unit: str
    numerator: int | None = Field(default=None, ge=0)
    denominator: int | None = Field(default=None, gt=0)
    n: int | None = Field(default=None, gt=0)
    scope: Scope
    source: str
    status: Status
    context: str = ''
    @model_validator(mode='after')
    def consistent(self):
        if UNITS.get(self.name) != self.unit or (self.status=='measured') != (self.value is not None):
            raise ValueError('Invalid unit, metric or missing-value state')
        if self.value is not None:
            if self.name in UNMEASURED or (self.unit=='fraction' and not 0 <= self.value <= 1):
                raise ValueError('Unsupported measured claim')
            if self.unit=='count' and (self.value<0 or not self.value.is_integer()):
                raise ValueError('Invalid count')
        if self.name in ('MAE','RMSE','sMAPE') and self.scope!='historical replay':
            raise ValueError('Forecast score needs held-out replay context')
        if self.name=='accuracy' and self.scope not in ('internal PlantVillage','external PlantDoc'):
            raise ValueError('Unrecognized classifier split')
        if self.source=='docs/RELIABILITY_TEST_REPORT.md' and self.scope!='historical benchmark':
            raise ValueError('Historical benchmark cannot be relabeled')
        retrieval_evidence = {'citation resolution':'docs/RAG_HELD_OUT.json',
                              'direct excerpt support':'docs/RAG_RETRIEVAL_EVALUATION.md'}
        if self.name in retrieval_evidence and (self.scope!='held-out retrieval'
                or self.source!=retrieval_evidence[self.name]):
            raise ValueError('Citation and content support require their respective evidence')
        if self.name in ('sell now','sell later','difference','break-even','remaining quantity') and self.scope!='hypothetical arithmetic':
            raise ValueError('Unverified financial outcome')
        if self.scope=='actual hosted' and self.status=='measured':
            raise ValueError('No authorized hosted evaluation')
        if (self.numerator is None)!=(self.denominator is None):
            raise ValueError('Incomplete ratio')
        if self.denominator is not None and (self.unit!='fraction' or self.numerator>self.denominator
            or self.value is None or not isclose(self.value,self.numerator/self.denominator)
            or self.n!=self.denominator):
            raise ValueError('Inconsistent ratio')
        return self

class Evidence(Contract):
    identifier: str
    sha256: str = Field(pattern=r'^[a-f0-9]{64}$')
    date: date
    model: str
    dataset: str
    category: Literal['predictive accuracy','classification quality','retrieval quality','tool orchestration',
                      'data coverage','rule correctness','service reliability','performance','security/readiness']

class Table(Contract):
    title: str
    columns: list[str]
    rows: list[list[str | int | float | None]]
    source: str
    @model_validator(mode='after')
    def dimensions(self):
        if any(len(row)!=len(self.columns) for row in self.rows):
            raise ValueError('Invalid table width')
        return self

class Section(Contract):
    name: str
    notes: str
    evidence: dict[str,Evidence] = {}
    metrics: list[Metric] = []
    tables: list[Table] = []
    failure: str | None = None
    def metric(self,name,value,scope,source,n=None,context='',status='measured',pair=None):
        self.metrics.append(Metric(metric_id=f'{self.name}/{scope}/{context}/{name}',name=name,value=value,
            unit=UNITS[name],scope=scope,source=source,n=n,context=context,status=status,
            numerator=pair[0] if pair else None,denominator=pair[1] if pair else None))
    def ratio(self,name,a,b,scope,source,context=''):
        self.metric(name,a/b if b else None,scope,source,b or None,context,
                    'measured' if b else 'unavailable',(a,b) if b else None)
    def table(self,title,columns,rows,source):
        self.tables.append(Table(title=title,columns=columns,rows=rows,source=source))

class Snapshot(Contract):
    schema_version: Literal[1] = 1
    run_id: UUID
    captured_at: datetime
    git_revision: str | None
    versions: dict[str,str]
    generated_with: dict[str,str] | None = None
    inherited_from: UUID | None = None
    readiness: dict[str,str]
    sections: list[Section]
    @model_validator(mode='after')
    def boundaries(self):
        if self.captured_at.utcoffset() is None or self.captured_at.utcoffset().total_seconds()!=0:
            raise ValueError('UTC capture time required')
        if self.readiness!={'Local research/demo':'Conditionally ready','Controlled staging':'Blocked','Public deployment':'Blocked'}:
            raise ValueError('Unreviewed release decision')
        for section in self.sections:
            ids=[m.metric_id for m in section.metrics]
            if len(ids)!=len(set(ids)): raise ValueError('Duplicate metric')
            for item in [*section.metrics,*section.tables]:
                if item.source not in section.evidence: raise ValueError('Missing source identity')
            for key,src in section.evidence.items():
                if key!=src.identifier or src.date>self.captured_at.date(): raise ValueError('Source identity or date')
        return self
