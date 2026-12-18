"""Create a fresh, private native rehearsal. All PostgreSQL mutations target its new cluster."""
import argparse, hashlib, json, os, secrets, shutil, subprocess, sys, time
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from pathlib import Path
from uuid import UUID,uuid4
import httpx
import psycopg
from psycopg import sql
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import DBAPIError
from finance_checks import finance_checks
from environment_checks import ENVIRONMENT_REVISION, grant_environment_runtime, probe as environment_probe
from farm_database import (FARM_REVISION, FINANCE_REVISION, grant_farm_runtime, grant_finance_runtime,
                           prepare_restored_farm_owner)
from mandi_database import MIGRATION, create_roles, grant_operators, grant_runtime, migrate, prepare_migration

ROOT=Path(__file__).resolve().parents[1]
BIN=ROOT/'.local/pgsql/bin'
BASE=ROOT/'.local/staging'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def package(dest,backup):
    manifest=json.loads((backup/'manifest.json').read_bytes())
    for name,checksum in manifest['sha256'].items():
        file=(backup/name).resolve()
        if not file.is_relative_to(backup.resolve()) or sha(file)!=checksum: raise ValueError('Backup integrity failure')
        if name.split('/')[0] in ('models','data'):
            out=dest/name;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(file,out)
    app=ROOT/'backend/app'
    for file in [*app.rglob('*.py'),app/'knowledge/approved.json',app/'knowledge/schemes.json']:
        if not file.resolve().is_relative_to(app):raise ValueError('Unexpected source link')
        out=dest/file.relative_to(ROOT)
        out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(file,out)
    from rehearsal_weather import PIN
    source=ROOT/'data/raw/weather'/(PIN+'.json')
    if sha(source)!=PIN:raise ValueError('Archived weather fixture failed verification')
    pin=dest/source.relative_to(ROOT)
    pin.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,pin)
    notices=dest/'notices';notices.mkdir()
    for name in ('DISEASE_SOURCES.json','HISTORICAL_SOURCE.json','RAG_SOURCE_VERIFICATION.md','DEPLOYMENT_SECURITY.md'):
        shutil.copyfile(ROOT/'docs'/name,notices/name)
    shutil.copyfile(ROOT/'deploy/serve.py',dest/'serve.py')
    env={**os.environ,'VITE_API_BASE_URL':'/'}
    subprocess.run(['node','node_modules/vite/bin/vite.js','build','--outDir',str(dest/'web')],cwd=ROOT/'frontend',env=env,check=True)
    files={p.relative_to(dest).as_posix():sha(p) for p in sorted(dest.rglob('*')) if p.is_file()}
    git=subprocess.run(['git','rev-parse','--verify','HEAD'],cwd=ROOT,capture_output=True,text=True)
    manifest=dict(source_state_sha256=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest(),
        model_versions={kind:json.loads((dest/'models'/kind/'active.json').read_bytes())['run'] for kind in ('forecasting','vision')},
        index_version=json.loads((ROOT/'docs/RAG_HELD_OUT.json').read_bytes())['index_version'],format=1,files=files,python=sys.version.split()[0],node=subprocess.check_output(['node','-v'],text=True).strip(),
        locks={n:sha(ROOT/n) for n in ('backend/requirements.lock','deploy/windows-cp313.lock','frontend/package-lock.json')},backup=backup.name,
        revision=git.stdout.strip() if git.returncode==0 else None,evaluation='428148ff-d138-4509-9d0b-88e06e3af591',migration='0008')
    (dest/'release.json').write_text(json.dumps(manifest,indent=2))
    return manifest

