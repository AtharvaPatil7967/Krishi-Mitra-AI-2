"""Stateless selling planner with owned snapshots and verified price references."""
from threading import BoundedSemaphore
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select, text

from app.api.v1.router import ERRORS, guarded
from app.farm.auth import mutation
from app.farm.service import IST, owned
from app.finance.api import read_cycle
from app.finance.calculations import KG_PER_UNIT
from app.finance.service import summary
from app.planner.contracts import (
    PlannerFarmContext, PlannerFarmInput, PlannerManualInput, PlannerManualPrice,
    PlannerProduce, PlannerQuote, PlannerResult,
)
from app.planner.engine import solve
from app.repositories.database import engine
from app.repositories import tables as tables

router = APIRouter(prefix="/api/v1", tags=["Selling planner"])
PUBLIC = "/decisions/selling-planner"
FARM = "/farm/cycles/{cycle_id}/selling-planner"
SLOTS = BoundedSemaphore(2)
Kind = Literal["archive","published"]


def archived_quote(reference_id):
    p = tables.prices.c
    a = tables.acquisitions.c
    statement = select(tables.prices, tables.locations.c.name.label("market"), tables.commodities.c.name.label("crop"),
        tables.varieties.c.name.label("variety"),tables.sources.c.url,tables.sources.c.license,a.source_id,a.collected_at
    ).join(tables.locations,p.market_id==tables.locations.c.id).join(tables.commodities,p.commodity_id==tables.commodities.c.id
    ).join(tables.varieties,p.variety_id==tables.varieties.c.id).join(tables.acquisitions,p.acquisition_id==a.id
    ).join(tables.sources,a.source_id==tables.sources.c.id).where(p.id==reference_id,p.grade.is_not(None),
        p.original_unit=="INR_PER_QUINTAL")
    with engine().connect() as db:
        row = db.execute(statement).mappings().one_or_none()
    if row is None:
        raise HTTPException(404,"Eligible exact archived observation unavailable.")
    return PlannerQuote(source="archived_what_if",market=row["market"],market_id=row["market_id"],
        produce=PlannerProduce(commodity=row["crop"],variety=row["variety"],grade=row["grade"]),amount_inr=row["modal"],
        unit=row["original_unit"],observed_on=row["observed_on"],retrieved_at=row["collected_at"],reference_id=reference_id,
        source_id=row["source_id"],source_url=row["url"],rights=row["license"])


def published_quote(reference_id):
    # This is the same published-only boundary as the current reported prices route.
    with engine().connect() as db:
        row = db.execute(text("SELECT * FROM official_mandi.latest_reported WHERE publication_id=:id"),
                         {"id":reference_id}).mappings().one_or_none()
    if row is None:
        raise HTTPException(404,"This official price is unavailable in the published view.")
    return PlannerQuote(source="published_confirmed",market=row["market"],state=row["state"],district=row["district"],
        produce=PlannerProduce(commodity=row["commodity"],variety=row["variety"],grade=row["grade"]),amount_inr=row["modal"],
        unit=row["unit"],observed_on=row["observed_on"],retrieved_at=row["retrieved_at"],published_at=row["published_at"],
        reference_id=reference_id,source_url=row["source_url"],rights=str(row["license_url"]))


def reference(kind, key):
    return archived_quote(key) if kind=="archive" else published_quote(key)


def resolve_quotes(body, context):
    produce = body.produce
    expected = {key:value for key,value in produce.model_dump().items() if value is not None}
    if context:
        if produce.commodity.casefold()!=context.crop.casefold() or (
            context.variety and produce.variety and produce.variety.casefold()!=context.variety.casefold()
        ):
            raise HTTPException(422,"The scenario produce must match the selected crop cycle.")
        if context.variety:
            expected["variety"] = context.variety

    resolved = {}
    for index, option in enumerate(body.destinations):
        price = option.price
        if isinstance(price, PlannerManualPrice):
            continue
        quote = reference(price.kind,price.reference_id)
        if quote.observed_on>body.plan_date or (
            quote.source=="published_confirmed" and quote.published_at.astimezone(IST).date()>body.plan_date
        ):
            raise HTTPException(422,"The selected reference is later than the planning date.")
        for field, value in quote.produce.model_dump().items():
            if value is None:
                raise HTTPException(422,"Choose a reference with exact commodity, variety and grade.")
            if field in expected and expected[field].casefold()!=value.casefold():
                raise HTTPException(422,"The references must match the scenario crop, variety and grade.")
            expected.setdefault(field,value)
        resolved[index] = quote
    common = PlannerProduce(**expected)
    return [resolved[i] if i in resolved else PlannerQuote(source="manual_assumption",market=option.price.destination,
            produce=common,amount_inr=option.price.amount_inr,unit=option.price.unit)
            for i,option in enumerate(body.destinations)]


