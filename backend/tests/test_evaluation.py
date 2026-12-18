"""Synthetic contract cases. None of these fixtures is exported as agricultural evidence."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from evaluation.schema import Metric, Section, Snapshot, Evidence
from evaluation.evidence import digest, source
from evaluate_system import DECISIONS, verified
from app.main import create_app

def record(**changes):
    values=dict(metric_id='fixture',name='accuracy',unit='fraction',value=.5,numerator=1,
                denominator=2,n=2,scope='internal PlantVillage',source='fixture',status='measured')
    return Metric(**{**values,**changes})

@pytest.mark.parametrize('changes',[
    {'unit':'ms'},{'n':0},{'denominator':0},{'denominator':4},{'n':3},{'numerator':3},
    {'value':None},{'status':'unavailable'},{'name':'arbitrary'},{'scope':'actual hosted'},
    {'name':'field diagnostic accuracy'},{'name':'crop-loss accuracy'},{'name':'live forecast accuracy'},
    {'name':'hosted routing','scope':'synthetic transport'},
    {'name':'realized profit','unit':'INR','numerator':None,'denominator':None},
    {'name':'direct excerpt support','scope':'held-out retrieval','source':'docs/RAG_HELD_OUT.json'},
    {'unit':'ms','name':'median latency','source':'docs/RELIABILITY_TEST_REPORT.md','scope':'runner process','numerator':None,'denominator':None},
])
def test_invalid_evaluation_record(changes):
    with pytest.raises(ValidationError): record(**changes)

def test_absence_and_zero_denominator():
    assert record().value==.5
    s=Section(name='test',notes='synthetic')
    s.ratio('coverage',0,0,'internal PlantVillage','fixture')
    assert s.metrics[0].status=='unavailable' and s.metrics[0].value is None

def snapshot(section=None,decision=None):
    return Snapshot(run_id=uuid4(),captured_at=datetime.now(timezone.utc),git_revision=None,versions={},
                    readiness=decision or DECISIONS,sections=[section] if section else [])

def test_identity_and_readiness_gates():
    with pytest.raises(ValidationError): snapshot(Section(name='case',notes='',metrics=[record()]))
    with pytest.raises(ValidationError): snapshot(decision={**DECISIONS,'Public deployment':'Ready'})

def test_changed_source(monkeypatch,tmp_path):
    from evaluation import evidence
    (tmp_path/'fixture.json').write_text('{}')
    pins=tmp_path/'pins.json'
    pins.write_text(json.dumps({'fixture.json':digest(b'{}')}))
    monkeypatch.setattr(evidence,'ROOT',tmp_path);monkeypatch.setattr(evidence,'PINS',pins)
    s=Section(name='Fixture',notes='')
    args=(s,'fixture.json','2020-01-01','v1','synthetic','data coverage')
    assert source(*args)=={}
    (tmp_path/'fixture.json').write_text('[]')
    with pytest.raises(ValueError): source(*args)

def test_corrupt_snapshot(tmp_path):
    value=snapshot()
    folder=tmp_path/str(value.run_id);folder.mkdir()
    raw=value.model_dump_json().encode()
    (folder/'snapshot.json').write_bytes(raw);(folder/'snapshot.sha256').write_text(digest(raw))
    assert verified(folder)==value
    (folder/'snapshot.json').write_text('{}')
    with pytest.raises(ValueError): verified(folder)

def test_stale_weather_snapshot():
    from app.services.weather import freshness
    from test_weather_risk import snapshot as weather_fixture, NOW
    assert freshness(weather_fixture(),NOW+timedelta(days=1))=='stale'

def test_reserved_endpoint_remains_private():
    response=TestClient(create_app()).get('/api/v1/evaluation/summary')
    assert response.status_code==501 and 'sections' not in response.json()
