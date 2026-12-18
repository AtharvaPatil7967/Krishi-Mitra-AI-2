"""Workstation-only Docker rehearsal. Requires verified local images, no registry access."""
import os,sys,re,json,hashlib,secrets,subprocess,shutil,time,ssl,base64
from pathlib import Path
from uuid import uuid4
from time import perf_counter as clock
import httpx
from release_guard import ROOT,source_check,sha,verify_manifest,topology
from staging_target import PROTECTED

LAB=ROOT/'.local/evaluations/phase-k5b'
SOURCE=LAB/'package'
PIN='0b0f26a6f65afa6e861b5249937a86de019fe6a7ac5f484aa2179611b6f38745'
BACKUP=ROOT/'.local/backups/42f73fb08e8747ef88ab169fa0a13613'
CLI=Path(os.environ['LOCALAPPDATA'])/'Programs/DockerDesktop/resources/bin/docker.exe'
ENV={key:os.environ[key] for key in ('SYSTEMROOT','PATH','USERPROFILE','LOCALAPPDATA','TEMP','TMP','APPDATA','PROGRAMDATA','HOMEDRIVE','HOMEPATH') if key in os.environ}
ENV.update(DOCKER_HOST='npipe:////./pipe/dockerDesktopLinuxEngine',DOCKER_CONFIG=str(LAB/'anonymous'),COMPOSE_PARALLEL_LIMIT='1',COMPOSE_DISABLE_ENV_FILE='1')
ENV['PATH']=str(CLI.parent)+';'+ENV['PATH']
def read(p):return json.loads(p.read_bytes())
def save(p,x):p.write_text(json.dumps(x,indent=2),encoding='utf8')
def docker(*args,payload=None,env=ENV,timeout=160,negative=False):
    r=subprocess.run([str(CLI),*map(str,args)],env=env,input=payload,capture_output=True,cwd=ROOT,timeout=timeout)
    if r.returncode and not negative:
        (LAB/'failure.log').write_bytes(r.stderr[-4096:])
        raise RuntimeError('Docker operation failed '+args[0]+', see restricted diagnostics')
    if negative:
        assert r.returncode
        return r.stderr
    return r.stdout
extra_compose=()
prefix='km5b'
def compose(*args):return docker('compose','--project-name',proj,'--env-file','deploy/compose.empty.env','-f','deploy/compose.local.yaml','-f',work/'override.json',*extra_compose,*args,env=env)
def container(service):
    ident=compose('ps','-q',service).decode().strip()
    assert re.fullmatch('[0-9a-f]{64}',ident)
    return ident
def info(cid):return json.loads(docker('inspect',cid))[0]
def record(**values):
    data.update(values)
    save(work/'results.json',data)
    print('Verified',','.join(values),round(clock()-begin,1),flush=True)
