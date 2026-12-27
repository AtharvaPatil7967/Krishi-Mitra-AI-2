"""Windows-only synthetic cluster, restricted API smoke test and encrypted round trip."""
import secrets, os, sys, subprocess, tempfile, hashlib
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'backend')]
import psycopg
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from dep2_schema import install, ROOT
from secure_backup import transform

def smoke(c, tls):
    from fastapi.testclient import TestClient
    from app.core.config import Settings
    from app.main import create_app
    from app.farm.auth import password_hash
    from app.farm.service import today
    from uuid import uuid4
    from psycopg import sql
    pw = secrets.token_hex(20)
    c.execute(sql.SQL('ALTER ROLE km_runtime LOGIN PASSWORD {}').format(sql.Literal(pw)))
    url = URL.create('postgresql+psycopg', username='km_runtime', password=pw, host='127.0.0.1',
                     port=55792, database='postgres', query=tls).render_as_string(hide_password=False)
    # The shared database health dependency builds Settings separately.
    os.environ.update(KM_DATABASE_URL=url, KM_FARM_DATABASE_URL=url)
    actor = {'username': 'dep2test', 'password': secrets.token_hex(16)}
    c.execute('select farm_state.register(%s,%s,%s,%s,%s)', (uuid4(), actor['username'], password_hash(actor['password']), 'Synthetic', 'en'))
    app = create_app(Settings(_env_file=None, database_url=url, farm_database_url=url, vision_prewarm=False, farm_secure_cookie=True))
    root = '/api/v1/farm'
    with TestClient(app, base_url='https://localhost', headers={'Origin': 'https://localhost', 'X-KM-Farm': '1'}) as client:

        def post(path, body, status=201):
            response = client.post(root + path, json=body)
            assert response.status_code == status, (path, response.status_code)
            return response.json()
        assert client.get('/health').status_code == 200
        assert client.get('/api/v1/health/database').status_code == 200
        post('/auth/login', actor, 200)
        farm = post('/farms', dict(name='Trial', area='1', area_unit='acre', state='Maharashtra'))
        plot = post('/farms/' + farm['id'] + '/plots', dict(name='Trial', area='100', area_unit='m2'))
        cycle = post('/plots/' + plot['id'] + '/cycles', dict(crop='potato', sowing_date=today().isoformat(), stage='sown', status='active'))
        finance = '/cycles/' + cycle['id'] + '/finance'
        post(finance + '/budget', dict(request_id=str(uuid4()), allocated_inr='100', estimated_future_inr='30', expected_revision=0, alert_percent=70), 200)
        assert client.get(root + finance + '/summary').status_code == 200
        assert client.get(root + '/overview').status_code == 200
        post('/auth/logout', {}, 200)
        assert client.get(root + '/account').status_code == 401
    print('Synthetic account, farm, plot, crop and budget passed')

