"""Synthetic fixtures only. No test row is imported into the development database."""
import os,json
from datetime import date
from pathlib import Path
from uuid import uuid4
import pytest,httpx
from sqlalchemy import create_engine,select,func,text
from alembic.config import Config
from alembic import command
from app.integrations.http import get_json,SourceError
from app.services.preprocessing import clean_records
from app.services.weather import parse,fetch_weather

ROW=dict(state='Maharashtra',district='Test district',market='Test market',commodity='Tomato',variety='Test variety',arrival_date='01/01/2026',min_price='1',modal_price='2',max_price='3')

def client_for(handler):return httpx.Client(transport=httpx.MockTransport(handler))

@pytest.mark.parametrize('status,code',[(401,'AUTHENTICATION_FAILED'),(403,'AUTHENTICATION_FAILED'),(429,'RATE_LIMITED'),(500,'PROVIDER_UNAVAILABLE')])
def test_http_failures(status,code):
    calls=[]
    def handler(r):calls.append(r);return httpx.Response(status,headers={'Retry-After':'0'},json={})
    with pytest.raises(SourceError,match=code):get_json('https://example.org',{},client_for(handler),sleep=lambda _:None)
    assert len(calls)==(1 if status in [401,403] else 3)

@pytest.mark.parametrize('error',[httpx.ConnectError,httpx.ReadTimeout])
def test_connections(error):
    def handler(r):raise error('test-only')
    with pytest.raises(SourceError,match='CONNECTION_FAILED'):get_json('https://example.org',{},client_for(handler),sleep=lambda _:None)

def test_json_and_retry():
    statuses=iter([429,200])
    c=client_for(lambda r:httpx.Response(next(statuses),json={'records':[]}))
    assert get_json('https://example.org',{},c,sleep=lambda _:None)=={'records':[]}
    with pytest.raises(SourceError,match='INVALID_RESPONSE'):get_json('https://example.org',{},client_for(lambda r:httpx.Response(200,text='bad')))

def test_preprocessing():
    rows=[ROW,ROW,{**ROW,'modal_price':'9'},{**ROW,'market':''},{**ROW,'arrival_date':'bad'},{**ROW,'modal_price':'NaN'}]
    accepted,report=clean_records(rows,'INR_PER_KG')
    assert len(accepted)==1 and accepted[0]['modal']=='200'
    assert report['duplicates']==1 and report['rejected_count']==4
    assert accepted[0]['raw']==ROW
    assert clean_records([ROW],None)[1]['rejected_count']==1

PAYLOAD={'utc_offset_seconds':0,'hourly_units':{'temperature_2m':chr(176)+'C','relative_humidity_2m':'%','precipitation':'mm','wind_speed_10m':'km/h'},'hourly':{'time':['2026-01-01T00:00'],'temperature_2m':[20],'relative_humidity_2m':[50],'precipitation':[0],'wind_speed_10m':[10]}}

def test_weather_validation():
    assert len(parse(PAYLOAD))==1
    with pytest.raises(SourceError):parse({})
    with pytest.raises(SourceError):parse({**PAYLOAD,'utc_offset_seconds':3600})
    with pytest.raises(SourceError):parse({**PAYLOAD,'hourly':{**PAYLOAD['hourly'],'precipitation':[None]}})
    raw,points=fetch_weather(18,73,1,client=client_for(lambda r:httpx.Response(200,json=PAYLOAD)),persist=False)
    assert len(points)==1

@pytest.fixture
def database(monkeypatch,tmp_path):
    url=os.environ.get('KM_TEST_DATABASE_URL')
    if not url:pytest.skip('Explicit isolated PostgreSQL test URL required')
    from sqlalchemy.engine import make_url
    from app.core.config import Settings
    assert make_url(url).database == 'krishi_stage3_test'
    assert make_url(Settings().database_url).database != make_url(url).database
    monkeypatch.setenv('KM_DATABASE_URL',url)
    from app.repositories.database import engine
    engine.cache_clear()
    config=Config(str(Path(__file__).resolve().parents[1]/'alembic.ini'))
    command.upgrade(config,'head')
    command.downgrade(config,'base')
    command.upgrade(config,'head')
    e=engine()
    from app.repositories.tables import metadata
    with e.begin() as c:
        for table in reversed(metadata.sorted_tables):c.execute(table.delete())
    import app.repositories.ingestion as ingestion
    monkeypatch.setattr(ingestion,'ROOT',tmp_path)
    yield e
    engine.cache_clear()