def init(new=False,recovery=False):
    global proj,work,env,data,api,web,pg,vol,begin,token,cert,admin,secret
    begin=clock()
    assert __debug__ and CLI.is_file() and sha(SOURCE/'release.json')==PIN
    verify_manifest(SOURCE)
    ptr=LAB/('restore.txt' if recovery else 'active.txt')
    if new:
        if ptr.exists():
            old=ptr.read_text().strip()
            assert re.fullmatch(prefix+'[a-f0-9]{12}',old)
            if docker('ps','-aq','--filter','label=com.docker.compose.project='+old).strip():
                raise RuntimeError('Existing rehearsal present. Preserve evidence and stop that project before replacing its pointer.')
        proj=prefix+uuid4().hex[:12]
        work=LAB/proj
        work.mkdir()
        ptr.write_text(proj)
        save(work/'results.json',dict(project=proj,restore=recovery))
    proj=ptr.read_text().strip()
    assert re.fullmatch(prefix+'[a-f0-9]{12}',proj)
    work=LAB/proj
    assert work.resolve()==work
    data=read(work/'results.json')
    vol=proj+'-pg'
    api=read(LAB/'api-image.json')
    web=read(LAB/'web-image.json')
    for im in [api,web]:
        assert docker('image','inspect','--format','{{.Id}}',im['tag']).decode().strip()==im['id']
    bases=read(LAB/'bases.json')
    images={k:bases[v]['digest'] for k,v in read(LAB/'plan.json')['images'].items()}
    pg=images['POSTGRES_IMAGE']
    cert=work/'cert.pem'
    if new:
        subprocess.run(['C:/Program Files/Git/usr/bin/openssl.exe','req','-x509','-newkey','rsa:2048','-nodes','-days','1',
           '-subj','/CN=127.0.0.1','-addext','subjectAltName=IP:127.0.0.1','-keyout',work/'local.key','-out',cert],capture_output=True,check=True)
        for n in ('admin','secret','token'):(work/n).write_text(secrets.token_hex(32))
    admin,secret,token=[(work/n).read_text() for n in ('admin','secret','token')]
    origin='https://127.0.0.1:18443'
    if new:
        (work/'runtime').write_text('postgresql+psycopg://km_runtime:'+secret+'@127.0.0.1:55439/km_rehearsal')
        # Only the protected fixture client may register, and only in this disposable run.
        config=(ROOT/'deploy/nginx.conf').read_text()
        deny='location = /api/v1/farm/auth/register { return 403; }'
        assert deny in config
        test=deny.replace('return 403;', 'if ($http_x_km_fixture != "'+token+'") { return 403; } proxy_pass http://127.0.0.1:18130;')
        (work/'fixture.conf').write_text(config.replace(deny,test))
        save(work/'override.json',dict(services=dict(api=dict(image=api['tag']),gateway=dict(image=web['tag'],volumes=[dict(type='bind',source=str(work/'fixture.conf'),target='/etc/nginx/nginx.conf',read_only=True,bind=dict(create_host_path=False))]))))
    inputs=ROOT/'.local/build-inputs/k5b'
    env=dict(ENV,**images,RELEASE_ID=proj,LINUX_WHEELS=str(inputs/'wheelhouse'),NPM_CACHE_DIR=str(inputs/'npmcache'),
        PACKAGE_DIR=str(SOURCE),KM_CLUSTER_ID=data.get('identity','invalid'),KM_RELEASE_SHA256=PIN,KM_DISPOSABLE_VOLUME=vol,
        RUNTIME_FILE=str(work/'runtime'),CERT_FILE=str(cert),KEY_FILE=str(work/'local.key'))
    config=json.loads(compose('config','--format','json'))
    mounts=config['services']['gateway'].pop('volumes',[])
    if (work/'restricted').exists():
        assert mounts==[]
    else:
        assert len(mounts)==1 and mounts[0]['target']=='/etc/nginx/nginx.conf' and mounts[0]['read_only'] and Path(mounts[0]['source'])==work/'fixture.conf'
    topology(config)
    assert config['volumes']['disposable']['name']==vol

def sql(command,db='km_rehearsal',input_bytes=b'',tool='psql'):
    if tool=='psql-stdin':
        tool='psql'
        command=None
    args=['exec','-i',container('database'),'sh','-ec','read -r PGPASSWORD; export PGPASSWORD; exec "$@"','sh',tool,'-h','127.0.0.1','-p','55439','-U','km_admin','-d',db]
    if tool=='psql':args.extend(['-X','-At','-v','ON_ERROR_STOP=1']+(['-c',command] if command else []))
    else:args.extend(command)
    return docker(*args,payload=admin.encode()+b'\n'+input_bytes)

def identity():
    assert sql('SELECT system_identifier FROM pg_control_system()','postgres').decode().strip()==data['identity']!=PROTECTED

def oneoff(action,negative=False):
    identity()
    args=['run','--rm','--pull','never','--network','container:'+container('database'),'--cap-drop','ALL','--security-opt','no-new-privileges','--read-only','--tmpfs','/tmp:rw,nosuid,noexec,size=64m','--memory','768m','--cpus','1','-i','--entrypoint','python']
    for name in ('deploy','backend/migrations','backend/alembic.ini'):
        args.extend(['--mount',f'type=bind,src={ROOT/name},dst=/project/{name},readonly'])
    args.extend(['--mount',f'type=bind,src={SOURCE},dst=/package,readonly','-e','PYTHONPATH=/opt/site:/package/backend',api['id'],'/project/deploy/k5b_database.py',action,PROTECTED if negative else data['identity']])
    r=docker(*args,payload=(admin+'\n'+secret+'\n').encode(),negative=negative)
    if negative:assert b'ValueError' in r
    return r

