"""Generate a non-deployed Linux namespace ingress and check syntax with local material."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
def render():
    src=(ROOT/'deploy/nginx.conf').read_text()
    start=src.index('  server {')
    end=src.index('    ssl_certificate ')
    src=src[:start]+'''  # Example only. No Docker host port. Bind inside the private Linux namespace.
  # An MFA gateway must forward raw TLS over loopback. Replace the name after origin review.
  limit_req_zone $binary_remote_addr zone=accounts:1m rate=10r/m;
  limit_req_status 429;
  map $http_origin $checked_origin {
    default denied;
    "" "";
    "https://staging.invalid" "https://127.0.0.1:18443";
  }
  map "$request_method:$checked_origin" $deny_write {
    default 1;
    ~^(GET|HEAD|OPTIONS): 0;
    ~^(POST|PUT|PATCH|DELETE):https://127[.]0[.]0[.]1:18443$ 0;
  }
  proxy_set_header Origin $checked_origin;
  proxy_set_header X-KM-Fixture "";
  server {
    listen 127.0.0.1:8443 ssl default_server;
    server_name staging.invalid;
    if ($host != "staging.invalid") { return 421; }
    if ($http_host != "staging.invalid") { return 421; }
    if ($ssl_server_name != "staging.invalid") { return 421; }
    if ($checked_origin = denied) { return 403; }
    if ($deny_write) { return 403; }
    ssl_client_certificate /run/secrets/client_ca;
    ssl_verify_client on;
    ssl_verify_depth 2;
    ssl_session_tickets off;
    ssl_session_cache off;
''' +src[end:]
    return src.replace('    location = /health', '''    location = /api/v1/farm/auth/login {
      limit_req zone=accounts burst=3 nodelay;
      proxy_pass http://127.0.0.1:18130;
    }
    location = /health''')
if __name__=='__main__':
    path=ROOT/'deploy/nginx.staging.conf.example'
    if '--write' in sys.argv:
        path.write_text(render())
    else:
        assert __debug__ and path.read_text()==render()
        from k5c_runtime import k,C
        k.init()
        args=['run','--rm','--pull','never','--network','none','--read-only','--cap-drop','ALL','--security-opt','no-new-privileges','--tmpfs','/tmp:nosuid,noexec,size=32m']
        for src,dst in [(path,'/etc/nginx/nginx.conf'),(k.cert,'/run/secrets/certificate'),(k.work/'local.key','/run/secrets/private_key')]:
            args+=['--mount',f'type=bind,src={src},dst={dst},readonly']
        assert b'client_ca' in k.docker(*args,'--entrypoint','nginx',k.web['id'],'-t',negative=True)
        k.docker(*args,'--mount',f'type=bind,src={k.cert},dst=/run/secrets/client_ca,readonly','--entrypoint','nginx',k.web['id'],'-t')
        k.save(C/'ingress.json',dict(template=k.sha(path),syntax=True,missing_ca_rejected=True,external=False))
        print('Staging template syntax verified, missing client CA refused')

