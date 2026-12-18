"""Farmer-entered assumptions and read-only planning results."""
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, model_validator

from app.farm.contracts import Area, Crop, Region, Unit as AreaUnit
from app.finance.calculations import KG_PER_UNIT
from app.finance.contracts import Category, EventDate, NonnegativeMoney, NonnegativeQuantity, Percentage, Unit
from app.planner.contracts import PlannerPrice, PlannerQuote
from app.schemas.contracts import Contract, Identifier
from app.schemas.knowledge import Evidence, Scheme

Feasibility = Literal["feasible", "infeasible", "insufficient_information"]
CostCategory = Category | Literal["land_preparation", "harvesting"]
SEASONS = Literal["kharif", "rabi", "summer", "other"]


class Land(Contract):
    amount: Area
    unit: AreaUnit


class AvailableLand(Contract):
    amount: NonnegativeQuantity
    unit: AreaUnit


class Season(Contract):
    name: SEASONS
    starts_on: EventDate
    ends_on: EventDate

    @model_validator(mode="after")
    def chronology(self):
        if not 0 <= (self.ends_on-self.starts_on).days <= 366:
            raise ValueError("The season must end within 366 days after it starts.")
        return self


class Resources(Contract):
    water_litres: NonnegativeQuantity | None = None
    labour_hours: NonnegativeQuantity | None = None
    storage_kg: NonnegativeQuantity | None = None


class Quantity(Contract):
    amount: NonnegativeQuantity
    unit: Unit


class Candidate(Contract):
    crop: Crop
    variety: Identifier | None = None
    grade: Identifier | None = None
    land: Land
    yield_total: Quantity | None = None
    saleable_before_storage: Quantity | None = None
    storage_loss_pct: Percentage | None = None
    resources: Resources
    costs_inr: dict[CostCategory, NonnegativeMoney] | None = Field(default=None,max_length=13)
    price: PlannerPrice | None = None

    @model_validator(mode="after")
    def stock(self):
        if self.yield_total is not None and self.saleable_before_storage is not None:
            harvested=self.yield_total
            saleable=self.saleable_before_storage
            if saleable.amount*KG_PER_UNIT[saleable.unit]>harvested.amount*KG_PER_UNIT[harvested.unit]:
                raise ValueError("Saleable quantity cannot exceed harvested quantity.")
        return self


class Sensitivity(Contract):
    price_down_pct: Percentage
    price_up_pct: Percentage
    yield_down_pct: Percentage
    yield_up_pct: Percentage
    cultivation_up_pct: Percentage
    transportation_up_pct: Percentage
    additional_loss_points: Percentage


class ComparisonInput(Contract):
    season: Season
    available_land: AvailableLand | None = None
    budget_inr: NonnegativeMoney | None = None
    resources: Resources
    candidates: list[Candidate] = Field(min_length=1,max_length=5)
    sensitivity: Sensitivity
    state: Region | None = None


class Selection(Contract):
    farm_id: UUID
    cycle_id: UUID | None = None
    historical_cycle_ids: list[UUID] = Field(default_factory=list,max_length=3)

    @model_validator(mode="after")
    def unique(self):
        keys=[key for key in [self.cycle_id,*self.historical_cycle_ids] if key is not None]
        if len(set(keys)) != len(keys):
            raise ValueError("Select each crop cycle once.")
        return self


class OwnedComparisonInput(ComparisonInput):
    selection: Selection
    budget_source: Literal["manual","remaining_cycle"] = "manual"

    @model_validator(mode="after")
    def budget_selection(self):
        if self.budget_source=="remaining_cycle" and (self.selection.cycle_id is None or self.budget_inr is not None):
            raise ValueError("Select a current crop cycle and leave the manual budget blank.")
        return self


class RecordedEconomics(Contract):
    cycle_id: UUID
    crop: Crop
    status: Literal["planned","active","completed","archived"]
    sowing_date: date
    budget_inr: Decimal | None
    expenditure_inr: Decimal
    remaining_budget_inr: Decimal | None
    cultivation_cost_inr: Decimal
    selling_cost_inr: Decimal
    harvested_kg: Decimal
    sold_kg: Decimal
    gross_sales_inr: Decimal
    outstanding_payments_inr: Decimal