def fresh(recovery=False):
    init(True,recovery)
    assert not compose('ps','-aq').strip()
    assert not docker('volume','ls','--filter','name=^'+vol+'$','-q').strip()
    assert docker('volume','create','--label','km.k5b='+proj,vol).decode().strip()==vol
    started=clock()
    out=docker('run','--rm','--pull','never','--network','none','--cap-drop','ALL','--security-opt','no-new-privileges','--memory','512m','--cpus','1',
       '--user','postgres','--mount','type=volume,src='+vol+',dst=/var/lib/postgresql/data','--mount',f'type=bind,src={work/"admin"},dst=/bootstrap,readonly',
       '--entrypoint','sh',pg,'-ec','test ! -f "$PGDATA/PG_VERSION"; initdb --auth=scram-sha-256 --encoding=UTF8 --locale=C -U km_admin --pwfile=/bootstrap >/dev/null; pg_controldata "$PGDATA" | grep "Database system identifier"')
    ident=out.decode().split()[-1]
    assert re.fullmatch('[0-9]{16,20}',ident) and ident!=PROTECTED
    record(identity=ident,initdb_seconds=clock()-started)
    provision()

def provision():
    init(recovery=data['restore'])
    started=clock()
    compose('up','--no-build','--pull','never','-d','database')
    wait('database')
    identity()
    record(database_seconds=clock()-started)
    assert sql("SELECT count(*) FROM pg_database WHERE datname='km_rehearsal'",'postgres').strip()==b'0'
    sql('CREATE DATABASE km_rehearsal','postgres')
    assert sql("SELECT current_database(),inet_server_port()").strip()==b'km_rehearsal|55439'
    if not data['restore']:
        dump=BACKUP/'database.dump'
        manifest=read(BACKUP/'manifest.json')
        assert manifest['counts']['farm_state.accounts']==0 and manifest['counts']['migration']=='0004'
        assert sha(dump)==manifest['sha256']['database.dump']
        sql(['--no-owner','--no-acl','--single-transaction','--exit-on-error'],input_bytes=dump.read_bytes(),tool='pg_restore')
        record(restored_base='0004')
        migrate()
    else:restore()

def migrate():
    oneoff('migrate',True)
    oneoff('migrate')
    record(revision='0008',wrong_target_denied=True)
def wait(service):
    cid=container(service)
    for _ in range(180):
        status=info(cid)['State']
        if status['Status'] in ('exited','dead','restarting'):break
        if status.get('Health',{}).get('Status')=='healthy':return
        time.sleep(.5)
    raise RuntimeError('Health failure '+service)
def up():
    identity()
    started=clock()
    compose('up','--no-build','--pull','never','-d')
    wait('api')
    ready=clock()
    wait('gateway')
    record(stack_after_database_seconds=clock()-started,api_health_seconds=ready-started)
    docker('exec',container('gateway'),'nginx','-t')
    record(nginx_syntax=True)


from contextlib import contextmanager
@contextmanager
def session():
    def header(request):
        assert request.url.host=='127.0.0.1' and request.url.port in (18080,18443)
        if request.headers.get('origin')=='http://127.0.0.1:18130':
            request.headers['origin']='https://127.0.0.1:18443'
        if request.url.path=='/api/v1/farm/auth/register' and request.headers.get('X-KM-Farm')=='1':
            request.headers['X-KM-Fixture']=token
    with httpx.Client(base_url='https://127.0.0.1:18443',timeout=70,trust_env=False,verify=ssl.create_default_context(cafile=str(cert)),event_hooks={'request':[header]}) as c:
        yield c

def spki():
    exe='C:/Program Files/Git/usr/bin/openssl.exe'
    key=subprocess.check_output([exe,'x509','-in',cert,'-pubkey','-noout'])
    raw=subprocess.check_output([exe,'pkey','-pubin','-outform','der'],input=key)
    return base64.b64encode(hashlib.sha256(raw).digest()).decode()

