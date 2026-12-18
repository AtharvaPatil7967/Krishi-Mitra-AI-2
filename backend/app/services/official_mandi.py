"""Read through the published-only view using ordinary runtime credentials."""
from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import text

from app.repositories.database import engine
from app.schemas.contracts import OfficialPrice, OfficialPrices

IST = ZoneInfo('Asia/Kolkata')


def latest_prices(limit, offset, *, market=None, commodity=None, variety=None, grade=None, district=None):
    filters = {'market': market, 'commodity': commodity, 'variety': variety, 'grade': grade, 'district': district}
    params = {name: value for name, value in filters.items() if value is not None}
    where = ' AND '.join(f'lower(btrim({name})) = lower(:{name})' for name in params)
    query = 'SELECT * FROM official_mandi.latest_reported'
    if where:
        query += ' WHERE ' + where
    with engine().connect() as connection:
        rows = connection.execute(text(query + """
            ORDER BY observed_on DESC, state,district,market,commodity,variety,grade,publication_id
            OFFSET :offset LIMIT :limit
        """), {**params, 'offset':offset, 'limit':limit+1}).mappings().all()
    today = datetime.now(IST).date()
    items = []
    for row in rows[:limit]:
        data = dict(row)
        threshold = data.pop('freshness_days')
        age = (today - data['observed_on']).days
        if age < 0:
            continue
        freshness = ('reported_today' if age==0 else
                     'delayed' if threshold is not None and age>threshold else 'previously_reported')
        items.append(OfficialPrice(**data,observation_age_days=age,freshness=freshness,
                                   cadence='unverified' if threshold is None else 'reviewed_age_threshold'))
    return OfficialPrices(items=items,next_offset=offset+limit if len(rows)>limit else None)


def source_ids(urls):
    with engine().connect() as connection:
        rows = connection.execute(
            text('SELECT url, id FROM public.sources WHERE url = ANY(:urls)'),
            {'urls': list(urls)},
        )
        return {url: source_id for url, source_id in rows}
