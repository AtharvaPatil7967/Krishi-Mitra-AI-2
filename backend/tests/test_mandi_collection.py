"""Explicitly synthetic collection and approved ledger fixtures."""
import json
import sqlite3
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app.integrations import mandi
from app.integrations.http import SourceError
from app.main import create_app
from test_mandi_prospective import Ledger

SERIES = dict(state='Maharashtra',district='Pune',market='Pune(Pimpri) ',
              commodity='Tomato',variety='Local',grade='Local')
ROW = dict(SERIES,arrival_date='24/11/2025',min_price=100,modal_price=120,max_price=150)
KEY = 'unit-test-secret-97'
POLICY = dict(status='approved',source_id=mandi.RESOURCE_ID,source_url=mandi.URL,
              rights_evidence='synthetic',unit_evidence='synthetic',reviewer='synthetic',
              access_evidence='synthetic',retain_raw=True,policy_version='fixture-v1',
              unit='INR_PER_QUINTAL',eligible_series=[SERIES])


@pytest.fixture(autouse=True)
def settings(monkeypatch):
    monkeypatch.setattr(mandi,'Settings',lambda:type('Settings',(),{'data_gov_api_key':KEY})())


def data(params, rows, **overrides):
    payload = dict(status='ok',title=mandi.TITLE,source='data.gov.in',version='2.2.0',
                   index_name=mandi.RESOURCE_ID,catalog_uuid=mandi.CATALOG_ID,
                   count=len(rows),total=len(rows),records=rows,
                   offset=str(params['offset']),limit=str(params['limit']))
    return 200,json.dumps({**payload,**overrides}).encode()


def acquire(rows, **kwargs):
    return mandi.acquire('Tomato',district='Pune',dry_run=True,sleep=lambda _:None,
                         transport=lambda params:data(params,rows),**kwargs)


@pytest.mark.parametrize('crop,unrelated',[('Potato','Sweet Potato'),('Onion','Onion Green')])
def test_exact_filters_and_quarantine(crop, unrelated):
    def transport(params):
        assert params['filters[state.keyword]']=='Maharashtra'
        assert params['filters[district]']=='Pune'
        assert params['filters[commodity]']==crop
        assert params['filters[market]']==SERIES['market']
        assert params['filters[variety]']=='Local' and params['filters[grade]']=='Local'
        assert params['api-key']==KEY and not any(k.startswith('sort') for k in params)
        return data(params,[dict(ROW,commodity=crop),dict(ROW,commodity=unrelated)])

    result = mandi.acquire(crop,SERIES['market'],district='Pune',variety='Local',grade='Local',
                           transport=transport,dry_run=True)
    assert result['accepted_count']==1 and result['collection_status']=='complete'
    assert result['observations'][0]['series']['market']==SERIES['market']
    mismatch = result['quarantine'][0]
    assert (mismatch['raw_commodity'],mismatch['normalized_commodity'],mismatch['expected_commodity'],
            mismatch['reason'])==(unrelated,unrelated.lower(),crop,'non_exact_commodity')
    assert KEY not in json.dumps(result) and 'api-key' not in json.dumps(result)


@pytest.mark.parametrize('override',[{'status':'error'},{'index_name':'wrong'},{'catalog_uuid':'wrong'},{'offset':5},{'count':3}])
def test_wrong_envelope(override):
    with pytest.raises(SourceError,match='INVALID_MANDI_RESPONSE'):
        mandi.acquire('Tomato',dry_run=True,transport=lambda params:data(params,[ROW],**override))


@pytest.mark.parametrize('status,code',[(403,'AUTHENTICATION_FAILED'),(429,'RATE_LIMITED'),(302,'PROVIDER_REQUEST_FAILED')])
def test_http_rejections_are_not_retried(status, code):
    calls = []
    def transport(params):
        calls.append(1)
        return status,KEY.encode()
    result = mandi.acquire('Tomato',dry_run=True,transport=transport,allow_incomplete=True)
    assert calls==[1] and result['failure']==code
    assert KEY not in json.dumps(result)


def test_timeout_and_reflection_are_redacted(caplog):
    def timeout(_):
        raise TimeoutError(KEY)
    with pytest.raises(SourceError,match='^CONNECTION_FAILED$') as error:
        mandi.acquire('Tomato',dry_run=True,transport=timeout,sleep=lambda _:None)
    assert error.value.__suppress_context__ and KEY not in caplog.text
    with pytest.raises(SourceError,match='SENSITIVE_MANDI_RESPONSE'):
        acquire([dict(ROW,market=KEY)])


def test_record_validation_duplicate_and_conflict():
    rows = [None,dict(ROW,grade=''),dict(ROW,variety=None),dict(ROW,modal_price=200),
            ROW,ROW,dict(ROW,market='Different market'),dict(ROW,grade='FAQ')]
    result = acquire(rows)
    assert (result['accepted_count'],result['rejected_count'],result['duplicates'])==(3,4,1)
    assert [q['reason'] for q in result['quarantine']]==[
        'malformed_record','missing_exact_identity','missing_exact_identity','invalid_date_or_prices']
    conflicted = acquire([ROW,dict(ROW,modal_price=121)])
    assert conflicted['accepted_count']==0
    assert all(item['reason']=='conflicting_prices' for item in conflicted['quarantine'])


