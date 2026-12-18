"""Only use synthetic credentials and an already verified isolated candidate."""
from k5c_runtime import k,C
import os,sys,ssl,hashlib,json,time,statistics
from pathlib import Path
def run():
    k.init()
    k.identity()
    assert k.data['default_gateway']
    sys.path.insert(0,str(k.ROOT/'backend'))
    from app.farm.auth import derive
    times=[]
    for _ in range(6):
        t=time.perf_counter()
        derive('synthetic-latency-only',bytes(range(16)))
        times.append(round(1000*(time.perf_counter()-t),2))
    k.save(C/'native-derive.json',dict(ssl=ssl.OPENSSL_VERSION,times=times))
    volume='km5c-assets-'+k.PIN[:16]
    args=['run','--rm','-i','--network','container:'+k.container('database'),'--pull','never','--read-only','--cap-drop','ALL',
          '--security-opt','no-new-privileges','--cpus','2.25','--memory','3584m','--tmpfs','/tmp:rw,nosuid,noexec,size=128m',
          '--mount',f'type=bind,src={k.work/"runtime"},dst=/run/secrets/runtime,readonly','--entrypoint','python']
    for name,mount in [('bind','type=bind,src='+str(k.SOURCE)),('linux','type=volume,src='+volume)]:
        probe=(k.ROOT/'deploy/k5c_profile.py').read_bytes()
        buf=k.docker(*args,'--mount',mount+',dst=/package,readonly',k.api['id'],'-',payload=probe,timeout=120)
        result=json.loads(buf)
        assert result['citations']==k.read(C/'bind.json')['citations']
        k.save(C/('matched-'+name+'.json'),result)
        print(name,'warm median',statistics.median(x['total'][0] for x in result['rag'][1:]))
if __name__=='__main__':run()