def test_postgres_ingestion_and_endpoints(database,monkeypatch):
    from app.repositories.ingestion import save_acquisition
    from app.repositories import tables as t
    from app.services import markets
    from app.schemas.contracts import PriceQuery,DiscoveryQuery
    accepted,report=clean_records([ROW,ROW],'INR_PER_QUINTAL')
    args=('test-only source','https://example.org/test','test-only',{'records':[ROW]}, {},'mandi',('2026-01-01','2026-01-01'),accepted,report)
    save_acquisition(*args);save_acquisition(*args)
    with database.connect() as c:
        assert c.scalar(select(func.count()).select_from(t.prices))==1
        assert c.scalar(select(func.count()).select_from(t.acquisitions))==1
    r=accepted[0]
    result=markets.prices(PriceQuery(commodity_id=r['commodity_id'],market_id=r['market_id'],start_date='2026-01-01',end_date='2026-01-01'))
    assert len(result.items)==1 and result.items[0].provenance.freshness=='unknown'
    assert len(markets.discovery('markets',DiscoveryQuery()).items)==1
    from fastapi.testclient import TestClient
    from app.main import create_app
    client=TestClient(create_app())
    assert client.get('/api/v1/markets').status_code==200
    response=client.get('/api/v1/markets/prices',params={'commodity_id':r['commodity_id'],'market_id':r['market_id'],'start_date':'2026-01-01','end_date':'2026-01-01'})
    assert response.status_code==200 and response.json()['items'][0]['modal']=='2.0000'
    archive = '/api/v1/markets/prices'
    query = dict(commodity_id=r['commodity_id'], market_id=r['market_id'],
                 start_date='2025-01-01', end_date='2025-01-02')
    no_records = client.get(archive, params=query)
    assert no_records.status_code == 200 and no_records.json()['items'] == []
    unknown = client.get(archive, params={**query, 'market_id': 'unknown-market'})
    assert unknown.status_code == 404 and 'error' in unknown.json()

    from sqlalchemy.exc import OperationalError
    def offline():
        raise OperationalError('test-only internal connection detail', {}, Exception())
    with monkeypatch.context() as patch:
        patch.setattr(markets, 'engine', offline)
        offline_response = client.get(archive, params=query)
    assert offline_response.status_code == 503
    assert 'error' in offline_response.json() and 'internal connection detail' not in offline_response.text
    assert client.get('/api/v1/health/database').status_code==200
    from app.services.weather import CACHE
    CACHE.clear()
    import app.services.weather as weather
    monkeypatch.setattr(weather,'provider_payload',lambda *a,**kw:PAYLOAD)
    response=client.get('/api/v1/weather',params={'latitude':18,'longitude':73,'days':1})
    assert response.status_code==200 and len(response.json()['points'])==1
    CACHE.clear()
    weather.fetch_weather(18,73,1)
    with database.connect() as c:assert c.scalar(select(func.count()).select_from(t.weather))==1


def test_mandi_gates(monkeypatch):
    from app.integrations.mandi import acquire
    from app.core.config import Settings
    import app.integrations.mandi as mandi
    monkeypatch.setattr(mandi,'Settings',lambda:Settings(_env_file=None,data_gov_api_key=None))
    with pytest.raises(SourceError,match='API_KEY_REQUIRED'):acquire('Tomato')

def test_unavailable_api(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import create_app
    import app.api.v1.router as routes
    def fail(*a,**kw):raise SourceError('CONNECTION_FAILED')
    monkeypatch.setattr(routes,'fetch_weather',fail)
    response=TestClient(create_app()).get('/api/v1/weather',params={'latitude':18,'longitude':73})
    assert response.status_code==503 and response.json()['status']=='error'


def test_mandi_success_fixture(monkeypatch):
    import app.integrations.mandi as mandi
    from app.core.config import Settings
    monkeypatch.setattr(mandi,'Settings',lambda:Settings(_env_file=None,data_gov_api_key='test-only',mandi_license='test-only'))
    def transport(row):
        return lambda params: (200,json.dumps(dict(status='ok',title=mandi.TITLE,source='data.gov.in',version='2.2.0',
            index_name=mandi.RESOURCE_ID,catalog_uuid=mandi.CATALOG_ID,records=[row],total=1,count=1,
            offset=params['offset'],limit=params['limit'])).encode())
    row={**ROW,'grade':'Local'}
    report=mandi.acquire('Tomato',page_size=2,unit='INR_PER_QUINTAL',dry_run=True,transport=transport(row))
    assert report['accepted_count']==1 and report['pagination_complete']
    rejected=mandi.acquire('Tomato',dry_run=True,transport=transport({**row,'state':'Other'}))
    assert rejected['quarantine'][0]['reason']=='source_filter_mismatch'