def benchmark_farm(client, run):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    prefix='/api/v1/farm'
    headers={'Origin':'http://127.0.0.1:18130','X-KM-Farm':'1'}
    credentials={'username':'test.'+uuid4().hex[:16],'password':secrets.token_urlsafe(24)}
    response=client.post(prefix+'/auth/register',json={**credentials,'display_name':'Synthetic benchmark account'},headers=headers)
    response.raise_for_status()

    def sample(method,path,payload=None):
        started=time.perf_counter()
        response=client.request(method,prefix+path,headers=headers,json=payload)
        if response.status_code not in (200,201):
            raise RuntimeError(f'Farm smoke {method} returned {response.status_code} ({response.json().get("error",{}).get("message","")})')
        return response.json(),round((time.perf_counter()-started)*1000,2)

    timings={'login':[],'farm_list':[],'farm_create':[],'plot_create':[],'cycle_get':[],'overview':[]}
    assert client.get(prefix+'/overview').status_code == 401
    for i in range(5):
        timings['login'].append(sample('POST','/auth/login',credentials)[1])
        farm,t=sample('POST','/farms',{'name':f'Synthetic holding {i}','area':'1','area_unit':'acre'})
        timings['farm_create'].append(t)
        plot,t=sample('POST','/farms/'+farm['id']+'/plots',{'name':'Synthetic plot','area':'1000','area_unit':'m2'})
        timings['plot_create'].append(t)
        day=datetime.now(ZoneInfo('Asia/Kolkata')).date().isoformat()
        cycle,_=sample('POST','/plots/'+plot['id']+'/cycles',{'crop':'potato','sowing_date':day,'status':'active'})
        timings['cycle_get'].append(sample('GET','/cycles/'+cycle['id'])[1])
        timings['farm_list'].append(sample('GET','/farms')[1])
        timings['overview'].append(sample('GET','/overview')[1])
    with ThreadPoolExecutor(max_workers=4) as executor:
        concurrent=list(executor.map(lambda _:sample('GET','/overview')[1],range(8)))
    count=len(sample('GET','/farms')[0])
    assert count==5 and len(concurrent)==8
    _,logout=sample('POST','/auth/logout',{})
    assert client.get(prefix+'/overview').status_code==401
    results={name:dict(n=len(values), median_ms=median(values), max_ms=max(values)) for name,values in timings.items()}
    results.update(farms=count,plots=5,cycles=5,concurrent_overview=concurrent,logout_ms=logout)
    (run/'farm-benchmark.json').write_text(json.dumps(results,indent=2))
    print('Farm synthetic benchmark',json.dumps(results),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('backup',type=UUID);parser.add_argument('--hold',action='store_true')
    parser.add_argument('--regressions',action='store_true',help='Run project suites against the isolated cluster')
    parser.add_argument('--regression-suite',action='append',choices=('backend','development_browser','compiled_browser','operator'),
        help='Repeat any selected suite on a fresh isolated restore')
    parser.add_argument('--study-demo',action='store_true',help='Prepare isolated synthetic study account')
    parser.add_argument('--k5c',action='store_true',help='Measure matched isolated workflow after server restart')
    parser.add_argument('--benchmark',action='store_true',help='Run bounded private HTTP stability probes')
    parser.add_argument('--research-export',action='store_true',help='Keep archive inputs in the private rehearsal for offline K2 replay')
    parser.add_argument('--offline-weather',action='store_true',default=True,help='Replay recorded weather in the isolated verification runtime (default)')
    parser.add_argument('--https',action='store_true',help='Local test certificate and loopback proxy')
    parser.add_argument('--rollback-check',action='store_true',help='Exercise pinned prior application on the disposable 0008 cluster')
    args=parser.parse_args()
    if args.https and args.hold:
        parser.error('HTTPS is confined to automated checks')
    sys.path.insert(0,str(ROOT/'backend'))
    from app.core.loopback import install as deny_external
    deny_external()
    subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',
        str(ROOT/'scripts/evaluation/protect_report.ps1'),'-Staging'],check=True)
    run=BASE/uuid4().hex;dest=run/'package';dest.mkdir(parents=True)
    backup=ROOT/'.local/backups'/args.backup.hex
    manifest=package(dest,backup)
    data=run/'pgdata';pw=run/'bootstrap.tmp';pw.write_text(secrets.token_hex(32))
    admin=pw.read_text(); secret=secrets.token_hex(32)
    def pg(name,*args,**kwargs):
        return subprocess.run([str(BIN/(name+'.exe')),*map(str,args)],check=True,**kwargs)
    try:pg('initdb','-D',data,'-U','km_admin','--auth=scram-sha-256','--encoding=UTF8','--locale=C','--pwfile',pw,stdout=subprocess.DEVNULL)
    finally:pw.unlink(missing_ok=True)
    config=dict(host='127.0.0.1',port=55439,dbname='postgres',user='km_admin',password=admin,connect_timeout=4)
    pg('pg_ctl','-D',data,'-l',run/'postgres.log','-o','-h 127.0.0.1 -p 55439','-w','start')
    server=None
    try:
        with psycopg.connect(**config,autocommit=True) as db:
            db.execute('CREATE DATABASE km_rehearsal')
        config['dbname']='km_rehearsal'
        restore_started=time.perf_counter()
        pg('pg_restore','--no-owner','--no-acl','--exit-on-error','--single-transaction','-d','km_rehearsal',
            backup/'database.dump',env={**os.environ,'PGHOST':'127.0.0.1','PGPORT':'55439','PGUSER':'km_admin','PGPASSWORD':admin})
        with psycopg.connect(**config) as db:
            print('Base restore seconds',round(time.perf_counter()-restore_started,3),flush=True)
            assert db.execute("SELECT current_database(),inet_server_port()").fetchone()==('km_rehearsal',55439)
            create_roles(db)
            prepare_migration(db,config['dbname'])
            if db.execute("SELECT to_regnamespace('farm_state')").fetchone()[0] is not None:
                prepare_restored_farm_owner(db)
        migration_engine = create_engine(URL.create('postgresql+psycopg',username='km_admin',password=admin,
            host='127.0.0.1',port=55439,database=config['dbname']))
        try:
            with migration_engine.begin() as db:
                before_archive = db.scalar(text("SELECT md5(string_agg(record_hash, ',' ORDER BY id)) FROM price_observations"))
                if args.research_export:
                    from app.forecasting.research_data import ARCHIVE_QUERY
                    rows = db.execute(text(ARCHIVE_QUERY)).mappings().all()
                    if len(rows)!=35479 or before_archive!='6ef06048a74737cec0942db073f1e28f':
                        raise ValueError('Unexpected research archive')
                    (run/'research-archive.json').write_text(json.dumps(list(map(dict,rows)),default=str),encoding='utf8')
                    print('Research archive',run.name,flush=True)
                version = db.scalar(text('SELECT version_num FROM alembic_version'))
            if version == '0002':
                for target, rollback in ((MIGRATION,False),('0002',True),(MIGRATION,False)):
                    with migration_engine.begin() as db:
                        db.execute(text('SET LOCAL ROLE km_mandi_migration'))
                        migrate(db,target,downgrade=rollback)
                        assert db.scalar(text('SELECT version_num FROM alembic_version')) == target
                print('Verified official mandi migration upgrade, downgrade and re-upgrade',flush=True)
            elif version not in (MIGRATION,FARM_REVISION):
                raise RuntimeError('Use a backup captured before the financial migration')
            if version != FARM_REVISION:
                for target, rollback in ((FARM_REVISION,False),(MIGRATION,True),(FARM_REVISION,False)):
                    with migration_engine.begin() as db:
                        db.execute(text('SET LOCAL ROLE km_mandi_migration'))
                        migrate(db,target,downgrade=rollback)
                        assert db.scalar(text('SELECT version_num FROM alembic_version')) == target
                print('Verified farm migration upgrade, empty downgrade and re-upgrade',flush=True)
            for target, rollback in ((FINANCE_REVISION,False),(FARM_REVISION,True),(FINANCE_REVISION,False)):
                with migration_engine.begin() as db:
                    db.execute(text('SET LOCAL ROLE km_mandi_migration'))
                    migrate(db,target,downgrade=rollback)
                    assert db.scalar(text('SELECT version_num FROM alembic_version')) == target
            print('Verified financial migration upgrade, empty downgrade and re-upgrade',flush=True)
            for target, rollback in ((ENVIRONMENT_REVISION,False),(FINANCE_REVISION,True),(ENVIRONMENT_REVISION,False)):
                with migration_engine.begin() as db:
                    db.execute(text('SET LOCAL ROLE km_mandi_migration'))
                    migrate(db,target,downgrade=rollback)
                    assert db.scalar(text('SELECT version_num FROM alembic_version')) == target
            print('Verified environmental migration upgrade, empty downgrade and re-upgrade',flush=True)
            for target, rollback in (('0007',False),(ENVIRONMENT_REVISION,True),('0007',False)):
                with migration_engine.begin() as db:
                    db.execute(text('SET LOCAL ROLE km_mandi_migration'))
                    migrate(db,target,downgrade=rollback)
                    assert db.scalar(text('SELECT version_num FROM alembic_version')) == target
            print('Verified private evidence upgrade, empty rollback and re-upgrade',flush=True)
            for target, rollback in (('0008',False),('0007',True),('0008',False)):
                with migration_engine.begin() as db:
                    db.execute(text('SET LOCAL ROLE km_mandi_migration'))
                    migrate(db,target,downgrade=rollback)
                    assert db.scalar(text('SELECT version_num FROM alembic_version')) == target
            print('Verified isolated account security 0008 upgrade, empty rollback and re-upgrade',flush=True)
            with migration_engine.begin() as db:
                assert db.scalar(text("SELECT md5(string_agg(record_hash, ',' ORDER BY id)) FROM price_observations")) == before_archive
        finally:
            migration_engine.dispose()
        with psycopg.connect(**config) as db:
            grant_operators(db)
            if db.execute('SELECT version FROM knowledge_index WHERE slot=1').fetchone()[0]!=manifest['index_version']:
                raise RuntimeError('Knowledge index release mismatch')
            for table in ('price_observations','knowledge_chunks'):
                actual=db.execute(sql.SQL('SELECT count(*) FROM {}').format(sql.Identifier(table))).fetchone()[0]
                if actual!=json.loads((backup/'manifest.json').read_bytes())['counts'][table]:
                    raise RuntimeError('Restored inventory mismatch')
            db.execute(sql.SQL('CREATE ROLE km_runtime LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD {}').format(sql.Literal(secret)))
            db.execute('REVOKE CREATE ON SCHEMA public FROM PUBLIC')
            db.execute('GRANT USAGE ON SCHEMA public TO km_runtime')
            db.execute('GRANT SELECT ON alembic_version,price_observations,commodities,locations,varieties,sources,acquisitions,weather_snapshots,knowledge_chunks,knowledge_documents,knowledge_versions,knowledge_index,knowledge_vectors,scheme_references TO km_runtime')
            db.execute('GRANT INSERT ON sources,acquisitions,weather_snapshots TO km_runtime')
            grant_runtime(db,'km_runtime')
            grant_farm_runtime(db,'km_runtime')
            grant_finance_runtime(db,'km_runtime')
            grant_environment_runtime(db,'km_runtime')
            db.execute('GRANT SELECT, INSERT ON farm_environment.damage_events TO km_runtime')
        runtime={**config,'user':'km_runtime','password':secret}
        with psycopg.connect(**runtime,autocommit=True) as db:
            role=db.execute('SELECT rolsuper,rolcreatedb,rolcreaterole FROM pg_roles WHERE rolname=current_user').fetchone()
            if role!=(False,False,False) or db.execute(
                "SELECT count(*) FROM pg_tables WHERE schemaname='public' AND tableowner=current_user"
            ).fetchone()[0]:
                raise RuntimeError('Runtime owns tables or holds administrative privileges')
            for stmt in ('CREATE SCHEMA permission_probe','UPDATE alembic_version SET version_num=version_num WHERE false',
                         'DELETE FROM price_observations WHERE false','CREATE TABLE public.permission_probe(id int)',
                         'SELECT * FROM farm_state.accounts','SELECT * FROM farm_state.sessions',
                         'UPDATE farm_finance.expenses SET notes=NULL WHERE false',
                         'DELETE FROM farm_finance.payments WHERE false',
                         'SELECT * FROM official_mandi.receipts','SELECT official_mandi.publish_batch(ARRAY[]::uuid[])'):
                try:db.execute(stmt)
                except psycopg.errors.InsufficientPrivilege:pass
                else:raise RuntimeError('Excess database privilege')
            before=db.execute('SELECT count(*) FROM weather_snapshots').fetchone()[0]
        if args.rollback_check:
            from staging_target import inspect as inspect_target
            with psycopg.connect(**config) as provision:
                identity=provision.execute("SELECT system_identifier::text FROM pg_control_system()").fetchone()[0]
                assert identity!='7708424738918446024'
                provision.execute('GRANT EXECUTE ON FUNCTION pg_catalog.pg_control_system() TO km_runtime')
            test_url=URL.create('postgresql+psycopg',username='km_runtime',password=secret,
                                host='127.0.0.1',port=55439,database='km_rehearsal')
            inspect_target(test_url,identity)
            try:
                inspect_target(test_url,'7708424738918446024')
            except ValueError:
                print('Verified restricted staging identity and protected target rejection',flush=True)
            else:
                raise RuntimeError('Protected identity accepted')
        env={**os.environ,'KM_DATABASE_URL':URL.create('postgresql+psycopg',username='km_runtime',password=secret,
            host='127.0.0.1',port=55439,database='km_rehearsal').render_as_string(hide_password=False),'KM_DOCS_ENABLED':'false',
            'KM_TRUSTED_HOSTS':'["127.0.0.1"]','KM_CORS_ORIGINS':'["http://127.0.0.1:18130"]','WEB_CONCURRENCY':'1','LLM_PROVIDER':'disabled','LLM_DAILY_REQUESTS':'0','KM_WEATHER_PROVIDER':'disabled'}
        env['KM_FARM_DATABASE_URL'] = env['KM_DATABASE_URL']
        for name in ('OPENAI_API_KEY','PGPASSWORD','KM_DATA_GOV_API_KEY'):
            env.pop(name,None)
        from https_checks import session as rehearsal_session, accounts, ORIGIN
        if args.https:
            env.update(KM_FARM_SECURE_COOKIE='true',KM_CORS_ORIGINS=json.dumps([ORIGIN]))
        def rejected(settings):
            probe=subprocess.run([sys.executable,'-c','from serve import ready; ready()'],cwd=dest,
                                 env=settings,capture_output=True,timeout=90)
            if probe.returncode==0:raise RuntimeError('Unsafe preflight accepted')
        rejected({**env,'KM_DATABASE_URL':'postgresql+psycopg://127.0.0.1:1/unavailable'})
        rejected({**env,'WEB_CONCURRENCY':'2'})
        rejected({**env,'KM_WEATHER_PROVIDER':'live'})
        rejected({**env,'LLM_PROVIDER':'openai'})
        rejected({**env,'KM_FARM_DATABASE_URL':'postgresql+psycopg://127.0.0.1:1/unavailable'})
        rejected({**env,'KM_RUN_MODE':'production'})
        rejected({**env,'KM_DEBUG':'true'})
        sentinel=dest/'web'/'unlisted-test.txt'
        sentinel.write_text('synthetic')
        try:
            rejected(env)
        finally:
            sentinel.unlink()
        for artifact in (dest/'models/vision/active.json',dest/'web/index.html'):
            original=artifact.read_bytes()
            try:
                if artifact.name=='index.html':artifact.write_bytes(b'incompatible build')
                else:artifact.unlink()
                rejected(env)
            finally:artifact.write_bytes(original)
        with psycopg.connect(**config,autocommit=True) as db:
            for table,field in [('alembic_version','version_num'),('knowledge_index','checksum')]:
                column=sql.Identifier(field);relation=sql.Identifier(table)
                original=db.execute(sql.SQL('SELECT {} FROM {}').format(column,relation)).fetchone()[0]
                update=sql.SQL('UPDATE {} SET {}=%s').format(relation,column)
                try:
                    db.execute(update,('invalid',));rejected(env)
                finally:db.execute(update,(original,))
        def start():
            started=time.monotonic()
            boot=[sys.executable,str(ROOT/'deploy/rehearsal_weather.py'),'package',str(dest)] if args.offline_weather else [
                sys.executable,str(dest/'serve.py')]
            process=subprocess.Popen(boot,cwd=dest,env=env)
            try:
                for i in range(180):
                    if process.poll() is not None:raise RuntimeError('Preflight or startup failed')
                    try:
                        if client.get('/health').is_success:
                            print('Startup to readiness (seconds)',round(time.monotonic()-started,2),flush=True)
                            return process
                    except httpx.ConnectError:pass
                    time.sleep(.25)
                raise TimeoutError('Startup deadline')
            except BaseException:
                if process.poll() is None:process.terminate()
                process.wait();raise
        with rehearsal_session(run,args.https) as (client,pin):
            # Reserve the fixed port check before starting to avoid probing another process.
            import socket
            with closing(socket.socket()) as sock:sock.bind(('127.0.0.1',18130))
            server=start()
            def call(method,path,**kw):
                response=client.request(method,path,**kw);response.raise_for_status();return response
            call('GET','/')
            subprocess.run(['node',str(ROOT/'deploy/browser.mjs'),*([pin] if pin else [])],check=True,timeout=80)
            assert client.get('/docs').status_code==404 and client.get('/api/v1/evaluation/summary').status_code==501
            forecast=json.loads((ROOT/'docs/FORECAST_REQUEST.json').read_bytes())
            call('POST','/api/v1/markets/forecast',json=forecast)
            identity={key:forecast[key] for key in ('commodity_id','market_id','variety_id','grade')}
            catalogue=call('GET','/api/v1/markets/archive-series',params={
                'commodity_id':identity['commodity_id'],'market_id':identity['market_id']}).json()['items']
            assert any(row['variety_id']==identity['variety_id'] and row['grade']==identity['grade'] for row in catalogue)
            outlook=call('POST','/api/v1/markets/outlook',json={**identity,'horizon_days':7}).json()
            assert outlook['status']=='unavailable' and 'predicted_modal' not in outlook
            assert client.post('/api/v1/markets/forecast',json={**forecast,'mode':'live'}).status_code==503
            print('Verified archive series lookup and fail-closed market outlook',flush=True)
            query={k:forecast[k] for k in ('commodity_id','market_id','variety_id','grade')}
            archive=call('GET','/api/v1/markets/prices',params={**query,'start_date':forecast['origin_date'],
                'end_date':forecast['origin_date']}).json()['items'][0]
            sys.path[:0]=[str(ROOT/'backend/tests'),str(ROOT/'backend')]
            from test_planner import split_case
            planner='/api/v1/decisions/selling-planner'
            quote=call('GET',planner+'/reference',params={'kind':'archive','reference_id':archive['observation_id']}).json()
            assert quote['source']=='archived_what_if' and quote['unit']=='INR_PER_QUINTAL'
            assert quote['produce']['grade']==identity['grade'] and quote['observed_on']==forecast['origin_date']
            assert client.get(planner+'/reference',params={'kind':'published','reference_id':archive['observation_id']}).status_code==404
            scenario=split_case()
            plan=call('POST',planner,json=scenario).json()
            assert plan['status']=='optimal' and plan['persistence']=='unsaved_what_if'
            from decimal import Decimal
            assert Decimal(plan['plan']['totals']['net_inr'])==1600
            assert Decimal(plan['plan']['totals']['cash_by_deadline_inr'])==400
            assert all(row['satisfied'] for row in plan['plan']['constraints'])
            scenario['produce']=quote['produce']
            scenario['destinations'][0]['price']={'kind':'archive','reference_id':archive['observation_id'],'confirmed':True}
            assert any(row['quote']['source']=='archived_what_if' for row in call('POST',planner,json=scenario).json()['comparisons'])
            scenario['produce']={**quote['produce'],'grade':'Synthetic incompatible grade'}
            assert client.post(planner,json=scenario).status_code==422
            print('Verified packaged selling planner, exact archive lookup and grade rejection, empty published view, and cash/storage split',flush=True)
            if args.benchmark:
                from test_planner import destination, example
                from threading import Barrier
                pressure=example(*(destination(f"Synthetic destination {index}",12) for index in range(6)))
                pressure.update(quantity="400",time_limit_ms=150)
                gate=Barrier(4,timeout=10)
                def planner_pressure(_):
                    gate.wait()
                    started=time.perf_counter()
                    response=client.post(planner,json=pressure)
                    latency=round((time.perf_counter()-started)*1000,2)
                    if response.status_code==200:
                        payload=response.json()
                        assert payload["status"]=="timed_out" and all(c["satisfied"] for c in payload["plan"]["constraints"])
                    else:
                        assert response.status_code==429 and response.headers["retry-after"]=="1"
                    return dict(http_status=response.status_code,ms=latency)
                with ThreadPoolExecutor(max_workers=4) as pool:
                    planner_samples=list(pool.map(planner_pressure,range(8)))
                assert {result["http_status"] for result in planner_samples}=={200,429}
                retry_status=call("POST",planner,json=split_case()).json()["status"]
                assert retry_status=="optimal"
                planner_benchmark=dict(workers=4,requests=planner_samples,successful_retry=retry_status)
                (run/"planner-http-benchmark.json").write_text(json.dumps(planner_benchmark,indent=2),encoding="utf-8")
                print("Synthetic planner HTTP benchmark",json.dumps(planner_benchmark),flush=True)
            from cultivation_checks import check_cultivation
            check_cultivation(client,run,args.benchmark,archive,quote)
            from manager_checks import check_manager
            check_manager(client,run,args.benchmark)
            call('GET','/api/v1/knowledge/search?q=potato%20irrigation');call('GET','/api/v1/schemes/pm-kisan')
            from test_selling import MANUAL,HISTORICAL
            for scenario in (MANUAL,HISTORICAL):call('POST','/api/v1/decisions/selling',json=scenario)
            meta=json.loads(next((dest/'models/vision').glob('*/metadata.json')).read_bytes())
            image=ROOT/meta['test_examples'][0]['path']
            from PIL import Image
            with Image.open(image) as img:mime=Image.MIME[img.format]
            files={'image':('test-image',image.read_bytes(),mime)}
            def screening():
                started=time.monotonic()
                response=client.post('/api/v1/disease/predict',files=files)
                elapsed=round((time.monotonic()-started)*1000,1)
                print('screening_probe',response.status_code,response.headers.get('x-request-id'),elapsed,flush=True)
                response.raise_for_status()
                return elapsed
            screening()
            if args.benchmark:
                benchmark_farm(client,run)
            if str(ROOT/'backend') not in sys.path:
                sys.path.insert(0,str(ROOT/'backend'))
            finance_checks(client,runtime,run,args.benchmark)
            try:
                with migration_engine.begin() as db:
                    db.execute(text('SET LOCAL ROLE km_mandi_migration'))
                    migrate(db,FARM_REVISION,downgrade=True)
            except DBAPIError as error:
                if getattr(error.orig,'sqlstate',None)!='P0001' or 'Financial downgrade blocked' not in str(error.orig):
                    raise
            else:
                raise RuntimeError('Expected populated financial rollback to refuse')
            finally:
                migration_engine.dispose()
            print('Verified populated financial downgrade refused under the migration-owner role',flush=True)
            def verify_environment_rollback():
                try:
                    with migration_engine.begin() as db:
                        db.execute(text('SET LOCAL ROLE km_mandi_migration'))
                        migrate(db,FINANCE_REVISION,downgrade=True)
                except DBAPIError as error:
                    if getattr(error.orig,'sqlstate',None)!='P0001' or 'Environmental downgrade blocked' not in str(error.orig):
                        raise
                else:
                    raise RuntimeError('Expected populated environmental rollback to refuse')
                finally:
                    migration_engine.dispose()
                print('Verified populated environmental downgrade refused under the migration-owner role',flush=True)
            import threading
            done=threading.Event()
            samples=[]
            def connections():
                with psycopg.connect(**config,autocommit=True) as monitor:
                    while not done.wait(.25):
                        samples.append(monitor.execute("SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() AND usename='km_runtime'").fetchone()[0])
            observer=threading.Thread(target=connections,daemon=True)
            observer.start()
            listener_pid=int(subprocess.check_output(['powershell.exe','-NoProfile','-Command',
                '(Get-NetTCPConnection -State Listen -LocalAddress 127.0.0.1 -LocalPort 18130).OwningProcess'],text=True))
            def cpu_seconds():
                return float(subprocess.check_output(['powershell.exe','-NoProfile','-Command',
                    f'(Get-Process -Id {listener_pid}).CPU.ToString([CultureInfo]::InvariantCulture)'],text=True))
            baseline=cpu_seconds()
            start_cpu=time.monotonic()
            try:
                environment_probe(client,run,args.benchmark,verify_environment_rollback,archive)
            finally:
                done.set()
                observer.join(timeout=6)
            elapsed=time.monotonic()-start_cpu
            usage=cpu_seconds()-baseline
            (run/'resources.json').write_text(json.dumps(dict(api_cpu_seconds=usage,elapsed_seconds=elapsed,
                runtime_sessions_peak=max(samples),samples=len(samples),api_core_percent=round(100*usage/elapsed,2))))
            try:
                with migration_engine.begin() as db:
                    db.execute(text('SET LOCAL ROLE km_mandi_migration'))
                    migrate(db,ENVIRONMENT_REVISION,downgrade=True)
            except DBAPIError as error:
                if getattr(error.orig,'sqlstate',None)!='P0001' or 'Damage evidence downgrade blocked' not in str(error.orig):
                    raise
            else:
                raise RuntimeError('Expected populated damage rollback to refuse')
            print('Verified populated damage evidence rollback refused',flush=True)



            if args.benchmark:
                print('screening_warm_ms',[screening() for _ in range(5)],flush=True)
                for name,method,path,kwargs in [
                    ('market','GET','/api/v1/markets/prices',{'params':{**query,'start_date':forecast['origin_date'],'end_date':forecast['origin_date']}}),
                    ('forecast','POST','/api/v1/markets/forecast',{'json':forecast}),
                    ('knowledge','GET','/api/v1/knowledge/search?q=potato%20irrigation',{}),
                    ('selling','POST','/api/v1/decisions/selling',{'json':MANUAL}),
                    ('assistant','POST','/api/v1/assistant/chat',{'json':{'message':'tomato price in Pune'}}),
                ]:
                    def sample(_):
                        started=time.monotonic()
                        response=client.request(method,path,**kwargs)
                        return response.status_code,round((time.monotonic()-started)*1000,1)
                    values=[sample(i) for i in range(5)]
                    print('benchmark',name,values,'median_ms',median(v[1] for v in values),flush=True)
                    assert all(v[0]==200 for v in values)
                    if name=='market':
                        with ThreadPoolExecutor(max_workers=4) as pool:
                            parallel=list(pool.map(sample,range(8)))
                        print('benchmark market_concurrent',parallel,flush=True)
                        assert all(v[0]==200 for v in parallel)
            if args.offline_weather:
                print('Weather smoke used a pinned offline rehearsal fixture',flush=True)
            weather=call('GET','/api/v1/weather?latitude=18.52&longitude=73.85&days=2').json()
            from app.services.preprocessing import canonical
            call('POST','/api/v1/weather/risks',json={'snapshot_id':weather['snapshot_id'],'crop_id':canonical('Tomato'),'growth_stage':'flowering','days':2})
            with psycopg.connect(**runtime) as db:
                assert db.execute('SELECT count(*) FROM weather_snapshots').fetchone()[0]>before
            session=call('POST','/api/v1/assistant/chat',json={'message':'tomato price'}).json()
            memory=subprocess.check_output(['powershell.exe','-NoProfile','-Command','$p=@(Get-NetTCPConnection -State Listen -LocalAddress 127.0.0.1 -LocalPort 18130 | Select-Object -ExpandProperty OwningProcess -Unique); if ($p.Count -ne 1) {throw "Expected exactly one listener"}; (Get-Process -Id $p[0]).PeakWorkingSet64'],text=True)
            print('API peak working set (bytes)',memory.strip(),flush=True)
            if args.benchmark:
                pg_memory=subprocess.check_output(['powershell.exe','-NoProfile','-Command',
                    '$p=Get-NetTCPConnection -State Listen -LocalAddress 127.0.0.1 -LocalPort 55439 | Select-Object -First 1 -ExpandProperty OwningProcess; (Get-Process -Id $p).PeakWorkingSet64'],text=True)
                with psycopg.connect(**runtime) as db:
                    print('PostgreSQL postmaster peak(bytes) and configured shared_buffers/work_mem:',
                          pg_memory.strip(), db.execute("SELECT current_setting('shared_buffers'),current_setting('work_mem')").fetchone(),flush=True)
            server.terminate();server.wait();server=start()
            assert client.post('/api/v1/assistant/chat',json={**{k:session[k] for k in ('conversation_id','session_token')},'message':'Pune'}).status_code==404
            if args.benchmark:
                screening()
            from readiness_checks import recovery
            from security_checks import check_security, recovered_login
            practice=finance_checks(client,runtime,run,False)
            check_security(client,practice,run)
            try:
                with migration_engine.begin() as db:
                    db.execute(text('SET LOCAL ROLE km_mandi_migration'))
                    migrate(db,'0007',downgrade=True)
            except DBAPIError as error:
                if 'Account security downgrade blocked' not in str(error.orig):
                    raise
            else:
                raise RuntimeError('Populated security rollback allowed')
            print('Verified 0008 protected rollback refusal',flush=True)
            target=recovery(pg,config,run)
            server.terminate();server.wait()
            saved_offline=args.offline_weather
            original=env['KM_DATABASE_URL']
            env['KM_DATABASE_URL']=env['KM_FARM_DATABASE_URL']=original.replace('/km_rehearsal','/'+target)
            try:
                subprocess.run([sys.executable,'-c','from serve import ready; ready()'],cwd=dest,env=env,check=True)
                args.offline_weather=False
                server=start()
                recovered_login(client,practice)
                print('Verified encrypted recovery startup and farmer workflow',flush=True)
                server.terminate();server.wait()
            finally:
                args.offline_weather=saved_offline
                env['KM_DATABASE_URL']=env['KM_FARM_DATABASE_URL']=original
            server=start()
            print('Verified native rehearsal:',run.name,len(manifest['files']),'files; runtime login, denied DDL/DML, weather write, restart and workflows',flush=True)
            if args.k5c:
                from k5c_bench import sample
                sample(client,practice,'native')
            if args.rollback_check:
                from release_guard import prior_package
                previous=prior_package(BASE,dest,'0008')
                with psycopg.connect(**config) as db:
                    assert db.execute("SELECT current_database(),inet_server_port(),version_num FROM alembic_version").fetchone()==('km_rehearsal',55439,'0008')
                server.terminate()
                server.wait()
                current=dest
                try:
                    dest=previous
                    # K4 only accepts the original loopback HTTP origin. Keep this smoke isolated.
                    old=dict(env)
                    env.update(KM_FARM_SECURE_COOKIE='false',KM_CORS_ORIGINS='["http://127.0.0.1:18130"]')
                    server=start()
                    with httpx.Client(base_url='http://127.0.0.1:18130',trust_env=False,timeout=30) as rollback:
                        recovered_login(rollback,practice)
                    server.terminate()
                    server.wait()
                finally:
                    dest=current
                    env=old
                server=start()
                recovered_login(client,practice)
                print('Verified compatible prior K4 package startup and K5 return at unchanged 0008',flush=True)
            if args.https:
                accounts(client,run)
            if args.study_demo:
                if config['dbname']!='km_rehearsal' or config['port']!=55439 or config['host']!='127.0.0.1':
                    raise RuntimeError('Study requires the disposable restore')
                with psycopg.connect(**runtime) as db:
                    if db.execute("SELECT current_database(),inet_server_port(),version_num FROM alembic_version").fetchone()!=('km_rehearsal',55439,'0008'):
                        raise RuntimeError('Unexpected study database')
                account=finance_checks(client,runtime,run,False)
                print('Synthetic study account verified',flush=True)
                if args.hold:
                    if not sys.stdout.isatty():
                        raise RuntimeError('Use an interactive private terminal for the study')
                    print('Private temporary practice login',account['username'],account['password'])
            suites=('backend','development_browser','compiled_browser','operator')
            selected=set(suites if args.regressions else args.regression_suite or ())
            if selected:
                check_env={**os.environ,'KM_STAGE13_CANDIDATE':'1','KM_STAGE13_PACKAGE':run.name,
                    'LLM_PROVIDER':'disabled','LLM_DAILY_REQUESTS':'0'}
                admin_url=URL.create('postgresql+psycopg',username='km_admin',password=admin,
                    host='127.0.0.1',port=55439,database='km_rehearsal').render_as_string(hide_password=False)
                results={}
                if 'backend' in selected:
                    result=subprocess.run([sys.executable,'scripts/test_postgres.py'],cwd=ROOT,
                        env={**check_env,'KM_DATABASE_URL':admin_url})
                    results['backend']=result.returncode
                if args.offline_weather:
                    check_env['KM_STAGE13_WEATHER_REPLAY']='1'
                check_env['KM_DATABASE_URL']=env['KM_DATABASE_URL']
                check_env['KM_FARM_DATABASE_URL']=env['KM_FARM_DATABASE_URL']
                for suite,compiled in (('development_browser','0'),('compiled_browser','1')):
                    if suite in selected:
                        result=subprocess.run(['node','node_modules/@playwright/test/cli.js','test'],
                            cwd=ROOT/'frontend',env={**check_env,'KM_BROWSER_BUILD':compiled})
                        results[suite]=result.returncode
                if 'operator' in selected:
                    result=subprocess.run(['node','node_modules/@playwright/test/cli.js','test','-c','operator/playwright.config.ts'],
                        cwd=ROOT/'frontend',env={**check_env,'KM_EVALUATION_RUN':manifest['evaluation']})
                    results['operator']=result.returncode
                print("Regression exit codes",json.dumps(results),flush=True)
                if any(results.values()):
                    raise SystemExit(1)
            if args.hold:input('Open http://127.0.0.1:18130 on this host. Press Enter to shut down.')
    finally:
        if server and server.poll() is None:server.terminate();server.wait()
        pg('pg_ctl','-D',data,'-m','fast','-w','stop')
if __name__=='__main__':main()
