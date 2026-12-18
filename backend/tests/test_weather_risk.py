"""Synthetic weather fixtures exist only in tests; never acquired as observations."""
from datetime import datetime, timezone, timedelta
from copy import deepcopy
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from app.main import create_app
from app.schemas.contracts import WeatherPoint, WeatherResponse, RiskRequest, RiskResponse, Location, Provenance
from app.services import risk_service as risk
from app.services.weather import parse, freshness, CACHE, fetch_weather
from app.services.weather_calculations import summary, exposure, local_date
from app.integrations.http import SourceError

NOW = datetime(2026,11,18,0,tzinfo=timezone.utc)


def snapshot(temp=20):
    return WeatherResponse(snapshot_id=uuid4(),location=Location(latitude=18,longitude=73),
        issued_at=NOW,data_kind='forecast',points=[WeatherPoint(valid_at=NOW+timedelta(hours=i),
        temperature_c=temp,rainfall_mm=1,humidity_percent=80,wind_kmh=i) for i in range(25)],
        sources=[Provenance(source_id=uuid4(),source_url='https://api.open-meteo.com/v1/forecast',
        license='test-only',collected_at=NOW,observed_on=None,freshness='fresh',freshness_policy='test-only')])


def request(**changes):
    return RiskRequest(crop_id=changes.pop('crop_id',risk.canonical('Tomato')),growth_stage='flowering',days=1,
        location={'latitude':18,'longitude':73},**changes)


@pytest.mark.parametrize('temp,heat,cold',[(32,'not_triggered','not_triggered'),(32.01,'triggered','not_triggered'),(10,'not_triggered','not_triggered'),(9.99,'not_triggered','triggered')])
def test_rules_boundaries_deterministic(temp,heat,cold):
    data=snapshot(temp); result=risk.evaluate(request(),data,NOW)
    assert [s.state for s in result.signals]==[heat,cold]
    assert result==risk.evaluate(request(),data,NOW)
    assert RiskResponse.model_validate_json(result.model_dump_json())==result
    for signal in result.signals:
        assert signal.rule_version=='1.0.0' and signal.citations and signal.trigger and signal.limitation
        assert signal.measurements['crossing_samples'] in (0,24)


def test_calculations_and_calendar():
    data=snapshot(33); result=summary(data.points,NOW,NOW+timedelta(days=1))
    assert result['precipitation_total_mm']==24 # Excludes preceding hour at start, includes final interval.
    assert result['temperature_max_c']==33 and result['wind_max_kmh']==23
    assert exposure(data.points,NOW,NOW+timedelta(days=1),'temperature_c',32)=={'crossing_samples':24,'longest_consecutive_samples':24}
    assert exposure(data.points,NOW,NOW+timedelta(days=1),'humidity_percent',79)['crossing_samples']==24
    assert exposure(data.points,NOW,NOW+timedelta(days=1),'absent_variable',1) is None
    assert local_date(data.points[19]).isoformat()=='2026-11-19'
    # A local midnight splits provider hourly precipitation intervals: no prorating/misleading total.
    local_start=NOW+timedelta(hours=18,minutes=30)
    assert summary(data.points,local_start,local_start+timedelta(hours=2))['precipitation_total_mm'] is None
    gap=data.points[:2]+data.points[3:]
    assert summary(gap,NOW,NOW+timedelta(days=1))['temperature_max_c'] is None
    assert exposure(gap,NOW,NOW+timedelta(days=1),'temperature_c',32)['longest_consecutive_samples']==21
    with pytest.raises(ValueError):summary(data.points+[data.points[0]],NOW,NOW+timedelta(days=1))
    with pytest.raises(ValueError):summary(data.points,NOW.replace(tzinfo=None),NOW+timedelta(days=1))


@pytest.mark.parametrize('kind',['stale','future','historical','legacy','missing','duplicate','gap','evidence','stage'])
def test_insufficient_data(kind,monkeypatch):
    data=snapshot(33); req=request()
    if kind=='stale':data.sources[0].collected_at=NOW-timedelta(seconds=900)
    if kind=='future':data.sources[0].collected_at=NOW+timedelta(seconds=1)
    if kind=='historical':data.data_kind='historical_reanalysis'
    if kind=='legacy':data.data_kind='unknown'
    if kind=='missing':data.sources=[]
    if kind=='duplicate':data.points.append(data.points[0])
    if kind=='gap':data.points.pop(10)
    if kind=='evidence':
        rules=deepcopy(risk.RULES);rules[0]['citations']=[];monkeypatch.setattr(risk,'RULES',rules)
    if kind=='stage':req.growth_stage='unknown'
    result=risk.evaluate(req,data,NOW)
    assert result.status=='insufficient_data'
    assert result.signals[0].level=='unknown' and result.signals[0].guidance==[]


