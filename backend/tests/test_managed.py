"""Managed hosting keeps local defaults and a narrow authenticated boundary."""
import secrets

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import Settings
from app.main import create_app


def managed(**changes):
    url = ("postgresql+psycopg://km_runtime:" + secrets.token_hex(12)
           + "@db.example.supabase.co:5432/postgres?sslmode=verify-full&sslrootcert=/etc/secrets/db.crt")
    options = dict(managed_cloud=True, docs_enabled=False, vision_prewarm=False,
                   farm_secure_cookie=True, trusted_hosts=["api.example.org"],
                   cors_origins=["https://app.example.org"], database_url=url, farm_database_url=url)
    return Settings(_env_file=None, **{**options, **changes})


@pytest.mark.parametrize("changes", [
    {"docs_enabled": True}, {"farm_secure_cookie": False}, {"trusted_hosts": ["localhost"]},
    {"cors_origins": ["http://localhost"]}, {"database_url": None}, {"farm_database_url": None},
])
def test_managed_rejects_local_defaults(changes):
    with pytest.raises(ValidationError):
        managed(**changes)


@pytest.mark.parametrize("old,new", [
    ("verify-full", "require"), ("km_runtime", "postgres"), ("5432", "6543"),
    (".supabase.co", ".supabase.co.invalid"), ("db.crt", "db.crt&host=localhost")
])
def test_managed_database_boundary(old, new):
    url = managed().database_url.replace(old, new)
    with pytest.raises(ValidationError):
        managed(database_url=url, farm_database_url=url)


def test_managed_web_boundary():
    client = TestClient(create_app(managed()), base_url="https://api.example.org")
    assert client.get("/health").status_code == 200
    assert client.get("/docs").status_code == 404
    assert client.get("/health", headers={"Host": "evil.invalid"}).status_code == 400
    path = "/api/v1/farm/auth/login"
    origin = "https://app.example.org"
    response = client.options(path, headers={"Origin": origin, "Access-Control-Request-Method": "POST",
                                             "Access-Control-Request-Headers": "X-KM-Farm,Content-Type"})
    assert response.headers["access-control-allow-origin"] == origin
    assert response.headers["access-control-allow-credentials"] == "true"
    denied = client.post("/api/v1/farm/auth/register", headers={"Origin": origin, "X-KM-Farm": "1"},
                         json={"username": "synthetic", "display_name": "Example", "password": secrets.token_hex(16)})
    assert denied.status_code == 403
    for headers in ({"Origin": origin}, {"Origin": "https://evil.invalid", "X-KM-Farm": "1"}):
        assert client.post(path, json={}, headers=headers).status_code == 403
