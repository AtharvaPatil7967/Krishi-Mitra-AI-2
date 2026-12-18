"""Selling-planner reference arithmetic and isolated financial-context integration."""
from decimal import Decimal as D
from itertools import count, product
from random import Random
from uuid import uuid4

import pytest

from app.farm.service import today
from app.planner.api import PUBLIC, manual_plan, resolve_quotes
from app.planner.contracts import PlannerManualInput
from app.planner.engine import solve
from test_finance import ROOT, add_stock, env, farm_database, finance_env, finance_grants, post
from test_farm import client, create_tree, register


def destination(name, price, payment=0, days=0, **overrides):
    return {"label":name,"price":{"kind":"manual","destination":name,"amount_inr":str(price),"unit":"INR_PER_KG"},
            "storage_days":days,"payment_delay_days":payment,"costs":{},**overrides}


def example(*destinations, **limits):
    return {"plan_date":today().isoformat(),"produce":{"commodity":"Tomato"},"quantity":"100","quantity_unit":"kg",
            "lot_kg":"10","destinations":list(destinations),"limits":limits,
            "sensitivity":{"lower_price_pct":10,"higher_price_pct":10,"transport_increase_pct":25,
                           "storage_increase_pct":10,"additional_loss_points":20,"additional_payment_days":2}}


def split_case():
    return example(destination("Immediate",10),destination("Stored",20,payment=1,days=2),
                   required_cash_inr=400,max_storage_days=2,storage_capacity_kg=60)


def calculate(data):
    return manual_plan(PlannerManualInput.model_validate(data))


def test_split_cash_due_before_delayed_buyer_and_reports_sensitivity():
    result=calculate(split_case())
    assert result.status=="optimal"
    plan=result.plan
    assert [(row.label,row.allocated_kg) for row in plan.allocations]==[("Immediate",D(40)),("Stored",D(60))]
    assert (plan.totals.net_inr,plan.totals.received_by_deadline_inr,plan.totals.cash_by_deadline_inr)==(1600,400,400)
    assert all(row.satisfied for row in plan.constraints)
    assert len(result.sensitivity)==7
    delayed=next(row for row in result.sensitivity if row.scenario=="delayed_payment")
    assert delayed.net_inr==1600 and delayed.cash_by_deadline_inr==0 and not delayed.still_feasible
    assert plan.allocations[1].difference_vs_immediate_net_inr==200
    assert plan.allocations[1].match_immediate_inr_per_price_unit==D("16.6666")


def test_fixed_cost_paisa_units_variable_storage_and_profit():
    row=destination("Quoted",1250,payment=1,days=3,loss_pct="10",costs={
        "fixed_transport_inr":"10.005","transport_per_kg_inr":"0.1","commission_pct":"2",
        "loading_inr":"1","unloading_inr":"2","other_selling_inr":"3",
        "storage_per_kg_day_inr":"0.1","fixed_storage_inr":"4","extra_handling_inr":"5","financing_inr":"6"})
    row["price"]["unit"]="INR_PER_QUINTAL"
    data=example(row,storage_capacity_kg=100,max_storage_days=3,cash_deadline_days=3)
    data.update(quantity="1",quantity_unit="quintal",prior_crop_cost_inr="1200")
    plan=calculate(data).plan
    item,=plan.allocations
    assert (item.allocated_kg,item.saleable_kg,item.lost_kg)==(100,90,10)
    assert item.gross_inr==1125 and item.costs.total_inr==D("92.51")
    assert item.costs.fixed_transport_inr==D("10.01")
    assert item.costs.storage_inr==34
    assert plan.totals.net_inr==D("1032.49") and plan.totals.estimated_crop_profit_inr==D("-167.51")
    assert plan.totals.received_by_deadline_inr==0 and plan.totals.cash_by_deadline_inr==D("-92.51")


def test_shared_caps_retain_and_hard_infeasibility():
    data=example(destination("Market A",12,market_limit_kg=40),destination("Market B",11),
                 destination("market a",21,days=1,market_limit_kg=50),required_cash_inr=600,
                 max_storage_days=1,storage_capacity_kg=50,daily_transport_capacity_kg=60,minimum_retained_kg=10)
    result=calculate(data)
    assert result.status=="optimal"
    assert sum(row.saleable_kg for row in result.plan.allocations if row.price.market.lower()=="market a")==40
    assert result.plan.totals.retained_kg==10 and result.plan.totals.cash_by_deadline_inr>=600
    data["limits"]["required_cash_inr"]=1000
    result=calculate(data)
    assert result.status=="infeasible" and result.plan is None and result.sensitivity==[]
    data=example(destination("Stored",100,days=1),storage_capacity_kg=0,max_storage_days=1)
    assert calculate(data).plan.totals.retained_kg==100
    data["limits"]["minimum_retained_kg"]=101
    assert calculate(data).status=="infeasible"


def test_zero_price_full_loss_negative_forced_plan_and_timeout():
    result=calculate(example(destination("Zero",0),destination("Storage",99,days=1,loss_pct=100,costs={
        "fixed_transport_inr":25,"fixed_storage_inr":5}),max_storage_days=1,storage_capacity_kg=100))
    assert result.plan.totals.net_inr==0 and not result.plan.allocations
    lost=result.comparisons[-1].ranked_plan.allocations[0]
    assert lost.saleable_kg==0 and lost.costs.total_inr==5 and lost.break_even_inr_per_price_unit is None
    result=calculate(example(destination("Delayed receipt",100,payment=2),required_cash_inr=1))
    assert result.status=="infeasible"
    req=PlannerManualInput.model_validate(split_case())
    tick=count(0,0.2)
    result=solve(req,resolve_quotes(req,None),D(100),clock=lambda:next(tick))
    assert result.status=="timed_out" and result.plan is None
    easy=example(destination("One",10))
    req=PlannerManualInput.model_validate(easy)
    tick=count(0,1)
    result=solve(req,resolve_quotes(req,None),D(100),clock=lambda:next(tick))
    assert result.status=="timed_out" and result.plan.totals.retained_kg==100