def snapshot(request,cycle_id,farm_id,plot_id):
    with read_cycle(request,cycle_id) as db:
        cycle = owned(db,"cycles",cycle_id)
        if cycle["plot_id"]!=plot_id:
            raise HTTPException(404,"Owned crop cycle or parent was not found.")
        plot = owned(db,"plots",plot_id)
        if plot["farm_id"]!=farm_id:
            raise HTTPException(404,"Owned crop cycle or parent was not found.")
        farm = owned(db,"farms",farm_id)
        view = summary(db,cycle_id)
    inv,totals = view.inventory,view.totals
    return PlannerFarmContext(farm_id=farm_id,farm_name=farm["name"],plot_id=plot_id,plot_name=plot["name"],
        cycle_id=cycle_id,cycle_status=cycle["status"],crop=cycle["crop"],variety=cycle["variety"],
        harvested_kg=inv.harvested_kg,saleable_harvest_kg=inv.saleable_harvest_kg,
        sold_kg=inv.sold_kg,available_kg=inv.available_kg,cultivation_expenses_inr=totals.cultivation_expenses_inr,
        selling_expenses_inr=totals.selling_expenses_inr,recorded_sales_inr=totals.gross_sales_inr,
        received_payments_inr=totals.payments_received_inr,outstanding_inr=totals.outstanding_inr,
        allocated_budget_inr=view.budget.current.allocated_inr if view.budget.current else None,
        remaining_budget_inr=view.budget.remaining_inr,unrecovered_inr=view.unrecovered_cost_inr,recorded_profit_inr=totals.recorded_profit_inr)


def calculate(body, available, prior, context=None):
    if not SLOTS.acquire(blocking=False):
        raise HTTPException(429,"The planner is busy. Try this unsaved calculation again shortly.",
                            headers={"Retry-After":"1"})
    try:
        quotes = guarded(lambda:resolve_quotes(body,context))
        if available>1_000_000:
            raise HTTPException(422,"Plan at most one million kg at a time.")
        try:
            return solve(body,quotes,available,prior,context)
        except ValueError as error:
            raise HTTPException(422,str(error)) from None
        except RuntimeError:
            raise HTTPException(503,"The planner could not verify this calculation. Try again shortly.") from None
    finally:
        SLOTS.release()


@router.get(PUBLIC+"/reference",response_model=PlannerQuote,responses=ERRORS)
def planner_reference(kind: Kind, reference_id: UUID):
    return guarded(lambda:reference(kind,reference_id))


@router.post(PUBLIC,response_model=PlannerResult,responses=ERRORS)
def manual_plan(body: PlannerManualInput):
    prior = -body.prior_crop_cost_inr if body.prior_crop_cost_inr is not None else None
    return calculate(body,body.quantity*KG_PER_UNIT[body.quantity_unit],prior)


@router.get(FARM,response_model=PlannerFarmContext,responses=ERRORS)
def farm_context(request: Request,cycle_id: UUID,farm_id: UUID,plot_id: UUID):
    return snapshot(request,cycle_id,farm_id,plot_id)


@router.post(FARM,response_model=PlannerResult,responses=ERRORS,dependencies=[Depends(mutation)])
def farm_plan(request: Request,cycle_id: UUID,body: PlannerFarmInput):
    context = snapshot(request,cycle_id,body.farm_id,body.plot_id)
    quantity = context.available_kg if body.included_inventory_kg is None else body.included_inventory_kg
    if quantity>context.available_kg:
        raise HTTPException(409,"The requested stock is above the selected cycle's recorded remaining inventory.")
    return calculate(body,quantity,context.recorded_profit_inr,context)
