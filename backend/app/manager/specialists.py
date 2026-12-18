"""Local adapters. Structured farmer inputs and owned bindings are immutable to routing."""
from dataclasses import dataclass
from decimal import Decimal

from fastapi import HTTPException, Request
from pydantic import ValidationError

from app.agents.contracts import Market
from app.agents.routing import query_fragment
from app.agents.tools import market as market_trace
from app.cultivation import api as crops
from app.cultivation.contracts import OwnedComparisonInput, Selection
from app.farm.auth import connection
from app.farm.service import owned, today
from app.finance.calculations import KG_PER_UNIT
from app.forecasting.market_api import ArchivedComparisonQuery, compare_archive
from app.manager.contracts import FarmFacts, FarmInputs, HealthFacts, ManualInputs, MarketInputs
from app.planner import api as planner
from app.schemas.contracts import DiscoveryQuery
from app.schemas.knowledge import EvidenceQuery
from app.services import markets, rag_service
from app.services.preprocessing import canonical


class Gap(Exception):
    def __init__(self, status, detail):
        super().__init__(detail)
        self.status=status
        self.detail=detail


@dataclass(frozen=True)
class Bound:
    input: ManualInputs | FarmInputs
    crop: str | None
    state: str | None
    market: MarketInputs | None
    request: Request | None = None
    farm: FarmFacts | None = None


def owned_facts(request,body):
    pick=body.selection
    with connection(request,snapshot=True) as db:
        farm=owned(db,"farms",pick.farm_id)
        plot=owned(db,"plots",body.plot_id) if body.plot_id else None
        cycle=owned(db,"cycles",pick.cycle_id) if pick.cycle_id else None
        if plot and plot["farm_id"]!=pick.farm_id or cycle and cycle["plot_id"]!=body.plot_id:
            raise HTTPException(404,"Owned farm selection was not found.")
        if pick.historical_cycle_ids and plot is None:
            raise HTTPException(422,"Select a plot for historical cycles.")
        for key in pick.historical_cycle_ids:
            history=owned(db,"cycles",key)
            if history["plot_id"]!=body.plot_id:
                raise HTTPException(404,"Owned crop cycle was not found on the selected plot.")
            if history["status"] not in ("completed","archived"):
                raise HTTPException(422,"Historical context must use completed or archived crop cycles.")
        values=cycle or {}
        return FarmFacts(farm_id=pick.farm_id,farm_name=farm["name"],farm_area_m2=farm["area_m2"],
            plot_id=body.plot_id,plot_name=plot["name"] if plot else None,plot_area_m2=plot["area_m2"] if plot else None,
            cycle_id=pick.cycle_id,crop=values.get("crop"),variety=values.get("variety"),cycle_status=values.get("status"),
            stage=values.get("stage"),sowing_date=values.get("sowing_date"),expected_harvest_date=values.get("expected_harvest_date"),
            state=farm["state"])


def farm(ctx,_):
    if not ctx.farm:
        raise Gap("input_needed","Select a farm in My Farm to review its recorded context.")
    return ctx.farm


def finance(ctx,previous):
    view=previous.get("farm")
    if not view or not view.cycle_id or not view.plot_id:
        raise Gap("input_needed","Select a crop cycle to review its budget, stock and buyer payments.")
    return planner.snapshot(ctx.request,view.cycle_id,view.farm_id,view.plot_id)


def exact_market_name(name):
    matches=markets.discovery("markets",DiscoveryQuery(q=name,limit=100)).items
    exact=[item.id for item in matches if item.name.casefold()==name.casefold()]
    if len(exact)!=1:
        raise Gap("input_needed","Choose the exact archived mandi name.")
    return exact[0]


def market(ctx,_):
    item=ctx.market
    if not item:
        raise Gap("input_needed","For the archive, supply the crop, exact mandi, variety, grade and observation date. Published and future prices use their separate availability gates.")
    if ctx.crop and item.crop!=ctx.crop:
        raise Gap("conflict","The archive crop and the selected request crop differ.")
    if item.observed_on>today():
        raise Gap("unavailable","Future mandi prices are unavailable. Choose an actual archive observation date.")
    if not item.second_market:
        answer=market_trace(Market(crop=item.crop,market=item.market,variety=item.variety,grade=item.grade,
                                  on=item.observed_on,archive_only=True),{})
        if answer.status!="ok":
            raise Gap("no_evidence",answer.detail)
        if not all(card.kind=="historical" and card.sources for card in answer.cards):
            raise Gap("conflict","The market response did not carry archived provenance.")
        return answer
    request=ArchivedComparisonQuery(commodity_id=canonical(item.crop),variety_id=canonical(item.crop,item.variety),
        grade=item.grade,first_market_id=exact_market_name(item.market),second_market_id=exact_market_name(item.second_market),
        observation_date=item.observed_on)
    result=compare_archive(request)
    if result.first is None and result.second is None:
        raise Gap("no_evidence","No exact archived records were found for either mandi on that date.")
    return result


