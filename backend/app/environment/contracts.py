"""Typed phase H inputs, assumptions and private record views."""
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, model_validator

from app.farm.contracts import Area, Crop, Stage, Unit
from app.finance.contracts import EventDate, NonnegativeMoney, NonnegativeQuantity, Percentage
from app.schemas.contracts import Contract, RiskSignal, WeatherResponse

ShortText = Annotated[str, Field(max_length=500)]
Method = Literal["drip","sprinkler","surface","manual","other"]
Measure = Literal["litre","m3"]
Millimetres = Annotated[Decimal, Field(ge=0, le=10000, decimal_places=4)]
Efficiency = Annotated[Decimal, Field(gt=0, le=100, decimal_places=4)]


class Land(Contract):
    amount: Area
    unit: Unit


class Volume(Contract):
    amount: NonnegativeQuantity
    unit: Measure


class EnvironmentalCosts(Contract):
    per_m3_inr: NonnegativeMoney
    electricity_inr: NonnegativeMoney
    fuel_inr: NonnegativeMoney
    labour_inr: NonnegativeMoney
    other_inr: NonnegativeMoney


class DailyCredit(Contract):
    effective_rain_mm: Millimetres
    net_irrigation_mm: Millimetres


class Bucket(Contract):
    initial_water_mm: Millimetres
    capacity_mm: Annotated[Decimal, Field(gt=0, le=1000, decimal_places=4)]
    daily_credits: list[DailyCredit] = Field(min_length=1,max_length=31)

    @model_validator(mode="after")
    def initial(self):
        if self.initial_water_mm>self.capacity_mm:
            raise ValueError("Initial root-zone water cannot exceed the entered storage limit.")
        return self


class EnvironmentalScenario(Contract):
    label: str = Field(min_length=1,max_length=80)
    days: int = Field(ge=1,le=31,strict=True)
    reference_et_mm_per_day: Millimetres | None = None
    coefficient: Annotated[Decimal, Field(gt=0,le=3,decimal_places=4)] | None=None
    rainfall_mm: Millimetres | None = None
    effective_rain_mm: Millimetres | None = None
    net_irrigation_already_applied: Volume | None = None
    efficiency_percent: Efficiency | None = None
    available_water: Volume | None = None
    costs: EnvironmentalCosts | None = None
    bucket: Bucket | None = None

    @model_validator(mode="after")
    def distinct_credits(self):
        if self.bucket:
            if self.effective_rain_mm is not None or self.net_irrigation_already_applied is not None:
                raise ValueError("Enter daily credits or whole-period credits once.")
            if len(self.bucket.daily_credits)!=self.days:
                raise ValueError("Enter one rainfall and irrigation credit for each plan day.")
        effective=sum(x.effective_rain_mm for x in self.bucket.daily_credits) if self.bucket else self.effective_rain_mm
        if self.rainfall_mm is not None and effective is not None and effective>self.rainfall_mm:
            raise ValueError("Effective rainfall cannot exceed total rainfall.")
        return self


class Plan(Contract):
    crop: Crop
    stage: Stage = "unknown"
    area: Land | None = None
    method: Method | None = None
    budget_inr: NonnegativeMoney | None = None
    scenarios: list[EnvironmentalScenario] = Field(min_length=1,max_length=4)


class EnvironmentalSelection(Contract):
    farm_id: UUID
    plot_id: UUID
    cycle_id: UUID


class FarmPlan(Plan):
    selection: EnvironmentalSelection
    budget_source: Literal["manual","recorded_remaining"] = "manual"

    @model_validator(mode="after")
    def distinct_budget(self):
        if self.budget_source=="recorded_remaining" and self.budget_inr is not None:
            raise ValueError("Choose manual budget or recorded remaining budget.")
        return self


class Balance(Contract):
    final_water_mm: Decimal
    overflow_mm: Decimal
    supplemental_net_mm: Decimal
    initial_water_mm: Decimal


class ScenarioResult(Contract):
    label: str
    assumptions: EnvironmentalScenario
    etc_mm: Decimal | None
    crop_water_l: Decimal | None
    net_required_l: Decimal | None
    gross_required_l: Decimal | None
    available_l: Decimal | None
    shortfall_l: Decimal | None
    estimated_cost_inr: Decimal | None
    budget_inr: Decimal | None
    budget_shortfall_inr: Decimal | None
    water_status: Literal["fits","exceeds","insufficient_information"]
    budget_status: Literal["fits","exceeds","insufficient_information"]
    balance: Balance | None
    missing: list[str]


