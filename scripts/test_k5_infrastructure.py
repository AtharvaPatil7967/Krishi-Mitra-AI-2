"""Offline checks on the Compose CLI's normalized output and pinned release."""
import json
import sys
from pathlib import Path
import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'deploy'))
from release_guard import LAB,BASE,topology,compatible,prior_package,PREVIOUS,PIN,sha
from container_gate import check_pins


def config():
    return json.loads((LAB/'compose.json').read_text('utf-8-sig'))


def test_normalized_config():
    topology(config())


@pytest.mark.parametrize('change',['privileged','public','database','writable','provider','outbound','socket','pull','key','network','user','secret','mount','override','dbuser','dbmount'])
def test_negative_compose(change):
    body=config()
    api=body['services']['api']
    db=body['services']['database']
    if change=='privileged':api['privileged']=True
    if change=='public':db['ports'][0]['host_ip']='0.0.0.0'
    if change=='database':db['ports'][0].update(published='55439',target=55439)
    if change=='writable':api['volumes'][0]['read_only']=False
    if change=='provider':api['environment']['LLM_PROVIDER']='openai'
    if change=='outbound':body['networks']['isolated']['internal']=False
    if change=='socket':api['volumes'].append({'source':'/var/run/docker.sock'})
    if change=='pull':api['pull_policy']='always'
    if change=='key':api['environment']['KM_DATA_GOV_API_KEY']='fixture'
    if change=='user':api['user']='root'
    if change=='secret':body['services']['gateway']['secrets'].append({'source':'runtime'})
    if change=='mount':api['volumes'].append({'source':'private'})
    if change=='override':api['environment']['KM_RUN_MODE']='production'
    if change=='dbuser':db['user']='root'
    if change=='dbmount':db['volumes'][0]['source']='development'
    if change=='network':api['build']['network']='host'
    with pytest.raises(ValueError):
        topology(body)


def test_schema_and_artifact_rollback():
    path=BASE/PREVIOUS/'package/release.json'
    assert sha(path)==PIN
    original=json.loads(path.read_bytes())
    compatible(original,original,'0008')
    for key in ('migration','index_version','model_versions','locks','backup','files'):
        with pytest.raises(ValueError):
            compatible(original,{**original,key:{}},'0008')
    with pytest.raises(ValueError):
        compatible(original,original,'0004')


def test_floating_image_blocked():
    pins={n:'local/fixture@sha256:'+'1'*64 for n in ('POSTGRES_IMAGE','CPU_BASE','NODE_BASE','NGINX_BASE')}
    check_pins(pins)
    with pytest.raises(ValueError):
        check_pins({**pins,'CPU_BASE':'python:latest'})


def test_proxy_policy_text():
    src=(ROOT/'deploy/nginx.conf').read_text()
    for token in ['proxy_buffering off','proxy_request_buffering off','X-Forwarded-For ""','Forwarded ""',
                  'proxy_cache off','proxy_ignore_client_abort off','proxy_set_header X-Forwarded-Proto https',
                  'location /api/','ssl_protocols TLSv1.2 TLSv1.3','client_max_body_size 5184k','gzip on',
                  'location = /api/v1/farm/auth/register { return 403; }']:
        assert token in src
    assert src.count('{')==src.count('}') and '$proxy_add_x_forwarded_for' not in src


def test_build_restrictions():
    for file,user in [('backend','10001:10001'),('frontend','101:101')]:
        text=(ROOT/'deploy'/(file+'.Dockerfile')).read_text()
        assert 'USER '+user in text and 'COPY . ' not in text and 'RUN --network=none' in text
        assert all(k not in text for k in ('API_KEY','PASSWORD','KM_DATABASE_URL'))
    assert (ROOT/'.dockerignore').read_text().startswith('**')



@pytest.mark.parametrize('change',[
    {'host':'localhost'}, {'database':'krishi_mitra'}, {'username':'km_admin'},
    {'port':55432}, {'query':{'host':'127.0.0.1'}},
])
def test_migration_target_deny_before_connect(change,monkeypatch):
    import staging_target
    from sqlalchemy.engine import URL
    monkeypatch.setattr(staging_target.psycopg,'connect',lambda **kw:pytest.fail('unexpected connection'))
    url=URL.create('postgresql+psycopg',username='km_runtime',password='synthetic',host='127.0.0.1',
                   port=55439,database='km_rehearsal')
    with pytest.raises(ValueError):
        staging_target.inspect(url.set(**change),'1234567890123456789')
    with pytest.raises(ValueError):
        staging_target.inspect(url,staging_target.PROTECTED)


def test_deployment_identity_and_missing_secret(monkeypatch):
    import container_entry
    monkeypatch.delenv('KM_RELEASE_SHA256',raising=False)
    with pytest.raises(KeyError):
        container_entry.main()
    monkeypatch.setenv('KM_RELEASE_SHA256','invalid')
    with pytest.raises(RuntimeError,match='pin'):
        container_entry.main()


def test_new_unreviewed_file_prevents_build(tmp_path,monkeypatch):
    import container_gate as gate
    from hashlib import sha256
    (tmp_path/'compose.json').write_text(json.dumps(config()))
    (tmp_path/'sources.json').write_text('{}')
    identity=sha256(b'{}').hexdigest()
    (tmp_path/'candidate.json').write_text(json.dumps(dict(source_sha256=identity,manifest_sha256='a'*64)))
    monkeypatch.setattr(gate,'LAB',tmp_path)
    monkeypatch.setattr(gate,'source_check',lambda:{'frontend/src/new.ts':'0'*64})
    with pytest.raises(ValueError,match='Source changed'):
        gate.audit(dict(scope='local-disposable-build',source=identity,release='a'*64),None)


def test_container_stops_at_permission_failure(monkeypatch):
    from hashlib import sha256
    import container_entry as entry
    monkeypatch.setenv('KM_RELEASE_SHA256',sha256(b'test').hexdigest())
    monkeypatch.setenv('KM_CLUSTER_ID','1234567890123456789')
    monkeypatch.setattr(Path,'read_bytes',lambda _:b'test')
    monkeypatch.setattr(Path,'read_text',lambda _:'postgresql+psycopg://127.0.0.1:55439/km_rehearsal')
    def deny(url,identity):
        assert url.database=='km_rehearsal' and identity=='1234567890123456789'
        raise ValueError('Unexpected privileges')
    monkeypatch.setattr(entry,'inspect_target',deny)
    monkeypatch.setattr(entry.runpy,'run_path',lambda *a,**kw:pytest.fail('service started'))
    with pytest.raises(ValueError,match='Unexpected privileges'):
        entry.main()