def selling(ctx,previous):
    body=ctx.input.selling
    if body is None:
        raise Gap("input_needed","Use the selling planner to enter lot size, prices, trip and storage costs, and buyer payment dates.")
    produce=body.produce
    if ctx.crop and produce.commodity.casefold()!=ctx.crop:
        raise Gap("conflict","The selling lot and the selected request crop differ.")
    if ctx.farm:
        ledger=previous.get("finance")
        if ledger is None:
            raise Gap("unavailable","Owned stock and finance are required for this selling calculation.")
        amount=body.included_inventory_kg if body.included_inventory_kg is not None else ledger.available_kg
        if amount>ledger.available_kg:
            raise Gap("conflict","The requested quantity is above the recorded available stock.")
        return planner.calculate(body,amount,ledger.recorded_profit_inr,ledger)
    return planner.calculate(body,body.quantity*KG_PER_UNIT[body.quantity_unit],
        -body.prior_crop_cost_inr if body.prior_crop_cost_inr is not None else None)


def cultivation(ctx,previous):
    body=ctx.input.cultivation
    if body is None:
        raise Gap("input_needed","Use the crop planner to enter season dates, land, expected harvest, resources and expected costs.")
    if ctx.state and body.state and ctx.state.casefold()!=body.state.casefold():
        raise Gap("conflict","The scenario study location and the selected request location differ.")
    if not ctx.farm:
        return crops.comparison(body.model_copy(update={"state":ctx.state or body.state}))
    if not ctx.farm.plot_id:
        raise Gap("input_needed","Select a plot to compare crops against recorded land commitments.")
    source=ctx.input.cultivation_budget_source
    selection=ctx.input.selection
    if source=="remaining_cycle":
        if previous.get("finance") is None:
            raise Gap("unavailable","The selected crop cycle's remaining budget could not be verified.")
        if ctx.farm.cycle_status not in ("planned","active"):
            raise Gap("input_needed","Select a current cycle to use its remaining budget.")
    else:
        selection=Selection(farm_id=selection.farm_id,historical_cycle_ids=selection.historical_cycle_ids)
    owned_body=OwnedComparisonInput.model_validate({**body.model_dump(),"selection":selection,
                                                      "budget_source":source,"state":ctx.state or body.state})
    view=crops.snapshot(ctx.request,ctx.farm.plot_id,selection,owned_body.season)
    return crops.comparison(owned_body,view)


def budget(ctx,previous):
    value=ctx.input.budget
    if value is None:
        raise Gap("input_needed","Use the budget question form to enter the crop, activity, budget and resource assumptions.")
    if ctx.crop and value.crop!=ctx.crop or ctx.state and value.state and ctx.state.casefold()!=value.state.casefold():
        raise Gap("conflict","The crop or location in the budget question conflicts with the selected context.")
    funds=value.budget_inr
    if ctx.farm and ctx.input.budget_question_source=="remaining_cycle":
        ledger=previous.get("finance")
        if ledger is None or ctx.farm.cycle_status not in ("active","planned"):
            raise Gap("input_needed","Select a current cycle with a verified remaining budget.")
        funds=max(Decimal(0),ledger.remaining_budget_inr) if ledger.remaining_budget_inr is not None else None
    return crops.question_result(value,funds,ctx.state or value.state)


def knowledge(ctx,_):
    if not ctx.crop or not ctx.input.message:
        raise Gap("input_needed","Choose one crop and write a specific agricultural research question.")
    query=EvidenceQuery(q=query_fragment(ctx.input.message,"knowledge"),crop=ctx.crop,state_id=ctx.state,language="en",limit=2)
    result=rag_service.search(query)
    if not result["passages"]:
        raise Gap("no_evidence","The approved collection has no applicable passage for this crop and study location.")
    return result


