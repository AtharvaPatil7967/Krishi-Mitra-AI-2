from datetime import datetime,timezone
from fastapi import HTTPException
from sqlalchemy import select
from app.repositories.database import engine
from app.repositories import tables as t
from app.schemas.contracts import *

def provenance(row):
    return Provenance(source_id=row['source_id'],source_url=row['url'],license=row['license'],collected_at=row['collected_at'],observed_on=row.get('observed_on'),freshness='stale' if 'huggingface.co/datasets/' in row['url'] else 'unknown',freshness_policy='Historical archive; not a live/current price' if 'huggingface.co/datasets/' in row['url'] else 'Observation date shown; provider cadence and live freshness not verified')

def discovery(kind,query):
    table={'commodities':t.commodities,'markets':t.locations,'varieties':t.varieties}[kind]
    statement=select(table)
    if kind=='markets':statement=statement.where(table.c.kind=='market')
    if query.q:statement=statement.where(table.c.name.ilike('%'+query.q+'%'))
    with engine().connect() as c:
        if query.state_id:
            district_ids=select(t.locations.c.id).where(t.locations.c.parent_id==query.state_id)
            market_ids=select(t.locations.c.id).where(t.locations.c.parent_id.in_(district_ids))
            if kind=='markets':statement=statement.where(table.c.id.in_(market_ids))
            else:
                idcol=t.prices.c.commodity_id if kind=='commodities' else t.prices.c.variety_id
                statement=statement.where(table.c.id.in_(select(idcol).where(t.prices.c.market_id.in_(market_ids))))
        rows=c.execute(statement.order_by(table.c.id).offset(query.offset).limit(query.limit+1)).mappings().all()
        if not c.scalar(select(t.acquisitions.c.id).join(t.prices,t.prices.c.acquisition_id==t.acquisitions.c.id).limit(1)):raise HTTPException(503,'No verified mandi observations have been acquired.')
        source_rows=c.execute(select(t.sources,t.acquisitions.c.source_id,t.acquisitions.c.collected_at).join(t.acquisitions,t.sources.c.id==t.acquisitions.c.source_id).join(t.prices,t.prices.c.acquisition_id==t.acquisitions.c.id).distinct()).mappings().all()
    return DiscoveryResponse(items=[Entity(id=r['id'],name=r['name'],parent_id=r.get('parent_id',r.get('commodity_id'))) for r in rows[:query.limit]],next_offset=query.offset+query.limit if len(rows)>query.limit else None,sources=[provenance(r) for r in source_rows],warnings=['Available metadata only; no nationwide coverage claim.'])

def prices(query):
    statement=select(t.prices,t.sources.c.url,t.sources.c.license,t.acquisitions.c.source_id,t.acquisitions.c.collected_at).join(t.acquisitions,t.prices.c.acquisition_id==t.acquisitions.c.id).join(t.sources,t.sources.c.id==t.acquisitions.c.source_id).where(t.prices.c.commodity_id==query.commodity_id,t.prices.c.market_id==query.market_id,t.prices.c.observed_on.between(query.start_date,query.end_date))
    if query.variety_id:statement=statement.where(t.prices.c.variety_id==query.variety_id)
    if query.grade:statement=statement.where(t.prices.c.grade==query.grade)
    with engine().connect() as c:
        if not c.scalar(select(t.prices.c.id).limit(1)):raise HTTPException(503,'No verified mandi observations have been acquired.')
        if not c.scalar(select(t.commodities.c.id).where(t.commodities.c.id==query.commodity_id)) or not c.scalar(select(t.locations.c.id).where(t.locations.c.id==query.market_id)):raise HTTPException(404,'Unknown commodity or market identifier.')
        rows=c.execute(statement.order_by(t.prices.c.observed_on.desc(),t.prices.c.id).offset(query.offset).limit(query.limit+1)).mappings().all()
    items=[price_observation(r) for r in rows[:query.limit]]
    return PriceResponse(items=items,next_offset=query.offset+query.limit if len(rows)>query.limit else None,sources=[x.provenance for x in items],warnings=['Newest available observations first; not necessarily current/live.'])

def price_observation(r):
    return PriceObservation(observation_id=r['id'],commodity_id=r['commodity_id'],market_id=r['market_id'],variety_id=r['variety_id'],observed_on=r['observed_on'],minimum=r['minimum'],modal=r['modal'],maximum=r['maximum'],grade=r['grade'],provenance=provenance(r))


def observation_by_id(observation_id):
    statement = (
        select(t.prices, t.sources.c.url, t.sources.c.license,
               t.acquisitions.c.source_id, t.acquisitions.c.collected_at)
        .join(t.acquisitions, t.prices.c.acquisition_id == t.acquisitions.c.id)
        .join(t.sources, t.sources.c.id == t.acquisitions.c.source_id)
        .where(t.prices.c.id == observation_id)
    )
    with engine().connect() as connection:
        row = connection.execute(statement).mappings().one_or_none()
    return price_observation(row) if row is not None else None
