"""Typed, bounded, non-mutating cultivation and agricultural research routes."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.api.v1.router import ERRORS, guarded
from app.cultivation.advice import crop_evidence, question_result
from app.cultivation.context import budget_for, snapshot
from app.cultivation.contracts import (
    BudgetAnswer, BudgetQuestion, ComparisonInput, ComparisonResult, OwnedBudgetQuestion, OwnedComparisonInput,
    PlotContext, Season, Selection,
)
from app.cultivation.economics import area_m2, compare_candidates
from app.farm.auth import mutation
from app.farm.service import IST, today
from app.planner.api import reference
from app.planner.contracts import PlannerManualPrice, PlannerProduce, PlannerQuote
from app.finance.contracts import EventDate

router=APIRouter(prefix="/api/v1",tags=["Cultivation planner"])
MANUAL="/decisions/crop-profitability"
OWNED="/farm/plots/{plot_id}/crop-profitability"
QUESTIONS="/decisions/budget-aware"
OWNED_QUESTIONS="/farm/plots/{plot_id}/budget-aware"

LIMITS=[
    "Costs describe this hypothetical season. Selected ledger history is shown for review.",
    "Crop scenarios are alternatives. They do not jointly reserve land or budget.",
    "Season dates and trial excerpts alone cannot establish local crop suitability.",
    "Outstanding buyer payments and any scheme benefits are outside the investment budget.",
]


def verified_price(candidate,cutoff):
    price=candidate.price
    if price is None:
        return None
    produce=PlannerProduce(commodity=candidate.crop,variety=candidate.variety,grade=candidate.grade)
    if isinstance(price,PlannerManualPrice):
        return PlannerQuote(source="manual_assumption",market=price.destination,produce=produce,amount_inr=price.amount_inr,unit=price.unit)
    quote=guarded(lambda:reference(price.kind,price.reference_id))
    for field,value in quote.produce.model_dump().items():
        if value is None or value.casefold()!=(getattr(produce,field) or "").casefold():
            raise HTTPException(422,"A recorded price must match the selected crop, variety and grade exactly.")
    if quote.observed_on>cutoff or (quote.published_at and quote.published_at.astimezone(IST).date()>cutoff):
        raise HTTPException(422,"The price observation or publication is later than the applicable planning date.")
    return quote


def location(requested, context):
    if context and context.state:
        if requested and requested.casefold()!=context.state.casefold():
            raise HTTPException(422,"The study state must match the selected farm state.")
        return context.state
    return requested


def comparison(body,context=None):
    state=location(body.state,context)
    cutoff=min(today(),body.season.starts_on)
    quotes=[verified_price(item,cutoff) for item in body.candidates]
    land=area_m2(body.available_land)
    if context:
        land=min(land,context.uncommitted_land_m2) if land is not None else context.uncommitted_land_m2
    budget=budget_for(body,context)
    evidence,status=crop_evidence((item.crop for item in body.candidates),state)
    return ComparisonResult(season=body.season,candidates=compare_candidates(body,quotes,land,budget,evidence),
        budget_source=body.budget_source if context else "manual",context=context,evidence_status=status,limitations=LIMITS)


@router.post(MANUAL,response_model=ComparisonResult,responses=ERRORS)
def manual_comparison(body: ComparisonInput):
    return comparison(body)


@router.get(OWNED,response_model=PlotContext,responses=ERRORS)
def plot_context(request: Request,plot_id: UUID,farm_id: UUID,cycle_id: UUID | None=None,
                 historical_cycle_ids: list[UUID]=Query(default_factory=list,max_length=3),
                 starts_on: EventDate | None=None,ends_on: EventDate | None=None):
    keys=[key for key in [cycle_id,*historical_cycle_ids] if key is not None]
    if len(set(keys))!=len(keys):
        raise HTTPException(422,"Select each crop cycle once.")
    if (starts_on is None)!=(ends_on is None) or (starts_on and not 0<=(ends_on-starts_on).days<=366):
        raise HTTPException(422,"Provide two season dates at most 366 days apart.")
    season=Season(name="other",starts_on=starts_on,ends_on=ends_on) if starts_on else None
    return snapshot(request,plot_id,Selection(farm_id=farm_id,cycle_id=cycle_id,historical_cycle_ids=historical_cycle_ids),season)


@router.post(OWNED,response_model=ComparisonResult,responses=ERRORS,dependencies=[Depends(mutation)])
def plot_comparison(request: Request,plot_id: UUID,body: OwnedComparisonInput):
    return comparison(body,snapshot(request,plot_id,body.selection,body.season))


@router.post(QUESTIONS,response_model=BudgetAnswer,responses=ERRORS)
def manual_question(body: BudgetQuestion):
    return question_result(body,body.budget_inr,body.state)


@router.post(OWNED_QUESTIONS,response_model=BudgetAnswer,responses=ERRORS,dependencies=[Depends(mutation)])
def plot_question(request: Request,plot_id: UUID,body: OwnedBudgetQuestion):
    view=snapshot(request,plot_id,body.selection)
    if view.current and view.current.crop!=body.crop:
        raise HTTPException(422,"The question crop must match the selected current crop cycle.")
    return question_result(body,budget_for(body,view),location(body.state,view))
