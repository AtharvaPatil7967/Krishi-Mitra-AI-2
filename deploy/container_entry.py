"""Refuse an unpinned release or an unidentified disposable cluster."""
import hashlib
import os
from pathlib import Path
import re
import runpy
from staging_target import inspect as inspect_target

def main():
    package=Path('/package')
    pin=os.environ['KM_RELEASE_SHA256']
    if not re.fullmatch('[a-f0-9]{64}',pin) or hashlib.sha256((package/'release.json').read_bytes()).hexdigest()!=pin:
        raise RuntimeError('Release pin mismatch')
    from sqlalchemy.engine import make_url
    dsn=Path('/run/secrets/runtime').read_text().strip()
    url=make_url(dsn)
    inspect_target(url, os.environ['KM_CLUSTER_ID'])
    os.environ.update(KM_DATABASE_URL=dsn,KM_FARM_DATABASE_URL=dsn,KM_FARM_SECURE_COOKIE='true',
        KM_CORS_ORIGINS='["https://127.0.0.1:18443"]',KM_RUN_MODE='evaluation')
    runpy.run_path(str(package/'serve.py'),run_name='__main__')

if __name__=='__main__':
    try:
        main()
    except Exception as exc:
        raise SystemExit('Container startup refused: '+type(exc).__name__) from None

