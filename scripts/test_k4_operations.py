"""Offline service and boundary fault tests. No login, data collection or external calls."""
from contextlib import nullcontext
import logging
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from app.core.loopback import install
install()
from app.core.config import Settings
from app.main import create_app
from app.environment import evidence
from app.services import rag_service
from app.farm import auth


@pytest.fixture
def client():
    settings=Settings(_env_file=None,docs_enabled=False,vision_prewarm=False)
    return TestClient(create_app(settings),base_url='http://127.0.0.1:8000')


def test_public_headers_and_liveness(client):
    status=client.get('/health')
    assert status.status_code==200 and set(status.json())=={'status','application','version'}
    assert status.headers['x-frame-options']=='DENY'
    assert status.headers['referrer-policy']=='no-referrer'
    assert 'geolocation=()' in status.headers['permissions-policy']
    assert 'strict-transport-security' not in status.headers
    assert "frame-ancestors 'none'" in client.get('/').headers['content-security-policy']
    private=client.get('/api/v1/farm/account/security')
    assert private.status_code==503 and 'no-store' in private.headers['cache-control']
    assert "default-src 'none'" in private.headers['content-security-policy']


def test_recovery_and_admin_absent(client):
    paths=set(client.app.openapi()['paths'])
    assert not any(word in path for word in ('/reset-password','/recover','/admin') for path in paths)
    for path in ('/api/v1/farm/auth/recover','/api/v1/farm/auth/reset-password','/api/v1/admin'):
        assert client.post(path,json={}).status_code==404


def test_sensitive_action_logs(client,caplog):
    caplog.set_level(logging.INFO,logger='security.audit')
    marker=uuid4().hex
    r=client.post('/api/v1/farm/account/security',json={'password':marker},headers={'Cookie':auth.COOKIE+'='+marker})
    assert r.status_code==403 and marker not in r.text+caplog.text
    assert 'event=account_security' in caplog.text and r.headers['x-request-id'] in caplog.text


def test_missing_selected_photo(monkeypatch):
    query=MagicMock()
    query.return_value.mappings.return_value.first.return_value=None
    monkeypatch.setattr(evidence,'sql',query)
    selection=SimpleNamespace(selected=[SimpleNamespace(kind='photograph',id=uuid4())])
    with pytest.raises(HTTPException) as error:
        evidence.inventory(None,SimpleNamespace(cycle_id=uuid4()),selection,{})
    assert error.value.status_code==409


def test_report_failure_returns_no_partial_file(client,monkeypatch,caplog):
    marker=uuid4().hex
    monkeypatch.setattr(evidence,'connection',lambda *a,**k:nullcontext())
    monkeypatch.setattr(evidence,'review',lambda *a:({},'0'*64,{}))
    monkeypatch.setattr(evidence,'render',MagicMock(side_effect=OSError(marker)))
    @client.app.get('/api/v1/test/interruption')
    def interrupt():
        return evidence.export(None,None,uuid4(),SimpleNamespace(digest='0'*64))
    response=client.get('/api/v1/test/interruption')
    assert response.status_code==500 and 'content-disposition' not in response.headers
    assert marker not in response.text+caplog.text and response.json()['request_id']==response.headers['x-request-id']
    assert client.get('/health').is_success


def test_missing_faiss(monkeypatch):
    monkeypatch.setattr(rag_service,'engine',MagicMock())
    sql=MagicMock()
    sql.return_value.mappings.return_value.first.return_value=None
    monkeypatch.setattr(rag_service,'sql',sql)
    with pytest.raises(HTTPException) as error:
        rag_service.search(None)
    assert error.value.status_code==503


def test_busy_password_slots(monkeypatch):
    slot=MagicMock()
    slot.acquire.return_value=False
    monkeypatch.setattr(auth,'HASH_SLOTS',slot)
    with pytest.raises(HTTPException) as error:
        auth.derive('synthetic',bytes(16))
    assert error.value.status_code==429
    slot.acquire.assert_called_once_with(blocking=False)