def test_horizon_and_unsupported():
    for name in ('Onion','Potato','Cabbage','Brinjal','Unknown'):
        result=risk.evaluate(request(crop_id=risk.canonical(name)),snapshot(),NOW)
        assert result.status=='unsupported_crop' and result.signals==[] and result.weather.points
    assert risk.evaluate(request(),snapshot(),NOW+timedelta(hours=23,minutes=30)).status=='insufficient_data'
    assert sum(c['supported'] for c in risk.capabilities()['crops'])==1


def test_invalid_requests():
    base={'crop_id':'test','location':{'latitude':18,'longitude':73}}
    for change in ({'days':0},{'days':8},{'location':{'latitude':91,'longitude':73}},{'location':{'latitude':18,'longitude':181}},{'snapshot_id':str(uuid4())},{'location':None}):
        with pytest.raises(ValidationError):RiskRequest(**{**base,**change})


def test_provider_malformed():
    payload={'utc_offset_seconds':0,'hourly_units':{'temperature_2m':'\u00b0C','relative_humidity_2m':'%','precipitation':'mm','wind_speed_10m':'km/h'},'hourly':{'time':['2026-11-18T00:00','2026-11-18T01:00'],'temperature_2m':[20,21],'relative_humidity_2m':[80,80],'precipitation':[1,1],'wind_speed_10m':[3,4]}}
    assert len(parse(payload))==2
    for key, value in [('time',['2026-11-18T00:00']*2),('time',['2026-11-18T01:00','2026-11-18T00:00']),('temperature_2m',[20,None]),('wind_speed_10m',[]),('time',['2026-11-18T00:30','2026-11-18T01:30'])]:
        invalid=deepcopy(payload);invalid['hourly'][key]=value
        with pytest.raises(SourceError):parse(invalid)
    with pytest.raises(SourceError):parse({**payload,'utc_offset_seconds':19800})


def test_cache_ages_and_reuses(monkeypatch):
    import app.services.weather as weather
    from datetime import datetime as dt
    data=snapshot(); now=dt.now(timezone.utc);data.sources[0].collected_at=now
    import time
    CACHE.clear();CACHE[(18.,73.,1,None,None)]=(time.monotonic(),data)
    monkeypatch.setattr(weather,'get_json',lambda *a:pytest.fail('Fresh cache must avoid provider call'))
    assert fetch_weather(18,73,1).snapshot_id==data.snapshot_id
    data.sources[0].collected_at=now-timedelta(seconds=901)
    monkeypatch.setattr(weather,'engine',lambda:None)
    def failed(*args):raise SourceError('CONNECTION_FAILED')
    monkeypatch.setattr(weather,'get_json',failed)
    with pytest.raises(SourceError):fetch_weather(18,73,1)
    CACHE.clear()


def test_api_success_failure(monkeypatch):
    client=TestClient(create_app());data=snapshot(33)
    monkeypatch.setattr(risk,'fetch_weather',lambda *a:data)
    class Clock:
        @staticmethod
        def now(tz):return NOW
    monkeypatch.setattr(risk,'datetime',Clock)
    body=request().model_dump(mode='json')
    response=client.post('/api/v1/weather/risks',json=body)
    assert response.status_code==200,response.text
    assert RiskResponse.model_validate(response.json()).signals[0].state=='triggered'
    assert client.post('/api/v1/weather/risks',json={**body,'crop_id':'unsupported'}).json()['status']=='unsupported_crop'
    assert client.get('/api/v1/weather/rules').status_code==200
    assert client.post('/api/v1/weather/risks',json={**body,'days':8}).status_code==422
    def fail(*a):raise SourceError('CONNECTION_FAILED')
    monkeypatch.setattr(risk,'fetch_weather',fail)
    response=client.post('/api/v1/weather/risks',json=body)
    assert response.status_code==503 and response.json()['error']['message']=='CONNECTION_FAILED'
    assert response.json()['request_id']==response.headers['x-request-id']


def test_stored_snapshot_errors(monkeypatch):
    from contextlib import contextmanager
    class Connection:
        def scalar(self, query):return None
    class Database:
        @contextmanager
        def connect(self):yield Connection()
    monkeypatch.setattr(risk,'engine',Database)
    response=TestClient(create_app()).post('/api/v1/weather/risks',json={
        'crop_id':risk.canonical('Tomato'),'snapshot_id':str(uuid4()),'growth_stage':'flowering'})
    assert response.status_code==404 and response.json()['error']['message']=='Weather snapshot not found.'
    monkeypatch.setattr(Connection,'scalar',lambda *a:{'invalid':'test-only'})
    response=TestClient(create_app()).post('/api/v1/weather/risks',json={
        'crop_id':risk.canonical('Tomato'),'snapshot_id':str(uuid4())})
    assert response.status_code==503 and response.json()['error']['message']=='Stored weather snapshot is invalid.'
