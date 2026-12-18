"""Stage 2 contracts. No agricultural inference or acquisition logic."""
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, AwareDatetime, model_validator

class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)

Identifier = Annotated[str, Field(min_length=1, max_length=100)]
Money = Annotated[Decimal, Field(ge=0, max_digits=18, decimal_places=4)]

class Citation(Contract):
    source_id: UUID
    title: str = Field(min_length=1)
    url: HttpUrl
    published_on: date | None
    verified_at: AwareDatetime
    passage_id: str | None = None

class Provenance(Contract):
    source_id: UUID
    source_url: HttpUrl
    license: str = Field(min_length=1)
    collected_at: AwareDatetime
    observed_on: date | None
    freshness: Literal["fresh", "stale", "unknown"]
    freshness_policy: str = Field(min_length=1)

class ErrorDetail(Contract):
    code: str
    message: str
    fields: list[str] = Field(default_factory=list)

class ErrorResponse(Contract):
    status: Literal["error"] = "error"
    request_id: UUID
    error: ErrorDetail

class Result(Contract):
    sources: list[Provenance]
    warnings: list[str] = Field(default_factory=list)

class DiscoveryQuery(Contract):
    q: str = Field(default="", max_length=200)
    state_id: Identifier | None = None
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

class Entity(Contract):
    id: Identifier
    name: str
    parent_id: Identifier | None = None

class DiscoveryResponse(Result):
    items: list[Entity]
    next_offset: int | None

class PriceQuery(Contract):
    grade: Identifier | None = None
    commodity_id: Identifier
    market_id: Identifier
    variety_id: Identifier | None = None
    start_date: date
    end_date: date
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)
    @model_validator(mode="after")
    def dates(self):
        if self.end_date < self.start_date: raise ValueError("end_date precedes start_date")
        return self

class PriceObservation(Contract):
    grade: str | None = None
    observation_id: UUID
    commodity_id: Identifier
    market_id: Identifier
    variety_id: Identifier | None
    observed_on: date
    unit: Literal["INR_PER_QUINTAL"] = "INR_PER_QUINTAL"
    minimum: Money
    modal: Money
    maximum: Money
    provenance: Provenance
    @model_validator(mode="after")
    def ordered(self):
        if not self.minimum <= self.modal <= self.maximum: raise ValueError("invalid price ordering")
        return self

class PriceResponse(Result):
    items: list[PriceObservation]
    next_offset: int | None

class OfficialPrice(Contract):
    model_config = ConfigDict(str_strip_whitespace=False)
    state: Identifier
    district: Identifier
    market: Identifier
    commodity: Identifier
    variety: Identifier
    grade: Identifier
    minimum: Money
    modal: Money
    maximum: Money
    unit: Literal["INR_PER_QUINTAL", "INR_PER_KG"]
    observed_on: date
    retrieved_at: AwareDatetime
    publication_id: UUID
    published_at: AwareDatetime
    source_url: HttpUrl
    attribution: str
    license_url: HttpUrl
    observation_age_days: int = Field(ge=0)
    freshness: Literal["reported_today", "previously_reported", "delayed"]
    cadence: Literal["unverified", "reviewed_age_threshold"]


class OfficialPrices(Contract):
    items: list[OfficialPrice]
    next_offset: int | None


class ForecastRequest(Contract):
    mode: Literal["historical", "live"] = "historical"
    grade: Identifier | None = None
    commodity_id: Identifier
    market_id: Identifier
    variety_id: Identifier | None = None
    origin_date: date
    horizon_days: int | None = Field(default=None, ge=1, strict=True)
    target_date: date | None = None
    @model_validator(mode="after")
    def horizon(self):
        if (self.horizon_days is None) == (self.target_date is None): raise ValueError("provide exactly one of horizon_days or target_date")
        if self.target_date is not None and self.target_date <= self.origin_date: raise ValueError("target_date must follow origin_date")
        return self

class Interval(Contract):
    lower: Money
    upper: Money
    coverage: float = Field(gt=0, lt=1)
    evaluation_id: UUID
    @model_validator(mode="after")
    def ordered(self):
        if self.lower > self.upper: raise ValueError("invalid interval")
        return self

class ForecastResponse(Result):
    mode: Literal["historical"] = "historical"
    origin_date: date | None = None
    target_date: date | None = None
    horizon_days: int | None = None
    evaluation_metrics: dict[str, float | int] = Field(default_factory=dict)
    target_coverage: float | None = Field(default=None, ge=0, le=1)
    forecast_id: UUID
    request: ForecastRequest
    predicted_modal: Money
    unit: Literal["INR_PER_QUINTAL"] = "INR_PER_QUINTAL"
    model_version: str
    evaluation_id: UUID
    interval: Interval | None
    uncertainty_status: Literal["calibrated", "unavailable"]
    @model_validator(mode="after")
    def uncertainty(self):
        if (self.interval is not None) != (self.uncertainty_status == "calibrated"): raise ValueError("interval requires calibration evidence")
        return self

