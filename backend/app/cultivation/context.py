"""Explicit selections inside the owner-restricted read-only farm snapshot."""
from decimal import Decimal

from fastapi import HTTPException

from app.cultivation.contracts import PlotContext, RecordedEconomics
from app.farm.auth import connection, sql
from app.farm.service import owned
from app.finance.calculations import ZERO
from app.finance.service import summary


def cycle_record(db, key, plot_id, statuses):
    cycle=owned(db,"cycles",key)
    if cycle["plot_id"]!=plot_id:
        raise HTTPException(404,"Owned crop cycle was not found on this plot.")
    if cycle["status"] not in statuses:
        raise HTTPException(422,"Select crop cycles that match the requested current or historical context.")
    stats=summary(db,key)
    budget,inv,totals=stats.budget,stats.inventory,stats.totals
    return RecordedEconomics(cycle_id=key,crop=cycle["crop"],status=cycle["status"],sowing_date=cycle["sowing_date"],
        budget_inr=budget.current.allocated_inr if budget.current else None,expenditure_inr=budget.recorded_expenditure_inr,
        remaining_budget_inr=budget.remaining_inr,cultivation_cost_inr=totals.cultivation_expenses_inr,
        selling_cost_inr=totals.selling_expenses_inr,harvested_kg=inv.harvested_kg,sold_kg=inv.sold_kg,
        gross_sales_inr=totals.gross_sales_inr,outstanding_payments_inr=totals.outstanding_inr)


def snapshot(request,plot_id,selection,season=None):
    with connection(request,snapshot=True) as db:
        plot=owned(db,"plots",plot_id)
        if plot["farm_id"]!=selection.farm_id:
            raise HTTPException(404,"Owned plot was not found on this farm.")
        farm=owned(db,"farms",selection.farm_id)
        active=cycle_record(db,selection.cycle_id,plot_id,{"active","planned"}) if selection.cycle_id else None
        history=[cycle_record(db,key,plot_id,{"completed","archived"}) for key in selection.historical_cycle_ids]
        occupancy=sql(db,"""SELECT count(*) AS cycles, coalesce(sum(coalesce(cultivated_area_m2,:area)),0) AS occupied
            FROM farm_state.cycles WHERE plot_id=:plot AND status IN ('active','planned')
            AND (CAST(:until AS date) IS NULL OR sowing_date <= :until) AND
                (CAST(:since AS date) IS NULL OR expected_harvest_date IS NULL OR expected_harvest_date >= :since)""",
            plot=plot_id,area=plot["area_m2"],until=season.ends_on if season else None,
            since=season.starts_on if season else None).mappings().one()
        area=plot["area_m2"]
        remaining=ZERO if farm["archived"] or plot["archived"] else max(ZERO,area-Decimal(occupancy["occupied"]))
        return PlotContext(farm_name=farm["name"],plot_name=plot["name"],land_m2=area,uncommitted_land_m2=remaining,
            overlapping_cycles=occupancy["cycles"],state=farm["state"],soil=plot["soil"],irrigation=plot["irrigation"],
            current=active,history=history)


def budget_for(body, context):
    if context and body.budget_source=="remaining_cycle":
        recorded=context.current.remaining_budget_inr
        return max(ZERO,recorded) if recorded is not None else None
    return body.budget_inr
