from datetime import date, timedelta
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, Field, PlainSerializer, model_validator

from app.schemas.contracts import Contract, ForecastResponse, Identifier, PriceObservation, Result

def compact(value: Decimal) -> Decimal:
    # Strip insignificant zeros after validating the numeric value.
    return value.normalize() if value else Decimal(0)


Normalize = AfterValidator(compact)
Amount = Annotated[Decimal, Field(ge=0, max_digits=16, decimal_places=4), Normalize]
ExactDecimal = Annotated[Decimal, PlainSerializer(lambda value: format(value, "f"), return_type=str, when_used="json")]
Days = Annotated[int, Field(ge=1, le=365, strict=True)]


class Costs(Contract):
    transport_inr: Amount
    other_inr: Amount


class SellingInputs(Contract):
    quantity: Annotated[Decimal, Field(gt=0, max_digits=13, decimal_places=4), Normalize]
    quantity_unit: Literal["kg", "quintal"]
    price_unit: Literal["INR_PER_QUINTAL"]
    storage_days: Days
    storage_inr: Amount
    storage_loss_percent: Annotated[Decimal, Field(ge=0, le=100, decimal_places=4), Normalize]
    now_costs: Costs
    later_costs: Costs


class ManualSelling(SellingInputs):
    mode: Literal["manual"]
    commodity: Identifier
    market: Identifier
    assumed_now_date: date
    price_now: Amount
    price_later: Amount

    @model_validator(mode="after")
    def validate_target_date(self):
        if (date.max - self.assumed_now_date).days < self.storage_days:
            raise ValueError("Assumed target date is outside the supported range.")
        return self

    @property
    def target_date(self):
        return self.assumed_now_date + timedelta(days=self.storage_days)


class HistoricalSelling(SellingInputs):
    mode: Literal["historical"]
    commodity_id: Identifier
    market_id: Identifier
    variety_id: Identifier | None
    grade: Identifier | None
    origin_date: date


SellingRequest = Annotated[ManualSelling | HistoricalSelling, Field(discriminator="mode")]


class ScenarioProceeds(Contract):
    quantity_quintals: ExactDecimal
    price_inr_per_quintal: ExactDecimal
    gross_inr: ExactDecimal
    transport_inr: ExactDecimal
    storage_inr: ExactDecimal
    other_inr: ExactDecimal
    total_cost_inr: ExactDecimal
    net_inr: ExactDecimal


class SensitivityPoint(Contract):
    price_change_percent: int
    future_price: ExactDecimal
    later_net_inr: ExactDecimal
    difference_inr: ExactDecimal


class SellingResponse(Result):
    simulation_id: UUID
    inputs: SellingRequest
    currency: Literal["INR"] = "INR"
    price_source: Literal["user_assumptions", "historical_observation_and_replay"]
    origin_date: date
    target_date: date
    now: ScenarioProceeds
    later: ScenarioProceeds
    difference_inr: ExactDecimal
    higher_estimated_proceeds: Literal["now", "later", "equal"]
    break_even_future_price: ExactDecimal | None
    sensitivity: list[SensitivityPoint]
    observation: PriceObservation | None = None
    forecast: ForecastResponse | None = None
    assumptions: list[str]


class ReplayOption(Contract):
    commodity: Identifier
    market: Identifier
    variety: Identifier
    commodity_id: Identifier
    market_id: Identifier
    variety_id: Identifier | None
    grade: Identifier | None
    horizon_days: Days
    origins: list[date]


class SellingOptions(Contract):
    options: list[ReplayOption]