class DiseaseResponse(Result):
    screening_state: Literal["disease_detected", "healthy", "uncertain", "unsupported_input", "insufficient_quality"] | None = None
    quality_issue: Literal["too_dark", "too_bright", "too_little_detail", "low_variability"] | None = None
    outcome: Literal["predicted", "uncertain", "unsupported"] = "uncertain"
    supported_classes: list[str] = Field(default_factory=list)
    score_kind: Literal["uncalibrated_softmax"] = "uncalibrated_softmax"
    inference_id: UUID
    status: Literal["classified", "abstained"]
    crop_id: Identifier | None
    disease_id: Identifier | None
    confidence: float | None = Field(ge=0, le=1)
    model_version: str
    symptoms: list[str]
    guidance: list[str]
    citations: list[Citation]
    reason: str | None
    @model_validator(mode="after")
    def abstention(self):
        if self.status == "classified" and (self.crop_id is None or self.disease_id is None or self.confidence is None): raise ValueError("classification requires supported labels and score")
        if self.status == "abstained" and (not self.reason or self.disease_id is not None): raise ValueError("abstention requires reason and no disease claim")
        return self

class Location(Contract):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

class WeatherQuery(Location):
    days: int = Field(default=7, ge=1, le=7)

class WeatherPoint(Contract):
    valid_at: AwareDatetime
    temperature_c: float
    rainfall_mm: float = Field(ge=0)
    humidity_percent: float = Field(ge=0, le=100)
    wind_kmh: float = Field(ge=0)

class WeatherResponse(Result):
    snapshot_id: UUID
    location: Location
    issued_at: AwareDatetime
    points: list[WeatherPoint]
    data_kind: Literal["forecast", "historical_reanalysis", "unknown"] = "unknown"
    provider: str = "Open-Meteo"
    provider_location: Location | None = None
    timezone: Literal["UTC"] = "UTC"
    display_timezone: Literal["Asia/Kolkata"] = "Asia/Kolkata"
    model_issued_at: AwareDatetime | None = None
    provider_timezone: Literal["UTC"] = "UTC"

class RiskRequest(Contract):
    snapshot_id: UUID | None = None
    crop_id: Identifier
    growth_stage: Identifier = "unknown"
    location: Location | None = None
    location_name: str | None = Field(default=None, max_length=120)
    days: int = Field(default=3, ge=1, le=7)

    @model_validator(mode="after")
    def weather_reference(self):
        if (self.snapshot_id is None) == (self.location is None):
            raise ValueError("Supply exactly one of snapshot_id or location")
        return self

class RiskSignal(Contract):
    rule_id: Identifier
    level: Literal["low", "moderate", "high", "unknown"]
    trigger: str
    limitation: str
    guidance: list[str]
    citations: list[Citation]
    rule_version: str
    title: str
    state: Literal["triggered", "not_triggered", "insufficient_data"]
    required_variables: list[str]
    evaluation_start: AwareDatetime
    evaluation_end: AwareDatetime
    measurements: dict[str, float | int | None]
    explanation: str

class RiskResponse(Result):
    kind: Literal["rule_based_indicator"] = "rule_based_indicator"
    signals: list[RiskSignal]
    status: Literal["evaluated", "insufficient_data", "unsupported_crop"]
    crop_id: str
    growth_stage: str
    location_name: str | None
    weather: WeatherResponse
    evaluated_at: AwareDatetime
    freshness: Literal["fresh", "stale", "unknown"]
    explanation: str

class Scenario(Contract):
    price: Money
    transport_inr: Money
    storage_inr: Money
    other_costs_inr: Money
    loss_fraction: Decimal = Field(ge=0, le=1)

class CompareRequest(Contract):
    quantity: Decimal = Field(gt=0)
    quantity_unit: Literal["kg", "quintal"]
    current_observation_id: UUID
    forecast_id: UUID
    now: Scenario
    later: Scenario

class CompareResponse(Result):
    simulation_id: UUID
    currency: Literal["INR"] = "INR"
    net_now: Decimal
    net_later: Decimal
    difference: Decimal
    assumptions: list[str]
    uncertainty: str

class SearchQuery(Contract):
    q: str = Field(min_length=1, max_length=1000)
    state_id: Identifier | None = None
    limit: int = Field(default=5, ge=1, le=20)

class Passage(Contract):
    text: str
    citation: Citation
    applicable_state_ids: list[Identifier]

class KnowledgeResponse(Result):
    status: Literal["found", "no_context", "outdated"]
    passages: list[Passage]

class ChatRequest(Contract):
    message: str = Field(min_length=1, max_length=4000)
    language: Literal["en", "hi"] = "en"
    conversation_id: UUID | None = None

class ToolResult(Contract):
    tool: Literal["market", "forecast", "selling", "disease", "weather", "knowledge"]
    status: Literal["ok", "error", "unavailable"]
    record_id: UUID | None

class ChatResponse(Result):
    conversation_id: UUID
    status: Literal["answered", "clarification", "abstained"]
    answer: str
    citations: list[Citation]
    tools: list[ToolResult]

class Metric(Contract):
    name: str
    value: float | None
    unit: str
    status: Literal["available", "unavailable"]
    evaluation_id: UUID | None
    horizon_days: int | None = Field(default=None, ge=1)
    segment: str | None = None
    @model_validator(mode="after")
    def evidence(self):
        if self.status == "available" and (self.value is None or self.evaluation_id is None): raise ValueError("metric requires evidence")
        if self.status == "unavailable" and self.value is not None: raise ValueError("unavailable metric must be null")
        return self

class EvaluationResponse(Result):
    generated_at: AwareDatetime
    metrics: list[Metric]
