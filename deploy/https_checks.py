"""Strictly local ephemeral certificate and verified single-origin client."""
from contextlib import contextmanager
import json
from pathlib import Path
import re
import secrets
import ssl
import subprocess
import tempfile
import httpx

ORIGIN='https://127.0.0.1:18443'
PLAIN='http://127.0.0.1:18130'


@contextmanager
def session(run,enabled):
    if not enabled:
        with httpx.Client(base_url=PLAIN,timeout=65,trust_env=False) as client:
            yield client,None
        return
    with tempfile.TemporaryDirectory(dir=run) as work:
        key=Path(work)/'server.key'
        cert=Path(work)/'server.pem'
        subprocess.run(['C:/Program Files/Git/usr/bin/openssl.exe','req','-x509','-newkey','rsa:2048',
                        '-nodes','-days','1','-subj','/CN=127.0.0.1','-addext','subjectAltName=IP:127.0.0.1',
                        '-keyout',key,'-out',cert],check=True,capture_output=True,timeout=30)
        ssl_context=ssl.create_default_context(cafile=str(cert))
        proxy=subprocess.Popen(['node',Path(__file__).with_name('local_tls.mjs'),cert,key],
                               stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        try:
            pin=proxy.stdout.readline().decode().strip()
            if not re.fullmatch('[A-Za-z0-9+/]{43}=',pin):
                raise RuntimeError('Local proxy did not bind')
            def origin(request):
                if request.headers.get('origin')==PLAIN:
                    request.headers['origin']=ORIGIN
            with httpx.Client(base_url=ORIGIN,verify=ssl_context,timeout=65,trust_env=False,
                              event_hooks={'request':[origin]}) as client:
                redirect=client.get('http://127.0.0.1:18080/health')
                assert redirect.status_code==308 and redirect.headers['location']==ORIGIN+'/health'
                assert client.get('/health',headers={'Host':'unexpected.invalid'}).status_code==421
                assert client.get('/health').status_code==502
                yield client,pin
        finally:
            proxy.terminate()
            proxy.wait(timeout=10)
            proxy.stdin.close()
            proxy.stdout.close()


def accounts(client,run,proxy='native Node HTTPS'):
    asset=re.search(r'src="(/assets/[^"]+\.js)"',client.get('/').text)[1]
    static=client.get(asset,headers={'Accept-Encoding':'gzip'})
    assert static.headers['content-encoding']=='gzip' and static.num_bytes_downloaded<len(static.content)
    prefix='/api/v1/farm'
    def post(route,body,status=200):
        reply=client.post(prefix+route,json=body,headers={'Origin':ORIGIN,'X-KM-Farm':'1'})
        if reply.status_code!=status:
            raise RuntimeError(f'HTTPS account check {route} returned {reply.status_code}')
        assert 'no-store' in reply.headers['cache-control']
        return reply
    def register():
        user={'username':'demo.'+secrets.token_hex(6),'password':secrets.token_hex(20)}
        post('/auth/register',dict(user,display_name='Synthetic rehearsal'),202)
        response=post('/auth/login',user)
        assert all(x in response.headers['set-cookie'].lower() for x in ('secure','httponly','samesite=strict'))
        return user
    first=register()
    farm=post('/farms',dict(name='Private fixture',area='1',area_unit='acre'),201).json()['id']
    replacement=secrets.token_hex(20)
    previous=client.cookies.get('km_farm_session')
    post('/account/security',dict(password=first['password'],action='password',confirm='password',new_password=replacement))
    assert client.get(prefix+'/account',headers={'Cookie':'km_farm_session='+previous}).status_code==401
    post('/auth/login',first,401)
    post('/auth/login',dict(first,password=replacement))
    post('/auth/logout',{})
    second=register()
    assert client.get(prefix+'/farms/'+farm).status_code==404
    assert farm not in post('/account/security',dict(action='export',confirm='export',password=second['password'])).text
    assert client.post(prefix+'/auth/logout',json={},headers={'Origin':'https://unexpected.invalid','X-KM-Farm':'1'}).status_code==403
    post('/auth/logout',{})
    (run/'tls.json').write_text(json.dumps(dict(proxy=proxy,redirect=308,upstream_offline=502 if proxy=='native Node HTTPS' else None,
        asset_bytes=len(static.content),gzip_bytes=static.num_bytes_downloaded,host_rejection=421,origin_rejection=403,secure_cookie=True,owners=2,password_revoked=True)))
    print('Verified local TLS, Secure cookie, owner isolation and password revocation',flush=True)

