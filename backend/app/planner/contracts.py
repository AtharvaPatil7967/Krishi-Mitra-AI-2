"""Typed what-if plans. Currency is INR and transport/storage capacities are kg."""
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, HttpUrl, model_validator

from app.schemas.contracts import Contract, Identifier

Kg = Annotated[Decimal, Field(ge=0, le=1_000_000, decimal_places=6)]
PositiveKg = Annotated[Decimal, Field(gt=0, le=1_000_000, decimal_places=6)]
Rupees = Annotated[Decimal, Field(ge=0, le=1_000_000_000, decimal_places=4)]
Percent = Annotated[Decimal, Field(ge=0, le=100, decimal_places=4)]
PlanDate = Annotated[date, Field(ge=date(1900,1,1), le=date(2100,12,31))]
StorageDays = Annotated[int, Field(ge=0, le=90, strict=True)]
PayDays = Annotated[int, Field(ge=0, le=120, strict=True)]
PriceUnit = Literal["INR_PER_KG","INR_PER_QUINTAL"]
MAX_LOTS = 40


class PlannerProduce(Contract):
    commodity: Identifier
    variety: Identifier | None = None
    grade: Identifier | None = None


class PlannerManualPrice(Contract):
    kind: Literal["manual"]
    destination: Identifier
    amount_inr: Rupees
    unit: PriceUnit


class PlannerReferencePrice(Contract):
    kind: Literal["archive", "published"]
    reference_id: UUID
    confirmed: Literal[True]


PlannerPrice = Annotated[PlannerManualPrice | PlannerReferencePrice, Field(discriminator="kind")]


class PlannerCosts(Contract):
    fixed_transport_inr: Rupees = Decimal(0)
    transport_per_kg_inr: Rupees = Decimal(0)
    loading_inr: Rupees = Decimal(0)
    unloading_inr: Rupees = Decimal(0)
    commission_pct: Percent = Decimal(0)
    other_selling_inr: Rupees = Decimal(0)
    fixed_storage_inr: Rupees = Decimal(0)
    storage_per_kg_day_inr: Rupees = Decimal(0)
    extra_handling_inr: Rupees = Decimal(0)
    financing_inr: Rupees = Decimal(0)


class PlannerDestination(Contract):
    label: Identifier
    price: PlannerPrice
    storage_days: StorageDays = 0
    payment_delay_days: PayDays
    loss_pct: Percent = Decimal(0)
    costs: PlannerCosts
    market_limit_kg: Kg | None = None
    trip_capacity_kg: Kg | None = None
    distance_km: Annotated[Decimal, Field(ge=0, le=10000, decimal_places=3)] | None = None

    @model_validator(mode="after")
    def timing(self):
        if isinstance(self.price, PlannerReferencePrice) and self.storage_days:
            raise ValueError("Enter an explicit manual price for a delayed sale.")
        if not self.storage_days and any((
            self.loss_pct,self.costs.fixed_storage_inr,self.costs.storage_per_kg_day_inr,
            self.costs.extra_handling_inr,self.costs.financing_inr,
        )):
            raise ValueError("Loss and storage costs apply only to delayed sales.")
        return self


class PlannerLimits(Contract):
    minimum_retained_kg: Kg = Decimal(0)
    storage_capacity_kg: Kg = Decimal(0)
    max_storage_days: StorageDays = 0
    daily_transport_capacity_kg: Kg | None = None
    required_cash_inr: Rupees | None = None
    cash_deadline_days: PayDays = 0


class PlannerSensitivityInput(Contract):
    lower_price_pct: Percent
    higher_price_pct: Percent
    transport_increase_pct: Percent
    storage_increase_pct: Percent
    additional_loss_points: Percent
    additional_payment_days: Annotated[int, Field(ge=0,le=60,strict=True)]


class PlannerPlanInput(Contract):
    produce: PlannerProduce
    plan_date: PlanDate
    lot_kg: PositiveKg
    limits: PlannerLimits
    destinations: list[PlannerDestination] = Field(min_length=1,max_length=6)
    sensitivity: PlannerSensitivityInput
    time_limit_ms: Annotated[int,Field(ge=10,le=750,strict=True)] = 300


class PlannerManualInput(PlannerPlanInput):
    quantity: PositiveKg
    quantity_unit: Literal["kg","quintal"]
    prior_crop_cost_inr: Rupees | None = None

    @model_validator(mode="after")
    def quantity_bound(self):
        if self.quantity_unit=="quintal" and self.quantity*100>1_000_000:
            raise ValueError("Available stock must be at most one million kg.")
        return self


