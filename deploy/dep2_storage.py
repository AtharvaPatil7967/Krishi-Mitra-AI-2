"""Local release inventory and private Supabase Storage synthetic probe only."""
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sys

import httpx

ROOT = Path(__file__).resolve().parents[1]
BUCKET = "krishi-mitra-models"
LIMIT = 32 * 1024 * 1024


def inventory():
    rows = {}
    for line in (ROOT / "deploy/managed-models.sha256").read_text("ascii").splitlines():
        digest, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT / "models") or name in rows or path.stat().st_size > LIMIT:
            raise ValueError("Unexpected artifact")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Invalid artifact")
        category = name.split("/")[1]
        if name.endswith(("-data.json", "/registry.json")):
            category = "market-data-review"
        rows[name] = dict(bytes=len(raw), sha256=digest, category=category)
    if len(rows) != 132:
        raise ValueError("Unexpected inventory")
    return rows


def probe(client, admin, anonymous, create=False):
    if not admin or not anonymous or admin == anonymous:
        raise ValueError("Separate operator and anonymous keys required")
    def headers(key):
        return {"apikey": key, "Authorization": "Bearer " + key}

    path = "/bucket/" + BUCKET
    response = client.get(path, headers=headers(admin))
    if create and response.status_code in (400, 404) and response.json().get("message") == "Bucket not found":
        client.post("/bucket", headers=headers(admin), json={
            "id": BUCKET, "name": BUCKET, "public": False, "file_size_limit": LIMIT
        }).raise_for_status()
        response = client.get(path, headers=headers(admin))
    bucket = response.raise_for_status().json()
    if bucket.get("id") != BUCKET or bucket.get("public") is not False:
        raise ValueError("Unverified private bucket")
    # A unique non-sensitive canary remains as evidence. No model file is read.
    obj = "/object/" + BUCKET + "/checks/" + secrets.token_hex(16) + ".bin"
    payload = secrets.token_bytes(64)
    client.post(obj, content=payload, headers={**headers(admin), "x-upsert": "false",
                "Content-Type": "application/octet-stream"}).raise_for_status()
    if client.get(obj, headers=headers(admin)).raise_for_status().content != payload:
        raise ValueError("Readback mismatch")
    for auth in ({}, headers(anonymous)):
        denied = client.get(obj, headers=auth)
        if denied.status_code not in (400, 401, 403, 404) or payload in denied.content:
            raise ValueError("Unexpected anonymous result")
    return hashlib.sha256(payload).hexdigest()


def main():
    if len(sys.argv) == 1:
        print(json.dumps(inventory(), indent=2))
        return
    ref = os.environ["KM_STAGING_REF"]
    if (not re.fullmatch("[a-z0-9]{20}", ref) or len(sys.argv) != 3
            or sys.argv[1] not in ("--probe", "--create-and-probe") or sys.argv[2] != ref):
        raise ValueError("Confirm staging reference")
    with httpx.Client(base_url=f"https://{ref}.supabase.co/storage/v1/",
                      timeout=15, trust_env=False, follow_redirects=False) as client:
        print(probe(client, os.environ["KM_STORAGE_OPERATOR_JWT"], os.environ["KM_STORAGE_ANON_JWT"],
                    sys.argv[1] == "--create-and-probe"))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit("Storage verification refused: " + type(exc).__name__) from None
