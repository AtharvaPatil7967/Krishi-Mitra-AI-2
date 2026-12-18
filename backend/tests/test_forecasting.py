"""Synthetic-only forecasting fixtures; no writes to agricultural records."""
import json,hashlib
from datetime import date,timedelta
from uuid import uuid4
import numpy as np
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from app.forecasting.features import features,samples,partition,baseline
from app.forecasting import service
from app.schemas.contracts import ForecastRequest,ForecastResponse

def synthetic():return {date(2023,1,1)+timedelta(days=i):float(i+100) for i in range(500)}

def test_features_are_past_only():
    series=synthetic();origin=date(2023,4,1)
    original=features(series,origin,7)
    changed={d:(v if d<=origin else 999999) for d,v in series.items()}
    np.testing.assert_array_equal(original,features(changed,origin,7))
    assert original[0]==series[origin]
    assert original[5]==np.mean([series[origin-timedelta(days=k)] for k in range(7)])

def test_calendar_alignment_and_purge():
    series=synthetic();absent=date(2023,6,1);series.pop(absent)
    rows,missing=samples(series,7)
    assert all(r['target']-r['origin']==timedelta(days=7) and r['target']!=absent for r in rows)
    assert any(m['target']==str(absent) for m in missing)
    valid=date(2023,9,1);test=date(2024,1,1)
    train,val,heldout=partition(rows,valid,test)
    assert max(r['target'] for r in train)<valid
    assert max(r['target'] for r in val)<test
    assert min(r['origin'] for r in heldout)>=test
    assert baseline(series,date(2023,5,1),14,'seasonal365') is None

@pytest.fixture
def saved(tmp_path,monkeypatch):
    series=synthetic();origin=date(2024,2,1);folder=tmp_path/'trusted';folder.mkdir()
    snapshot=[{'observed_on':str(d),'modal':str(v),'source_id':str(uuid4()),'url':'https://example.org/test','license':'test-only','collected_at':'2026-01-01T00:00:00Z'} for d,v in series.items()]
    (folder/'data.json').write_text(json.dumps(snapshot));(folder/'last.json').write_text('{"kind":"last"}')
    checks={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir()}
    entry={'commodity_id':'test','market_id':'test','variety_id':'test','grade':'FAQ','horizon':7,'supported':True,'selected':'last','artifacts':{'last':'last.json'},'snapshot':'data.json','evaluation_id':str(uuid4()),'test_metrics':{'last':{'n':50,'mae':7,'rmse':7,'smape':1}},'coverage':{'fraction':1},'boundaries':{'test_start':'2024-01-01'},'backtest':[{'origin':str(origin),'target':str(origin+timedelta(days=7)),'predictions':{'last':series[origin]}}]}
    reg={'entries':[entry],'checksums':checks};monkeypatch.setattr(service,'registry',lambda:(folder,reg))
    request=ForecastRequest(commodity_id='test',market_id='test',variety_id='test',grade='FAQ',origin_date=origin,horizon_days=7)
    return request,folder,reg

def test_inference_response_and_api(saved):
    body,folder,reg=saved
    result=service.forecast(body);assert ForecastResponse.model_validate_json(result.model_dump_json()).unit=='INR_PER_QUINTAL'
    assert result.mode=='historical' and result.interval is None and result.sources[0].freshness=='stale'
    from app.main import create_app
    r=TestClient(create_app()).post('/api/v1/markets/forecast',json=body.model_dump(mode='json'))
    assert r.status_code==200 and r.json()['uncertainty_status']=='unavailable'

@pytest.mark.parametrize('update,status',[({'mode':'live'},503),({'horizon_days':99},422),({'commodity_id':'unsupported'},422),({'grade':None},422),({'origin_date':date(2026,11,18)},422)])
def test_rejections(saved,update,status):
    body,_,_=saved
    with pytest.raises(HTTPException) as error:service.forecast(body.model_copy(update=update))
    assert error.value.status_code==status

def test_tampered_artifact(saved):
    body,folder,_=saved;(folder/'last.json').write_text('corrupted')
    with pytest.raises(HTTPException) as error:service.forecast(body)
    assert error.value.status_code==503

def test_missing_registry(tmp_path,monkeypatch):
    monkeypatch.setattr(service,'ROOT',tmp_path)
    with pytest.raises(HTTPException) as error:service.registry()
    assert error.value.status_code==503
