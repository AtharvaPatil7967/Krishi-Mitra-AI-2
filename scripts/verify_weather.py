"""Controlled real Pune smoke test; never supplies synthetic production weather."""
import json, sys
from pathlib import Path
from sqlalchemy import select
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from app.main import create_app
from app.services.preprocessing import canonical
from app.repositories.database import engine
from app.repositories.tables import weather

client=TestClient(create_app())
body={'crop_id':canonical('Tomato'),'growth_stage':'flowering','location_name':'Pune',
      'location':{'latitude':18.51957,'longitude':73.85535},'days':3}
response=client.post('/api/v1/weather/risks',json=body)
assert response.status_code==200,response.text
result=response.json();snapshot=result['weather']
assert result['freshness']=='fresh' and result['status']=='evaluated'
assert len(snapshot['points'])==72 and len(result['signals'])==2
with engine().connect() as connection:
    assert connection.scalar(select(weather.c.id).where(weather.c.id==snapshot['snapshot_id'])) is not None
second=client.post('/api/v1/weather/risks',json={**body,'location':None,'snapshot_id':snapshot['snapshot_id']})
assert second.status_code==200 and second.json()['signals']==result['signals']
report={'executed_at':result['evaluated_at'],'http_status':response.status_code,
        'snapshot_id':snapshot['snapshot_id'],'location':snapshot['location'],
        'provider_location':snapshot['provider_location'],'points':len(snapshot['points']),
        'retrieved_at':snapshot['issued_at'],'freshness':result['freshness'],
        'period':[snapshot['points'][0]['valid_at'],snapshot['points'][-1]['valid_at']],
        'signals':result['signals'],'persisted_snapshot_replay_http':second.status_code,
        'provider':'Open-Meteo; CC BY 4.0; model forecast, not station observations'}
(ROOT/'docs/WEATHER_LIVE_SMOKE.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='signals'},indent=2))