def inspect_stack():
    report={}
    for s,user in [('database','postgres'),('gateway','101:101'),('api','10001:10001')]:
        c=container(s)
        obj=info(c)
        hc=obj['HostConfig']
        assert obj['Config']['User']==user and not hc['Privileged'] and hc['ReadonlyRootfs']
        assert 'ALL' in hc['CapDrop'] and any('no-new-privileges' in v for v in hc['SecurityOpt'])
        assert all('docker.sock' not in m['Source'] for m in obj['Mounts'])
        assert all(not m['RW'] for m in obj['Mounts'] if m['Type']=='bind')
        assert int(docker('exec',c,'id','-u'))!=0
        assert obj['State']['Health']['Status']=='healthy'
        assert not any('postgresql+' in v or 'API_KEY=' in v for v in obj['Config']['Env'])
        if s=='database':
            assert {p for p in hc['PortBindings']}=={'18443/tcp','18080/tcp'}
            assert all(len(v)==1 and v[0]['HostIp']=='127.0.0.1' for v in hc['PortBindings'].values())
            assert any(m['Type']=='volume' and m['Name']==vol for m in obj['Mounts'])
            net=list(obj['NetworkSettings']['Networks'])
            assert len(net)==1 and json.loads(docker('network','inspect',net[0]))[0]['Internal']
        else:
            assert not hc['PortBindings'] and hc['NetworkMode'].startswith('container:')
        report[s]=dict(user=user,memory_limit=hc['Memory'],nano_cpus=hc['NanoCpus'],image=obj['Image'])
    route=docker('exec',container('api'),'cat','/proc/net/route').decode()
    assert all(line.split()[1]!='00000000' for line in route.splitlines()[1:] if line.strip())
    record(runtime=report,no_default_route=True)

def probe():
    inspect_stack()
    with session() as c:
        home=c.get('/')
        assert home.status_code==200 and c.get('/demo/route').content==home.content
        assert 'no-store' in home.headers['cache-control'] and home.headers['x-frame-options']=='DENY'
        assert c.get('http://127.0.0.1:18080/health').headers['location']=='https://127.0.0.1:18443/health'
        assert c.get('/health',headers={'Host':'wrong.invalid'}).status_code==421
        assert c.get('/health',headers={'X-Forwarded-For':'192.0.2.1','X-Forwarded-Proto':'http'}).status_code==200
        assert c.get('/api/v1/health/database').status_code==200
        assert c.get('/api/v1/unavailable').status_code==404
        for path in ('/docs','/operator','/snapshot.json','/api/v1/evaluation/summary'):
            assert c.get(path).status_code==404
        assert c.post('/api/v1/farm/auth/register',json={}).status_code==403
        assert c.post('/api/v1/farm/auth/logout',content=b'a'*65537).status_code==413
        assert c.post('/api/v1/disease/predict',content=b'a'*(5184*1024+1)).status_code==413
        assets={}
        for path in re.findall(r'["\x27](/assets/[^"\x27]+\.(?:js|css))["\x27]',home.text):
            gz=c.get(path,headers={'Accept-Encoding':'gzip'})
            plain=c.get(path,headers={'Accept-Encoding':'identity'})
            assert gz.content==plain.content and gz.headers['content-encoding']=='gzip' and 'immutable' in gz.headers['cache-control']
            assets[path]=[plain.num_bytes_downloaded,gz.num_bytes_downloaded]
        assert len(assets)>=2
        forecast=read(ROOT/'docs/FORECAST_REQUEST.json')
        assert c.post('/api/v1/markets/forecast',json=forecast).status_code==200
        assert c.post('/api/v1/markets/forecast',json={**forecast,'mode':'live'}).status_code==503
        assert c.get('/api/v1/markets/latest-reported').status_code==503
        from PIL import Image
        from io import BytesIO
        image=BytesIO()
        Image.new('RGB',(240,240),(40,150,70)).save(image,format='PNG')
        vision=c.post('/api/v1/disease/predict',files={'image':('fixture.png',image.getvalue(),'image/png')})
        assert vision.status_code==200,vision.status_code
        record(static=assets,nginx_routing=True,forecast_gate=True,vision_inference=True)
    subprocess.run(['node',ROOT/'deploy/browser.mjs',spki()],check=True,timeout=90)
    record(browser=True)

