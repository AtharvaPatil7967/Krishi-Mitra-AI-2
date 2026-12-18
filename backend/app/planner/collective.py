"""Minimum-cost divisible loads with identical vehicles and a common delivery day."""
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
from time import monotonic
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import Field, model_validator

from app.environment.api import CHANGE, ERRORS, Picked
from app.environment.records import authorise
from app.farm.auth import connection
from app.finance.service import inventory
from app.planner.contracts import Identifier, PlanDate, PositiveKg, Percent, Rupees
from app.schemas.contracts import Contract

router = APIRouter(prefix="/api/v1", tags=["Collective selling simulation"])
Fare = Annotated[Decimal, Field(ge=0, le=1_000_000_000, decimal_places=2)]


class Shipment(Contract):
    label: Identifier
    crop: Identifier
    quantity: PositiveKg
    unit: Literal["kg","quintal"]
    destination: Identifier
    earliest: PlanDate
    latest: PlanDate
    individual: Fare
    pickup: Fare
    handling: Fare
    percent: Percent | None = None

    @model_validator(mode="after")
    def ordered(self):
        if self.latest < self.earliest:
            raise ValueError("Invalid selling window")
        return self

    @property
    def kg(self):
        return self.quantity * (100 if self.unit=="quintal" else 1)


class CollectivePlan(Contract):
    participants: list[Shipment] = Field(min_length=2,max_length=20)
    capacity_kg: PositiveKg
    vehicles: int = Field(ge=1,le=20,strict=True)
    trips_per_vehicle: int = Field(ge=1,le=10,strict=True)
    fixed: Fare
    per_kg: Rupees
    loading: Fare
    unloading: Fare
    compatible: bool = False


class VehicleLoad(Contract):
    vehicle: int
    trip: int
    kg: Decimal
    cargo: dict[str,Decimal]


class TransportShare(Contract):
    label: str
    cost: Decimal
    saving: Decimal


class TransportComparison(Contract):
    status: Literal["optimal","infeasible","missing_information","timed_out","feasible"]
    reason: str
    source: Literal["manual","first_quantity_from_inventory"] = "manual"
    day: PlanDate | None = None
    total_kg: Decimal | None = None
    loads: list[VehicleLoad] = Field(default_factory=list)
    individual: Decimal | None = None
    shared: Decimal | None = None
    savings: Decimal | None = None
    percent_saved: Decimal | None = None
    allocations: dict[str,list[TransportShare]] = Field(default_factory=dict)
    higher_fixed_cost_total: Decimal | None = None


def split(pool,people,weights):
    # Integer remainders avoid ties caused by rounding repeating decimals.
    paise = int(pool*100)
    units = [int(w*1_000_000) for w in weights]
    denominator = sum(units)
    parts = [divmod(paise*w,denominator) for w in units]
    residual = paise-sum(q for q,_ in parts)
    order = sorted(range(len(parts)),key=lambda i:(-parts[i][1],i))
    shares = []
    for i,p in enumerate(people):
        amount = Decimal(parts[i][0]+int(i in order[:residual]))/100+p.handling+p.pickup
        shares.append(TransportShare(label=p.label,cost=amount,saving=p.individual-amount))
    return shares


def solve(plan, *, clock=monotonic):
    deadline = clock()+0.25
    people = plan.participants
    if len({p.label.casefold() for p in people})!=len(people):
        return TransportComparison(status="missing_information",reason="Use distinct participant labels.")
    if len({p.destination.casefold() for p in people})!=1:
        return TransportComparison(status="infeasible",reason="Destinations differ.")
    day = max(p.earliest for p in people)
    if day>min(p.latest for p in people):
        return TransportComparison(status="infeasible",reason="Selling windows have no common day.")
    if len({p.crop.casefold() for p in people})>1 and not plan.compatible:
        return TransportComparison(status="missing_information",reason="Confirm mixed-crop transport compatibility.")
    weights = {"Equal":[1]*len(people),"By quantity":[p.kg for p in people]}
    custom = [p.percent for p in people]
    if any(x is not None for x in custom):
        if None in custom or sum(custom)!=100:
            return TransportComparison(status="missing_information",reason="Enter every custom share and total exactly 100%.")
        weights["Custom"] = custom
    total = sum(weights["By quantity"])
    count = int((total/plan.capacity_kg).to_integral_value(rounding=ROUND_CEILING))
    if count>plan.vehicles*plan.trips_per_vehicle:
        return TransportComparison(status="infeasible",reason=f"Need {count} trips. Vehicle limits are too low.")
    remaining = {p.label:p.kg for p in people}
    loads = []
    for i in range(count):
        if clock()>deadline:
            return TransportComparison(status="timed_out",reason="Calculation exceeded the local time limit.")
        cargo = {}
        room = plan.capacity_kg
        for label,value in remaining.items():
            if value and room:
                cargo[label] = min(value,room)
                remaining[label] -= cargo[label]
                room -= cargo[label]
        loads.append(VehicleLoad(vehicle=i%plan.vehicles+1,trip=i//plan.vehicles+1,kg=sum(cargo.values()),cargo=cargo))
    def money(value):
        return value.quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)
    def pool(multiplier):
        return money(count*(plan.fixed*multiplier+plan.loading+plan.unloading)+total*plan.per_kg)
    extra = sum(p.pickup+p.handling for p in people)
    shared = pool(1)+extra
    individual = sum(p.individual for p in people)
    allocations = {name:split(pool(1),people,w) for name,w in weights.items()}
    if (any(sum(load.cargo.get(p.label,0) for load in loads)!=p.kg for p in people)
        or any(load.kg>plan.capacity_kg or load.trip>plan.trips_per_vehicle for load in loads)
        or any(sum(row.cost for row in rows)!=shared for rows in allocations.values())):
        raise RuntimeError("Transport reconciliation failed")
    return TransportComparison(status="optimal",reason="Minimum trips for divisible loads and identical vehicles.",
        total_kg=total,day=day,loads=loads,individual=individual,shared=shared,savings=individual-shared,
        percent_saved=money(100*(individual-shared)/individual) if individual else None,
        allocations=allocations,higher_fixed_cost_total=pool(Decimal("1.1"))+extra)


@router.post("/decisions/collective-selling",responses=ERRORS,response_model=TransportComparison)
def simulate(body: CollectivePlan):
    return solve(body)


@router.post("/farm/collective-selling/{farm_id}/{plot_id}/{cycle_id}",dependencies=CHANGE,responses=ERRORS,response_model=TransportComparison)
def simulate_owned(request: Request,pick: Picked,body: CollectivePlan):
    with connection(request,snapshot=True) as db:
        _,_,cycle = authorise(db,pick)
        stock = inventory(db,pick.cycle_id).available_kg
        if not 0<stock<=1_000_000 or body.participants[0].crop.casefold()!=cycle["crop"].casefold():
            raise HTTPException(422,"First crop must match a selected cycle with available inventory up to 1,000,000 kg.")
        body.participants[0] = body.participants[0].model_copy(update={"quantity":stock,"unit":"kg"})
        return solve(body).model_copy(update={"source":"first_quantity_from_inventory"})