def test_cap_and_partial_collection():
    first = lambda params:data(params,[ROW],total=2)
    result = mandi.acquire('Tomato',page_size=1,dry_run=True,transport=first)
    assert result['collection_status']=='incomplete' and not result['pagination_complete']
    def partial(params):
        return first(params) if params['offset']==0 else (503,b'')
    result = mandi.acquire('Tomato',pages=2,page_size=1,dry_run=True,transport=partial,
                           sleep=lambda _:None,allow_incomplete=True)
    assert result['collection_status']=='incomplete' and result['failure']=='PROVIDER_UNAVAILABLE'
    assert result['accepted_count']==1 and len(result['receipts'])==1


def test_receipt_bytes_policy_revision_and_rollback():
    saved = []
    acquire([ROW],receipt_sink=lambda receipt,raw:saved.append((receipt,raw)),policy_version='fixture-v1')
    receipt,raw = saved[0]
    close = datetime.fromisoformat(receipt['retrieved_at'])
    next_receipts = []
    acquire([dict(ROW,modal_price=130)],receipt_sink=lambda meta,body:next_receipts.append((meta,body)),
            policy_version='fixture-v1')
    now = max(close,datetime.fromisoformat(next_receipts[0][0]['retrieved_at']))
    with sqlite3.connect(':memory:') as db:
        ledger = Ledger(db,POLICY,lambda:now)
        with pytest.raises(ValueError,match='retained receipt'):
            ledger.ingest([])
        with pytest.raises(ValueError,match='Receipt bytes or policy'):
            ledger.ingest_receipts([(receipt,raw+b' ')])
        assert ledger.records('observation')==[]
        assert ledger.ingest_receipts(saved)['accepted']==1
        assert ledger.ingest_receipts(saved)['duplicates']==1
        with pytest.raises(ValueError,match='Receipt bytes or policy'):
            ledger.ingest_receipts([*next_receipts,({**receipt,'source_policy_version':'wrong'},raw)])
        assert len(ledger.records('observation'))==1
        assert ledger.ingest_receipts(next_receipts)['revised']==1
        values = ledger.records('observation')
        assert [v[2]['source_values'][1] for v in values]==['120','130']
        assert values[1][2]['predecessor']==values[0][0]
        assert ledger.health(SERIES)['observation_state']=='previously_reported'
        assert ledger.health(SERIES,max_age_days=0)['status']=='delayed'


def test_pending_unit_or_policy_cannot_stage():
    for change in ({'status':'pending_review'},{'unit':None},{'unit_evidence':None}):
        with sqlite3.connect(':memory:') as db, pytest.raises(ValueError,match='Approved source'):
            Ledger(db,{**POLICY,**change})


@pytest.mark.parametrize('state', ['upstream_documented_resource_pending', 'unknown', 'conflicting'])
def test_private_research_does_not_confirm_units(tmp_path, monkeypatch, state):
    import mandi_collect
    import mandi_publish

    monkeypatch.setattr(mandi_collect, 'PRIVATE', tmp_path)
    policy = {**POLICY, 'status':'research_approved', 'unit':None,
              'unit_verification':state, 'evidence_date':'2026-12-15',
              'reviewer_decision':'Synthetic research-only approval'}
    saved = []
    report = acquire([ROW], receipt_sink=lambda receipt, raw: saved.append((receipt, raw)),
                     policy_version=policy['policy_version'])
    receipt, raw = saved[0]
    (tmp_path / ('body-' + receipt['sha256'] + '.bin')).write_bytes(raw)
    mandi_collect.save(tmp_path / 'collection.json', {
        'policy_version':policy['policy_version'], 'policy_sha256':mandi_collect.digest(policy),
        'reports':[report],
    })
    assert mandi_collect.store_research(tmp_path, policy) == 1
    research = json.loads((tmp_path / 'research-observations.json').read_bytes())
    assert research['unit_review']['unit_verification'] == state
    item = research['observations'][0]
    assert (item['unit'], item['modal'], item['approval_status']) == (None, '120', 'private_research_only')
    with pytest.raises(ValueError, match='Source approval'):
        mandi_collect.store_research(tmp_path, {**policy, 'retain_raw':False})
    mislabelled = {**policy, 'status':'approved', 'unit':'INR_PER_QUINTAL'}
    with pytest.raises(ValueError, match='Reviewed source policy'):
        mandi_publish.approved_id(mislabelled)
    with sqlite3.connect(':memory:') as db, pytest.raises(ValueError, match='Approved source'):
        Ledger(db, mislabelled)


def test_latest_endpoint_cannot_read_diagnostics(monkeypatch):
    from app.services import markets
    from app.services import official_mandi
    from app.schemas.contracts import OfficialPrices
    monkeypatch.setattr(official_mandi,'latest_prices',lambda *args:OfficialPrices(items=[],next_offset=None))
    def forbidden(*args):
        raise AssertionError('Latest-price boundary should not contact the archive')
    monkeypatch.setattr(markets,'prices',forbidden)
    response = TestClient(create_app()).get('/api/v1/markets/latest-reported')
    assert response.status_code==503
    assert response.json()['error']['code']=='OFFICIAL_PRICES_UNAVAILABLE'
    assert response.json()['request_id']
