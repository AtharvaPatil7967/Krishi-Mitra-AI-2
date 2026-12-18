import json
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from app.main import create_app
from app.schemas.contracts import *

client = TestClient(create_app())
BASE = {"commodity_id":"test-crop", "market_id":"test-market", "origin_date":"2026-11-15"}

@pytest.mark.parametrize("extra", [{}, {"horizon_days":0}, {"horizon_days":True}, {"horizon_days":1,"target_date":"2026-11-16"}, {"target_date":"2026-11-15"}, {"horizon_days":1,"unexpected":True}])
def test_invalid_forecast(extra):
    with pytest.raises(ValidationError): ForecastRequest(**BASE, **extra)

def test_forecast_modes():
    for extra in [{"horizon_days":1}, {"target_date":"2026-11-16"}]:
        request = ForecastRequest(**BASE, **extra)
        assert ForecastRequest.model_validate_json(request.model_dump_json()) == request

@pytest.mark.parametrize("method,path,kwargs", [
("get","/commodities",{}), ("get","/markets",{}), ("get","/varieties",{}),
("get","/markets/prices",{"params":{"commodity_id":"test","market_id":"test","start_date":"2026-01-01","end_date":"2026-02-01"}}),
("post","/markets/forecast",{"json":{**BASE,"horizon_days":1}}),
("post","/disease/predict",{}),
("get","/weather",{"params":{"latitude":18,"longitude":73}}),
("post","/weather/risks",{"json":{"snapshot_id":str(uuid4()),"crop_id":"test","growth_stage":"test"}}),
("post","/decisions/compare",{"json":{"quantity":"1","quantity_unit":"quintal","current_observation_id":str(uuid4()),"forecast_id":str(uuid4()),"now":{"price":"0","transport_inr":"0","storage_inr":"0","other_costs_inr":"0","loss_fraction":"0"},"later":{"price":"0","transport_inr":"0","storage_inr":"0","other_costs_inr":"0","loss_fraction":"0"}}}),
("get","/knowledge/search",{"params":{"q":"test"}}), ("get","/schemes/search",{"params":{"q":"test"}}),
("get","/evaluation/summary",{})])
def test_explicit_skeleton(method,path,kwargs,monkeypatch):
    from app.api.v1 import router as routes
    from fastapi import HTTPException
    def absent(*a,**kw): raise HTTPException(503,"No acquired records in this test")
    monkeypatch.setattr(routes.market_service,"discovery",absent)
    monkeypatch.setattr(routes.market_service,"prices",absent)
    monkeypatch.setattr(routes,"fetch_weather",absent)
    monkeypatch.setattr(routes,"historical_forecast",absent)
    monkeypatch.setattr(routes.risk_service,"analyze",absent)
    monkeypatch.setattr(routes.rag_service,"search",absent)
    monkeypatch.setattr(routes.rag_service,"scheme_results",absent)
    response = getattr(client,method)("/api/v1"+path,**kwargs)
    implemented=path in ["/commodities","/markets","/varieties","/markets/prices","/weather","/markets/forecast","/weather/risks","/knowledge/search","/schemes/search"]
    assert response.status_code == (415 if path=='/disease/predict' else 503 if implemented else 501), response.text
    error = ErrorResponse.model_validate(response.json())
    assert error.error.code == ("HTTP_415" if path=="/disease/predict" else "HTTP_503" if implemented else "NOT_IMPLEMENTED")
    assert str(error.request_id) == response.headers["x-request-id"]

@pytest.mark.parametrize("path,payload", [("/markets/forecast",BASE),("/assistant/chat",{"message":" "}),("/weather/risks",{"snapshot_id":"invalid"})])
def test_validation_error(path,payload):
    response=client.post('/api/v1'+path,json=payload)
    assert response.status_code==422
    assert ErrorResponse.model_validate(response.json()).error.code=='VALIDATION_ERROR'

def test_constraints():
    for cls,data in [(WeatherQuery,{"latitude":91,"longitude":0}), (Scenario,{"price":"-1","transport_inr":"0","storage_inr":"0","other_costs_inr":"0","loss_fraction":"0"}), (Metric,{"name":"MAE","value":0,"unit":"INR_PER_QUINTAL","status":"available","evaluation_id":None}), (PriceQuery,{"commodity_id":"x","market_id":"x","start_date":"2026-02-01","end_date":"2026-01-01"})]:
        with pytest.raises(ValidationError): cls(**data)

def test_shared_provenance_and_citations():
    source_id=uuid4()
    prov=Provenance(source_id=source_id,source_url="https://example.org/test",license="test-only",collected_at="2026-11-15T00:00:00Z",observed_on=None,freshness="unknown",freshness_policy="test")
    citation=Citation(source_id=source_id,title="test",url=prov.source_url,published_on=None,verified_at=prov.collected_at)
    assert citation.source_id==prov.source_id
    with pytest.raises(ValidationError): Provenance(**{**prov.model_dump(),"collected_at":"2026-11-15T00:00:00"})

def test_openapi():
    schema=client.get('/openapi.json').json()
    from pathlib import Path
    expected = Path(__file__).resolve().parents[2] / 'docs/openapi.json'
    assert schema == json.loads(expected.read_bytes())
    assert len([p for p in schema['paths'] if p.startswith('/api/v1') and not p.startswith('/api/v1/farm/')])==38
    for path,operations in schema['paths'].items():
        if path == '/api/v1/markets/latest-reported':
            assert set(operations['get']['responses']) == {'200','422','503'}
        elif path.startswith('/api/v1/farm/'):
            assert operations and all('200' in op['responses'] or '201' in op['responses'] or '202' in op['responses'] for op in operations.values())
        elif path.startswith('/api/v1'):
            for operation in operations.values():
                assert '501' in operation['responses'] or path.startswith('/api/v1/disease')
                assert '422' in operation['responses']
    assert 'multipart/form-data' in schema['paths']['/api/v1/disease/predict']['post']['requestBody']['content']
    json.dumps(schema,allow_nan=False)


def test_invalid_query_cross_field_returns_422():
    response=client.get('/api/v1/markets/prices',params={"commodity_id":"test","market_id":"test","start_date":"2026-02-01","end_date":"2026-01-01"})
    assert response.status_code==422
    assert ErrorResponse.model_validate(response.json()).error.code=='VALIDATION_ERROR'