class WaterResult(Contract):
    crop: Crop
    stage: Stage
    area_m2: Decimal | None
    area_source: Literal["farmer_assumption","recorded_crop_or_plot","unavailable"]
    budget_source: Literal["manual","recorded_remaining"]
    method: Method | None
    scenarios: list[ScenarioResult]
    provenance: Literal["manual_research_assumptions"] = "manual_research_assumptions"
    limitations: list[str]


class WeatherView(Contract):
    availability: Literal["available","stale","missing","provider_disabled"]
    data_type: Literal["forecast_model","historical_reanalysis","offline_replay","farmer_reported"] | None
    provider: str | None
    location_reference: str | None = None
    resolution: str | None = None
    observation_time: datetime | None = None
    model_issued_at: datetime | None = None
    retrieved_at: datetime | None = None
    first_target_at: datetime | None = None
    last_target_at: datetime | None = None
    units: dict[str,str]
    reference_et_mm: Decimal | None = None
    snapshot: WeatherResponse | None = None
    note: str


class ReportedWeather(Contract):
    observed_at: datetime
    temperature_c: Annotated[Decimal,Field(ge=-60,le=70)] | None = None
    humidity_percent: Percentage | None = None
    rainfall_mm: Millimetres | None = None
    wind_kmh: Annotated[Decimal,Field(ge=0,le=350)] | None=None

    @model_validator(mode="after")
    def observation(self):
        if self.observed_at.tzinfo is None:
            raise ValueError("An offset is required for the observed time.")
        if all(x is None for x in (self.temperature_c,self.humidity_percent,self.rainfall_mm,self.wind_kmh)):
            raise ValueError("Provide at least one recorded condition.")
        return self


class Condition(Contract):
    factor: str
    value: Decimal
    unit: str
    status: Literal["observation_needed","insufficient_evidence"]


class RiskView(Contract):
    status: Literal["weather_unavailable","information_only","reviewed_condition"]
    crop: Crop
    conditions: list[Condition]
    reviewed: list[RiskSignal] = Field(default_factory=list)
    source: str | None
    geography: str | None
    reported: ReportedWeather | None = None
    note: str
    review_steps: list[str]


class IrrigationInput(Contract):
    request_id: UUID
    occurred_on: EventDate
    applied: Volume
    method: Method
    duration_minutes: Annotated[int,Field(ge=1,le=1440,strict=True)] | None=None
    observed_rainfall_mm: Millimetres | None=None
    cost_inr: NonnegativeMoney | None=None
    notes: ShortText | None=None

    @model_validator(mode="after")
    def positive(self):
        if self.applied.amount<=0:
            raise ValueError("Applied volume must be positive.")
        return self


class ObservationInput(Contract):
    request_id: UUID
    observed_on: EventDate
    condition: Literal["no_visible_concern","visible_change","uncertain"]
    symptoms: ShortText | None = None
    notes: ShortText | None = None
    follow_up_on: EventDate | None = None
    follows_id: UUID | None = None
    plant_tag: Annotated[str,Field(max_length=60)] | None=None

    @model_validator(mode="after")
    def follow_up(self):
        if self.follow_up_on is not None and self.follow_up_on<self.observed_on:
            raise ValueError("Follow-up cannot precede the observation date.")
        return self


class Correction(Contract):
    expected_revision: Annotated[int,Field(ge=1,le=1000000,strict=True)]
    reason: Annotated[str,Field(min_length=3,max_length=200)]
    archive: bool = False


class IrrigationCorrection(Correction):
    updated: IrrigationInput | None = None

    @model_validator(mode="after")
    def change(self):
        if self.archive==(self.updated is not None):
            raise ValueError("Choose one correction or archival action.")
        return self


class ObservationCorrection(Correction):
    updated: ObservationInput | None = None

    @model_validator(mode="after")
    def change(self):
        if self.archive==(self.updated is not None):
            raise ValueError("Choose one correction or archival action.")
        return self


class IrrigationRecord(IrrigationInput):
    id: UUID
    litres: Decimal
    revision: int
    archived: bool
    created_at: datetime
    updated_at: datetime
    correction_reason: str | None


class ObservationRecord(ObservationInput):
    id: UUID
    has_photo: bool
    revision: int
    archived: bool
    created_at: datetime
    updated_at: datetime
    correction_reason: str | None


class IrrigationHistory(Contract):
    items: list[IrrigationRecord]
    total_applied_l: Decimal
    total_reported_cost_inr: Decimal | None
    count: int
    source: Literal["farmer_reported"] = "farmer_reported"


class EnvironmentContext(Contract):
    farm_name: str
    plot_name: str
    crop: Crop
    stage: Stage
    cultivated_area_m2: Decimal
    soil: str | None
    irrigation: str | None
    state: str | None
    district: str | None
    provenance: Literal["farmer_reported"] = "farmer_reported"
