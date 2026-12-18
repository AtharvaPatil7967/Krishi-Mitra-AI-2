import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from uuid import UUID

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.main import create_app
from app.schemas.contracts import PriceObservation
from app.schemas.selling import SellingResponse
from app.services import selling_service as selling

URL = "/api/v1/decisions/selling"
client = TestClient(create_app())
# Hypothetical arithmetic fixture. These values are never stored as observed prices.
MANUAL = {
    "mode": "manual", "commodity": "Tomato", "market": "Example market",
    "quantity": "100", "quantity_unit": "quintal", "price_unit": "INR_PER_QUINTAL",
    "assumed_now_date": "2025-01-01", "storage_days": 7, "price_now": "2000",
    "price_later": "2200", "storage_loss_percent": "5", "storage_inr": "10000",
    "now_costs": {"transport_inr": "4000", "other_inr": "0"},
    "later_costs": {"transport_inr": "5000", "other_inr": "0"},
}
REPLAY_PATH = Path(__file__).resolve().parents[2] / "docs/FORECAST_REQUEST.json"
forecast_request = json.loads(REPLAY_PATH.read_text())
HISTORICAL = {
    key: value for key, value in MANUAL.items()
    if key not in {"commodity", "market", "assumed_now_date", "price_now", "price_later"}
}
HISTORICAL.update({key: value for key, value in forecast_request.items() if key != "horizon_days"})
HISTORICAL["storage_days"] = forecast_request["horizon_days"]


def submit(body):
    response = client.post(URL, json=body)
    assert response.status_code == 200, response.text
    return SellingResponse.model_validate_json(response.content)


def test_reference_example():
    result = submit(MANUAL)
    assert result.now.gross_inr == 200000
    assert result.later.gross_inr == 209000
    assert result.later.quantity_quintals == 95
    assert result.later.total_cost_inr == 15000
    assert result.now.net_inr == 196000
    assert result.later.net_inr == 194000
    assert result.difference_inr == -2000
    assert result.higher_estimated_proceeds == "now"
    assert result.break_even_future_price == Decimal("2221.05")
    assert [x.later_net_inr for x in result.sensitivity] == [173100, 183550, 194000, 204450, 214900]
    assert result.price_source == "user_assumptions" and result.sources == []
    assert result.origin_date == date(2025, 1, 1)
    assert result.target_date == date(2025, 1, 8)


def test_kg_exact_arithmetic_and_other_expenses():
    result = submit({
        **MANUAL, "quantity": "0.0011", "quantity_unit": "kg", "price_now": "0.0101",
        "now_costs": {"transport_inr": "0", "other_inr": "0.0001"},
    })
    assert result.now.quantity_quintals == Decimal("0.000011")
    assert result.now.gross_inr == Decimal("0.0000001111")
    assert result.now.net_inr == Decimal("-0.0000998889")
    assert result.higher_estimated_proceeds == "now"


def test_total_loss_has_no_break_even():
    result = submit({**MANUAL, "storage_loss_percent": "100"})
    assert result.later.gross_inr == 0
    assert result.later.net_inr == -15000
    assert result.break_even_future_price is None
    assert {point.later_net_inr for point in result.sensitivity} == {-15000}


def test_zero_values_and_tie():
    zero = {"transport_inr": "0", "other_inr": "0"}
    result = submit({**MANUAL, "price_now": "0", "price_later": "0",
                     "now_costs": zero, "later_costs": zero, "storage_inr": "0"})
    assert result.higher_estimated_proceeds == "equal"
    assert result.break_even_future_price == 0


def test_zero_exponents_are_compacted():
    zero = "0E-999999"
    result = client.post(URL, json={**MANUAL, "price_now": zero, "storage_loss_percent": zero})
    assert result.status_code == 200
    assert result.json()["now"]["price_inr_per_quintal"] == "0"
    assert len(result.content) < 10000


