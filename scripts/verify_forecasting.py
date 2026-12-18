"""Real local artifacts and held-out API replay; no agricultural fixtures inserted."""
import sys,json,hashlib
from pathlib import Path
from datetime import date
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.forecasting.service import registry,infer,forecast
from app.schemas.contracts import ForecastRequest
from fastapi.testclient import TestClient
from app.main import create_app
folder,reg=registry();count=0
client=TestClient(create_app())
for entry in reg['entries']:
    data=json.loads((folder/entry['snapshot']).read_text());series={date.fromisoformat(r['observed_on']):float(r['modal']) for r in data}
    for model in entry['artifacts']:
        record=next((r for r in entry['backtest'] if r['predictions'][model] is not None),None)
        if record is None:continue
        value=infer(folder,reg,{**entry,'selected':model},series,date.fromisoformat(record['origin']))
        assert np.isclose(value,record['predictions'][model],rtol=1e-5,atol=.001),(entry['identity'],model)
        count+=1
    record=entry['backtest'][0]
    body=ForecastRequest(commodity_id=entry['commodity_id'],market_id=entry['market_id'],variety_id=entry['variety_id'],grade=entry['grade'],origin_date=record['origin'],horizon_days=entry['horizon'])
    response=client.post('/api/v1/markets/forecast',json=body.model_dump(mode='json'))
    if not entry['supported']:
        assert response.status_code==422;continue
    assert response.status_code==200,response.text
    target_body=body.model_dump(mode='json');target_body.update(horizon_days=None,target_date=record['target'])
    assert client.post('/api/v1/markets/forecast',json=target_body).status_code==200
    assert client.post('/api/v1/markets/forecast',json={**body.model_dump(mode='json'),'mode':'live'}).status_code==503
result={'artifact_roundtrip_checks':count,'series_horizon_api_checks':len(reg['entries']),'historical':True,'live_status':503,'run':folder.name}
(ROOT/'.local/forecast-verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