class PlotContext(Contract):
    farm_name: str
    plot_name: str
    land_m2: Decimal
    uncommitted_land_m2: Decimal
    overlapping_cycles: int
    state: str | None
    soil: str | None
    irrigation: str | None
    current: RecordedEconomics | None = None
    history: list[RecordedEconomics]
    provenance: Literal["derived_from_farmer_reported_records"] = "derived_from_farmer_reported_records"


class Constraint(Contract):
    resource: Literal["land_m2","water_litres","labour_hours","storage_kg","budget_inr"]
    required: Decimal | None
    available: Decimal | None
    status: Feasibility


class Economics(Contract):
    harvested_kg: Decimal | None
    saleable_kg: Decimal | None
    cultivation_inr: Decimal | None
    selling_inr: Decimal | None
    investment_inr: Decimal | None
    gross_inr: Decimal | None
    selling_proceeds_inr: Decimal | None
    profit_inr: Decimal | None
    roi_pct: Decimal | None
    break_even_inr: Decimal | None
    break_even_unit: Unit
    production_cost_per_kg: Decimal | None
    shortfall_inr: Decimal | None
    remaining_budget_inr: Decimal | None
    budget: Constraint


class SensitivityRow(Contract):
    case: Literal["base","lower_price","higher_price","lower_yield","higher_yield","higher_cultivation",
                  "higher_transport","higher_storage_loss","combined_adverse"]
    result: Economics
    profit_change_inr: Decimal | None


class CandidateResult(Contract):
    option: int
    assumptions: Candidate
    price: PlannerQuote | None
    economics: Economics
    resource_status: Feasibility
    constraints: list[Constraint]
    agronomy: Literal["review_required","insufficient_information"]
    financial_rank: int | None = None
    missing: list[str]
    evidence: list[Evidence]
    sensitivity: list[SensitivityRow]
    explanation: str


class ComparisonResult(Contract):
    season: Season
    candidates: list[CandidateResult]
    budget_source: Literal["manual","remaining_cycle"]
    context: PlotContext | None
    evidence_status: Literal["reviewed","insufficient_evidence","unavailable"]
    limitations: list[str]
    persistence: Literal["unsaved_what_if"] = "unsaved_what_if"


Activity = Literal["compare_mulch_materials","compare_irrigation_regimes"]


class ActivityAssumption(Contract):
    activity: Activity
    cost_inr: NonnegativeMoney | None = None
    resources: Resources


class BudgetQuestion(Contract):
    question: Annotated[str,Field(min_length=5,max_length=360)]
    crop: Crop
    state: Region | None = None
    budget_inr: NonnegativeMoney | None = None
    resources: Resources
    options: list[ActivityAssumption] = Field(default_factory=list,max_length=2)

    @model_validator(mode="after")
    def unique_options(self):
        if len({item.activity for item in self.options})!=len(self.options):
            raise ValueError("Select each activity once.")
        return self


class OwnedBudgetQuestion(BudgetQuestion):
    selection: Selection
    budget_source: Literal["manual","remaining_cycle"] = "manual"

    @model_validator(mode="after")
    def budget_selection(self):
        if self.budget_source=="remaining_cycle" and (self.selection.cycle_id is None or self.budget_inr is not None):
            raise ValueError("Select a current crop cycle and leave the manual budget blank.")
        return self


class BudgetOption(Contract):
    activity: Activity
    label: str
    cost_inr: Decimal | None
    budget_feasibility: Feasibility
    resource_feasibility: Feasibility
    checks: list[Constraint]
    evidence: list[Evidence]


class BudgetAnswer(Contract):
    status: Literal["feasible_options","infeasible_options","insufficient_information","insufficient_evidence",
                    "unsupported_request","evidence_unavailable","reviewed_references"]
    crop: Crop
    explanation: str
    missing: list[str]
    review_steps: list[str]
    evidence: list[Evidence]
    schemes: list[Scheme]
    options: list[BudgetOption]
    mode: Literal["deterministic_local"] = "deterministic_local"
