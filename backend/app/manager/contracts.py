"""Typed inputs, evidence and review activities for the farm manager."""
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, SecretStr, model_validator

from app.agents.contracts import Trace
from app.cultivation.contracts import BudgetAnswer, BudgetQuestion, ComparisonInput, ComparisonResult, Selection
from app.farm.contracts import Crop, Region, Stage, Status
from app.finance.contracts import EventDate
from app.forecasting.market_api import ArchivedMarketPair
from app.planner.contracts import PlannerFarmContext, PlannerManualInput, PlannerPlanInput, PlannerResult, PositiveKg
from app.schemas.contracts import Contract, Identifier
from app.schemas.knowledge import EvidenceResult, SchemeResult

Tool = Literal["farm","finance","market","selling","cultivation","budget","knowledge","schemes","health"]
Intent = Literal["review","farm","finance","market","selling","cultivation","budget","knowledge","schemes","health"]
State = Literal["ok","input_needed","no_evidence","unavailable","timed_out","conflict","cancelled"]


class MarketInputs(Contract):
    crop: Crop
    market: Identifier
    variety: Identifier
    grade: Identifier
    observed_on: EventDate
    second_market: Identifier | None = None

    @model_validator(mode="after")
    def markets_differ(self):
        if self.second_market and self.second_market.casefold()==self.market.casefold():
            raise ValueError("Select two different markets.")
        return self


class OwnedSelling(PlannerPlanInput):
    included_inventory_kg: PositiveKg | None = None


class Inputs(Contract):
    message: str = Field(default="",max_length=1000)
    focus: list[Intent] = Field(default_factory=list,max_length=6)
    crop: Crop | None = None
    state: Region | None = None
    market: MarketInputs | None = None
    cultivation: ComparisonInput | None = None
    budget: BudgetQuestion | None = None

    @model_validator(mode="after")
    def task(self):
        if not (self.message or self.focus or self.market or self.cultivation or self.budget or self.selling):
            raise ValueError("Enter a question or choose what to review.")
        return self


class ManualInputs(Inputs):
    selling: PlannerManualInput | None = None


class FarmInputs(Inputs):
    plot_id: UUID | None = None
    selection: Selection
    selling: OwnedSelling | None = None
    cultivation_budget_source: Literal["manual","remaining_cycle"] = "manual"
    budget_question_source: Literal["manual","remaining_cycle"] = "manual"

    @model_validator(mode="after")
    def funding(self):
        for source, inputs in ((self.cultivation_budget_source,self.cultivation),(self.budget_question_source,self.budget)):
            if source=="remaining_cycle" and (not self.selection.cycle_id or inputs is None or inputs.budget_inr is not None):
                raise ValueError("Remaining cycle budget requires an owned cycle and no competing manual amount.")
        return self


class FarmFacts(Contract):
    farm_id: UUID
    farm_name: str
    farm_area_m2: Decimal
    plot_id: UUID | None
    plot_name: str | None
    plot_area_m2: Decimal | None
    cycle_id: UUID | None
    crop: Crop | None
    variety: str | None
    cycle_status: Status | None
    stage: Stage | None
    sowing_date: date | None
    expected_harvest_date: date | None
    state: str | None
    provenance: Literal["farmer_reported_area_normalized_to_m2"] = "farmer_reported_area_normalized_to_m2"


class HealthFacts(Contract):
    crop: Crop
    recorded_stage: Stage
    source: Literal["farmer_reported_crop_cycle"] = "farmer_reported_crop_cycle"
    screening: Literal["research_only"] = "research_only"


Payload = FarmFacts | PlannerFarmContext | Trace | ArchivedMarketPair | PlannerResult | ComparisonResult | BudgetAnswer | EvidenceResult | SchemeResult | HealthFacts


class Finding(Contract):
    tool: Tool
    status: State
    detail: str
    result: Payload | None = None


class Activity(Contract):
    title: str
    reason: str
    category: Literal["information","financial","evidence_gap","expert_review"]
    priority: Literal["before_decision","review","information"]
    source_tool: Tool
    cycle_id: UUID | None = None
    prerequisites: list[str] = Field(default_factory=list)
    review_by: date | None = None
    review_timing: str
    financial_amount_inr: Decimal | None = None
    limitation: str


class WorkflowResult(Contract):
    status: Literal["complete","partial","needs_information","unavailable","timed_out","cancelled","abstained","review_required"]
    mode: Literal["deterministic_local"] = "deterministic_local"
    provider: Literal["disabled_for_workflow"] = "disabled_for_workflow"
    activities: list[Activity]
    tools: list[Finding]
    as_of: datetime
    explanation: str
    persistence: Literal["unsaved_review"] = "unsaved_review"


class Started(Contract):
    event: Literal["started"] = "started"
    cancellation_token: str


class Progress(Contract):
    event: Literal["tool_started","tool_finished"]
    tool: Tool
    status: State | None = None


class Finished(Contract):
    event: Literal["finished"] = "finished"
    result: WorkflowResult


class Cancellation(Contract):
    token: SecretStr = Field(min_length=32,max_length=32)


class CancellationReceipt(Contract):
    status: Literal["received"] = "received"


class ToolAvailability(Contract):
    tool: Tool
    permission: Literal["public","owned","public_or_owned"]
    needs: str
    timeout_seconds: float
    operation: Literal["read_only"] = "read_only"
    evidence: str
    modes: list[Literal["manual","owned"]]


class Capabilities(Contract):
    tools: list[ToolAvailability]
    max_tools: int
    max_parallel: int
    deadline_seconds: float
    weather: Literal["future_interface"] = "future_interface"
    irrigation: Literal["future_interface"] = "future_interface"
