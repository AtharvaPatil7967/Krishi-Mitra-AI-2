"""Archive analytics, a fail-closed outlook, and private farm context."""
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import Field, model_validator
from sqlalchemy import func, select

from app.api.v1.router import ERRORS, guarded
from app.finance.api import read_cycle
from app.finance.service import summary
from app.forecasting.service import registry
from app.repositories import tables as t
from app.repositories.database import engine
from app.schemas.contracts import Contract, Identifier, PriceObservation
from app.services.markets import price_observation

router = APIRouter(prefix="/api/v1", tags=["Market intelligence"])
UNIT = "INR_PER_QUINTAL"
HORIZONS = (1, 3, 7, 14, 28)
IST = ZoneInfo("Asia/Kolkata")


class ExactArchiveSeries(Contract):
    commodity_id: Identifier
    market_id: Identifier
    variety_id: Identifier
    grade: Identifier


class ArchiveSeriesStatus(ExactArchiveSeries):
    market: str
    variety: str
    first_date: date
    last_date: date
    record_count: int
    unit: Literal["INR_PER_QUINTAL"] = UNIT
    available_replay_days: list[int]


class ArchiveSeriesPage(Contract):
    items: list[ArchiveSeriesStatus]
    next_offset: int | None
    status: Literal["historical_archive"] = "historical_archive"


class PriceOutlookInput(ExactArchiveSeries):
    horizon_days: int | None = Field(default=None, ge=1, le=28, strict=True)
    target_date: date | None = None

    @model_validator(mode="after")
    def exactly_one_mode(self):
        if (self.horizon_days is None) == (self.target_date is None):
            raise ValueError("Choose either a number of days or a target date.")
        return self


class PriceOutlookStatus(Contract):
    series: ExactArchiveSeries
    issue_date: date
    target_date: date
    horizon_days: int
    last_archive_date: date
    archive_age_days: int
    archive_record_count: int
    available_replay_days: list[int]
    unit: Literal["INR_PER_QUINTAL"] = UNIT
    status: Literal["unavailable"] = "unavailable"
    reason: Literal["prospective_evaluation_required"] = "prospective_evaluation_required"
    message: str = "Future prices are unavailable until the exact series passes prospective evaluation and publication review."


class ArchivedComparisonQuery(Contract):
    commodity_id: Identifier
    variety_id: Identifier
    grade: Identifier
    first_market_id: Identifier
    second_market_id: Identifier
    observation_date: date

    @model_validator(mode="after")
    def distinct_markets(self):
        if self.first_market_id == self.second_market_id:
            raise ValueError("Choose two different mandis.")
        return self


class ArchivedMarketPair(Contract):
    comparison: ArchivedComparisonQuery
    first: PriceObservation | None
    second: PriceObservation | None
    second_minus_first_modal: Decimal | None
    unit: Literal["INR_PER_QUINTAL"] = UNIT
    status: Literal["historical_archive"] = "historical_archive"


class MarketCycleContext(Contract):
    cycle_id: UUID
    cultivation_expenses_inr: Decimal
    selling_expenses_inr: Decimal
    remaining_budget_inr: Decimal | None
    available_inventory_kg: Decimal
    recorded_sales_inr: Decimal
    outstanding_inr: Decimal
    unrecovered_cost_inr: Decimal
    recovery_price_inr_per_kg: Decimal | None
    provenance: Literal["derived_from_farmer_reported_records"] = "derived_from_farmer_reported_records"
    basis: Literal["recorded_costs_and_gross_sales_remaining_inventory"] = "recorded_costs_and_gross_sales_remaining_inventory"


def archive_scope(statement, commodity, market=None):
    p = t.prices.c
    statement = statement.where(p.commodity_id==commodity, p.original_unit==UNIT,
                                p.variety_id.is_not(None),p.grade.is_not(None))
    return statement.where(p.market_id==market) if market else statement


def replay_days():
    _, active = registry()
    supported = {}
    for row in active["entries"]:
        if row["supported"]:
            key = tuple(row[field] for field in ExactArchiveSeries.model_fields)
            supported.setdefault(key,[]).append(row["horizon"])
    return supported


