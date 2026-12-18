"""Offline immutable release checks. No migration or network operations."""
from hashlib import sha256
import json
from pathlib import Path
import re
from serve import verify_manifest

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'.local/staging'
LAB=ROOT/'.local/evaluations/phase-k5'
PREVIOUS='e7b941e08c494c8f8cbc40ff04b97d38'
PIN='a814ad4cfcde93c57edbae0b5da9ad342f2f826328bdfd202ebb9e60e9add635'


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def compatible(a,b,revision):
    if revision!='0008' or a['migration']!=revision or b['migration']!=revision:
        raise ValueError('Incompatible schema')
    for key in ('index_version','model_versions','locks','backup'):
        if a[key]!=b[key]:
            raise ValueError('Independent artifact approval required')
    stable=lambda m:{k:v for k,v in m['files'].items() if k.startswith(('models/','data/','backend/'))}
    if stable(a)!=stable(b):
        raise ValueError('Review required for changed backend or artifacts')


def prior_package(base,current,revision):
    old=base/PREVIOUS/'package'
    if base!=BASE or old.resolve()!=old or sha(old/'release.json')!=PIN:
        raise ValueError('Unexpected prior package')
    compatible(verify_manifest(current),verify_manifest(old),revision)
    return old


def topology(config):
    services=config['services']
    if set(services)!={'database','api','gateway'} or not config['networks']['isolated']['internal']:
        raise ValueError('Wrong topology')
    if not config['volumes']['disposable']['external']:
        raise ValueError('Existing volume required')
    for name,service in services.items():
        if (service.get('privileged') or not service['read_only'] or service['pull_policy']!='never'
                or service['cap_drop']!=['ALL'] or 'no-new-privileges:true' not in service['security_opt']
                or service.get('cap_add') or 'docker.sock' in json.dumps(service)
                or not all(service.get(k) for k in ('mem_limit','cpus','pids_limit'))):
            raise ValueError('Unsafe service')
        if name!='database' and (service.get('ports') or service['network_mode']!='service:database'
                or service['build']['network']!='none'):
            raise ValueError('Unexpected network')
    db=services['database']
    if (set(db['networks'])!={'isolated'} or db.get('user')!='postgres' or db.get('entrypoint')!=['postgres']
            or db.get('command')!=['-D','/var/lib/postgresql/data','-k','/tmp','-h','127.0.0.1','-p','55439']
            or len(db['volumes'])!=1 or db['volumes'][0]['type']!='volume'
            or db['volumes'][0]['source']!='disposable' or db['volumes'][0]['target']!='/var/lib/postgresql/data'
            or db.get('secrets') or db.get('environment')):
        raise ValueError('Unsafe database configuration')
    for name,allowed in [('api',{'runtime'}),('gateway',{'certificate','private_key'})]:
        service=services[name]
        if (service.get('user') or service.get('entrypoint') or service.get('command')
                or {s['source'] for s in service.get('secrets',[])}!=allowed):
            raise ValueError('Runtime identity override')
    if services['gateway'].get('volumes') or services['gateway'].get('environment'):
        raise ValueError('Unsafe gateway configuration')
    ports=db['ports']
    if len(ports)!=2 or any(p['host_ip']!='127.0.0.1' or int(p['published'])!=p['target'] for p in ports) or {p['target'] for p in ports}!={18080,18443}:
        raise ValueError('Unexpected external bind')
    api=services['api']
    if len(api['volumes'])!=1 or not api['volumes'][0]['read_only'] or api['volumes'][0]['target']!='/package':
        raise ValueError('Writable package')
    env=api['environment']
    values={'LLM_PROVIDER':'disabled','LLM_DAILY_REQUESTS':'0','LLM_ALLOW_NETWORK':'false',
            'WEB_CONCURRENCY':'1','KM_DOCS_ENABLED':'false','KM_WEATHER_PROVIDER':'disabled'}
    if (set(env)!=set(values)|{'KM_CLUSTER_ID','KM_RELEASE_SHA256','KM_TRUSTED_HOSTS'}
            or env['KM_TRUSTED_HOSTS']!='["127.0.0.1"]' or any(env[k]!=v for k,v in values.items())):
        raise ValueError('Unsafe provider or secret')


def source_check():
    import subprocess
    paths=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split(chr(0))
    if not any(paths):
        raise ValueError('Missing source')
    entries={}
    for name in filter(None,paths):
        path=ROOT/name
        if (path.resolve()!=path or not path.is_file() or not path.resolve().is_relative_to(ROOT)
                or path.suffix.lower() in {'.key','.pfx','.pem','.kmbackup','.dpapi','.dump','.bak','.p12','.jpg','.jpeg'}
                or (path.suffix.lower()=='.env' and name!='deploy/compose.empty.env')
                or (path.suffix.lower()=='.png' and not name.startswith('docs/figures/'))
                or name.startswith(('.local/','frontend/dist/')) or path.name in {'dashboard.html','snapshot.json'}
                or (name.startswith(('data/','models/')) and path.name!='.gitkeep')):
            raise ValueError('Unapproved file in source inventory')
        raw=path.read_bytes()
        if re.search(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|sk-proj-[A-Za-z0-9_-]{48,}',raw):
            raise ValueError('Potential credential in source')
        entries[name]=sha256(raw).hexdigest()
    return entries


def record(run):
    if not re.fullmatch('[0-9a-f]{32}',run):
        raise ValueError('Bad release ID')
    root=BASE/run/'package'
    prior_package(BASE,root,'0008')
    meta=verify_manifest(root)
    topology(json.loads((LAB/'compose.json').read_text('utf-8-sig')))
    entries=source_check()
    if not all(sha(ROOT/k)==v for k,v in meta['locks'].items()):
        raise ValueError('Changed dependencies')
    for k,v in meta['files'].items():
        if k.startswith('backend/') and sha(ROOT/k)!=v:
            raise ValueError('Changed backend')
    source=sha256(json.dumps(entries,sort_keys=True).encode()).hexdigest()
    result=dict(release=run,manifest_sha256=sha(root/'release.json'),version=meta['source_state_sha256'],
        migration=meta['migration'],artifacts=meta['model_versions'],index=meta['index_version'],
        source_sha256=source,files=len(entries),locks=meta['locks'],base_images='unresolved',
        staging_approved=False,public_approved=False)
    (LAB/'sources.json').write_text(json.dumps(entries,indent=2))
    (LAB/'candidate.json').write_text(json.dumps(result,indent=2))
    print('Recorded local release',run,len(entries),'source files')


if __name__=='__main__':
    import sys
    record(sys.argv[1])

