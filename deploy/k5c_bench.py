"""Same synthetic owner flow and manual review on the two local test servers."""
import json,time,statistics,sys
from pathlib import Path
from security_checks import call
from manager_checks import NEW,metrics
ROOT=Path(__file__).resolve().parents[1]
C=ROOT/'.local/evaluations/phase-k5c'
def sample(client,user,label):
    assert label in ('native','docker','k6')
    f=json.loads((ROOT/'docs/FORECAST_REQUEST.json').read_bytes())
    query={k:f[k] for k in ('commodity_id','market_id','variety_id','grade')}
    query.update(start_date=f['origin_date'],end_date=f['origin_date'])
    body=dict(message='What tomato soil water and irrigation results were reported?',focus=['market','knowledge'],market=dict(crop='tomato',market='Pune (Pimpri)',second_market='Pune (Moshi)',variety='local',grade='FAQ',observed_on='2024-10-06'))
    samples={}
    def record(key,t):samples.setdefault(key,[]).append(round((time.perf_counter()-t)*1000,2))
    for i in range(6):
        t=time.perf_counter()
        call(client,'/auth/login',user)
        record('login',t)
        assert call(client,'/account/security')['active_sessions']>=1
        t=time.perf_counter()
        call(client,'/overview')
        record('overview',t)
        call(client,'/auth/logout',{})
        assert client.get('/api/v1/farm/overview').status_code==401
        t=time.perf_counter()
        assert client.get('/api/v1/knowledge/search?q=potato%20irrigation').raise_for_status().json()['passages']
        record('rag',t)
        t=time.perf_counter()
        assert client.get('/api/v1/markets/prices',params=query).raise_for_status().json()['items'][0]['provenance']
        record('prices',t)
        t=time.perf_counter()
        result=client.post(NEW,json=body).raise_for_status().json()
        assert result['status']=='complete' and len(result['tools'])==2
        record('manager',t)
        t=time.perf_counter()
        with client.stream('POST',NEW,params={'stream':'true'},json=body) as resp:
            lines=resp.raise_for_status().iter_lines()
            assert json.loads(next(lines))['event']=='started'
            record('first_event',t)
            last=[json.loads(line) for line in lines][-1]
            assert last['result']['status']=='complete'
        record('stream',t)
    output={k:dict(first=v[0],warm=metrics(v[1:]),samples=v) for k,v in samples.items()}
    target=C.parent/'phase-k6' if label=='k6' else k.LAB if label=='docker' else C
    (target/(label+'-http.json')).write_text(json.dumps(output,indent=2))
    print('Verified matched benchmark',label,flush=True)
if __name__=='__main__':
    from k5c_runtime import k
    from k5b_tunnel import tunnel
    k.init()
    k.identity()
    assert k.data['default_gateway']
    with tunnel(k.CLI,k.ENV,k.container('api')), k.session() as client:
        sample(client,k.read(k.work/'owner.private'),'docker')