def schemes(ctx,_):
    return rag_service.scheme_results(query_fragment(ctx.input.message,"schemes"),ctx.state,limit=2)


def health(ctx,_):
    if not ctx.farm or not ctx.farm.crop:
        raise Gap("input_needed","Select a crop cycle to review its farmer-reported stage. Use leaf screening separately for research.")
    return HealthFacts(crop=ctx.farm.crop,recorded_stage=ctx.farm.stage)


def validate(tool,context,result,previous):
    """Independently check cross-tool binding and critical arithmetic before presenting facts."""
    if tool=="finance":
        field=context.farm
        if (result.farm_id,result.plot_id,result.cycle_id,result.crop)!=(field.farm_id,field.plot_id,field.cycle_id,field.crop):
            raise Gap("conflict","The financial snapshot does not match the selected crop cycle.")
        if result.available_kg<0 or result.outstanding_inr<0:
            raise Gap("conflict","The stock or buyer balance needs ledger review.")
    if tool=="market":
        if hasattr(result,"comparison"):
            request=result.comparison
            for position,record in (("first",result.first),("second",result.second)):
                if record is None:
                    continue
                expected=(request.observation_date,request.commodity_id,getattr(request,position+"_market_id"),request.variety_id,request.grade)
                if (record.observed_on,record.commodity_id,record.market_id,record.variety_id,record.grade)!=expected:
                    raise Gap("conflict","An archived observation does not match the requested series or date.")
            if result.first and result.second and result.second.modal-result.first.modal!=result.second_minus_first_modal:
                raise Gap("conflict","The historical market difference could not be verified.")
        else:
            for fact in result.cards:
                if (fact.kind!="historical" or not fact.sources or fact.data.get("grade")!=context.market.grade
                    or fact.data.get("observed_on")!=context.market.observed_on.isoformat()
                    or fact.data.get("variety_id")!=canonical(context.market.crop,context.market.variety)):
                    raise Gap("conflict","An observation does not match the exact archived assumptions.")
    if tool=="selling":
        inventory=previous.get("finance")
        source=result.context
        if (inventory is not None and (source!=inventory or result.available_kg>inventory.available_kg)
                or inventory is None and source is not None):
            raise Gap("conflict","The selling result uses a different inventory snapshot.")
        if result.plan:
            plan=result.plan
            t=plan.totals
            if (not all(row.satisfied for row in plan.constraints)
                    or t.retained_kg+t.lost_kg+t.saleable_kg!=result.available_kg
                    or t.gross_inr-t.costs_inr!=t.net_inr
                    or sum((row.net_inr for row in plan.allocations),Decimal(0))!=t.net_inr
                    or sum((row.cash_by_deadline_inr for row in plan.allocations),Decimal(0))!=t.cash_by_deadline_inr):
                raise Gap("conflict","The sale totals could not be verified against stock, costs and buyer payments.")
    if tool=="cultivation":
        prior=previous.get("finance")
        for item in result.candidates:
            econ=item.economics
            if (econ.profit_inr is not None and econ.gross_inr-econ.investment_inr!=econ.profit_inr
                    or source_mismatch(result,prior,econ)):
                raise Gap("conflict","The cultivation estimate no longer matches the chosen budget or financial totals.")
            for check in [econ.budget,*item.constraints]:
                if check.status=="feasible" and (check.required is None or check.available is None or check.required>check.available):
                    raise Gap("conflict","A feasible cultivation result exceeded an entered limit.")
    if tool=="budget":
        for option in result.options:
            if not option.evidence or any(hit.crop!=context.input.budget.crop for hit in option.evidence):
                raise Gap("conflict","The budget option lacks evidence for the selected crop.")
            for check in option.checks:
                if check.status=="feasible" and (check.required is None or check.available is None or check.required>check.available):
                    raise Gap("conflict","A feasible budget option exceeded an entered limit.")
    if tool=="knowledge":
        if any(hit.crop!=context.crop or context.state and hit.geography.casefold()!=context.state.casefold()
               for hit in result.passages):
            raise Gap("conflict","The reviewed passage is outside the selected crop or study location.")


def source_mismatch(result,prior,economics):
    if result.budget_source!="remaining_cycle":
        return False
    if not prior:
        return True
    expected=max(Decimal(0),prior.remaining_budget_inr) if prior.remaining_budget_inr is not None else None
    return economics.budget.available!=expected
