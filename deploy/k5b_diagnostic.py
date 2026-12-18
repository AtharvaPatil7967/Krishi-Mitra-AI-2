"""Run the standard preflight only and return sanitized code coordinates."""
import os,sys,traceback
sys.path[:0]=['/package','/opt']
import serve
try:
    dsn=open('/run/secrets/runtime').read().strip()
    os.environ.update(KM_DATABASE_URL=dsn,KM_FARM_DATABASE_URL=dsn,KM_FARM_SECURE_COOKIE='true',
        KM_CORS_ORIGINS='["https://127.0.0.1:18443"]',KM_RUN_MODE='evaluation')
    serve.ready()
except Exception as exc:
    print(type(exc).__name__,[(os.path.basename(f.filename),f.lineno) for f in traceback.extract_tb(exc.__traceback__)])
    raise SystemExit(1) from None
print('Preflight passed')

