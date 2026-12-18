"""Privilege provisioning for the separate official mandi schema."""
from pathlib import Path

from alembic import command
from alembic.config import Config
from psycopg import sql
from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[1]
MIGRATION = '0003'
OWNER = 'km_mandi_migration'
REVIEWER = 'km_mandi_reviewer'
COLLECTOR = 'km_mandi_collector'
PUBLISHER = 'km_mandi_publisher'
BACKUP = 'km_mandi_backup'
SCHEMA = 'official_mandi'


def create_roles(db):
    for name in (OWNER, REVIEWER, COLLECTOR, PUBLISHER, BACKUP):
        db.execute(sql.SQL('CREATE ROLE {} NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE').format(sql.Identifier(name)))


def prepare_migration(db, database):
    db.execute(sql.SQL('GRANT CREATE ON DATABASE {} TO km_mandi_migration').format(sql.Identifier(database)))
    db.execute('GRANT USAGE ON SCHEMA public TO km_mandi_migration')
    db.execute('GRANT REFERENCES ON public.sources TO km_mandi_migration')
    db.execute('ALTER TABLE public.alembic_version OWNER TO km_mandi_migration')
    if db.execute("SELECT to_regnamespace('official_mandi')").fetchone()[0] is not None:
        db.execute('ALTER SCHEMA official_mandi OWNER TO km_mandi_migration')
        for name in ('policies','series','collections','receipts','revisions','publications'):
            db.execute(sql.SQL('ALTER TABLE official_mandi.{} OWNER TO km_mandi_migration').format(sql.Identifier(name)))
        db.execute('ALTER VIEW official_mandi.latest_reported OWNER TO km_mandi_migration')
        db.execute('ALTER FUNCTION official_mandi.publish_batch(uuid[]) OWNER TO km_mandi_migration')
        db.execute('ALTER FUNCTION official_mandi.check_revision() OWNER TO km_mandi_migration')
        db.execute('ALTER FUNCTION official_mandi.check_revocation() OWNER TO km_mandi_migration')


def migrate(connection, target=MIGRATION, *, downgrade=False):
    config = Config(str(ROOT/'backend/alembic.ini'))
    config.attributes['connection'] = connection
    (command.downgrade if downgrade else command.upgrade)(config,target)


def grant_runtime(db, role):
    principal = sql.Identifier(role)
    db.execute(sql.SQL('GRANT USAGE ON SCHEMA official_mandi TO {}').format(principal))
    db.execute(sql.SQL('GRANT SELECT ON official_mandi.latest_reported TO {}').format(principal))


def grant_operators(db):
    db.execute("""
        REVOKE ALL ON SCHEMA official_mandi FROM PUBLIC;
        REVOKE ALL ON FUNCTION official_mandi.publish_batch(uuid[]) FROM PUBLIC;
        GRANT USAGE ON SCHEMA official_mandi TO km_mandi_reviewer,km_mandi_collector,km_mandi_publisher,km_mandi_backup;
        GRANT USAGE ON SCHEMA public TO km_mandi_reviewer,km_mandi_backup;
        GRANT SELECT, INSERT ON public.sources TO km_mandi_reviewer;
        GRANT SELECT, INSERT ON official_mandi.policies,official_mandi.series TO km_mandi_reviewer;
        GRANT UPDATE(revoked_at) ON official_mandi.policies,official_mandi.series TO km_mandi_reviewer;
        GRANT SELECT ON official_mandi.policies,official_mandi.series,official_mandi.collections,
            official_mandi.receipts,official_mandi.revisions TO km_mandi_collector;
        GRANT INSERT ON official_mandi.collections,official_mandi.receipts,official_mandi.revisions TO km_mandi_collector;
        GRANT EXECUTE ON FUNCTION official_mandi.publish_batch(uuid[]) TO km_mandi_publisher;
        GRANT SELECT ON official_mandi.latest_reported TO km_mandi_publisher;
        GRANT SELECT ON ALL TABLES IN SCHEMA official_mandi,public TO km_mandi_backup;
    """)