def test_negative_break_even():
    result = submit({**MANUAL, "price_now": "0", "storage_inr": "0",
                     "now_costs": {"transport_inr": "6000", "other_inr": "0"}})
    assert result.break_even_future_price == Decimal("-10.53")
    assert result.higher_estimated_proceeds == "later"


@pytest.mark.parametrize("field,value", [
    ("quantity", "0"), ("quantity", "-1"), ("quantity", "1000000000"),
    ("price_now", "-0.01"), ("price_later", "1000000000000"), ("price_now", "NaN"),
    ("storage_loss_percent", "101"), ("storage_loss_percent", "-1"),
    ("quantity_unit", "tonne"), ("price_unit", "INR_PER_KG"), ("storage_days", True),
    ("storage_days", 366), ("mode", "live"), ("storage_inr", "0.00001"),
    ("now_costs", {"transport_inr": "0"}), ("assumed_now_date", "9999-12-31"),
])
def test_invalid_assumptions(field, value):
    response = client.post(URL, json={**MANUAL, field: value})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


@pytest.mark.parametrize("changes", [
    {"storage_days": 14}, {"origin_date": "2026-11-18"}, {"market_id": "unknown"},
    {"variety_id": "wrong"}, {"grade": "wrong"}, {"commodity_id": "wrong"},
])
def test_replay_gate_uses_existing_forecast(changes):
    response = client.post(URL, json={**HISTORICAL, **changes})
    assert response.status_code == 422, response.text


def test_supported_replay_and_observation_errors(monkeypatch):
    def lookup(identifier):
        return observation if identifier == observation.observation_id else None

    # Real saved forecast with a test-only stand-in for the database row.
    from app.schemas.contracts import ForecastRequest
    replay, row = selling.forecasts.forecast_with_origin(ForecastRequest(**forecast_request))
    observation = PriceObservation(
        observation_id=UUID(row["id"]), commodity_id=row["commodity_id"], market_id=row["market_id"],
        variety_id=row["variety_id"], grade=row["grade"], observed_on=row["observed_on"],
        modal=row["modal"], minimum=row["minimum"], maximum=row["maximum"], provenance=replay.sources[0],
    )
    monkeypatch.setattr(selling.markets, "observation_by_id", lookup)
    result = submit(HISTORICAL)
    assert result.forecast == replay and result.observation == observation
    assert result.origin_date == replay.origin_date and result.target_date == replay.target_date
    assert result.now.price_inr_per_quintal == observation.modal
    assert result.later.price_inr_per_quintal == replay.predicted_modal
    assert result.sources[0].freshness == "stale"
    observation = observation.model_copy(update={"modal": observation.modal + 1})
    assert client.post(URL, json=HISTORICAL).status_code == 409
    monkeypatch.setattr(selling.markets, "observation_by_id", lambda _: None)
    assert client.post(URL, json=HISTORICAL).status_code == 404


def test_catalog_and_unavailable_forecast(monkeypatch):
    response = client.get(URL + "/options")
    assert response.status_code == 200
    options = response.json()["options"]
    assert len(options) == 11
    assert not any(item["commodity"] == "tomato" and item["horizon_days"] == 14 for item in options)

    def unavailable(*args):
        raise HTTPException(503, "Forecast unavailable.")
    monkeypatch.setattr(selling.forecasts, "registry", unavailable)
    assert client.get(URL + "/options").status_code == 503
    assert client.post(URL, json=HISTORICAL).status_code == 503
    assert client.post(URL, json=MANUAL).status_code == 200


def test_unexpected_error_is_redacted(monkeypatch):
    def broken(*args):
        raise RuntimeError("test-only internal details")
    monkeypatch.setattr(selling, "compare", broken)
    response = client.post(URL, json=MANUAL)
    assert response.status_code == 503
    assert response.headers["x-request-id"] == response.json()["request_id"]
    assert "internal details" not in response.text