class PlannerFarmInput(PlannerPlanInput):
    farm_id: UUID
    plot_id: UUID
    included_inventory_kg: PositiveKg | None = None


class PlannerQuote(Contract):
    source: Literal["manual_assumption","archived_what_if","published_confirmed"]
    market: Identifier
    market_id: Identifier | None = None
    state: Identifier | None = None
    district: Identifier | None = None
    produce: PlannerProduce
    amount_inr: Decimal
    unit: PriceUnit
    observed_on: date | None = None
    retrieved_at: datetime | None = None
    published_at: datetime | None = None
    reference_id: UUID | None = None
    source_id: UUID | None = None
    source_url: HttpUrl | None = None
    rights: str | None = None


class PlannerFarmContext(Contract):
    farm_id: UUID
    farm_name: str
    plot_id: UUID
    plot_name: str
    cycle_id: UUID
    cycle_status: str
    crop: str
    variety: str | None
    harvested_kg: Decimal
    saleable_harvest_kg: Decimal
    sold_kg: Decimal
    available_kg: Decimal
    cultivation_expenses_inr: Decimal
    selling_expenses_inr: Decimal
    recorded_sales_inr: Decimal
    received_payments_inr: Decimal
    outstanding_inr: Decimal
    allocated_budget_inr: Decimal | None
    remaining_budget_inr: Decimal | None
    unrecovered_inr: Decimal
    recorded_profit_inr: Decimal
    source: Literal["derived_from_farmer_reported_records"] = "derived_from_farmer_reported_records"


class PlannerCostBreakdown(Contract):
    fixed_transport_inr: Decimal
    variable_transport_inr: Decimal
    loading_inr: Decimal
    unloading_inr: Decimal
    commission_inr: Decimal
    other_selling_inr: Decimal
    storage_inr: Decimal
    extra_handling_inr: Decimal
    financing_inr: Decimal
    total_inr: Decimal


class PlannerAllocation(Contract):
    option: int
    label: str
    price: PlannerQuote
    allocated_kg: Decimal
    saleable_kg: Decimal
    lost_kg: Decimal
    distance_km: Decimal | None
    sale_on: date
    payment_on: date
    costs: PlannerCostBreakdown
    gross_inr: Decimal
    net_inr: Decimal
    cash_by_deadline_inr: Decimal
    net_per_saleable_kg_inr: Decimal | None
    break_even_inr_per_price_unit: Decimal | None
    difference_vs_immediate_net_inr: Decimal | None = None
    match_immediate_inr_per_price_unit: Decimal | None = None


class PlannerConstraintResult(Contract):
    label: str
    actual: Decimal
    limit: Decimal
    unit: Literal["kg","days","INR"]
    relation: Literal["at_most","at_least"]
    satisfied: bool


class PlannerTotals(Contract):
    allocated_kg: Decimal
    retained_kg: Decimal
    lost_kg: Decimal
    saleable_kg: Decimal
    stored_kg: Decimal
    gross_inr: Decimal
    costs_inr: Decimal
    net_inr: Decimal
    received_by_deadline_inr: Decimal
    cash_by_deadline_inr: Decimal
    estimated_crop_profit_inr: Decimal | None
    unrecovered_after_plan_inr: Decimal | None


class PlannerPlan(Contract):
    allocations: list[PlannerAllocation]
    totals: PlannerTotals
    constraints: list[PlannerConstraintResult]
    explanation: str


class PlannerComparison(Contract):
    option: int
    label: str
    quote: PlannerQuote
    ranked_plan: PlannerPlan | None
    reason: str | None


class PlannerSensitivityResult(Contract):
    scenario: Literal["lower_price","base","higher_price","increased_transport","increased_storage","increased_loss","delayed_payment"]
    change: Decimal
    net_inr: Decimal
    cash_by_deadline_inr: Decimal
    saleable_kg: Decimal
    still_feasible: bool


class PlannerResult(Contract):
    status: Literal["optimal","infeasible","timed_out"]
    plan: PlannerPlan | None
    comparisons: list[PlannerComparison]
    sensitivity: list[PlannerSensitivityResult]
    available_kg: Decimal
    lot_kg: Decimal
    assumptions: PlannerPlanInput
    prior_profit_inr: Decimal | None
    context: PlannerFarmContext | None
    cash_deadline: date
    visited_nodes: int
    search_ms: float
    explanation: str
    limitations: list[str]
    persistence: Literal["unsaved_what_if"] = "unsaved_what_if"
