"""Synthetic publication on the disposable rehearsal test database only."""
import json
import os
import subprocess
import sys
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID, uuid4

import psycopg
from psycopg import sql
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'deploy'),str(ROOT/'scripts')]
from mandi_database import BACKUP, COLLECTOR, PUBLISHER, REVIEWER, grant_operators, grant_runtime, prepare_migration
from mandi_publish import approve, publish, revoke, stage
from app.integrations import mandi
from app.agents.contracts import Market, Turn
from app.agents.routing import bind_slots, prepare
from app.agents.tools import market, published_market
from app.main import create_app
from app.services import markets, official_mandi

SERIES = dict(state='Maharashtra',district='Pune',market='Synthetic Pune yard ',
              commodity='Tomato',variety='Local',grade='Local')
POLICY = dict(status='approved',policy_version='synthetic-publication-v1',
              source_id=mandi.RESOURCE_ID,source_url=mandi.URL,retain_raw=True,
              reviewer='synthetic reviewer',unit='INR_PER_QUINTAL',
              rights_evidence='synthetic',unit_evidence='synthetic',access_evidence='synthetic',
              eligible_series=[SERIES],freshness_days=0)


@pytest.fixture
def database(monkeypatch):
    url = os.environ.get('KM_TEST_DATABASE_URL')
    if not url or not os.environ.get('KM_STAGE13_PACKAGE'):
        pytest.skip('Publication tests require the disposable deployment rehearsal')
    parsed = make_url(url)
    assert parsed.database == 'krishi_stage3_test' and parsed.host == '127.0.0.1' and parsed.port == 55439
    monkeypatch.setenv('KM_DATABASE_URL',url)
    from app.repositories.database import engine
    engine.cache_clear()
    config = Config(str(ROOT/'backend/alembic.ini'))
    migration_engine = create_engine(url)
    with migration_engine.connect() as db:
        exists = db.scalar(text("SELECT to_regclass('public.alembic_version')")) is not None
        revision = db.scalar(text("SELECT version_num FROM alembic_version")) if exists else None
    migration_engine.dispose()
    if revision in ('0004', '0005', '0006', '0007', '0008'):
        command.downgrade(config,'0003')
    else:
        command.upgrade(config,'0003')
    engine.cache_clear()
    with psycopg.connect(parsed.set(drivername='postgresql').render_as_string(hide_password=False)) as db:
        grant_operators(db)
        grant_runtime(db,'km_runtime')
        db.execute('GRANT SELECT ON public.sources TO km_runtime')
    dsn = parsed.set(drivername='postgresql').render_as_string(hide_password=False)

    @contextmanager
    def connection(role):
        with psycopg.connect(dsn) as db:
            db.execute('SET LOCAL ROLE ' + role)
            yield db

    runtime = create_engine(url)
    @event.listens_for(runtime,'connect')
    def set_reader(dbapi, _):
        dbapi.execute('SET ROLE km_runtime')
        dbapi.commit()

    monkeypatch.setattr(official_mandi,'engine',lambda:runtime)
    try:
        yield connection
    finally:
        runtime.dispose()


def bundles(monkeypatch, rows):
    def transport(params):
        payload=dict(status='ok',title=mandi.TITLE,source='data.gov.in',version='synthetic',
                     index_name=mandi.RESOURCE_ID,catalog_uuid=mandi.CATALOG_ID,records=rows,
                     total=len(rows),count=len(rows),offset=params['offset'],limit=params['limit'])
        return 200,json.dumps(payload).encode()
    monkeypatch.setattr(mandi,'Settings',
                        lambda:type('Settings',(),{'data_gov_api_key':'synthetic-key-not-usable'})())
    saved=[]
    mandi.acquire('Tomato',district='Pune',dry_run=True,transport=transport,
                  receipt_sink=lambda receipt,raw:saved.append((receipt,raw)),
                  policy_version=POLICY['policy_version'])
    return saved


