"""Synthetic fixed-clock tests for the private ledger and diagnostic connector."""
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
import json
import sqlite3
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from mandi_prospective import Ledger, digest
from app.core.config import Settings
from app.integrations import mandi
from app.integrations.http import SourceError

SERIES = dict(state='Maharashtra',district='Pune',market='Pune (Pimpri)',commodity='Tomato',variety='Local',grade='FAQ')
POLICY = dict(status='approved',source_id='test-only',source_url='https://example.org/synthetic',
              rights_evidence='test-only',reviewer='test-only',unit_evidence='test-only',
              unit='INR_PER_QUINTAL',eligible_series=[SERIES])


def quote(day, value='120', fetched_day=None, **kw):
    return dict(series=SERIES, observed_on=date(2025,1,day).isoformat(),
                retrieved_at=datetime(2025,1,fetched_day or day,9,tzinfo=UTC).isoformat(),
                unit=POLICY['unit'],source_url=POLICY['source_url'],
                raw_sha256=digest([day,value,fetched_day,kw]),minimum='100',modal=value,
                maximum='150',**kw)


@pytest.fixture
def run():
    clock = [datetime(2025,1,7,12,tzinfo=UTC)]
    with sqlite3.connect(':memory:') as db:
        yield Ledger(db,POLICY,lambda:clock[0]),clock
    db.close()


def test_approval_and_freeze(run):
    ledger,_ = run
    with pytest.raises(ValueError,match='Approved source'):
        Ledger(ledger.db,{**POLICY,'status':'unavailable'})
    with pytest.raises(ValueError,match='frozen'):
        Ledger(ledger.db,{**POLICY,'reviewer':'other'})


@pytest.mark.parametrize('change',[
    {'unit':'INR_PER_TONNE'},{'modal':'NaN'},{'minimum':'0'},{'modal':'151'},
    {'observed_on':'2025-01-08'},{'observed_on':'2025-02-30'},
    {'series':{**SERIES,'market':''}},{'series':{**SERIES,'grade':'Other'}},
    {'series':{**SERIES,'market':'Pune (Manjri)'}},{'raw_sha256':'missing'},
    {'published_at':'2025-01-08T09:00:00Z'},
])
def test_invalid_batch_rolls_back(run,change):
    ledger,_ = run
    with pytest.raises(ValueError):
        ledger.ingest([quote(2),{**quote(6),**change}])
    assert ledger.records('observation')==[]


def test_duplicate_revision_and_conflict(run):
    ledger,clock = run
    original = quote(6)
    assert ledger.ingest([original,original])==dict(accepted=1,duplicates=1,revised=0)
    with pytest.raises(ValueError,match='Conflicting'):
        ledger.ingest([original,quote(6,'130')])
    clock[0]+=timedelta(days=1)
    assert ledger.ingest([quote(6,'130',fetched_day=8,provider_revision='2')])['revised']==1
    assert ledger.ingest([original])['duplicates']==1
    versions = ledger.records('observation')
    assert len(versions)==2 and versions[1][2]['predecessor']==versions[0][0]
    assert ledger.health(SERIES)['status']=='cadence_unverified'
    assert ledger.health(SERIES,1)['status']=='delayed'
    assert ledger.health(SERIES,2)['status']=='recently_reported'


def test_frozen_issue_and_exact_settlement(run):
    ledger,clock = run
    ledger.ingest([quote(i) for i in range(1,8)])
    with pytest.raises(ValueError,match='Unsupported horizon'):
        ledger.issue(SERIES,2)
    with pytest.raises(ValueError,match='grade'):
        ledger.issue({**SERIES,'grade':''},1)
    key,issued = ledger.issue(SERIES,1)
    assert issued['origin_observation']=='2025-01-07'
    assert issued['target']=='2025-01-08' and issued['interval'] is None
    assert issued['predictions']['last-price:v1']=='120'
    assert len(issued['engine_sha256'])==64
    with pytest.raises(ValueError,match='already frozen'):
        ledger.issue(SERIES,1)
    with pytest.raises(ValueError):
        ledger.ingest([quote(8)])
    assert ledger.settle(key) is None
    assert ledger.evaluate(SERIES)[1]['awaiting_target_day']==1
    clock[0]+=timedelta(days=2)
    ledger.ingest([quote(7,'140',fetched_day=9),quote(9,'145')])
    assert ledger.settle(key) is None  # Don't substitute the next reporting date.
    assert ledger.evaluate(SERIES)[1]['past_target_unsettled']==1
    ledger.ingest([quote(8,'130',fetched_day=9)])
    result = ledger.settle(key)
    assert result['actual']=='130' and result['absolute_errors']['last-price:v1']=='10'
    clock[0]+=timedelta(days=1)
    ledger.ingest([quote(8,'145',fetched_day=10,provider_revision='2')])
    assert ledger.settle(key)==result
    assert ledger.records('forecast')[0][2]==issued
    sample=ledger.evaluate(SERIES)[1]
    assert sample['evaluated']==1 and sample['metrics']['last-price:v1']['MAE']=='10'
    assert sample['interval_status']=='unavailable'
    with pytest.raises(sqlite3.IntegrityError):
        ledger.db.execute('UPDATE events SET data=data')
    ledger.db.rollback()
    clock[0]-=timedelta(days=1)
    with pytest.raises(ValueError,match='backwards'):
        ledger.issue(SERIES,3)


def test_connector_never_writes_to_archive(monkeypatch):
    monkeypatch.setattr(mandi,'Settings',lambda:Settings(_env_file=None,data_gov_api_key='test-fixture',mandi_license='test-fixture'))
    with pytest.raises(SourceError,match='OFFICIAL_PERSISTENCE_NOT_APPROVED'):
        mandi.acquire('Tomato',unit='INR_PER_QUINTAL')


@pytest.mark.parametrize('records,pages,error',[
    ([None],1,'INVALID_MANDI_RESPONSE'),
    ([dict(state='Maharashtra',commodity='Tomato')],2,'REPEATED_MANDI_PAGE'),
])
def test_connector_rejects_invalid_pages(monkeypatch,records,pages,error):
    monkeypatch.setattr(mandi,'Settings',lambda:Settings(_env_file=None,data_gov_api_key='test-fixture'))
    def transport(params):
        base=dict(status='ok',title=mandi.TITLE,source='data.gov.in',version='2.2.0',
                  index_name=mandi.RESOURCE_ID,catalog_uuid=mandi.CATALOG_ID)
        return 200,json.dumps(dict(base,records=records,total=pages,count=len(records),
                                   offset=params['offset'],limit=params['limit']) if pages>1 else {'records':records}).encode()
    with pytest.raises(SourceError,match=error):
        mandi.acquire('Tomato',pages=pages,page_size=1,unit='INR_PER_QUINTAL',dry_run=True,
                      transport=transport,sleep=lambda _:None)
