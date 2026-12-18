from decimal import Decimal
from itertools import product
from uuid import uuid4

import pytest
from pydantic import ValidationError
from app.planner.collective import CollectivePlan, solve
from test_environment import private
from test_farm import client, env, farm_database, register
from app.farm.service import today


def example(quantities=(1,3),**changes):
    people=[dict(label=str(i),crop="potato",quantity=q,unit="kg",destination="Pune",
                 earliest="2026-12-01",latest="2026-12-03",individual=1 if i==0 else 99,
                 pickup=0,handling=0) for i,q in enumerate(quantities)]
    return CollectivePlan(**{**dict(participants=people,capacity_kg=4,vehicles=2,trips_per_vehicle=3,
        fixed="10.01",per_kg="0.50",loading=1,unloading=2),**changes})


def test_reference():
    for quantities in product(range(1,6),repeat=2):
        for capacity in range(1,7):
            plan=example(quantities,capacity_kg=capacity)
            result=solve(plan)
            # Independent enumeration of the two vehicles' trip counts.
            costs=[Decimal("13.01")*(a+b)+Decimal("0.50")*sum(quantities)
                   for a,b in product(range(4),repeat=2) if (a+b)*capacity>=sum(quantities)]
            if not costs:
                assert result.status=="infeasible"
                continue
            assert result.status=="optimal" and result.shared==min(costs)
            assert all(load.kg<=capacity and load.trip<=3 for load in result.loads)
            for person in plan.participants:
                assert sum(row.cargo.get(person.label,0) for row in result.loads)==person.quantity
            for shares in result.allocations.values():
                assert sum(row.cost for row in shares)==result.shared


def test_allocation():
    result=solve(example())
    assert result.allocations["Equal"][0].cost==Decimal("7.51")
    assert result.allocations["By quantity"][0].cost==Decimal("3.75")
    assert result.savings>0 and result.allocations["Equal"][0].saving<0
    plan=example([1,2,3,4,5],fixed=300)
    for p in plan.participants:
        p.percent=Decimal(20)
    plan.participants[0].pickup=Decimal("4")
    result=solve(plan)
    assert len(result.loads)==4 and result.savings<0
    assert sum(x.cost for x in result.allocations["Custom"])==result.shared
    plan.participants[0].percent=Decimal(0)
    assert solve(plan).status=="missing_information"


def test_constraints():
    plan=example()
    plan.participants[1].crop="onion"
    assert solve(plan).status=="missing_information"
    plan.compatible=True
    assert solve(plan).status=="optimal"
    assert solve(plan,clock=iter([0,1]).__next__).status=="timed_out"
    plan.participants[0].destination="Other"
    assert solve(plan).status=="infeasible"
    plan.participants[0].destination="Pune"
    plan.participants[1].earliest=plan.participants[1].latest
    plan.participants[0].latest=plan.participants[0].earliest
    assert solve(plan).status=="infeasible"
    data=example().model_dump()
    data["participants"][0]["unit"]="bag"
    with pytest.raises(ValidationError):
        CollectivePlan.model_validate(data)


def test_owned_transport(private):
    app,owner,pick,root=private
    path=root.replace("/environment/","/collective-selling/")
    finance="/api/v1/farm/cycles/"+pick["cycle_id"]+"/finance"
    body=example().model_dump(mode="json")
    assert owner.post(finance+"/harvests",json=dict(request_id=str(uuid4()),occurred_on=today().isoformat(),
        quantity="4",unit="kg")).status_code==200
    before=owner.get(finance+"/summary").json()
    response=owner.post(path,json=body)
    assert Decimal(response.json()["total_kg"])==7
    assert owner.get(finance+"/summary").json()==before
    other=client(app)
    register(other)
    assert other.post(path,json=body).status_code==404

