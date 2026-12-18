"""Reproduce synthetic planner results and CPU measurements without connecting to PostgreSQL."""
from ctypes import Structure, byref, c_size_t, c_ulong, c_void_p, sizeof
from decimal import Decimal
from itertools import product
import json
from pathlib import Path
import platform
from random import Random
from statistics import median
import sys
from time import perf_counter

from scipy import __version__ as scipy_version
from scipy.optimize import Bounds, LinearConstraint, milp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"backend"))
from app.planner.contracts import PlannerManualInput, PlannerQuote
from app.planner.engine import solve

SENSITIVITY = dict(lower_price_pct=10,higher_price_pct=10,transport_increase_pct=10,
                   storage_increase_pct=10,additional_loss_points=5,additional_payment_days=7)


def working_set():
    if platform.system() != "Windows":
        return None

    from ctypes import WinDLL

    class Counters(Structure):
        _fields_ = [("size",c_ulong),("faults",c_ulong),("peak",c_size_t),("current",c_size_t),
                    ("reserved",c_size_t*6)]

    get_process = WinDLL("kernel32").GetCurrentProcess
    get_process.restype = c_void_p
    get_memory = WinDLL("psapi").GetProcessMemoryInfo
    get_memory.argtypes = (c_void_p,c_void_p,c_ulong)
    data = Counters()
    data.size = sizeof(data)
    return data.peak if get_memory(get_process(),byref(data),data.size) else None


def fixture(prices, fixed, rates, days, payments, limits=None, lots=5, budget=300):
    request = PlannerManualInput.model_validate(dict(plan_date="2026-12-16",produce=dict(commodity="Synthetic crop"),
        lot_kg=10,quantity=lots*10,quantity_unit="kg",time_limit_ms=budget,sensitivity=SENSITIVITY,limits=limits or {},
        destinations=[
            dict(label=f"Option {i+1}",price=dict(kind="manual",destination=f"Synthetic market {i+1}",
                 amount_inr=unit,unit="INR_PER_KG"),storage_days=day,payment_delay_days=delay,
                 costs=dict(fixed_transport_inr=fare,transport_per_kg_inr=rate))
            for i,(unit,fare,rate,day,delay) in enumerate(zip(prices,fixed,rates,days,payments))]))
    quotes = [PlannerQuote(source="manual_assumption",market=d.price.destination,produce=request.produce,
                            amount_inr=d.price.amount_inr,unit=d.price.unit) for d in request.destinations]
    return request, quotes


def reference(lots, prices, fixed, rates, immediate, storage_limit, minimum_cash):
    # An independent Cartesian-grid reference with a single storage group and no spoilage.
    def score(vector):
        net=Decimal(0)
        cash=Decimal(0)
        if sum(vector)>lots or sum(n for n,now in zip(vector,immediate) if not now)>storage_limit:
            return None
        for i,quantity in enumerate(vector):
            if quantity:
                expense=Decimal(fixed[i]+10*quantity*rates[i])
                gross=Decimal(10*quantity*prices[i])
                net+=gross-expense
                if immediate[i]:
                    cash+=gross-expense
        return (net,-sum(vector)) if cash>=minimum_cash else None

    scores=(score(vector) for vector in product(range(lots+1),repeat=len(prices)))
    return max((value for value in scores if value is not None),default=None), score


