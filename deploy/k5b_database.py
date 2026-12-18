"""One-shot migration and integrity checks. Only inside the new disposable namespace."""
import json,sys
from pathlib import Path
import psycopg
from psycopg import sql
from sqlalchemy import create_engine,text
from sqlalchemy.engine import URL
from mandi_database import create_roles, prepare_migration, grant_operators, grant_runtime, migrate
from farm_database import grant_farm_runtime,grant_finance_runtime,prepare_restored_farm_owner
from environment_checks import grant_environment_runtime
from readiness_checks import fingerprint
from staging_target import inspect, PROTECTED

def run(action,expected):
    if not __debug__ or not expected.isdecimal() or expected==PROTECTED:raise ValueError('Protected cluster')
    admin,runtime=sys.stdin.read().splitlines()
    cfg=dict(user='km_admin',password=admin,dbname='km_rehearsal',port=55439,host='127.0.0.1',connect_timeout=4)
    url=URL.create('postgresql+psycopg','km_runtime',runtime,'127.0.0.1',55439,'km_rehearsal')
    with psycopg.connect(**cfg) as db:
        def check():
            assert db.execute('SELECT current_database(),inet_server_port(),current_user,system_identifier::text FROM pg_control_system()').fetchone()==('km_rehearsal',55439,'km_admin',expected)
        check()
        assert db.execute("SELECT count(*),md5(string_agg(record_hash, ',' ORDER BY id)) FROM price_observations").fetchone()==(35479,'6ef06048a74737cec0942db073f1e28f')
        assert db.execute("SELECT count(*) FROM official_mandi.latest_reported").fetchone()==(0,)
        if action=='migrate':
            assert db.execute('SELECT version_num FROM alembic_version').fetchall()==[('0004',)]
            assert db.execute('SELECT count(*) FROM farm_state.accounts').fetchone()==(0,)
            create_roles(db)
            prepare_migration(db,'km_rehearsal')
            prepare_restored_farm_owner(db)
            db.commit()
            engine=create_engine(url.set(username='km_admin',password=admin),hide_parameters=True)
            with engine.begin() as conn:
                assert conn.scalar(text('SELECT system_identifier::text FROM pg_control_system()'))==expected
                conn.execute(text('SET LOCAL ROLE km_mandi_migration'))
                for version in ('0005','0006','0007','0008'):
                    migrate(conn,version)
                    assert conn.scalar(text('SELECT version_num FROM alembic_version'))==version
            engine.dispose()
            check()
            grant_operators(db)
            db.execute(sql.SQL('CREATE ROLE km_runtime LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD {}').format(sql.Literal(runtime)))
            db.execute('REVOKE CREATE ON SCHEMA public FROM PUBLIC')
            db.execute('GRANT USAGE ON SCHEMA public TO km_runtime')
            db.execute('GRANT SELECT ON alembic_version,price_observations,commodities,locations,varieties,sources,acquisitions,weather_snapshots,knowledge_chunks,knowledge_documents,knowledge_versions,knowledge_index,knowledge_vectors,scheme_references TO km_runtime')
            db.execute('GRANT INSERT ON sources,acquisitions,weather_snapshots TO km_runtime')
            for grant in (grant_runtime,grant_farm_runtime,grant_finance_runtime,grant_environment_runtime):
                grant(db,'km_runtime')
            db.execute('GRANT SELECT, INSERT ON farm_environment.damage_events TO km_runtime')
            db.execute('GRANT EXECUTE ON FUNCTION pg_catalog.pg_control_system() TO km_runtime')
            db.commit()
        inspect(url,expected)
        if action=='fingerprint':
            print(json.dumps(fingerprint(db),sort_keys=True))
        else:
            print('Verified 0008 and restricted owner access')

if __name__=='__main__':
    try:run(*sys.argv[1:])
    except Exception as exc:
        import traceback
        print(type(exc).__name__,[(Path(t.filename).name,t.lineno) for t in traceback.extract_tb(exc.__traceback__)],file=sys.stderr)
        raise SystemExit(1) from None

