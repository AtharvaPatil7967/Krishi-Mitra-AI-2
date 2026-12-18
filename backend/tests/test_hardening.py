"""Local contract and resource-control checks with inert requests."""
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.boundary import Admission, JSON_LIMIT
from app.core.config import Settings
from app.integrations.http import SourceError, get_json
from app.main import create_app


@pytest.mark.parametrize('settings', [
    {'trusted_hosts': ['*']}, {'cors_origins': ['*']},
    {'cors_origins': ['http://farm.example']}, {'cors_origins': ['https://farm.example/settings']},
])
def test_reject_unbounded_configuration(settings):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **settings)


def test_single_worker_environment(monkeypatch):
    monkeypatch.setenv('WEB_CONCURRENCY', '2')
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_closed_docs_host_and_cache_policy():
    client = TestClient(create_app(Settings(_env_file=None, docs_enabled=False)))
    for path in ('/docs', '/redoc', '/openapi.json'):
        assert client.get(path).status_code == 404
    assert client.get('/health', headers={'host': 'unconfigured.example'}).status_code == 400
    response = client.get('/api/v1/evaluation/summary')
    assert response.status_code == 501
    assert response.headers['Cache-Control'] == 'no-store'
    assert response.headers['X-Content-Type-Options'] == 'nosniff'
    assert UUID(response.headers['X-Request-ID'])


def test_body_media_and_redacted_errors():
    app = create_app()
    client = TestClient(app)
    path = '/api/v1/assistant/chat'
    assert client.post(path, content='sample', headers={'Content-Type': 'text/plain'}).status_code == 415
    # Iterator exercises the streaming limit without a declared length.
    large = client.post(path, content=iter([b' ' * (JSON_LIMIT + 1)]), headers={'Content-Type': 'application/json'})
    assert large.status_code == 413
    rejected = client.post(path, json={'message': 'example', 'private_test_label': 'example'})
    assert rejected.status_code == 422 and 'private_test_label' not in rejected.text

    @app.get('/test-failure')
    def failure():
        raise RuntimeError('private_test_marker')

    response = client.get('/test-failure')
    assert response.status_code == 500 and 'private_test_marker' not in response.text
    assert response.json()['request_id'] == response.headers['X-Request-ID']
    assert app.state.request_totals['errors'] == 4


def test_bounded_admission_and_release():
    gate = Admission(concurrency=1, requests_per_minute=2)
    assert gate.enter()
    assert not gate.enter()
    gate.slots.release()
    assert gate.enter()
    gate.slots.release()
    assert not gate.enter()


def test_provider_destination_policy():
    with pytest.raises(SourceError, match='UNAPPROVED_SOURCE'):
        get_json('https://unconfigured.example', {})


def test_backpressure_envelope_and_preflight():
    app = create_app()
    app.state.admission.maximum = 1
    client = TestClient(app)
    headers = {'Origin': 'http://localhost:5173', 'Access-Control-Request-Method': 'POST'}
    preflight = client.options('/api/v1/assistant/chat', headers=headers)
    assert preflight.status_code == 200 and preflight.headers['X-Request-ID']
    rejected = client.get('/api/v1/weather/rules', headers={'Origin': headers['Origin']})
    assert rejected.status_code == 429
    assert rejected.headers['Access-Control-Allow-Origin'] == headers['Origin']
    assert rejected.headers['Retry-After']
    assert rejected.json()['request_id'] == rejected.headers['X-Request-ID']
    assert app.state.request_totals['rejected_capacity'] == 1
