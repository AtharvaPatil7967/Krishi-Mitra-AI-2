"""Exact crop-season accounting and independent feasibility checks."""
from decimal import Decimal, localcontext

from app.cultivation.contracts import CandidateResult, Constraint, Economics, SensitivityRow
from app.farm.service import AREA
from app.finance.calculations import KG_PER_UNIT, ZERO, forecast_point, price_to_recover, ratio, rounded
from app.finance.contracts import SELLING_CATEGORIES

RESOURCE_NAMES = ("water_litres","labour_hours","storage_kg")
HUNDRED = Decimal(100)


def kg(quantity):
    return quantity.amount*KG_PER_UNIT[quantity.unit] if quantity is not None else None


def area_m2(land):
    return land.amount*AREA[land.unit] if land is not None else None


def constraint(resource, required, available):
    status = ("insufficient_information" if required is None or available is None else
              "feasible" if required<=available else "infeasible")
    return Constraint(resource=resource, required=required, available=available, status=status)


def summary_status(checks):
    if any(check.status=="infeasible" for check in checks):
        return "infeasible"
    return "feasible" if all(check.status=="feasible" for check in checks) else "insufficient_information"


def resource_checks(required, available):
    return [constraint(name,getattr(required,name),getattr(available,name)) for name in RESOURCE_NAMES]


def totals(candidate, quote, budget, *, price_delta=ZERO, yield_delta=ZERO, cultivation_delta=ZERO,
           transport_delta=ZERO, loss_delta=ZERO):
    harvested=kg(candidate.yield_total)
    saleable=kg(candidate.saleable_before_storage)
    if harvested is not None:
        harvested*=1+yield_delta/HUNDRED
    if saleable is not None and candidate.storage_loss_pct is not None:
        loss=min(HUNDRED,candidate.storage_loss_pct+loss_delta)
        saleable*=(1+yield_delta/HUNDRED)*(1-loss/HUNDRED)
    else:
        saleable=None
    cultivation=selling=investment=None
    if candidate.costs_inr is not None:
        items=candidate.costs_inr
        cultivation=rounded(sum((v for name,v in items.items() if name not in SELLING_CATEGORIES),ZERO)
                            *(1+cultivation_delta/HUNDRED))
        selling=sum((v for name,v in items.items() if name in SELLING_CATEGORIES and name!="transportation"),ZERO)
        selling+=rounded(items.get("transportation",ZERO)*(1+transport_delta/HUNDRED))
        investment=cultivation+selling
    unit="quintal" if quote and quote.unit=="INR_PER_QUINTAL" else "kg"
    point=gross=None
    if quote is not None and saleable is not None:
        price=quote.amount_inr*(1+price_delta/HUNDRED)
        if investment is not None:
            point=forecast_point(saleable,price,unit,investment)
            gross=point.revenue_inr
        else:
            gross=rounded(saleable*price/KG_PER_UNIT[unit])
    break_even=(point.break_even_inr_per_price_unit if point else
                price_to_recover(investment,saleable,unit) if investment is not None and saleable is not None else None)
    check=constraint("budget_inr",investment,budget)
    remaining=budget-investment if check.status!="insufficient_information" else None
    return Economics(
        harvested_kg=harvested,saleable_kg=saleable,cultivation_inr=cultivation,selling_inr=selling,investment_inr=investment,
        gross_inr=gross,selling_proceeds_inr=gross-selling if gross is not None and selling is not None else None,
        profit_inr=point.profit_inr if point else None,
        roi_pct=point.roi_percent if point else None,
        break_even_inr=break_even,
        break_even_unit=unit,production_cost_per_kg=ratio(cultivation,harvested) if cultivation is not None and harvested is not None else None,
        shortfall_inr=max(ZERO,-remaining) if remaining is not None else None,
        remaining_budget_inr=max(ZERO,remaining) if remaining is not None else None,budget=check)


def sensitivity(candidate,quote,budget,inputs,base):
    adverse=dict(price_delta=-inputs.price_down_pct,yield_delta=-inputs.yield_down_pct,
                 cultivation_delta=inputs.cultivation_up_pct,transport_delta=inputs.transportation_up_pct,
                 loss_delta=inputs.additional_loss_points)
    rows=[("base",{}),("lower_price",{"price_delta":-inputs.price_down_pct}),
          ("higher_price",{"price_delta":inputs.price_up_pct}),("lower_yield",{"yield_delta":-inputs.yield_down_pct}),
          ("higher_yield",{"yield_delta":inputs.yield_up_pct}),("higher_cultivation",{"cultivation_delta":inputs.cultivation_up_pct}),
          ("higher_transport",{"transport_delta":inputs.transportation_up_pct}),
          ("higher_storage_loss",{"loss_delta":inputs.additional_loss_points}),("combined_adverse",adverse)]
    result=[]
    for name,deltas in rows:
        values=totals(candidate,quote,budget,**deltas) if deltas else base
        delta=values.profit_inr-base.profit_inr if values.profit_inr is not None and base.profit_inr is not None else None
        result.append(SensitivityRow(case=name,result=values,profit_change_inr=delta))
    return result


def compare_candidates(body, quotes, available_land, budget, evidence):
    with localcontext() as precision:
        precision.prec=50
        results=[]
        for index,(candidate,quote) in enumerate(zip(body.candidates,quotes),1):
            constraints=[constraint("land_m2",area_m2(candidate.land),available_land),
                         *resource_checks(candidate.resources,body.resources)]
            estimate=totals(candidate,quote,budget)
            missing=[name for name,value in (
                ("Investment budget",budget),("Itemized costs",candidate.costs_inr),("Assumed selling price",quote),
                ("Expected harvest",candidate.yield_total),("Saleable quantity before storage loss",candidate.saleable_before_storage),
                ("Storage loss assumption",candidate.storage_loss_pct)) if value is None]
            missing.extend(row.resource for row in constraints if row.status=="insufficient_information")
            passages=evidence.get(candidate.crop,[])
            results.append(CandidateResult(option=index,assumptions=candidate,price=quote,economics=estimate,
                resource_status=summary_status(constraints),constraints=constraints,
                agronomy="review_required" if passages else "insufficient_information",missing=missing,evidence=passages,
                sensitivity=sensitivity(candidate,quote,budget,body.sensitivity,estimate),
                explanation="The estimate uses the costs and price selected for this season. Financial rank compares estimated profit."))
        # Only completed financial estimates enter the ranking. Feasibility remains visible separately.
        scored=sorted((row for row in results if row.economics.profit_inr is not None),
                      key=lambda row:(-row.economics.profit_inr,row.option))
        for rank,row in enumerate(scored,1):
            row.financial_rank=rank
        return results
