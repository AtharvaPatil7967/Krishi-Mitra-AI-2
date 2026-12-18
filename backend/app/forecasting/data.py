from sqlalchemy import select
from app.repositories.database import engine
from app.repositories import tables as t

CANDIDATES=[('tomato','Pune (Pimpri)','local','FAQ'),('onion','Pune (Manjri)','local','FAQ'),('potato','Pune (Manjri)','other','FAQ'),('cabbage','Pune (Pimpri)','other','FAQ'),('brinjal','Pune (Manjri)','other','FAQ')]
def load(candidate):
    crop,market,variety,grade=candidate
    query=select(t.prices,t.acquisitions.c.source_id,t.acquisitions.c.collected_at,t.sources.c.url,t.sources.c.license).join(t.commodities,t.prices.c.commodity_id==t.commodities.c.id).join(t.locations,t.prices.c.market_id==t.locations.c.id).join(t.varieties,t.prices.c.variety_id==t.varieties.c.id).join(t.acquisitions,t.prices.c.acquisition_id==t.acquisitions.c.id).join(t.sources,t.acquisitions.c.source_id==t.sources.c.id).where(t.commodities.c.name==crop,t.locations.c.name==market,t.varieties.c.name==variety,t.prices.c.grade==grade).order_by(t.prices.c.observed_on)
    with engine().connect() as connection:rows=[dict(r) for r in connection.execute(query).mappings()]
    if not rows:raise ValueError('No series data')
    if len({r['observed_on'] for r in rows})!=len(rows):raise ValueError('Duplicate dates require revision review')
    return rows
