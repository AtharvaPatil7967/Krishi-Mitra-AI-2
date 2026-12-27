"""No provider calls. Verify the staging refusal paths with synthetic responses."""
import secrets
import sys
from pathlib import Path

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deploy"))
from dep2_schema import target
from dep2_storage import BUCKET, probe


def test_tls(tmp_path):
    ca = tmp_path / "ca.crt"
    ca.touch()
    ref = "a" * 20
    raw = ("postgresql+psycopg://km_migration:" + secrets.token_hex(10)
           + f"@db.{ref}.supabase.co:5432/postgres?sslmode=verify-full&sslrootcert={ca.as_posix()}")
    assert target(raw, ref).username == "km_migration"
    for candidate in [raw.replace(ref, "b"*20), raw.replace("verify-full", "require"),
                      raw.replace("km_migration", "postgres"), raw + "&host=other",
                      raw.replace("5432", "6543")]:
        with pytest.raises(ValueError):
            target(candidate, ref)
    ca.unlink()
    with pytest.raises(ValueError):
        target(raw, ref)


@pytest.mark.parametrize("case", ["create", "private", "public", "wrong", "bad-read", "anon", "error"])
def test_private_probe(case):
    admin, anon = secrets.token_hex(16), secrets.token_hex(16)
    objects = {}
    state = {"exists": case != "create"}

    def handle(request):
        path = request.url.path
        operator = request.headers.get("apikey") == admin
        if path == "/storage/v1/bucket":
            assert operator and request.method == "POST" and b'"public":false' in request.content
            state["exists"] = True
            return httpx.Response(200)
        if path == "/storage/v1/bucket/" + BUCKET:
            assert operator and request.method == "GET"
            if not state["exists"]:
                return httpx.Response(404, json={"message": "Bucket not found"})
            return httpx.Response(200, json={"public": case == "public", "id": "other" if case == "wrong" else BUCKET})
        assert path.startswith("/storage/v1/object/" + BUCKET + "/checks/")
        if request.method == "POST":
            assert operator and request.headers["x-upsert"] == "false" and path not in objects
            objects[path] = request.content
            return httpx.Response(200)
        if operator:
            return httpx.Response(200, content=b"x" if case == "bad-read" else objects[path])
        if case == "anon" and request.headers.get("apikey") == anon:
            return httpx.Response(200, content=objects[path])
        return httpx.Response(500 if case == "error" else 403)

    with httpx.Client(base_url="https://example.invalid/storage/v1/", transport=httpx.MockTransport(handle)) as client:
        if case in ("create", "private"):
            assert len(probe(client, admin, anon, case == "create")) == 64
            assert len(objects) == 1
        else:
            with pytest.raises(ValueError):
                probe(client, admin, anon)
            if case in ("public", "wrong"):
                assert not objects
