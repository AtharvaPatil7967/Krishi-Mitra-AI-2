import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from app.main import create_app
from app.core.config import Settings

@pytest.fixture
def client():
    with TestClient(create_app(Settings(_env_file=None))) as client:
        yield client

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "application": "Krishi Mitra AI", "version": "0.1.0"}

@pytest.mark.parametrize("origin", ["http://localhost:5173", "http://127.0.0.1:5173"])
def test_allowed_origin(client, origin):
    response = client.get("/health", headers={"Origin": origin})
    assert response.headers["access-control-allow-origin"] == origin

def test_disallowed_origin(client):
    response = client.get("/health", headers={"Origin": "https://untrusted.example"})
    assert "access-control-allow-origin" not in response.headers

def test_unknown_route(client):
    assert client.get("/route-that-does-not-exist").status_code == 404

def test_invalid_settings():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, log_level="INVALID")
