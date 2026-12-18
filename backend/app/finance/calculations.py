"""Deterministic INR and quantity calculations for the farmer's own ledger."""
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP, localcontext

from app.finance.contracts import ProfitabilityInput, ProfitabilityResult, ScenarioPoint

ZERO = Decimal(0)
PAISA = Decimal("0.01")
KG_PER_UNIT = {"kg": Decimal(1), "quintal": Decimal(100)}


def rounded(value, rounding=ROUND_HALF_UP):
    return value.quantize(PAISA, rounding=rounding)


def ratio(numerator, denominator, rounding=ROUND_HALF_UP):
    if not denominator:
        return None
    with localcontext() as context:
        context.prec = 50
        return rounded(numerator / denominator, rounding)


def price_to_recover(cost, quantity_kg, price_unit="kg"):
    return ratio(cost * KG_PER_UNIT[price_unit], quantity_kg, ROUND_CEILING)


def forecast_point(quantity_kg, price_inr, price_unit, costs):
    revenue = rounded(quantity_kg * price_inr / KG_PER_UNIT[price_unit])
    profit = revenue - costs
    return ScenarioPoint(
        saleable_kg=quantity_kg, revenue_inr=revenue, cost_inr=costs,
        profit_inr=profit, roi_percent=ratio(profit * 100, costs),
        break_even_inr_per_price_unit=price_to_recover(costs, quantity_kg, price_unit),
    )


def calculate_scenario(inputs: ProfitabilityInput, inventory_kg, unrecovered_inr):
    quantity_kg = (inputs.expected_quantity * KG_PER_UNIT[inputs.quantity_unit]
                   * (1 - inputs.quantity_loss_percent / 100))
    costs = inputs.cultivation_inr + inputs.selling_inr + inputs.storage_inr
    price = inputs.assumed_price_inr
    estimate = forecast_point(quantity_kg, price, inputs.price_unit, costs)
    sensitivity = []
    for factor in ("price", "yield", "cost"):
        for change in (-10, 10):
            multiplier = 1 + Decimal(change) / 100
            values = (
                quantity_kg * multiplier if factor == "yield" else quantity_kg,
                price * multiplier if factor == "price" else price,
                inputs.price_unit,
                costs * multiplier if factor == "cost" else costs,
            )
            result = forecast_point(values[0], values[1], values[2], rounded(values[3]))
            sensitivity.append(dict(factor=factor, change_percent=change, result=result))

    # Future incremental costs still need funding even if the recorded margin is positive.
    recovery = max(ZERO, unrecovered_inr + inputs.recovery_additional_inr)
    return ProfitabilityResult(
        assumptions=inputs, estimate=estimate, sensitivity=sensitivity,
        recovery_required_inr=recovery, recovery_inventory_kg=inventory_kg,
        recovery_price_inr_per_price_unit=price_to_recover(recovery, inventory_kg, inputs.price_unit),
    )
