"""Stage 7 scenario arithmetic and historical price resolution."""
from decimal import Decimal, ROUND_HALF_UP, localcontext
from uuid import UUID, uuid4

from fastapi import HTTPException

from app.forecasting import service as forecasts
from app.schemas.contracts import ForecastRequest
from app.schemas.selling import (
    Costs, HistoricalSelling, ManualSelling, ReplayOption, ScenarioProceeds,
    SellingInputs, SellingOptions, SellingResponse, SensitivityPoint,
)
from app.services import markets


def proceeds(quantity: Decimal, price: Decimal, costs: Costs, storage: Decimal):
    gross = quantity * price
    total_cost = costs.transport_inr + costs.other_inr + storage
    return ScenarioProceeds(
        quantity_quintals=quantity, price_inr_per_quintal=price, gross_inr=gross,
        transport_inr=costs.transport_inr, storage_inr=storage, other_inr=costs.other_inr,
        total_cost_inr=total_cost, net_inr=gross - total_cost,
    )


def calculate(inputs: SellingInputs, price_now: Decimal, price_later: Decimal):
    """Compare at full precision. Round only the repeating break-even quotient."""
    with localcontext() as context:
        context.prec = 50
        quantity = inputs.quantity / 100 if inputs.quantity_unit == "kg" else inputs.quantity
        remaining = quantity * (1 - inputs.storage_loss_percent / 100)
        now = proceeds(quantity, price_now, inputs.now_costs, Decimal(0))
        later = proceeds(remaining, price_later, inputs.later_costs, inputs.storage_inr)
        difference = later.net_inr - now.net_inr
        higher = "later" if difference > 0 else "now" if difference < 0 else "equal"
        break_even = None
        if remaining:
            break_even = ((now.net_inr + later.total_cost_inr) / remaining).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
        sensitivity = []
        for change in (-10, -5, 0, 5, 10):
            price = price_later * (1 + Decimal(change) / 100)
            net = remaining * price - later.total_cost_inr
            sensitivity.append(SensitivityPoint(
                price_change_percent=change, future_price=price,
                later_net_inr=net, difference_inr=net - now.net_inr,
            ))
        return now, later, difference, higher, break_even, sensitivity


def options() -> SellingOptions:
    _, registry = forecasts.registry()
    choices = []
    for entry in registry["entries"]:
        if not entry["supported"]:
            continue
        commodity, market, variety, _ = entry["identity"]
        choices.append(ReplayOption(
            commodity=commodity, market=market, variety=variety,
            **{key: entry[key] for key in ("commodity_id", "market_id", "variety_id", "grade")},
            horizon_days=entry["horizon"],
            origins=sorted(record["origin"] for record in entry["backtest"]),
        ))
    return SellingOptions(options=choices)


def resolve_history(inputs: HistoricalSelling):
    request = ForecastRequest(
        mode="historical", commodity_id=inputs.commodity_id, market_id=inputs.market_id,
        variety_id=inputs.variety_id, grade=inputs.grade, origin_date=inputs.origin_date,
        horizon_days=inputs.storage_days,
    )
    replay, origin = forecasts.forecast_with_origin(request)
    observation = markets.observation_by_id(UUID(origin["id"]))
    if observation is None:
        raise HTTPException(404, "Historical starting observation is unavailable.")
    if (
        observation.observed_on != replay.origin_date
        or observation.commodity_id != request.commodity_id
        or observation.market_id != request.market_id
        or observation.variety_id != request.variety_id
        or observation.grade != request.grade
        or observation.modal != Decimal(origin["modal"])
        or str(observation.provenance.source_id) != origin["source_id"]
        or str(observation.provenance.source_url) != origin["url"]
        or observation.provenance.collected_at != replay.sources[0].collected_at
        or (replay.target_date - replay.origin_date).days != inputs.storage_days
    ):
        raise HTTPException(409, "Stored starting observation or replay dates differ from the saved replay.")
    return replay, observation


def compare(inputs: ManualSelling | HistoricalSelling) -> SellingResponse:
    replay = observation = None
    sources = []
    warnings = [
        "Changing assumptions can change which scenario has higher estimated proceeds.",
        "Sensitivity uses illustrative price changes. Forecast probability and calibrated intervals are unavailable.",
        "Use this comparison to explore assumptions. Verified current selling guidance is unavailable.",
    ]
    if isinstance(inputs, HistoricalSelling):
        replay, observation = resolve_history(inputs)
        price_now, price_later = observation.modal, replay.predicted_modal
        origin, target = replay.origin_date, replay.target_date
        sources = [observation.provenance, *replay.sources]
        warnings.extend(replay.warnings)
        price_source = "historical_observation_and_replay"
    else:
        price_now, price_later = inputs.price_now, inputs.price_later
        origin, target = inputs.assumed_now_date, inputs.target_date
        price_source = "user_assumptions"

    now, later, difference, higher, break_even, sensitivity = calculate(inputs, price_now, price_later)
    if break_even is None:
        warnings.append("No quantity remains after storage. Break-even price is undefined.")
    elif now.net_inr + later.total_cost_inr < 0:
        warnings.append("The algebraic break-even is below zero. At any nonnegative future price, the later scenario is ahead.")

    return SellingResponse(
        simulation_id=uuid4(), inputs=inputs, price_source=price_source, origin_date=origin,
        target_date=target, now=now, later=later, difference_inr=difference,
        higher_estimated_proceeds=higher, break_even_future_price=break_even,
        sensitivity=sensitivity, forecast=replay, observation=observation,
        sources=sources, warnings=warnings,
        assumptions=[
            "Costs are total INR per scenario. Storage expense and quantity loss apply only to Sell Later.",
            "Prices use INR per quintal. One quintal equals 100 kg.",
            "Net proceeds deduct only the supplied costs. The comparison excludes any unentered expenses.",
        ],
    )