def test_solver_matches_independent_exhaustive_small_cases():
    rng=Random(43)
    for _ in range(38):
        prices=[rng.randint(3,18) for _ in range(3)]
        fees=[rng.randint(0,25) for _ in range(3)]
        rates=[rng.randint(0,4) for _ in range(3)]
        minimum=rng.randint(0,170)
        storage=rng.randint(0,4)*10
        trip=rng.randint(2,4)*10
        data=example(*(destination(str(i),prices[i],days=int(i==2),costs={
            "fixed_transport_inr":fees[i],"transport_per_kg_inr":rates[i]},trip_capacity_kg=trip)
            for i in range(3)),required_cash_inr=minimum,storage_capacity_kg=storage,
            daily_transport_capacity_kg=40,max_storage_days=1,minimum_retained_kg=10)
        data["quantity"]="50"
        independent=[]
        for a,b,c in product(range(0,41,10),repeat=3):
            if a+b+c>40 or c>storage or max(a,b,c)>trip:
                continue
            scores=[quantity*(price-rate)-fee if quantity else 0
                    for quantity,price,rate,fee in zip((a,b,c),prices,rates,fees)]
            if scores[0]+scores[1]>=minimum:
                independent.append((sum(scores),-(a+b+c)))
        answer=calculate(data)
        if independent:
            assert answer.status=="optimal"
            assert (answer.plan.totals.net_inr,-answer.plan.totals.allocated_kg)==max(independent)
        else:
            assert answer.status=="infeasible"


@pytest.mark.parametrize("change",["unsupported_unit","negative_cost","missing_payment","too_many_lots","unconfirmed"])
def test_invalid_requests(change):
    data=split_case()
    first=data["destinations"][0]
    if change=="unsupported_unit":
        first["price"]["unit"]="USD"
    if change=="negative_cost":
        first["costs"]["fixed_transport_inr"]="-1"
    if change=="missing_payment":
        del first["payment_delay_days"]
    if change=="too_many_lots":
        data["lot_kg"]="1"
    if change=="unconfirmed":
        first["price"]={"kind":"published","reference_id":str(uuid4()),"confirmed":False}
    with pytest.raises(Exception) as outcome:
        calculate(data)
    assert getattr(outcome.value,"status_code",422)==422


def test_owner_financial_snapshot_insufficient_inventory_and_no_writes(finance_env):
    app,*_=finance_env
    a,b=client(app),client(app)
    for account in (a,b):
        register(account)
    holding,plot,cycle=create_tree(a)
    other_hold,other_plot,_=create_tree(b)
    root=f"{ROOT}/cycles/{cycle['id']}/finance"
    planner=f"{ROOT}/cycles/{cycle['id']}/selling-planner"
    parent={"farm_id":holding["id"],"plot_id":plot["id"]}
    day=today().isoformat()
    add_stock(a,root,occurred_on=day,quantity="1",unit="quintal",damaged="0.2")
    add_stock(a,root,occurred_on=day,quantity="50",unit="kg")
    assert post(a,root+"/budget",allocated_inr="40",expected_revision=0).status_code==200
    assert post(a,root+"/expenses",category="seeds",amount_inr="15",occurred_on=day).status_code==200
    sale=post(a,root+"/sales",occurred_on=day,quantity="30",unit="kg",unit_price_inr="5",price_unit="kg",
              transport_inr="10",initial_payment={"occurred_on":day,"amount_inr":"50"})
    assert sale.status_code==200,sale.text
    snapshot=a.get(planner,params=parent)
    assert snapshot.status_code==200,snapshot.text
    facts=snapshot.json()
    assert tuple(D(facts[field]) for field in ("harvested_kg","saleable_harvest_kg","available_kg","sold_kg",
                 "received_payments_inr","outstanding_inr","allocated_budget_inr","recorded_profit_inr"))==(150,130,100,30,50,100,40,125)
    endpoints=["/summary","/expenses","/harvests","/inventory","/transactions","/sales",
               f"/sales/{sale.json()['id']}/payments"]
    before={suffix:a.get(root+suffix).json() for suffix in endpoints}
    data=split_case()
    del data["quantity"],data["quantity_unit"]
    data["produce"]["commodity"]=cycle["crop"]
    data.update(parent)
    good=a.post(planner,json=data)
    assert good.status_code==200,good.text
    assert D(good.json()["plan"]["totals"]["estimated_crop_profit_inr"])==1725
    assert a.post(planner,json={**data,"included_inventory_kg":"101"}).status_code==409
    assert a.post(planner,json=data,headers={"Origin":"https://invalid.example"}).status_code==403
    assert b.get(planner,params=parent).status_code==404
    assert b.post(planner,json=data).status_code==404
    forged={**parent,"plot_id":other_plot["id"]}
    assert a.get(planner,params=forged).status_code==404
    assert a.post(planner,json={**data,"farm_id":other_hold["id"]}).status_code==404
    anonymous=client(app)
    assert anonymous.get(planner,params=parent).status_code==401
    assert {suffix:a.get(root+suffix).json() for suffix in endpoints}==before
    assert a.get(planner,params=parent).json()==facts
