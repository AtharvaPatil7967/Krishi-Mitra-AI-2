"""Reviewed deterministic exposure indicators. Independent of image inference/LLMs."""
from datetime import datetime, timezone, timedelta
from uuid import NAMESPACE_URL, uuid5
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import select
from app.schemas.contracts import Citation, RiskResponse, RiskSignal, WeatherResponse
from app.services.preprocessing import canonical
from app.services.weather import fetch_weather, freshness, refreshed
from app.services.weather_calculations import summary, exposure
from app.repositories.database import engine
from app.repositories.tables import weather

VERIFIED = '2026-11-18T00:00:00Z'
CLIMATE = 'https://nhb.gov.in/bulletin_files/vegetable/tomato/tom012.pdf'
IRRIGATION = 'https://nhb.gov.in/pdf/vegetable/tomato/tom006.pdf'


def citation(url, title):
    return Citation(source_id=uuid5(NAMESPACE_URL,url), title=title, url=url,
                    published_on=None, verified_at=VERIFIED)


RULES = (
    dict(id='tomato-heat-exposure', version='1.0.0', title='Tomato fruit-set heat exposure',
         threshold=32., above=True, stages=('flowering','fruiting'),
         concern='Temperatures above 32 C can impair tomato fruit set and development.',
         guidance=['Check soil moisture and avoid water stress during flowering and fruit development; adjust irrigation to soil and rainfall, avoiding heavy watering after drought.'],
         citations=[citation(CLIMATE,'NHB: Tomato - Soil & Climate'), citation(IRRIGATION,'NHB: Tomato - Irrigation')]),
    dict(id='tomato-cold-exposure', version='1.0.0', title='Tomato low-temperature exposure',
         threshold=10., above=False, stages=None,
         concern='Temperatures below 10 C can slow physiological activity in tomato tissues.',
         guidance=['Review planting and site suitability with a local extension adviser; NHB describes tomato as a warm-season crop.'],
         citations=[citation(CLIMATE,'NHB: Tomato - Soil & Climate')]),
)


def capabilities():
    return {'version':'1.0.0', 'crops':[
        {'id':canonical(name), 'name':name, 'supported':name=='Tomato',
         'reason':'Two reviewed temperature exposure rules.' if name=='Tomato' else 'No reviewed, tested weather rule activated; forecast remains available.'}
        for name in ('Tomato','Onion','Potato','Cabbage','Brinjal')],
        'rules':[{'id':r['id'],'version':r['version'],'title':r['title'],
                  'threshold_c':r['threshold'],'comparison':'>' if r['above'] else '<',
                  'stages':r['stages'],'citations':[c.model_dump(mode='json') for c in r['citations']]} for r in RULES],
        'limitations':['Exposure indicators, not disease diagnoses or crop-loss probabilities.',
                        'Moderate means a documented threshold was crossed; low means no crossing in complete data. High is not assigned.']}


def evaluate(request, snapshot, now):
    """Pure evaluation given a validated snapshot and explicit clock."""
    if now.tzinfo is None:raise ValueError('Timezone-aware clock required')
    now = now.astimezone(timezone.utc)
    start = now.replace(minute=0,second=0,microsecond=0)
    if start < now:start += timedelta(hours=1)
    end = now.replace(hour=0,minute=0,second=0,microsecond=0)+timedelta(days=request.days)
    state = freshness(snapshot,now)
    supported = request.crop_id == canonical('Tomato')
    signals = []
    try:
        measurements = summary(snapshot.points,start,end)
        invalid = not measurements['complete']
    except ValueError:
        measurements = {'samples':len(snapshot.points),'expected_samples':int((end-start).total_seconds()/3600),'complete':False}
        invalid = True
    for rule in RULES if supported else ():
        applicable = rule['stages'] is None or request.growth_stage in rule['stages']
        evidence = bool(rule['citations'])
        reason = None
        if not evidence:reason='Agricultural evidence is unavailable; rule disabled.'
        elif state != 'fresh':reason='Weather is stale, historical, or freshness is unknown; no current alert.'
        elif end <= start:reason='No future hourly samples remain in the requested provider period.'
        elif invalid:reason='Incomplete, duplicate or missing hourly weather measurements.'
        elif not applicable:reason='Heat rule requires a known flowering or fruiting stage.'
        counts = exposure(snapshot.points,start,end,'temperature_c',rule['threshold'],rule['above']) if not reason else None
        if counts is None and not reason:reason='Required temperature variable unavailable.'
        triggered = bool(counts and counts['crossing_samples'])
        status = 'insufficient_data' if reason else 'triggered' if triggered else 'not_triggered'
        trigger = f"Hourly temperature {'>' if rule['above'] else '<'} {rule['threshold']:g} C in [{start.isoformat()}, {end.isoformat()})."
        explanation = reason or f"{counts['crossing_samples']} hourly samples cross the threshold. {rule['concern']}"
        signals.append(RiskSignal(rule_id=rule['id'],rule_version=rule['version'],title=rule['title'],
            level='unknown' if reason else 'moderate' if triggered else 'low',state=status,
            required_variables=['temperature_c'],evaluation_start=start,evaluation_end=end,
            measurements={**{k:v for k,v in measurements.items() if k!='complete'},**(counts or {}),'threshold_c':rule['threshold']},
            trigger=trigger,explanation=explanation,
            limitation='A sampled 2 m model temperature exposure proxy, not continuous duration, canopy temperature, frost diagnosis or a validated loss probability. Cultivar, soil, water and local conditions matter. Low does not mean safe.',
            guidance=rule['guidance'] if triggered and not reason else [],citations=rule['citations']))
    status = 'unsupported_crop' if not supported else 'insufficient_data' if any(s.state=='insufficient_data' for s in signals) else 'evaluated'
    result_weather = snapshot.model_copy(deep=True)
    for source in result_weather.sources:source.freshness=state
    return RiskResponse(status=status,crop_id=request.crop_id,growth_stage=request.growth_stage,
        location_name=request.location_name,weather=result_weather,evaluated_at=now,freshness=state,signals=signals,
        explanation='No evidence-backed rules activated for this crop; weather forecast only.' if not supported else 'Only the listed temperature rules were evaluated; other hazards remain unassessed.',
        sources=result_weather.sources,warnings=[*snapshot.warnings,'Forecast model data, not local station observations. No disease model or LLM is used.',
        'Period ends at UTC midnight after the requested number of provider calendar days. Past hours excluded. Display timezone Asia/Kolkata.',
        'Rainfall values are total precipitation for the preceding hour; no disease, humidity, wind or rainfall risk threshold is activated.'])


def analyze(request):
    if request.location:
        snapshot = fetch_weather(request.location.latitude,request.location.longitude,request.days)
    else:
        with engine().connect() as connection:
            payload = connection.scalar(select(weather.c.payload).where(weather.c.id==request.snapshot_id))
        if payload is None:raise HTTPException(404,'Weather snapshot not found.')
        try:snapshot = WeatherResponse.model_validate(payload)
        except ValidationError:raise HTTPException(503,'Stored weather snapshot is invalid.') from None
    return evaluate(request,snapshot,datetime.now(timezone.utc))
