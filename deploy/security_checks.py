"""Bounded HTTP smoke for a single synthetic account on the isolated package."""
import json
from statistics import median
from time import perf_counter
from math import ceil

PREFIX='/api/v1/farm'
HEADERS={'Origin':'http://127.0.0.1:18130','X-KM-Farm':'1'}


def call(client,path,body=None):
    if str(client.base_url).rstrip('/') not in ('http://127.0.0.1:18130','https://127.0.0.1:18443'):
        raise RuntimeError('Disposable HTTP client required')
    response=client.request('POST' if body is not None else 'GET',PREFIX+path,headers=HEADERS,json=body)
    if response.status_code!=200 or 'no-store' not in response.headers.get('cache-control',''):
        raise RuntimeError(f'Private operation {path} failed with status {response.status_code}')
    return response.json()


def check_security(client,user,run):
    times={}
    def timed(name,path,body=None):
        start=perf_counter()
        result=call(client,path,body)
        times.setdefault(name,[]).append(round((perf_counter()-start)*1000,2))
        return result
    timed('login','/auth/login',user)
    for _ in range(5):
        assert timed('status','/account/security')['active_sessions']==1
    for _ in range(3):
        export=timed('export','/account/security',dict(action='export',confirm='export',password=user['password']))
        assert len(export['records']['farm_finance.sales'])==1 and len(export['records']['farm_state.farms'])==1
        assert not export['photos_included'] and 'password_hash' not in str(export)
    timed('review','/account/security',dict(action='request_deletion',confirm='request_deletion',password=user['password']))
    assert call(client,'/account/security')['requested_at']
    call(client,'/auth/logout',{})
    stats={key:dict(n=len(v),median_ms=median(v),p95_ms=sorted(v)[ceil(.95*len(v))-1],max_ms=max(v)) for key,v in times.items()}
    (run/'security.json').write_text(json.dumps(stats,indent=2))


def recovered_login(client,user):
    call(client,'/auth/login',user)
    assert call(client,'/account/security')['requested_at']
    assert len(call(client,'/farms'))==1
    call(client,'/auth/logout',{})

