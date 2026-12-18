"""Single-process private rehearsal entry point, copied into the serving package."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys

ROOT=Path(__file__).resolve().parent
def verify_manifest(root):
    manifest = json.loads((root / 'release.json').read_bytes())
    if manifest.get('format') != 1 or not isinstance(manifest.get('files'), dict):
        raise ValueError('Unsupported release manifest format')
    files = manifest['files']
    required = {'serve.py', 'backend/app/main.py', 'web/index.html',
                'models/forecasting/active.json', 'models/vision/active.json'}
    if not required <= files.keys():
        raise ValueError('Incomplete release inventory')
    inventory = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    if inventory != manifest.get('source_state_sha256'):
        raise ValueError('Release inventory digest mismatch')
    for name, digest in files.items():
        relative = PurePosixPath(name)
        if (name != relative.as_posix() or relative.is_absolute()
                or '..' in relative.parts or '\\' in name or ':' in name
                or not isinstance(digest, str) or not re.fullmatch('[a-f0-9]{64}', digest)):
            raise ValueError('Invalid release inventory entry')
        path = root / name
        resolved = path.resolve()
        if resolved != path.absolute() or not resolved.is_relative_to(root):
            raise ValueError('Release inventory link rejected')
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('Package integrity failure')
    web=root/'web'
    for asset in web.rglob('*'):
        if asset.is_symlink() or (asset.is_file() and asset.relative_to(root).as_posix() not in files):
            raise ValueError('Unlisted public asset')
    for folder in ('backend','models'):
        for entry in (root/folder).rglob('*'):
            if entry.is_symlink() or (entry.is_file() and entry.suffix!='.pyc' and entry.relative_to(root).as_posix() not in files):
                raise ValueError('Unlisted runtime file')
    for model in ('forecasting', 'vision'):
        pointer = json.loads((root/'models'/model/'active.json').read_bytes())
        if pointer.get('run') != manifest['model_versions'].get(model):
            raise ValueError('Release model version mismatch')
    return manifest


def ready():
    manifest = verify_manifest(ROOT)
    sys.path.insert(0,str(ROOT/'backend'))
    from app.core.loopback import install
    install()
    from sqlalchemy import text
    from app.repositories.database import engine
    from app.forecasting.service import registry
    from app.forecasting.features import NAMES
    from app.vision.service import artifact_files
    from app.knowledge.repository import approved
    from app.schemas.knowledge import EvidenceQuery
    from app.services.rag_service import search
    from app.agents.provider import Config
    from app.core.config import Settings
    cfg=Settings()
    from sqlalchemy.engine import make_url
    url=make_url(cfg.database_url)
    if (os.getenv("KM_RUN_MODE","evaluation")!="evaluation" or cfg.log_level=="DEBUG"
            or os.getenv("KM_DEBUG","").lower() in ("1","true") or Config().llm_allow_network
            or (url.host,url.port,url.username)!=("127.0.0.1",55439,"km_runtime") or not url.password
            or len(url.password)<32 or len(set(url.password))<8 or url.query
            or not re.fullmatch("km_rehearsal|km_recovered_[a-f0-9]{12}",url.database or "")
            or manifest['migration']!='0008'):
        raise RuntimeError('Invalid isolated runtime')
    if (cfg.weather_provider!="disabled" or cfg.farm_database_url!=cfg.database_url or cfg.data_gov_api_key
            or cfg.docs_enabled or cfg.trusted_hosts!=['127.0.0.1'] or cfg.cors_origins!=['https://127.0.0.1:18443' if cfg.farm_secure_cookie else 'http://127.0.0.1:18130']
            or Config().llm_provider!='disabled' or Config().llm_daily_requests!=0 or os.environ['WEB_CONCURRENCY']!='1'):
        raise RuntimeError('Unsafe rehearsal configuration')
    with engine().connect() as db:
        role=db.execute(text('select current_user,rolsuper,rolcreatedb,rolcreaterole from pg_roles where rolname=current_user')).one()
        if (db.scalar(text('select current_database()'))!=url.database or
                db.scalar(text("select rolbypassrls from pg_roles where rolname=current_user")) or
                db.scalar(text("select has_table_privilege(current_user,'farm_state.accounts','SELECT')"))):
            raise RuntimeError('Unsafe role')
        if role!=('km_runtime',False,False,False) or db.scalar(text('select version_num from alembic_version'))!=manifest['migration']:
            raise RuntimeError('Unexpected database identity or revision')
        if db.scalar(text('select version from knowledge_index where slot=1')) != manifest['index_version']:
            raise RuntimeError('Knowledge index release mismatch')
    if list(registry()[1]['features'])!=list(NAMES) or not artifact_files() or not list(approved()):
        raise RuntimeError('Serving assets unavailable')
    if not search(EvidenceQuery(q='potato irrigation'))['passages']:
        raise RuntimeError('Evidence read-back failed')

if __name__=='__main__':
    try:
        ready()
    except Exception as error:
        print(f'preflight_failed category={type(error).__name__}',file=sys.stderr)
        sys.exit(1)
    from app.main import app
    from fastapi.staticfiles import StaticFiles
    import uvicorn
    app.mount('/',StaticFiles(directory=ROOT/'web',html=True))
    uvicorn.run(app,host='127.0.0.1',port=18130,workers=1,proxy_headers=False,access_log=False)
