"""Read-only application checks and bounded session performance for the restricted stack."""
from time import perf_counter
from statistics import median
from pathlib import Path
import json
import k5b_runtime as k
from k5b_tunnel import tunnel
from security_checks import call

def run():
    k.init()
    assert k.data['default_gateway']
    k.identity()
    snapshot=k.snapshot()
    info=k.info(k.container('api'))
    assert info['Config']['User']=='10001:10001'
    # Without a runtime file or with missing private storage the image must refuse to start.
    for name,mount,expected in [('secret',k.SOURCE,b'FileNotFoundError'),('storage',None,b'FileNotFoundError')]:
        args=['run','--rm','--pull','never','--network','none','--read-only','--cap-drop','ALL',
              '--security-opt','no-new-privileges','--memory','256m','--cpus','1','-e','KM_RELEASE_SHA256='+k.PIN]
        if mount:args.extend(['--mount',f'type=bind,src={mount},dst=/package,readonly'])
        assert expected in k.docker(*args,k.api['id'],negative=True)
    with tunnel(k.CLI,k.ENV,k.container('api')), k.session() as client:
        user=k.read(k.work/'owner.private')
        samples={name:[] for name in ('login','home','knowledge','health')}
        for _ in range(5):
            for name,action in [('login',lambda:call(client,'/auth/login',user)),
                                ('home',lambda:call(client,'/overview')),
                                ('knowledge',lambda:client.get('/api/v1/knowledge/search?q=potato%20irrigation').raise_for_status()),
                                ('health',lambda:client.get('/api/v1/health/database').raise_for_status())]:
                t=perf_counter()
                result=action()
                samples[name].append(round(1000*(perf_counter()-t),2))
                if name=='knowledge':assert result.json()['passages']
            call(client,'/auth/logout',{})
        assert client.get('/api/v1/farm/overview').status_code==401
    after=k.snapshot()
    assert all(snapshot[key]==value for key,value in after.items() if key not in ('farm_state.sessions','farm_state.accounts'))
    k.save(k.work/'quiet.json',dict(missing_storage=True,missing_secret=True,samples=samples,
             values={k:dict(n=len(v),median=median(v),p95=max(v)) for k,v in samples.items()}))
    print('Restricted probes complete')
if __name__=='__main__':run()