def verify_restored_publication(directory, expected_revision):
    url = make_url(os.environ['KM_TEST_DATABASE_URL'])
    target = 'km_mandi_restore_' + uuid4().hex
    dump = directory/'synthetic-0003.dump'
    bin_path = ROOT/'.local/pgsql/bin'
    env = {**os.environ,'PGHOST':url.host,'PGPORT':str(url.port),'PGUSER':url.username,
           'PGPASSWORD':url.password,'PGCONNECT_TIMEOUT':'5','PGOPTIONS':''}
    subprocess.run([str(bin_path/'pg_dump.exe'),'-Fc','--no-acl','--no-owner','--no-password',
                    '-f',str(dump),'-d',url.database],check=True,
                   env={**env,'PGOPTIONS':'-c role=km_mandi_backup'})
    admin = url.set(drivername='postgresql',database='postgres')
    restored = admin.set(database=target)
    with psycopg.connect(admin.render_as_string(hide_password=False),autocommit=True) as control:
        control.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(target)))
        try:
            subprocess.run([str(bin_path/'pg_restore.exe'),'--exit-on-error','--single-transaction',
                            '--no-owner','--no-acl','--no-password','-d',target,str(dump)],env=env,check=True)
            with psycopg.connect(restored.render_as_string(hide_password=False)) as db:
                prepare_migration(db,target)
                grant_operators(db)
                grant_runtime(db,'km_runtime')
                owner=db.execute("""SELECT pg_get_userbyid(proowner)
                    FROM pg_proc WHERE oid='official_mandi.publish_batch(uuid[])'::regprocedure""").fetchone()[0]
                assert owner=='km_mandi_migration'
                assert db.execute('SELECT version_num FROM alembic_version').fetchone()[0]=='0003'
                assert db.execute('SELECT count(*) FROM official_mandi.revisions').fetchone()[0]==2
                assert db.execute('SELECT revision_id FROM official_mandi.publications WHERE revision_id=%s',
                                  (expected_revision,)).fetchone()[0]==expected_revision
            with psycopg.connect(restored.render_as_string(hide_password=False)) as db:
                db.execute('SET LOCAL ROLE km_runtime')
                assert db.execute('SELECT modal FROM official_mandi.latest_reported').fetchone()[0]==130
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                with psycopg.connect(restored.render_as_string(hide_password=False)) as db:
                    db.execute('SET LOCAL ROLE km_runtime')
                    publish(db,[expected_revision])
        finally:
            control.execute(sql.SQL('DROP DATABASE {}').format(sql.Identifier(target)))


