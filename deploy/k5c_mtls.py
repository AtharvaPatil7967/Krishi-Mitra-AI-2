"""Offline admission test only. No host listener, DNS, upstream connection or global trust."""
import os,subprocess,tempfile
from pathlib import Path
from k5c_ingress import render
from k5c_runtime import k,C
def run():
    assert __debug__ and k.LAB==C/'patched'
    path=k.ROOT/'deploy/nginx.staging.conf.example'
    assert render()==path.read_text()
    with tempfile.TemporaryDirectory(dir=Path(os.environ['TEMP'])) as tmp:
        d=Path(tmp)
        for name,host,purpose in [('service','staging.invalid','serverAuth'),('client','synthetic.invalid','clientAuth')]:
            subprocess.run(['C:/Program Files/Git/usr/bin/openssl.exe','req','-x509','-newkey','rsa:2048','-nodes','-days','1',
                '-subj','/CN='+host,'-addext','subjectAltName=DNS:'+host,'-addext','extendedKeyUsage='+purpose,
                '-keyout',d/(name+'.key'),'-out',d/(name+'.pem')],capture_output=True,check=True)
        args=['run','--rm','--pull','never','--network','none','--read-only','--cap-drop','ALL','--security-opt','no-new-privileges','--tmpfs','/tmp:nosuid,noexec,size=32m']
        for file,dst in [(path,'/etc/nginx/nginx.conf'),(d/'service.pem','/run/secrets/certificate'),(d/'service.key','/run/secrets/private_key'),(d/'client.pem','/run/secrets/client_ca'),(d/'client.key','/tmp-client-key')]:
            args+=['--mount',f'type=bind,src={file},dst={dst},readonly']
        script="""set -eu
nginx -t
nginx
request() {
  curl --http1.1 --noproxy '*' --resolve staging.invalid:8443:127.0.0.1 --max-time 4 -sS --cacert /run/secrets/certificate -o /dev/null -w '%{http_code} ' -H 'Host: staging.invalid' "$@"
}
client() { request --cert /run/secrets/client_ca --key /tmp-client-key "$@"; }
base=https://staging.invalid:8443
request "$base/"
client "$base/"
client "$base/snapshot.json"
client "$base/api/v1/farm/auth/register" -X POST -H 'Origin: https://staging.invalid'
client "$base/api/v1/farm/auth/login" -X POST -H 'Origin: https://elsewhere.invalid'
client "$base/api/v1/farm/auth/login" -X POST
# No application is attached. Passing the boundary reaches a deliberately absent upstream.
for i in 1 2 3 4 5; do client "$base/api/v1/farm/auth/login" -X POST -H 'Origin: https://staging.invalid'; done
nginx -s quit
"""
        codes=list(map(int,k.docker(*args,'--entrypoint','sh',k.read(k.LAB/'web-image.json')['id'],'-ec',script).split()))
        print('Offline boundary',codes)
        assert codes==[400,200,404,403,403,403,502,502,502,502,429]
        k.save(k.LAB/'mtls.json',dict(checks=codes,template=k.sha(path),public_trust=False))
if __name__=='__main__':run()