def test():
    sys.path[:0]=[str(ROOT/'backend/tests'),str(ROOT/'backend')]
    from app.core.loopback import install
    install()
    from manager_checks import check_manager
    from finance_checks import finance_checks
    from environment_checks import probe as lifecycle
    from security_checks import check_security
    from https_checks import accounts
    with session() as c:
        if 'manager' not in data:
            check_manager(c,work,True)
            record(manager=True)
        if 'lifecycle' not in data:
            f=read(ROOT/'docs/FORECAST_REQUEST.json')
            query={k:f[k] for k in ('commodity_id','market_id','variety_id','grade')}
            archive=c.get('/api/v1/markets/prices',params={**query,'start_date':f['origin_date'],'end_date':f['origin_date']}).json()['items'][0]
            def guard():
                assert sql("SELECT version_num FROM alembic_version").strip()==b'0008'
            lifecycle(c,work,True,guard,archive)
            record(lifecycle=25)
        if 'security' not in data:
            u=finance_checks(c,None,work,False)
            check_security(c,u,work)
            save(work/'owner.private',u)
            record(security=True)
            time.sleep(61)  # Respect the per-peer account window before the independent two-owner suite.
        if 'ownership' not in data:
            accounts(c,work,'nginx 1.30.9')
            record(ownership=True)
        import concurrent.futures
        from test_planner import destination,example
        pressure=example(*(destination(f'Synthetic destination {i}',12) for i in range(6)))
        pressure.update(quantity='400',time_limit_ms=150)
        def request(_):
            return c.post('/api/v1/decisions/selling-planner',json=pressure).status_code
        with concurrent.futures.ThreadPoolExecutor(4) as pool:codes=list(pool.map(request,range(8)))
        assert set(codes)=={200,429},codes
        record(pressure=codes)
def mobile():
    assert 'Regression exit codes' in (LAB/'native.log').read_text('utf-8-sig')
    folder=work/'dist'
    folder.mkdir(exist_ok=True)
    docker('cp',container('gateway')+':/srv/web/.',folder)
    with (work/'mobile.json').open('wb') as out:
        subprocess.run(['node',ROOT/'frontend/tests/measure-frontend.mjs',folder,'--gzip'],env={**os.environ,'KM_K5B_SPKI':spki()},stdout=out,check=True,timeout=180)
    from statistics import median
    samples=read(work/'mobile.json')['samples']
    assert len(samples)==5
    record(mobile={k:[median(s[k] for s in samples),max(s[k] for s in samples)] for k in ('overviewMs','marketReadyMs','lcpMs','cls','initialRequests','priceRequests','chartMs')})


def snapshot():
    return json.loads(oneoff('fingerprint'))
def curl(path='/health'):
    return int(docker('exec',container('gateway'),'curl','--silent','--cacert','/run/secrets/certificate','-o','/dev/null','-w','%{http_code}','https://127.0.0.1:18443'+path,timeout=115))
def persist():
    assert data['ownership'] and data['security']
    before=snapshot()
    assert len(before)==18
    if (work/'before.json').exists():assert read(work/'before.json')==before
    else:save(work/'before.json',before)
    for service in ('api','gateway','database','recreate'):
        if 'persistence_'+service in data:continue
        start=clock()
        if service=='recreate':
            ids=[container(s) for s in ('api','gateway')]
            compose('up','--pull','never','--no-build','--force-recreate','--no-deps','-d','api','gateway')
            assert all(container(s)!=old for s,old in zip(('api','gateway'),ids))
        elif service=='api':
            compose('stop','api')
            try:code=curl()
            finally:compose('start','api')
            assert code==502
            record(upstream_offline=code)
        elif service=='database':
            # A restart creates a new namespace. Reattach both dependents before admission.
            docker('stop','-t','30',container('database'))
            try:code=curl('/api/v1/health/database')
            finally:compose('start','database')
            assert 500<=code<=599
            record(database_offline=code)
            wait('database')
            compose('up','--no-build','--pull','never','--force-recreate','--no-deps','-d','api','gateway')
        else:compose('restart',service)
        wait('database')
        wait('api')
        wait('gateway')
        assert curl('/api/v1/health/database')==200
        assert before==snapshot()
        record(**{'persistence_'+service:round(clock()-start,3)})
    record(persisted_tables=len(before))