def test_synthetic_publication_permissions_integrity_revisions_and_rollback(database,monkeypatch,tmp_path):
    app = TestClient(create_app())
    url = '/api/v1/markets/latest-reported'
    empty = app.get(url)
    assert empty.status_code==503 and empty.json()['error']['code']=='OFFICIAL_PRICES_UNAVAILABLE'
    with database(COLLECTOR) as db, pytest.raises(ValueError,match='absent'):
        stage(db,POLICY,[(None,b'')])
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with database('km_runtime') as db:
            approve(db,POLICY)
    with database(REVIEWER) as db:
        with pytest.raises(ValueError,match='Reviewed source'):
            approve(db,{**POLICY,'status':'pending_review'})
        policy_id=approve(db,POLICY)['policy_id']
    day = datetime.now(mandi.IST).date()-timedelta(days=1)
    row = dict(SERIES,arrival_date=day.strftime('%d/%m/%Y'),min_price=100,modal_price=120.125,max_price=150)
    first = bundles(monkeypatch,[row,dict(row,grade='FAQ')])
    with pytest.raises(ValueError,match='Receipt bytes'):
        with database(COLLECTOR) as db:
            stage(db,POLICY,[(first[0][0],first[0][1]+b' ')])
    with database(BACKUP) as db:
        assert db.execute('SELECT count(*) FROM official_mandi.receipts').fetchone()[0]==0
    with database(COLLECTOR) as db:
        result = stage(db,POLICY,first)
        assert result['accepted']==1 and result['pending_review']==1
        v1 = UUID(result['revision_ids'][0])
    assert app.get(url).status_code==503
    query = Market(crop="Tomato", market=SERIES["market"])
    assert published_market(query) is None
    with database(COLLECTOR) as db:
        assert stage(db,POLICY,first)['duplicate_rows']==1
        equal = bundles(monkeypatch,[row])
        # Capture is completed before the next transaction acquires its timestamp.
    with database(COLLECTOR) as db:
        assert stage(db,POLICY,equal)['duplicate_rows']==1
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with database(COLLECTOR) as db:
            publish(db,[v1])
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with database('km_runtime') as db:
            db.execute('SELECT * FROM official_mandi.revisions')
    with pytest.raises(psycopg.errors.RaiseException):
        with database(PUBLISHER) as db:
            publish(db,[v1,uuid4()])
    assert app.get(url).status_code==503
    with database(PUBLISHER) as db:
        assert publish(db,[v1])==1 and publish(db,[v1])==0
    response = app.get(url)
    assert response.status_code==200 and response.headers['cache-control']=='no-store'
    item = response.json()['items'][0]
    assert (item['market'],item['grade'],item['unit'],item['observed_on'],item['modal'])==(
        SERIES['market'],'Local','INR_PER_QUINTAL',day.isoformat(),'120.1250')
    assert item['source_url']==mandi.URL and 'Directorate' in item['attribution']
    assert item['observation_age_days']==1 and item['freshness']=='delayed'
    card = market(query, {}).cards[0]
    assert card.kind == 'official' and card.data['market'] == SERIES['market']
    assert card.sources[0].observed_on == day and str(card.sources[0].source_url) == mandi.URL
    assert published_market(query.model_copy(update={'grade':'FAQ'})) is None
    assert market(Market(crop='Tomato', market='Pune'), {}).status == 'clarification'
    msg = "archived tomato price in Pune(Pimpri)"
    args = prepare("market", msg, bind_slots(msg, {}), Turn(message=msg)).args
    assert args['archive_only'] and args['reported_market'] == 'Pune(Pimpri)'
    with monkeypatch.context() as context:
        context.setattr(markets, 'discovery', lambda *args: SimpleNamespace(items=[]))
        assert market(query.model_copy(update={'archive_only':True}), {}).status == 'clarification'
    conflict = bundles(monkeypatch,[row,dict(row,modal_price=130)])
    with database(COLLECTOR) as db:
        assert stage(db,POLICY,conflict)['quarantined']==2
    corrected=bundles(monkeypatch,[dict(row,modal_price=130)])
    with database(COLLECTOR) as db:
        result=stage(db,POLICY,corrected)
        assert result['revisions']==1
        v2=UUID(result['revision_ids'][0])
    assert app.get(url).json()['items'][0]['publication_id']==item['publication_id']
    with database(PUBLISHER) as db:
        assert publish(db,[v2])==1
    assert app.get(url).json()['items'][0]['modal']=='130.0000'
    verify_restored_publication(tmp_path,v2)
    with database(BACKUP) as db:
        assert db.execute('SELECT predecessor FROM official_mandi.revisions WHERE id=%s',(v2,)).fetchone()[0]==v1
    with database(COLLECTOR) as db:
        assert stage(db,POLICY,first)['duplicate_rows']==1
    with database(REVIEWER) as db:
        assert revoke(db,policy_id,None)==1
    assert app.get(url).status_code==503
    with pytest.raises(psycopg.errors.RaiseException):
        with database(PUBLISHER) as db:
            publish(db,[v2])
    with pytest.raises(ValueError,match='revoked'):
        with database(COLLECTOR) as db:
            stage(db,POLICY,corrected)