def main():
    if not __debug__ or os.name != 'nt' or Path.cwd() != ROOT:
        raise RuntimeError('Run from project root on Windows with assertions enabled')
    os.environ.update(KM_MANAGED_CLOUD='false', KM_DATABASE_URL='', KM_FARM_DATABASE_URL='',
                      KM_WEATHER_PROVIDER='disabled', LLM_PROVIDER='disabled', LLM_ALLOW_NETWORK='false')
    M = ROOT / '.local/evaluations/dep2'
    M.mkdir(parents=True, exist_ok=True)
    pg = M / ('scratch' + secrets.token_hex(5))
    env = {**{k: v for k, v in os.environ.items() if not k.startswith('PG')}, 'PGPASSWORD': secrets.token_hex(24), 'PGHOST': '127.0.0.1', 'PGPORT': '55792', 'PGUSER': 'km_admin', 'PGDATABASE': 'postgres'}

    def run(tool, *args, data=None):
        r = subprocess.run([str(Path('.local/pgsql/bin') / (tool + '.exe')), *args], env=env, input=data, stdout=subprocess.DEVNULL if tool == 'pg_ctl' else subprocess.PIPE, stderr=subprocess.DEVNULL if tool == 'pg_ctl' else subprocess.PIPE, timeout=140)
        if r.returncode:
            raise RuntimeError(tool)
        return r.stdout
    with tempfile.NamedTemporaryFile(dir=M, delete_on_close=False) as tmp:
        tmp.write(env['PGPASSWORD'].encode())
        tmp.close()
        run('initdb', '-D', str(pg), '-U', 'km_admin', '--auth=scram-sha-256', '--encoding=UTF8', '--locale=C', '--pwfile=' + tmp.name)
    # One-day certificate scoped to this fresh loopback instance. Never change the OS trust store.
    openssl = Path(os.environ['ProgramFiles']) / 'Git/usr/bin/openssl.exe'
    subprocess.run([str(openssl), 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                    '-subj', '/CN=127.0.0.1', '-addext', 'subjectAltName=IP:127.0.0.1',
                    '-keyout', 'server.key', '-out', 'server.crt'], cwd=pg, check=True,
                   capture_output=True, timeout=30)
    tls = dict(sslmode='verify-full', sslrootcert=str(pg / 'server.crt'))
    env.update(PGSSLMODE=tls['sslmode'], PGSSLROOTCERT=tls['sslrootcert'])
    run('pg_ctl', '-D', str(pg), '-l', str(pg / 'private.log'), '-o', '-h 127.0.0.1 -p 55792 -c ssl=on', '-w', 'start')
    try:

        def connect(db='postgres'):
            return psycopg.connect(host='127.0.0.1', port=55792, user='km_admin', password=env['PGPASSWORD'], dbname=db, autocommit=True, **tls)
        with connect() as c:
            assert c.execute('select ssl from pg_stat_ssl where pid=pg_backend_pid()').fetchone() == (True,)
            try:
                with psycopg.connect(host='wrong.invalid', hostaddr='127.0.0.1', port=55792, dbname='postgres',
                                     user='km_admin', password=env['PGPASSWORD'], **tls):
                    raise AssertionError('Unexpected hostname accepted')
            except psycopg.OperationalError as error:
                assert 'does not match' in str(error)
            print('TLS verified and wrong hostname rejected')
            for role in ['anon', 'authenticated', 'service_role', 'km_runtime', 'km_migration']:
                c.execute('CREATE ROLE ' + role + ' NOLOGIN')
            c.execute('create database verified')
            c.execute('grant create on database postgres to km_migration')
            c.execute('grant create on schema public to km_migration')
            c.execute('alter default privileges for role km_migration in schema public grant all on tables to anon, authenticated, service_role')
        engine = create_engine(URL.create('postgresql+psycopg', username='km_admin', password=env['PGPASSWORD'], host='127.0.0.1', port=55792, database='postgres', query=tls), hide_parameters=True)
        with engine.begin() as db:
            db.exec_driver_sql('SET LOCAL ROLE km_migration')
            install(db)
            print('migrated')
        with engine.begin() as db:
            db.exec_driver_sql('SET LOCAL ROLE km_migration')
            try:
                install(db)
            except ValueError as e:
                assert 'empty dedicated' in str(e)
            else:
                raise AssertionError
            print('repeat blocked')
        engine.dispose()
        with connect() as c:
            c.execute('SET ROLE km_runtime')
            assert c.execute('select count(*) from farm_state.farms').fetchone() == (0,)
            for query in ['select * from farm_state.accounts', 'select * from farm_state.sessions', 'insert into price_observations default values']:
                try:
                    c.execute(query)
                except psycopg.errors.InsufficientPrivilege:
                    pass
                else:
                    raise AssertionError
            print('runtime denied')
            c.execute('reset role')
            c.execute("insert into locations(id,name,kind) values ('dep2','Synthetic','state')")
            smoke(c, tls)
        dump = run('pg_dump', '-Fc', '-d', 'postgres')
        key = secrets.token_hex(16)
        f = M / (key + '.sealed')
        with f.open('xb') as out:
            out.write(transform('seal', key, dump))
        saved = transform('open', key, f.read_bytes())
        assert saved == dump
        run('pg_restore', '--exit-on-error', '--single-transaction', '-d', 'verified', data=saved)
        with connect('verified') as c:
            assert c.execute('select count(*) from locations').fetchone() == (1,)
            assert c.execute('select count(*) from farm_finance.budget_versions').fetchone() == (1,)
            assert c.execute('select version_num from alembic_version').fetchone() == ('0008',)
            assert not c.execute("select has_table_privilege('anon','locations','SELECT')").fetchone()[0]
            print('recovery pass', len(saved), hashlib.sha256(saved).hexdigest())
    finally:
        run('pg_ctl', '-D', str(pg), '-w', 'stop')
        print('stopped')
if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        raise SystemExit('Scratch check failed: ' + type(exc).__name__) from None
