"""Read/import/read actual acquired history; report real idempotency and API evidence."""
import sys,json
from pathlib import Path
from sqlalchemy import select,func
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.repositories.database import engine
from app.repositories import tables as t
from fastapi.testclient import TestClient
from app.main import create_app
from import_historical import run

def counts():
    with engine().connect() as c:return {table.name:c.scalar(select(func.count()).select_from(table)) for table in [t.prices,t.acquisitions,t.links]}
before=counts();run();after=counts();assert before==after,(before,after)
client=TestClient(create_app());evidence={'before':before,'after':after,'idempotent':True,'endpoints':{}}
for route in ['commodities','markets','varieties']:
    r=client.get('/api/v1/'+route);assert r.status_code==200 and r.json()['items'];evidence['endpoints'][route]={'status':200,'items_on_page':len(r.json()['items'])}
with engine().connect() as c:row=c.execute(select(t.prices).limit(1)).mappings().one()
params=dict(commodity_id=row['commodity_id'],market_id=row['market_id'],variety_id=row['variety_id'],grade=row['grade'],start_date='2023-01-01',end_date='2026-11-18',limit=1)
r=client.get('/api/v1/markets/prices',params=params);assert r.status_code==200
item=r.json()['items'][0];assert item['provenance']['freshness']=='stale'
evidence['endpoints']['prices']={'status':200,'latest_matching_observed_on':item['observed_on'],'freshness':item['provenance']['freshness'],'source_url':item['provenance']['source_url']}
assert client.get('/health').status_code==200
assert client.post('/api/v1/markets/forecast',json={'commodity_id':'test','market_id':'test','origin_date':'2026-11-18','horizon_days':1}).status_code==422
(ROOT/'.local/historical-live-verification.json').write_text(json.dumps(evidence,indent=2));print(json.dumps(evidence,indent=2))
