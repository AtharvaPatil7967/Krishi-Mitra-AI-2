"""Exercise the existing weather adapter offline in the disposable rehearsal only."""
from datetime import UTC, datetime, timedelta
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import sys

ROOT=Path(__file__).resolve().parents[1]
PIN="04ef52ad2ddd37fb1bdb6d6243e738c80c153873aa6980184cdfdca331d13511"


def install(backend):
    from sqlalchemy.engine import make_url
    url=make_url(os.environ["KM_DATABASE_URL"])
    if (url.host,url.port,url.database,url.username)!=("127.0.0.1",55439,"km_rehearsal","km_runtime"):
        raise RuntimeError("Recorded weather is confined to the disposable rehearsal.")
    payload=(ROOT/"data/raw/weather"/(PIN+".json")).read_bytes()
    if sha256(payload).hexdigest()!=PIN:
        raise RuntimeError("Recorded weather fixture failed verification.")
    fixture=json.loads(payload)
    sys.path.insert(0,str(backend))
    from app.core.loopback import install as deny_external
    deny_external()
    from app.services import weather
    from app.integrations.http import SourceError

    def replay(url,params,client=None):
        if url!=weather.FORECAST or "forecast_days" not in params:
            raise SourceError("OFFLINE_REHEARSAL")
        count=24*params["forecast_days"]
        if count>len(fixture["hourly"]["time"]):
            raise SourceError("OFFLINE_REHEARSAL")
        # Rebase only the fixture's time axis for reproducible freshness and chart tests.
        # The stored meteorological values are never sent to a real farmer.
        start=datetime.now(UTC).replace(hour=0,minute=0,second=0,microsecond=0)
        hourly={key:values[:count] for key,values in fixture["hourly"].items() if key!="time"}
        hourly["time"]=[(start+timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(count)]
        return {**fixture,"hourly":hourly,"_local_offline_replay":True}

    weather.provider_payload=replay


def main():
    mode,path=sys.argv[1:]
    target=Path(path).resolve()
    if mode=="package":
        install(target/"backend")
        runpy.run_path(str(target/"serve.py"),run_name="__main__")
    elif mode in ("browser","browser-disabled"):
        if mode=="browser":
            install(target)
        else:
            sys.path.insert(0,str(target))
            from app.core.loopback import install as deny_external
            deny_external()
        import uvicorn
        uvicorn.run("app.main:app",host="127.0.0.1",port=8000,proxy_headers=False,access_log=False)
    else:
        raise ValueError("Choose a rehearsal mode.")


if __name__=="__main__":
    main()