def compare_references():
    rng=Random(4272)
    results={"exhaustive_agreements":0,"milp_agreements":0,"feasible":0,"infeasible":0,"selected_constraints_checked":0}
    for _ in range(60):
        prices = [rng.randint(2,20) for _ in range(3)]
        fixed = [rng.randint(0,50) for _ in range(3)]
        rates = [rng.randint(0,5) for _ in range(3)]
        storage = rng.randint(0,5)
        cash = rng.randint(1,400)
        req, quotes = fixture(prices,fixed,rates,[0,0,2],[0,0,1],dict(
            max_storage_days=2,storage_capacity_kg=storage*10,required_cash_inr=cash))
        answer=solve(req,quotes,req.quantity)
        expected, score=reference(5,prices,fixed,rates,[True,True,False],storage,cash)

        # x are whole lots and y are trip activations. Inputs are exact integer paise.
        unit = [1000*(price-rate) for price,rate in zip(prices,rates)]
        fee = [100*value for value in fixed]
        matrix=[[1,1,1,0,0,0],[0,0,1,0,0,0],[unit[0],unit[1],0,-fee[0],-fee[1],0]]
        low=[-float("inf"),-float("inf"),cash*100]
        high=[5,storage,float("inf")]
        for i in range(3):
            link=[0]*6
            link[i],link[i+3]=1,-5
            matrix.append(link)
            low.append(-float("inf"))
            high.append(0)
            reverse=[0]*6
            reverse[i],reverse[i+3]=-1,1
            matrix.append(reverse)
            low.append(-float("inf"))
            high.append(0)
        scipy=milp([-value for value in unit]+fee,integrality=[1]*6,
            bounds=Bounds([0]*6,[5,5,5,1,1,1]),constraints=LinearConstraint(matrix,low,high),
            options={"time_limit":0.5,"mip_rel_gap":0})
        if expected is None:
            assert answer.status=="infeasible" and scipy.status==2
            results["infeasible"]+=1
        else:
            assert answer.status=="optimal" and scipy.status==0
            assert all(abs(value-round(value))<1e-7 for value in scipy.x)
            checked=score([round(value) for value in scipy.x[:3]])
            assert checked is not None and checked[0]==expected[0]
            assert (answer.plan.totals.net_inr,-answer.plan.totals.allocated_kg/10)==expected
            assert all(item.satisfied for item in answer.plan.constraints)
            total=answer.plan.totals
            assert total.retained_kg+total.saleable_kg+total.lost_kg==req.quantity
            assert total.gross_inr-total.costs_inr==total.net_inr
            results["selected_constraints_checked"]+=len(answer.plan.constraints)
            results["feasible"]+=1
        results["exhaustive_agreements"]+=1
        results["milp_agreements"]+=1
    return results


def performance():
    stats=[]
    for markets in (1,3,6):
        req, quotes=fixture(list(range(10,10+markets)),[12]*markets,[1]*markets,list(range(markets)),[1]*markets,
            dict(max_storage_days=5,storage_capacity_kg=200),lots=20)
        calculations, searches, statuses=[],[],[]
        for _ in range(9):
            start=perf_counter()
            plan=solve(req,quotes,req.quantity)
            calculations.append((perf_counter()-start)*1000)
            searches.append(plan.search_ms)
            statuses.append(plan.status)
        stats.append(dict(markets=markets,sale_dates=markets,whole_lots=20,samples=len(calculations),
            calculation_median_ms=round(median(calculations),3),calculation_max_ms=round(max(calculations),3),
            solver_median_ms=round(median(searches),3),optimal=statuses.count("optimal"),timeouts=statuses.count("timed_out")))
    req,quotes=fixture([12]*6,[0]*6,[0]*6,[0]*6,[0]*6,lots=40,budget=10)
    answer=solve(req,quotes,req.quantity)
    assert answer.status=="timed_out" and answer.plan and all(check.satisfied for check in answer.plan.constraints)
    timeout=dict(status=answer.status,limit_ms=10,measured_ms=answer.search_ms,incumbent_verified=True,nodes=answer.visited_nodes)
    return stats,timeout


def main():
    stats, timeout = performance()
    peak=working_set()
    verification=compare_references()
    output=dict(python=platform.python_version(),scipy=scipy_version,os=platform.system(),comparison=verification,
                timings=stats,timeout=timeout,performance_process_peak_bytes=peak,total_process_peak_bytes=working_set())
    directory=ROOT/".local/evaluations/phase-g-part2"
    directory.mkdir(parents=True,exist_ok=True)
    (directory/"benchmark.json").write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(output,indent=2))


if __name__=="__main__":
    main()
