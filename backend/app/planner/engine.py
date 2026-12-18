"""Exact bounded lot search over Decimal cash and physical constraint equations."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal, localcontext
from time import perf_counter

from app.finance.calculations import ZERO, rounded
from app.planner.contracts import (
    MAX_LOTS, PlannerAllocation, PlannerComparison, PlannerConstraintResult, PlannerCostBreakdown,
    PlannerPlan, PlannerResult, PlannerSensitivityResult, PlannerTotals,
)

HUNDRED = Decimal(100)
PAISE_PER_QUOTE_STEP = Decimal("0.0001")
MAX_QUOTE_STEPS = 10**13


@dataclass(frozen=True)
class LotQuote:
    index: int
    lots: int
    allocated: Decimal
    delivered: Decimal
    stored: Decimal
    gross: Decimal
    cash: Decimal
    costs: PlannerCostBreakdown

    @property
    def net(self):
        return self.gross - self.costs.total_inr


def market_key(quote):
    if quote.market_id:
        return ("archive",quote.market_id)
    names = (quote.state,quote.district,quote.market)
    return tuple(name.casefold() if name else None for name in names)


def sell_revenue(quantity, amount, unit):
    return rounded(quantity*amount/(HUNDRED if unit=="INR_PER_QUINTAL" else 1))


def commission(gross, percentage):
    return rounded(gross*percentage/HUNDRED)


def price_floor(delivered, unit, percentage, other_cost, target=ZERO):
    """Minimum allowed quote, on the four-decimal grid, under accounting rounding."""
    if not delivered:
        return None

    def meets(steps):
        gross = sell_revenue(delivered,steps*PAISE_PER_QUOTE_STEP,unit)
        return gross-commission(gross,percentage)-other_cost >= target

    if meets(0):
        return ZERO
    low, high = 0, MAX_QUOTE_STEPS
    if not meets(high):
        return None
    while low+1<high:
        middle=(low+high)//2
        if meets(middle):
            high=middle
        else:
            low=middle
    return high*PAISE_PER_QUOTE_STEP


def quote_lots(index, lots, option, quote, lot, cash_day, *, price_delta=ZERO,
               transport_delta=ZERO, storage_delta=ZERO, loss_delta=ZERO, payment_delta=0):
    allocated = lots*lot
    delivered = allocated*(1-min(HUNDRED,option.loss_pct+loss_delta)/HUNDRED)
    has_trip = bool(delivered)
    stored = allocated if option.storage_days else ZERO
    cost = option.costs
    gross = sell_revenue(delivered,quote.amount_inr*(1+price_delta/HUNDRED),quote.unit)
    values = dict(
        fixed_transport_inr=rounded(cost.fixed_transport_inr*(1+transport_delta/HUNDRED)) if has_trip else ZERO,
        variable_transport_inr=rounded(cost.transport_per_kg_inr*delivered*(1+transport_delta/HUNDRED)),
        loading_inr=rounded(cost.loading_inr) if has_trip else ZERO,
        unloading_inr=rounded(cost.unloading_inr) if has_trip else ZERO,
        commission_inr=commission(gross,cost.commission_pct),
        other_selling_inr=rounded(cost.other_selling_inr) if has_trip else ZERO,
        storage_inr=rounded((cost.fixed_storage_inr+cost.storage_per_kg_day_inr*stored*option.storage_days)
                            *(1+storage_delta/HUNDRED)) if stored else ZERO,
        extra_handling_inr=rounded(cost.extra_handling_inr) if stored else ZERO,
        financing_inr=rounded(cost.financing_inr) if stored else ZERO,
    )
    breakdown = PlannerCostBreakdown(**values,total_inr=sum(values.values(),ZERO))
    upfront = breakdown.storage_inr+breakdown.extra_handling_inr+breakdown.financing_inr
    incurred = breakdown.total_inr if option.storage_days<=cash_day else upfront
    received = gross if option.storage_days+option.payment_delay_days+payment_delta<=cash_day else ZERO
    return LotQuote(index,lots,allocated,delivered,stored,gross,received-incurred,breakdown)


def market_limits(options, quotes):
    limits = {}
    for option, quote in zip(options,quotes):
        if option.market_limit_kg is not None:
            key = market_key(quote)
            # The tightest quoted capacity applies across dates for the same destination.
            limits[key] = min(limits.get(key,option.market_limit_kg),option.market_limit_kg)
    return limits


def checks(request, quotes, available, rows, limits):
    options = request.destinations
    bound = request.limits

    def result(label, actual, limit, unit="kg", relation="at_most"):
        return PlannerConstraintResult(label=label,actual=actual,limit=limit,unit=unit,relation=relation,
            satisfied=actual<=limit if relation=="at_most" else actual>=limit)

    allocated = sum((row.allocated for row in rows),ZERO)
    cash = sum((row.cash for row in rows),ZERO)
    stored = sum((row.stored for row in rows),ZERO)
    validation = [
        result("Allocated stock",allocated,available),
        result("Retained stock",available-allocated,bound.minimum_retained_kg,relation="at_least"),
        result("Shared storage at day zero",stored,bound.storage_capacity_kg),
        result("Longest storage period",max((options[row.index].storage_days for row in rows),default=0),
               bound.max_storage_days,"days"),

    ]
    if bound.required_cash_inr is not None:
        validation.append(result("Net cash by the deadline",cash,bound.required_cash_inr,"INR","at_least"))
    total_by_market = defaultdict(Decimal)
    label_by_market = {}
    total_by_day = defaultdict(Decimal)
    for row in rows:
        option, quote = options[row.index], quotes[row.index]
        key = market_key(quote)
        total_by_market[key] += row.delivered
        label_by_market[key] = quote.market
        total_by_day[option.storage_days] += row.delivered
        if option.trip_capacity_kg is not None:
            validation.append(result(option.label+" trip",row.delivered,option.trip_capacity_kg))
    for key, quantity in total_by_market.items():
        if key in limits:
            validation.append(result(label_by_market[key]+" across dates",quantity,limits[key]))
    if bound.daily_transport_capacity_kg is not None:
        for day,quantity in sorted(total_by_day.items()):
            validation.append(result(f"Shared transport on day {day}",quantity,bound.daily_transport_capacity_kg))
    return validation


def candidates(request, quotes, lots, limits):
    bound = request.limits
    groups = []
    for i,(option,quote) in enumerate(zip(request.destinations,quotes)):
        maximum = max(0,lots)
        if option.storage_days>bound.max_storage_days:
            maximum=0
        elif option.storage_days:
            maximum=min(maximum,int(bound.storage_capacity_kg//request.lot_kg))
        ceiling = min((value for value in (option.trip_capacity_kg,bound.daily_transport_capacity_kg,
                                           limits.get(market_key(quote))) if value is not None),default=None)
        rows = [quote_lots(i,count,option,quote,request.lot_kg,bound.cash_deadline_days) for count in range(maximum+1)]
        groups.append(sorted((row for row in rows if ceiling is None or row.delivered<=ceiling),
                             key=lambda row:(-row.net,row.lots)))
    return groups


def enumerate_lots(request, quotes, groups, lots, limits, clock):
    """Search the finite grid with only conservative upper bounds and exact prefix pruning."""
    started = clock()
    deadline = started+request.time_limit_ms/1000
    count = len(groups)
    # Visit the highest standalone net offers first to establish a useful incumbent.
    order = sorted(range(count),key=lambda index:(-groups[index][0].net,index))
    groups = [groups[index] for index in order]
    suffix_net, suffix_cash = [ZERO]*(count+1), [ZERO]*(count+1)
    suffix_rate = [(ZERO,1)]*(count+1)
    for index in range(count-1,-1,-1):
        suffix_net[index] = suffix_net[index+1] + groups[index][0].net
        suffix_cash[index] = suffix_cash[index+1] + max(row.cash for row in groups[index])
        amount,quantity = suffix_rate[index+1]
        for row in groups[index]:
            if row.lots and row.net*quantity > amount*row.lots:
                amount,quantity = row.net,row.lots
        suffix_rate[index] = amount,quantity
    markets = [market_key(quotes[index]) for index in order]
    sale_days = [request.destinations[index].storage_days for index in order]
    by_market = defaultdict(Decimal)
    by_day = defaultdict(Decimal)
    selected = []
    best = None
    best_score = None
    visited = 0
    timed_out = False
    needed = request.limits.required_cash_inr
    daily = request.limits.daily_transport_capacity_kg

    def visit(index, used, stored, net, cash):
        nonlocal best, best_score, visited, timed_out
        visited += 1
        if clock()>=deadline:
            timed_out = True
            return
        upper = net+suffix_net[index]
        if needed is not None and cash+suffix_cash[index]<needed:
            return
        if best_score is not None:
            if (upper,-used)<=best_score:
                return
            # Even without shared constraints, remaining lots cannot exceed the best
            # attainable route-average rate. Cross multiplication keeps the bound exact.
            rate, divisor = suffix_rate[index]
            if (best_score[0]-net)*divisor > (lots-used)*rate:
                return
        if index==count:
            best_score = (net,-used)
            best = tuple(sorted(selected,key=lambda row:row.index))
            return
        key,day = markets[index],sale_days[index]
        for row in groups[index]:
            if (row.lots+used>lots or row.stored+stored>request.limits.storage_capacity_kg
                or (key in limits and by_market[key]+row.delivered>limits[key])
                or (daily is not None and by_day[day]+row.delivered>daily)):
                continue
            if row.lots:
                by_market[key] += row.delivered
                by_day[day] += row.delivered
                selected.append(row)
            visit(index+1,used+row.lots,stored+row.stored,net+row.net,cash+row.cash)
            if row.lots:
                selected.pop()
                by_market[key] -= row.delivered
                by_day[day] -= row.delivered
            if timed_out:
                break

    if lots>=0:
        # A known feasible retain-all option provides an incumbent before any search work.
        if needed is None or needed==0:
            best, best_score = (), (ZERO,0)
        visit(0,0,ZERO,ZERO,ZERO)
    return best,timed_out,visited,round((clock()-started)*1000,3)


def materialize(request, quotes, available, rows, limits, prior, comparison_target=None):
    validation = checks(request,quotes,available,rows,limits)
    if not all(item.satisfied for item in validation):
        raise RuntimeError("Planner found an invalid allocation")
    allocations = []
    gross = costs = cash = received = allocated = saleable = stored = ZERO
    cash_day = request.limits.cash_deadline_days
    for row in rows:
        option, quote = request.destinations[row.index],quotes[row.index]
        verification = quote_lots(row.index,row.lots,option,quote,request.lot_kg,cash_day)
        if row!=verification:
            raise RuntimeError("Planner totals differ from the Decimal reference calculation")
        date = request.plan_date+timedelta(days=option.storage_days)
        paid_on = date+timedelta(days=option.payment_delay_days)
        non_commission = row.costs.total_inr-row.costs.commission_inr
        allocations.append(PlannerAllocation(
            option=row.index,label=option.label,price=quote,allocated_kg=row.allocated,saleable_kg=row.delivered,
            lost_kg=row.allocated-row.delivered,distance_km=option.distance_km,sale_on=date,payment_on=paid_on,
            costs=row.costs,gross_inr=row.gross,net_inr=row.net,cash_by_deadline_inr=row.cash,
            net_per_saleable_kg_inr=rounded(row.net/row.delivered) if row.delivered else None,
            break_even_inr_per_price_unit=price_floor(row.delivered,quote.unit,option.costs.commission_pct,non_commission),
            difference_vs_immediate_net_inr=row.net-comparison_target
                if option.storage_days and comparison_target is not None else None,
            match_immediate_inr_per_price_unit=price_floor(row.delivered,quote.unit,option.costs.commission_pct,
                non_commission,comparison_target) if option.storage_days and comparison_target is not None else None,
        ))
        gross += row.gross
        costs += row.costs.total_inr
        cash += row.cash
        allocated += row.allocated
        saleable += row.delivered
        stored += row.stored
        if option.storage_days+option.payment_delay_days<=cash_day:
            received += row.gross
    net = gross-costs
    profit = prior+net if prior is not None else None
    totals = PlannerTotals(allocated_kg=allocated,retained_kg=available-allocated,lost_kg=allocated-saleable,
        stored_kg=stored,saleable_kg=saleable,gross_inr=gross,costs_inr=costs,net_inr=net,
        received_by_deadline_inr=received,cash_by_deadline_inr=cash,estimated_crop_profit_inr=profit,
        unrecovered_after_plan_inr=max(ZERO,-profit) if profit is not None else None)
    return PlannerPlan(allocations=allocations,totals=totals,constraints=validation,
        explanation=("No produce is assigned to a sale under this allocation." if not rows else
                     "Estimated proceeds are gross revenue less the quoted costs. "
                     "Only buyer receipts due by the cash deadline count toward available cash."))


def comparisons(request, quotes, available, groups, limits, prior):
    result, selected = [], []
    for index, rows in enumerate(groups):
        legal = [row for row in rows if row.lots and (request.limits.required_cash_inr is None or row.cash>=request.limits.required_cash_inr)]
        selected.append(max(legal,key=lambda row:(row.lots,row.net),default=None))
    immediate = max((row.net for row in selected if row and not request.destinations[row.index].storage_days),default=None)
    for index,row in enumerate(selected):
        result.append(PlannerComparison(option=index,label=request.destinations[index].label,quote=quotes[index],
            ranked_plan=materialize(request,quotes,available,(row,),limits,prior,immediate) if row else None,
            reason=None if row else "No positive lot fits these constraints and the cash deadline."))
    return sorted(result,key=lambda item:(item.ranked_plan is None,
        -item.ranked_plan.totals.net_inr if item.ranked_plan else ZERO,item.option)),immediate


def sensitivity(request, quotes, available, rows, limits):
    values = request.sensitivity
    scenarios = (
        ("lower_price","price_delta",-values.lower_price_pct),
        ("base","price_delta",ZERO),
        ("higher_price","price_delta",values.higher_price_pct),
        ("increased_transport","transport_delta",values.transport_increase_pct),
        ("increased_storage","storage_delta",values.storage_increase_pct),
        ("increased_loss","loss_delta",values.additional_loss_points),
        ("delayed_payment","payment_delta",values.additional_payment_days),
    )
    outcomes=[]
    for label,key,change in scenarios:
        adjusted = [quote_lots(row.index,row.lots,request.destinations[row.index],quotes[row.index],
            request.lot_kg,request.limits.cash_deadline_days,
            **({key:change} if key!="loss_delta" or row.stored else {})) for row in rows]
        outcomes.append(PlannerSensitivityResult(scenario=label,change=change,
            net_inr=sum((row.net for row in adjusted),ZERO),cash_by_deadline_inr=sum((row.cash for row in adjusted),ZERO),
            saleable_kg=sum((row.delivered for row in adjusted),ZERO),
            still_feasible=all(item.satisfied for item in checks(request,quotes,available,adjusted,limits))))
    return outcomes


def solve(request, quotes, available, prior=None, context=None, *, clock=perf_counter):
    with localcontext() as decimal:
        decimal.prec=50
        if available//request.lot_kg>MAX_LOTS:
            raise ValueError(f"Choose a lot size that creates at most {MAX_LOTS} lots.")
        lots = int((available-request.limits.minimum_retained_kg)//request.lot_kg)
        if request.limits.minimum_retained_kg>available:
            lots = -1
        limits = market_limits(request.destinations,quotes)
        groups = candidates(request,quotes,lots,limits)
        rows,timed_out,visited,elapsed=enumerate_lots(request,quotes,groups,lots,limits,clock)
        ranked,immediate = comparisons(request,quotes,available,groups,limits,prior)
        plan = materialize(request,quotes,available,rows,limits,prior,immediate) if rows is not None else None
        status = "timed_out" if timed_out else "optimal" if plan is not None else "infeasible"
        note = {
            "optimal":"Highest estimated net proceeds among feasible allocations on the selected lot grid.",
            "infeasible":"No allocation on this lot grid satisfies every constraint.",
            "timed_out":"The search reached its time limit. Any result shown is a checked feasible allocation.",
        }[status]
        return PlannerResult(status=status,plan=plan,comparisons=ranked,
            sensitivity=sensitivity(request,quotes,available,rows,limits) if rows is not None else [],
            available_kg=available,lot_kg=request.lot_kg,assumptions=request,prior_profit_inr=prior,context=context,
            cash_deadline=request.plan_date+timedelta(days=request.limits.cash_deadline_days),
            visited_nodes=visited,search_ms=elapsed,explanation=note,limitations=[
                "Standalone comparisons use the largest feasible single-destination load. Loads can differ across markets.",
                "Fractional stock smaller than a lot remains unallocated. Retained stock is outside the planned paid storage.",
                "Storage, handling and financing are reserved up front. Other charges are paid on sale day.",
                "Payment dates and costs come from your assumptions. Distance is informational and does not generate a transport quote.",
                "Estimated crop profit adds the plan to the entered or recorded season balance and assigns no value to retained stock.",
            ])