def series_rows(commodity, market, offset, limit):
    p = t.prices.c
    identity = (p.commodity_id,p.market_id,p.variety_id,p.grade,t.locations.c.name,t.varieties.c.name)
    query = select(p.commodity_id,p.market_id,p.variety_id,p.grade,
                   t.locations.c.name.label("market"),t.varieties.c.name.label("variety"),
                   func.min(p.observed_on).label("first_date"),func.max(p.observed_on).label("last_date"),
                   func.count().label("record_count")).join(t.locations,p.market_id==t.locations.c.id).join(
                       t.varieties,p.variety_id==t.varieties.c.id)
    query = archive_scope(query,commodity,market).group_by(*identity).order_by(p.market_id,p.variety_id,p.grade)
    with engine().connect() as db:
        rows = db.execute(query.offset(offset).limit(limit+1)).mappings().all()
    replay = replay_days()
    return ArchiveSeriesPage(items=[ArchiveSeriesStatus(**row,
        available_replay_days=sorted(replay.get(tuple(row[name] for name in ExactArchiveSeries.model_fields),[])))
        for row in rows[:limit]],next_offset=offset+limit if len(rows)>limit else None)


def outlook(body, issue):
    days = body.horizon_days if body.horizon_days is not None else (body.target_date-issue).days
    if days not in HORIZONS:
        raise HTTPException(422,"Choose exactly 1, 3, 7, 14 or 28 future calendar days from today's India date.")
    p = t.prices.c
    statement = archive_scope(select(func.max(p.observed_on),func.count()),body.commodity_id,body.market_id).where(
        p.variety_id==body.variety_id,p.grade==body.grade,p.observed_on<=issue)
    with engine().connect() as db:
        last,count = db.execute(statement).one()
    if not last:
        raise HTTPException(404,"This exact series has no eligible archived price records.")
    supported = replay_days().get(tuple(getattr(body,name) for name in ExactArchiveSeries.model_fields),[])
    return PriceOutlookStatus(
        series=ExactArchiveSeries(**body.model_dump(include=set(ExactArchiveSeries.model_fields))),
        issue_date=issue,target_date=issue+timedelta(days=days),horizon_days=days,last_archive_date=last,
        archive_age_days=(issue-last).days,archive_record_count=count,available_replay_days=sorted(supported),
    )


def compare_archive(body):
    p = t.prices.c
    query = select(t.prices,t.sources.c.url,t.sources.c.license,t.acquisitions.c.source_id,t.acquisitions.c.collected_at)
    query = query.join(t.acquisitions,p.acquisition_id==t.acquisitions.c.id).join(t.sources,t.acquisitions.c.source_id==t.sources.c.id)
    pair = (body.first_market_id,body.second_market_id)
    query = archive_scope(query,body.commodity_id).where(p.market_id.in_(pair),p.variety_id==body.variety_id,
        p.grade==body.grade,p.observed_on==body.observation_date)
    with engine().connect() as db:
        rows = db.execute(query.limit(3)).mappings().all()
    by_market = {row["market_id"]:price_observation(row) for row in rows}
    if len(by_market)!=len(rows):
        raise HTTPException(409,"This date has multiple archived records for an exact market series.")
    first,second = (by_market.get(key) for key in pair)
    return ArchivedMarketPair(comparison=body,first=first,second=second,
        second_minus_first_modal=second.modal-first.modal if first and second else None)


@router.get("/markets/archive-series", response_model=ArchiveSeriesPage, responses=ERRORS)
def archive_series(commodity_id: Identifier, market_id: Identifier | None = None,
                   offset: int = Query(0,ge=0,le=10000), limit: int = Query(50,ge=1,le=100)):
    return guarded(lambda:series_rows(commodity_id,market_id,offset,limit))


@router.post("/markets/outlook", response_model=PriceOutlookStatus, responses=ERRORS)
def price_outlook(body: PriceOutlookInput):
    return guarded(lambda:outlook(body,datetime.now(IST).date()))


@router.get("/markets/archive-comparison", response_model=ArchivedMarketPair, responses=ERRORS)
def market_comparison(query: Annotated[ArchivedComparisonQuery,Query()]):
    return guarded(lambda:compare_archive(query))


@router.get("/farm/cycles/{cycle_id}/market-context", response_model=MarketCycleContext, responses=ERRORS)
def market_financial_context(request: Request, cycle_id: UUID):
    with read_cycle(request,cycle_id) as db:
        view = summary(db,cycle_id)
        return MarketCycleContext(cycle_id=cycle_id,cultivation_expenses_inr=view.totals.cultivation_expenses_inr,
            selling_expenses_inr=view.totals.selling_expenses_inr,remaining_budget_inr=view.budget.remaining_inr,
            available_inventory_kg=view.inventory.available_kg,recorded_sales_inr=view.totals.gross_sales_inr,
            outstanding_inr=view.totals.outstanding_inr,unrecovered_cost_inr=view.unrecovered_cost_inr,
            recovery_price_inr_per_kg=view.break_even_remaining_inr_per_kg)