def backup():
    assert snapshot()==read(work/'before.json')
    start=clock()
    dump=sql(['-Fc'],tool='pg_dump')
    dump_time=clock()-start
    from secure_backup import recoverable
    copy=work/'package'
    if not copy.exists():shutil.copytree(SOURCE,copy)
    verify_manifest(copy)
    assert sha(copy/'release.json')==PIN
    recovered,details=recoverable(work,dump)
    assert recovered==dump
    record(archive=dict(**details,bytes=len(dump),dump_seconds=dump_time,sha256=hashlib.sha256(dump).hexdigest()))
def primary():
    path=LAB/(LAB/'active.txt').read_text().strip()
    assert path.parent==LAB and path.resolve()==path and path!=work
    return path
def restore():
    from secure_backup import transform
    from zipfile import ZipFile
    from io import BytesIO
    first=primary()
    source=read(first/'results.json')
    assert data['identity']!=source['identity'] and data['restore']
    details=source['archive']
    key=details['backup_id']
    archive=first/(key+'.kmbackup')
    assert sha(archive)==details['archive_sha256']
    started=clock()
    with ZipFile(BytesIO(transform('open',key,archive.read_bytes()))) as z:
        manifest=json.loads(z.read('manifest.json'))
        assert manifest['id']==key and manifest['revision']=='0008'
        assert set(z.namelist())==set(manifest['files'])|{'manifest.json'}
        for name,m in manifest['files'].items():
            blob=z.read(name)
            assert len(blob)==m['bytes'] and hashlib.sha256(blob).hexdigest()==m['sha256']
        assert z.read('package/release.json')==(SOURCE/'release.json').read_bytes()
        dump=z.read('database.dump')
    assert hashlib.sha256(dump).hexdigest()==details['sha256']
    identity()
    roles=['km_mandi_migration','km_mandi_reviewer','km_mandi_collector','km_mandi_publisher','km_mandi_backup','km_runtime']
    sql(';'.join('CREATE ROLE '+name+' NOLOGIN' for name in roles))
    sql(['--single-transaction','--exit-on-error'],input_bytes=dump,tool='pg_restore')
    # Password generated here is hexadecimal. Provision over stdin, never as a process argument.
    assert re.fullmatch('[a-f0-9]{64}',secret)
    sql([],input_bytes=("ALTER ROLE km_runtime LOGIN PASSWORD '"+secret+"';\nGRANT EXECUTE ON FUNCTION pg_catalog.pg_control_system() TO km_runtime;\n").encode(),tool='psql-stdin')
    elapsed=clock()-started
    assert snapshot()==read(first/'before.json')
    record(revision='0008',restored_tables=18,restore_seconds=elapsed)
def compare():
    from security_checks import recovered_login
    source=primary() if data['restore'] else work
    with session() as c:recovered_login(c,read(source/'owner.private'))
    record(recovered_owner=True)


