from datetime import datetime,timezone,date
from uuid import uuid5
import time
from math import isfinite
from threading import Lock
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import select
from app.integrations.http import get_json,SourceError
from app.schemas.contracts import WeatherResponse,WeatherPoint,Location,Provenance
from app.repositories.ingestion import save_acquisition
from app.repositories.database import engine
from app.repositories import tables as t
from app.core.config import Settings

FORECAST='https://api.open-meteo.com/v1/forecast'
ARCHIVE='https://archive-api.open-meteo.com/v1/archive'
VARIABLES='temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m'
CACHE={}
CACHE_LOCK=Lock()

def freshness(result, now=None):
    """Never trust a persisted/cache label as a clock. Retrieval is not model issue time."""
    now=now or datetime.now(timezone.utc)
    if not result.sources or result.data_kind!='forecast':return 'unknown'
    ages=[(now-s.collected_at).total_seconds() for s in result.sources]
    if any(age<0 for age in ages):return 'unknown'
    return 'fresh' if max(ages)<900 and all(s.freshness=='fresh' for s in result.sources) else 'stale'

def refreshed(result):
    result=result.model_copy(deep=True)
    state=freshness(result)
    for source in result.sources:source.freshness=state
    return result

def parse(payload):
    try:
        units=payload['hourly_units'];hour=payload['hourly'];times=hour['time']
        expected={'temperature_2m':chr(176)+'C','relative_humidity_2m':'%','precipitation':'mm','wind_speed_10m':'km/h'}
        if any(units.get(k)!=v for k,v in expected.items()) or payload.get('utc_offset_seconds')!=0:raise ValueError()
        if not times or any(len(hour[k])!=len(times) for k in expected):raise ValueError()
        points=[WeatherPoint(valid_at=stamp+'Z',temperature_c=hour['temperature_2m'][i],humidity_percent=hour['relative_humidity_2m'][i],rainfall_mm=hour['precipitation'][i],wind_kmh=hour['wind_speed_10m'][i]) for i,stamp in enumerate(times)]
        # Unique, ordered UTC hours; gaps remain visible to rule coverage checks.
        if any(not isfinite(value) for point in points for value in (point.temperature_c,point.humidity_percent,point.rainfall_mm,point.wind_kmh)):raise ValueError()
        if any(p.valid_at.minute or p.valid_at.second or p.valid_at.microsecond for p in points):raise ValueError()
        if any(b.valid_at<=a.valid_at for a,b in zip(points,points[1:])):raise ValueError()
        return points
    except (KeyError,TypeError,ValueError,ValidationError):raise SourceError('INVALID_WEATHER_RESPONSE') from None

def provider_payload(url, params, client=None):
    if client is None and Settings().weather_provider != "live":
        raise SourceError("WEATHER_PROVIDER_DISABLED")
    return get_json(url, params, client)


def fetch_weather(latitude,longitude,days=7,start=None,end=None,client=None,persist=True):
    latitude=float(latitude);longitude=float(longitude)
    Location(latitude=latitude,longitude=longitude)
    if not 1<=days<=7:raise ValueError('Forecast days must be 1..7')
    key=(latitude,longitude,days,start,end)
    ttl=max(0,min(900,Settings().weather_cache_seconds))
    with CACHE_LOCK:
        entry = CACHE.get(key) if persist else None
    if entry and time.monotonic()-entry[0]<ttl:
        cached=refreshed(entry[1])
        if start or freshness(cached)=='fresh':return cached
    url=ARCHIVE if start else FORECAST
    params={'latitude':latitude,'longitude':longitude,'hourly':VARIABLES,'timezone':'UTC','wind_speed_unit':'kmh'}
    if start:
        if not end or date.fromisoformat(end)<date.fromisoformat(start) or (date.fromisoformat(end)-date.fromisoformat(start)).days>31:raise ValueError('Archive range must be ordered and at most 32 days')
        params.update(start_date=start,end_date=end)
    else:params['forecast_days']=days
    if persist:engine()  # Fail fast when persistence is unconfigured.
    payload=provider_payload(url,params,client);points=parse(payload)
    if not persist:return payload,points
    coverage=(points[0].valid_at.date().isoformat(),points[-1].valid_at.date().isoformat())
    sid,aid,collected=save_acquisition('Open-Meteo',url,'CC-BY-4.0; Open-Meteo attribution; free API non-commercial',payload,params,'weather',coverage)
    snapshot=uuid5(aid,f'{latitude}:{longitude}')
    result=WeatherResponse(snapshot_id=snapshot,location=Location(latitude=latitude,longitude=longitude),issued_at=collected,points=points,sources=[Provenance(source_id=sid,source_url=url,license='CC-BY-4.0',collected_at=collected,observed_on=None,freshness='unknown' if start else 'fresh',freshness_policy='Fetched within 900 seconds; provider model issue time unavailable')],warnings=['Open-Meteo model/reanalysis data, not a local station observation.','issued_at is retrieval time; provider model initialization time is not supplied.','Requested coordinates may differ from the provider grid cell.'])
    result.data_kind='historical_reanalysis' if start else 'forecast'
    if payload.get('_local_offline_replay') is True:
        result.warnings.append('Offline verification replay fixture. No live weather was retrieved.')
    if payload.get('latitude') is not None and payload.get('longitude') is not None:
        try:result.provider_location=Location(latitude=payload['latitude'],longitude=payload['longitude'])
        except ValidationError:raise SourceError('INVALID_WEATHER_RESPONSE') from None
    from sqlalchemy.dialects.postgresql import insert
    with engine().begin() as c:
        c.execute(insert(t.weather).values(id=snapshot,acquisition_id=aid,latitude=latitude,longitude=longitude,issued_at=collected,collected_at=collected,payload=result.model_dump(mode='json')).on_conflict_do_nothing())
        stored=c.scalar(select(t.weather.c.payload).where(t.weather.c.id==snapshot))
    result=WeatherResponse.model_validate(stored)
    result=refreshed(result)
    with CACHE_LOCK:
        if len(CACHE)>=128 and key not in CACHE:
            CACHE.pop(next(iter(CACHE)))
        CACHE[key]=(time.monotonic(),result)
    return result
