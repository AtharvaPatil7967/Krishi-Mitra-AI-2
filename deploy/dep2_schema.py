"""DEP.2 schema only. Never runs at application startup or reads a dump."""
from pathlib import Path
import os
import re
import sys

from alembic import command
from alembic.config import Config
from psycopg import sql
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

from environment_checks import grant_environment_runtime
from farm_database import grant_farm_runtime, grant_finance_runtime
from mandi_database import grant_runtime

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ('public', 'farm_state', 'farm_finance', 'farm_environment', 'official_mandi')
READ = ('alembic_version', 'price_observations', 'commodities', 'locations', 'varieties',
        'sources', 'acquisitions', 'weather_snapshots', 'knowledge_chunks', 'knowledge_documents',
        'knowledge_versions', 'knowledge_index', 'knowledge_vectors', 'scheme_references')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def target(raw, ref):
    url = make_url(raw)
    require(re.fullmatch('[a-z0-9]{20}', ref) and url.host == f'db.{ref}.supabase.co'
            and url.drivername == 'postgresql+psycopg' and url.port == 5432
            and url.database == 'postgres' and url.username == 'km_migration' and url.password
            and set(url.query) == {'sslmode', 'sslrootcert'} and url.query['sslmode'] == 'verify-full'
            and Path(url.query['sslrootcert']).is_absolute()
            and Path(url.query['sslrootcert']).is_file(), 'Invalid migration target')
    return url


def install(connection):
    db = connection.connection.driver_connection
    def one(query):
        return db.execute(query).fetchone()[0]

    require(one("SELECT current_user = 'km_migration'"), 'Unexpected identity')
    require(one("""SELECT count(*)=2 FROM pg_roles WHERE rolname IN ('km_migration','km_runtime')
                 AND NOT (rolsuper OR rolcreaterole OR rolcreatedb OR rolbypassrls OR rolreplication)""")
            and not one("""SELECT EXISTS(SELECT FROM pg_auth_members
                         WHERE member IN ('km_runtime'::regrole, 'km_migration'::regrole))"""),
            'Unsafe role privileges')
    require(not one("""SELECT EXISTS(SELECT FROM pg_namespace WHERE nspname IN
                 ('official_mandi','farm_state','farm_finance','farm_environment'))
                 OR EXISTS(SELECT FROM pg_class WHERE relnamespace='public'::regnamespace)
                 OR EXISTS(SELECT FROM pg_proc WHERE pronamespace='public'::regnamespace)"""),
            'Require an empty dedicated staging project')
    db.execute("SET LOCAL search_path TO public")
    db.execute("SET LOCAL lock_timeout = '4s'")
    db.execute("SET LOCAL statement_timeout = '60s'")
    require(not one("SELECT has_schema_privilege('km_runtime','public','CREATE')"),
            'Runtime must not create objects')
    config = Config(str(ROOT / 'backend/alembic.ini'))
    config.attributes['connection'] = connection
    command.upgrade(config, '0008')
    for name in SCHEMAS:
        schema = sql.Identifier(name)
        for kind in ('TABLES', 'SEQUENCES', 'FUNCTIONS'):
            db.execute(sql.SQL('REVOKE ALL ON ALL {} IN SCHEMA {} FROM PUBLIC, anon, authenticated, service_role, km_runtime')
                       .format(sql.SQL(kind), schema))
        if name != 'public':
            db.execute(sql.SQL('REVOKE ALL ON SCHEMA {} FROM PUBLIC, anon, authenticated, service_role').format(schema))
    db.execute('GRANT USAGE ON SCHEMA public TO km_runtime')
    for table in READ:
        db.execute(sql.SQL('GRANT SELECT ON public.{} TO km_runtime').format(sql.Identifier(table)))
    grant_runtime(db, 'km_runtime')
    grant_farm_runtime(db, 'km_runtime')
    grant_finance_runtime(db, 'km_runtime')
    grant_environment_runtime(db, 'km_runtime')
    db.execute('GRANT SELECT, INSERT ON farm_environment.damage_events TO km_runtime')
    db.execute('REVOKE EXECUTE ON FUNCTION farm_state.register(uuid,text,text,text,text) FROM km_runtime')
    require(one('SELECT version_num FROM alembic_version') == '0008', 'Revision mismatch')
    require(one("""SELECT count(*)=39 AND bool_and(NOT has_table_privilege('anon',c.oid,'SELECT')
            AND NOT has_table_privilege('authenticated',c.oid,'SELECT')
            AND NOT has_table_privilege('service_role',c.oid,'SELECT'))
            FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind='r'
            AND n.nspname IN ('public','official_mandi','farm_state','farm_finance','farm_environment')"""),
            'Unexpected table or API access')
    require(one("""SELECT count(*)=13 AND bool_and(relrowsecurity AND relforcerowsecurity)
            FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind='r'
            AND n.nspname IN ('farm_state','farm_finance','farm_environment')
            AND c.relname NOT IN ('accounts','sessions')"""), 'Owner policies required')
    require(not one("""SELECT has_table_privilege('km_runtime','farm_state.accounts','SELECT')
            OR has_table_privilege('km_runtime','farm_state.sessions','SELECT')
            OR has_table_privilege('km_runtime','price_observations','INSERT')
            OR has_function_privilege('km_runtime','official_mandi.publish_batch(uuid[])','EXECUTE')"""),
            'Runtime exceeds scope')


def main():
    ref = os.environ['KM_STAGING_REF']
    require(sys.argv[1:] == ['--empty-staging', ref], 'Confirm the selected staging reference')
    engine = create_engine(target(os.environ['KM_MIGRATION_URL'], ref), hide_parameters=True,
                           connect_args={'connect_timeout': 6})
    with engine.begin() as conn:
        require(conn.exec_driver_sql('SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()').scalar_one(),
                'TLS required')
        install(conn)
    print('Empty staging schema committed at 0008')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        raise SystemExit('Staging refused: ' + type(exc).__name__) from None
