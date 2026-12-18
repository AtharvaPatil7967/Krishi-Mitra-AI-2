"""Expose only dated, labeled weather and conservative environmental review."""
from datetime import UTC, datetime
from decimal import Decimal
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select

from app.core.config import Settings
from app.environment.contracts import Condition, RiskView, WeatherView
from app.repositories.database import engine
from app.repositories.tables import weather as snapshots
from app.schemas.contracts import Location, Provenance, RiskRequest, WeatherResponse
from app.services import risk_service, weather
from app.services.preprocessing import canonical

PIN="04ef52ad2ddd37fb1bdb6d6243e738c80c153873aa6980184cdfdca331d13511"
REPLAY_ON=datetime.fromisoformat("2026-11-19T17:49:39.989206+00:00")
PUNE_COORDINATES={(18.51957,73.85535),(18.52,73.85)}
UNITS={"temperature":"°C","humidity":"%","precipitation":"mm","wind":"km/h","reference_et":"mm"}
REPLAY_ID=uuid5(NAMESPACE_URL,"phase-h-archived-open-meteo:"+PIN)


def pinned():
    path=Path(__file__).resolve().parents[3]/"data/raw/weather"/(PIN+".json")
    try:
        raw=path.read_bytes()
        if sha256(raw).hexdigest()!=PIN:
            return None
        data=json.loads(raw)
        points=weather.parse(data)
    except (OSError,ValueError,weather.SourceError):
        return None
    return WeatherResponse(snapshot_id=REPLAY_ID,location=Location(latitude=18.51957,longitude=73.85535),
        provider_location=Location(latitude=data["latitude"],longitude=data["longitude"]),issued_at=REPLAY_ON,
        data_kind="forecast",points=points,sources=[
            Provenance(source_id=uuid5(NAMESPACE_URL,weather.FORECAST),source_url=weather.FORECAST,
                       license="CC BY 4.0",collected_at=REPLAY_ON,observed_on=None,freshness="stale",
                       freshness_policy="Pinned historical forecast response; original timestamps preserved")
        ],warnings=["Offline replay of a dated Pune model response. No current weather, farm sensor measurements or crop alerts."])


def read(snapshot_id=None,replay=False,*,now=None):
    clock=now or datetime.now(UTC)
    snapshot=None
    if replay or snapshot_id==REPLAY_ID:
        replay=True
        snapshot=pinned()
    elif snapshot_id:
        with engine().connect() as db:
            value=db.scalar(select(snapshots.c.payload).where(snapshots.c.id==snapshot_id))
        if value:
            try:
                candidate=WeatherResponse.model_validate(value)
            except ValueError:
                candidate=None
            if candidate and (candidate.location.latitude,candidate.location.longitude) in PUNE_COORDINATES:
                snapshot=candidate
    if not snapshot:
        disabled=not snapshot_id and not replay and Settings().weather_provider=="disabled"
        return WeatherView(availability="provider_disabled" if disabled else "missing",data_type=None,provider=None,units=UNITS,
            note="Live weather requests are disabled. Choose the archived Pune replay or enter your own observation." if disabled
                 else "No eligible weather snapshot is available. Live weather was not requested.")
    numbers=(v for point in snapshot.points for v in (
        point.temperature_c,point.humidity_percent,point.rainfall_mm,point.wind_kmh))
    dates=[point.valid_at for point in snapshot.points]
    if (not dates or len(dates)>768 or any(value.tzinfo is None for value in [snapshot.issued_at,*dates,*(s.collected_at for s in snapshot.sources)])
            or any(not isfinite(v) for v in numbers)
            or any(a>=b for a,b in zip(dates,dates[1:]))):
        return WeatherView(availability="missing",data_type=None,provider=None,units=UNITS,
            note="The snapshot failed the time or measurement validation.")
    replay=replay or any("Offline verification replay" in message for message in snapshot.warnings)
    historical=snapshot.data_kind=="historical_reanalysis"
    is_current=not replay and not historical and snapshot.data_kind=="forecast" and weather.freshness(snapshot,clock)=="fresh" and dates[-1]>clock
    kind="offline_replay" if replay else "historical_reanalysis" if historical else "forecast_model"
    for source in snapshot.sources:
        source.freshness="fresh" if is_current else "stale"
    return WeatherView(availability="available" if is_current or replay or historical else "stale",
        data_type=kind,provider=snapshot.provider,location_reference="Pune archive reference" if replay else "Public Pune reference grid",
        resolution=None,model_issued_at=snapshot.model_issued_at,
        retrieved_at=snapshot.issued_at,first_target_at=dates[0],last_target_at=dates[-1],units=UNITS,snapshot=snapshot,
        note="Historical model replay with original source dates. This is not current weather." if replay else
             "Historical reanalysis is a reconstructed model estimate." if historical else
             "Values come from a weather model at the requested location. Retrieval time is separate from model issue time." if is_current else
             "The recorded model forecast is stale, expired, or lacks verified freshness.")


def review(crop,stage,view,reported,*,clock=None):
    now=clock or datetime.now(UTC)
    if reported and reported.observed_at.astimezone(UTC)>now:
        from fastapi import HTTPException
        raise HTTPException(422,"The reported observation cannot be in the future.")
    point=view.snapshot.points[0] if view and view.snapshot else None
    mapping=(("temperature_c","Temperature","°C"),("humidity_percent","Relative humidity","%"),
             ("rainfall_mm","Precipitation","mm"),("wind_kmh","Wind","km/h"))
    values=[Condition(factor=label,value=Decimal(str(value)),unit=unit,status="observation_needed")
        for key,label,unit in mapping if (value:=getattr(reported or point,key,None)) is not None]
    signals=[]
    if view and view.data_type=="forecast_model" and view.availability=="available" and reported is None:
        request=RiskRequest(snapshot_id=view.snapshot.snapshot_id,crop_id=canonical(crop),growth_stage=stage,days=1)
        result=risk_service.evaluate(request,view.snapshot,now)
        signals=[signal for signal in result.signals if signal.state=="triggered"]
        for signal in signals:
            signal.guidance=["Review the documented temperature exposure and verify field conditions locally."]
    return RiskView(status="reviewed_condition" if signals else "information_only" if values else "weather_unavailable",crop=crop,
        conditions=values,reviewed=signals,source="farmer_reported" if reported else view.data_type if view else None,
        geography=view.location_reference if view and not reported else None,reported=reported,
        note="These conditions and model exposure checks do not establish plot moisture, crop damage or disease.",
        review_steps=["Verify conditions at the plot and record any visible change.",
                      "Seek locally applicable evidence before selecting an irrigation or crop-health action."])