def failure():
    import tempfile
    assert snapshot()==read(work/'before.json')
    c=container('api')
    def check(args,mount=SOURCE,runtime=None,expect=b'preflight_failed'):
        cmd=['run','--rm','--pull','never','--cap-drop','ALL','--security-opt','no-new-privileges','--network','container:'+container('database'),'--memory','850m','--cpus','1','--read-only','--tmpfs','/tmp:rw,nosuid,noexec,size=64m',
             '--mount',f'type=bind,src={mount},dst=/package,readonly','--mount',f'type=bind,src={runtime or work/"runtime"},dst=/run/secrets/runtime,readonly']
        for key,value in {**json.loads(compose('config','--format','json'))['services']['api']['environment'],**args}.items():
            cmd+=['-e',key+'='+value]
        result=docker(*cmd,api['id'],negative=True,timeout=55)
        assert expect in result
    check({'KM_RELEASE_SHA256':'0'*64},expect=b'Container startup refused')
    check({'LLM_ALLOW_NETWORK':'true'})
    check({'KM_WEATHER_PROVIDER':'live'})
    with tempfile.TemporaryDirectory(dir=work) as d:
        tmp=Path(d)
        invalid=tmp/'invalid'
        invalid.write_text('unconfigured')
        check({},runtime=invalid,expect=b'Container startup refused')
        dest=tmp/'candidate'
        shutil.copytree(SOURCE,dest)
        file=dest/'models/vision/active.json'
        file.rename(tmp/'pointer')
        check({},dest,expect=b'FileNotFoundError')
        file.write_text('{}')
        check({},dest,expect=b'ValueError')
    record(failed_candidates_rejected=6)
    assert info(c)['State']['Health']['Status']=='healthy'
    docker('pause',c)
    try:
        start=clock()
        code=curl()
        elapsed=clock()-start
    finally:docker('unpause',c)
    assert code==504 and elapsed>=89 and curl()==200
    record(upstream_timeout=code,timeout_seconds=round(elapsed,3))

def restrict_gateway():
    from k5b_tunnel import tunnel
    assert not data['restore'] and data['persisted_tables']==18 and data['upstream_timeout']==504
    save(work/'override.json',dict(services=dict(api=dict(image=api['tag']),gateway=dict(image=web['tag']))))
    (work/'restricted').touch()
    init()
    compose('up','-d','--no-build','--pull','never','--no-deps','--force-recreate','gateway')
    wait('gateway')
    assert not any(m['Destination']=='/etc/nginx/nginx.conf' for m in info(container('gateway'))['Mounts'])
    assert docker('exec',container('gateway'),'cat','/etc/nginx/nginx.conf').strip()==(ROOT/'deploy/nginx.conf').read_bytes().strip()
    assert snapshot()==read(work/'before.json')
    docker('exec',container('gateway'),'nginx','-t')
    with tunnel(CLI,ENV,container('api')):
        with session() as c:
            assert c.post('/api/v1/farm/auth/register',headers={'X-KM-Farm':'1'},json={}).status_code==403
        compare()
        probe()
    record(default_gateway=True)
def main():
    mode=sys.argv[1]
    if mode=='fresh':fresh()
    elif mode=='recover':fresh(True)
    else:
        init(recovery='--restored' in sys.argv)
        if mode=='provision':provision()
        elif mode=='migrate':migrate()
        elif mode=='up':up()
        elif mode=='restore':restore()
        elif mode=='recovery-start':
            from k5b_tunnel import tunnel
            up()
            with tunnel(CLI,ENV,container('api')):compare()
        elif mode=='start':
            from k5b_tunnel import tunnel
            up()
            with tunnel(CLI,ENV,container('api')):probe()
        elif mode=='down':compose('down','--timeout','25')
        elif mode=='local':
            from k5b_tunnel import tunnel
            assert data['default_gateway'] and (work/'restricted').exists()
            with tunnel(CLI,ENV,container('api')):
                with session() as client:assert client.get('/health').status_code==200
                input('Local test HTTPS on 127.0.0.1 port 18443. Press Enter to close the tunnel. ')
        elif mode=='status':
            print(compose('ps','--format','{{.Service}} {{.State}} {{.Health}}').decode())
            for service in ('api','gateway','database'):
                (work/(service+'.log')).write_bytes(compose('logs','--tail','20',service))
        elif mode in ('probe','verify','workflow','lab','login'):
            from k5b_tunnel import tunnel
            with tunnel(CLI,ENV,container('api')):
                if mode in ('probe','verify'):probe()
                if mode in ('workflow','verify'):test()
                if mode=='lab':mobile()
                if mode=='login':compare()
        elif mode=='mobile':
            from k5b_tunnel import tunnel
            with tunnel(CLI,ENV,container('api')):mobile()
        elif mode=='test':test()
        elif mode=='persist':persist()
        elif mode=='drill':persist();backup()
        elif mode=='backup':backup()
        elif mode=='compare':compare()
        elif mode=='failure':failure()
        elif mode=='restrict':restrict_gateway()
        else:raise ValueError(mode)

if __name__=='__main__':main()

