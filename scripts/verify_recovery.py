"""Back up the local project, then verify a restore in a newly created database."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import UUID, uuid4

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from app.core.config import Settings

BIN = ROOT / '.local/pgsql/bin'
TABLE_COUNTS = ("price_observations", "sources", "acquisitions", "knowledge_chunks",
                "knowledge_vectors", "knowledge_documents", "knowledge_index", "scheme_references")


def inventory(db):
    counts = {name: db.scalar(text(f'SELECT count(*) FROM {name}')) for name in TABLE_COUNTS}
    counts['migration'] = db.scalar(text('SELECT version_num FROM alembic_version'))
    counts['foreign_keys'] = db.scalar(text("SELECT count(*) FROM pg_constraint WHERE contype='f' AND connamespace='public'::regnamespace"))
    counts['price_indexes'] = len(inspect(db).get_indexes('price_observations'))
    if counts['migration'] in ('0003','0004','0005'):
        for name in ('policies','series','collections','receipts','revisions','publications','latest_reported'):
            counts['official_mandi.'+name] = db.scalar(text(f'SELECT count(*) FROM official_mandi.{name}'))
    if counts['migration'] in ('0004', '0005'):
        for name in ('accounts','sessions','farms','plots','cycles'):
            counts['farm_state.'+name] = db.scalar(text(f'SELECT count(*) FROM farm_state.{name}'))
    if counts['migration'] == '0005':
        for name in ('budget_versions','expenses','inventory_events','sales','payments','payment_reversals','receipts'):
            counts['farm_finance.'+name] = db.scalar(text(f'SELECT count(*) FROM farm_finance.{name}'))
    return counts


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def backup_assets(folder):
    from app.knowledge.catalog import ARTICLES, DATA
    from app.knowledge.embedding import DIR, FILES
    from app.vision.service import artifact_files
    from app.forecasting.service import registry

    vision, _ = artifact_files()
    forecasts, reg = registry()
    files = [ROOT / '.env.example', vision.parent / 'active.json', forecasts.parent / 'active.json',
             vision / 'weights.pt', vision / 'metadata.json', forecasts / 'registry.json',
             DATA / 'review.json']
    files.extend(DIR / name for name in FILES)
    files.extend(forecasts / name for name in reg['checksums'])
    review = json.loads((DATA / 'review.json').read_bytes())
    for key in ARTICLES:
        meta = DATA / review[key]
        files.extend([meta, meta.with_name('abstract.html')])
    checks = {}
    for source in files:
        source = source.resolve()
        relative = source.relative_to(ROOT)
        destination = folder / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        checks[relative.as_posix()] = digest(destination)
    return checks


def main():
    url = make_url(Settings().database_url)
    if url.host not in ('localhost', '127.0.0.1'):
        raise SystemExit('Recovery verification requires a loopback PostgreSQL cluster.')
    run = uuid4().hex
    target = 'krishi_restore_' + run
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--from-backup', type=UUID, help='Verify an existing trusted local backup ID')
    backup_id = args.parse_args().from_backup
    folder = ROOT / '.local' / 'backups' / (backup_id.hex if backup_id else run)
    if not backup_id:
        folder.mkdir(parents=True, exist_ok=False)
        subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',
                        str(ROOT/'scripts/evaluation/protect_report.ps1'),'-BackupId',run],check=True)
    dump = folder / 'database.dump'
    source_engine = create_engine(url)
    env = {**os.environ, 'PGHOST': url.host, 'PGPORT': str(url.port or 5432),
           'PGUSER': url.username, 'PGPASSWORD': url.password or '', 'PGCONNECT_TIMEOUT': '5'}

    def pg(tool, *args):
        subprocess.run([str(BIN / (tool + '.exe')), '--no-password', *args], env=env, check=True)

    if not backup_id:
        with source_engine.connect().execution_options(isolation_level='REPEATABLE READ') as source:
            source.execute(text('SET TRANSACTION READ ONLY'))
            expected = inventory(source)
            role = source.execute(text('SELECT rolsuper, rolcreatedb FROM pg_roles WHERE rolname=current_user')).one()
            print('Development role superuser/createdb:', bool(role[0]), bool(role[1]))
            print('Listen address:', source.scalar(text('SHOW listen_addresses')))
            snap = source.scalar(text('SELECT pg_export_snapshot()'))
            pg('pg_dump', '-Fc', '--no-owner', '--no-acl', '--snapshot', snap, '-f', str(dump), '-d', url.database)
        checks = backup_assets(folder)
        checks['database.dump'] = digest(dump)
        (folder / 'manifest.json').write_text(json.dumps({'counts': expected, 'sha256': checks}, indent=2))
    manifest = json.loads((folder / 'manifest.json').read_bytes())
    checks, expected = manifest['sha256'], manifest['counts']
    if 'database.dump' not in checks or any(not (folder/name).resolve().is_relative_to(folder.resolve()) for name in checks):
        raise RuntimeError('Invalid backup manifest.')
    if any(digest(folder / name) != value for name, value in checks.items()):
        raise RuntimeError('Backup failed integrity verification.')
    admin = create_engine(url.set(database='postgres'), isolation_level='AUTOCOMMIT')
    restored = create_engine(url.set(database=target))
    role_name = 'krishi_verify_' + run
    role_created = False
    with admin.connect() as control:
        control.execute(text('CREATE DATABASE ' + target + ' TEMPLATE template0'))
        try:
            pg('pg_restore', '--single-transaction', '--exit-on-error', '--no-acl', '--no-owner', '-d', target, str(dump))
            with restored.connect() as db:
                if inventory(db) != expected:
                    raise RuntimeError('Restored database inventory mismatch.')
                missing = db.scalar(text('SELECT count(*) FROM price_observations p LEFT JOIN acquisitions a ON a.id=p.acquisition_id LEFT JOIN sources s ON s.id=a.source_id WHERE s.id IS NULL'))
                if missing:
                    raise RuntimeError('Restored prices missing acquisition lineage.')
            control.execute(text('CREATE ROLE ' + role_name + ' NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE'))
            role_created = True
            with restored.begin() as db:
                db.execute(text('GRANT USAGE ON SCHEMA public TO ' + role_name))
                db.execute(text('GRANT SELECT ON price_observations, commodities, locations, varieties, '
                                'sources, acquisitions, weather_snapshots, knowledge_chunks, knowledge_documents, '
                                'knowledge_versions, knowledge_index, knowledge_vectors, scheme_references TO ' + role_name))
                db.execute(text('GRANT INSERT ON sources, acquisitions, weather_snapshots TO ' + role_name))
                if expected['migration'] in ('0003','0004'):
                    db.execute(text('REVOKE ALL ON SCHEMA official_mandi FROM PUBLIC'))
                    db.execute(text('REVOKE ALL ON FUNCTION official_mandi.publish_batch(uuid[]) FROM PUBLIC'))
                    db.execute(text('GRANT USAGE ON SCHEMA official_mandi TO ' + role_name))
                    db.execute(text('GRANT SELECT ON official_mandi.latest_reported TO ' + role_name))
            os.environ.update(KM_DATABASE_URL=url.set(database=target).render_as_string(hide_password=False),
                              LLM_PROVIDER='disabled', LLM_DAILY_REQUESTS='0')
            from app.repositories.database import engine
            from app.main import app
            from app.vision import service as vision
            from app.forecasting import service as forecasting
            from app.knowledge import embedding
            from fastapi.testclient import TestClient
            engine.cache_clear()
            @event.listens_for(engine(), 'connect')
            def use_runtime_role(connection, _):
                with connection.cursor() as cursor:
                    cursor.execute('SET ROLE ' + role_name)
                connection.commit()
            with engine().connect() as db:
                assert db.scalar(text('SELECT current_user')) == role_name
                assert not db.scalar(text("SELECT has_table_privilege(current_user,'price_observations','DELETE')"))
                assert db.scalar(text("SELECT has_table_privilege(current_user,'weather_snapshots','INSERT')"))

            vision.ROOT = folder / 'models/vision'
            forecasting.ROOT = folder / 'models/forecasting'
            embedding.DIR = folder / embedding.DIR.relative_to(ROOT)
            with TestClient(app) as client:
                def read(path, key):
                    response = client.get('/api/v1/' + path)
                    response.raise_for_status()
                    if not response.json()[key]:
                        raise RuntimeError('Restored endpoint returned no evidence.')
                read('commodities', 'items')
                read('knowledge/search?q=potato%20irrigation', 'passages')
                read('disease/classes', 'classes')
                forecast = client.post('/api/v1/markets/forecast', json=json.loads((ROOT/'docs/FORECAST_REQUEST.json').read_bytes()))
                forecast.raise_for_status()
                if not forecast.json()['sources']:
                    raise RuntimeError('Missing restored forecast provenance.')
            print(json.dumps(expected, sort_keys=True))
            print('Verified backup', folder.relative_to(ROOT), 'files', len(checks))
        finally:
            if 'engine' in locals():
                engine().dispose()
            restored.dispose()
            control.execute(text('DROP DATABASE ' + target))
            if role_created:
                control.execute(text('DROP ROLE ' + role_name))


if __name__ == '__main__':
    main()
