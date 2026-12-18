from datetime import date, timedelta
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.forecasting import market_api, research_data
from app.main import create_app
from scripts.run_market_research import interval, metrics

ISSUE = date(2024,11,4)
SERIES = dict(commodity_id="tomato",market_id="market-a",variety_id="local",grade="FAQ")


def test_features_respect_origin_and_exclude_same_day_peers():
    days = [ISSUE+timedelta(days=i) for i in range(-40,2) if i != -3]
    target = research_data.Series((),days,{day:1000+i for i,day in enumerate(days)},{})
    peer = research_data.Series((),days,{day:2000+i for i,day in enumerate(days)},{})
    before = research_data.observe(target,ISSUE,[peer])
    assert np.isnan(before["day_lag_3"])
    assert before["report_lag_3"] != before["day_lag_3"]
    assert before["peer_median"] == peer.values[ISSUE-timedelta(days=1)]
    target.values[ISSUE+timedelta(days=1)] = 1e9
    peer.values[ISSUE] = 1e9
    peer.values[ISSUE+timedelta(days=1)] = 1e9
    after = research_data.observe(target,ISSUE,[peer])
    np.testing.assert_allclose(list(before.values()),list(after.values()),equal_nan=True)


def test_calendar_split_purges_targets_and_uses_only_fold_scale():
    rows = pd.DataFrame({"origin":[date(2024,10,i) for i in (14,16,17,18,20)],
                         "target":[date(2024,10,i) for i in (16,18,19,20,22)]})
    train, final = research_data.partition(rows,date(2024,10,17),date(2024,10,22))
    assert list(train.target)==[date(2024,10,16)]
    assert list(final.origin)==[date(2024,10,17),date(2024,10,18)]
    values = pd.DataFrame({"actual":[10,20],"last":[10,15],"series":["s","s"],"train_scale":[2,4]})
    result = metrics(values,np.array([12,24]),{"s":900})
    assert result["mase"] == 1
    assert result["bias"] == 3


def test_interval_reports_empirical_coverage_width_and_missing():
    rows = pd.DataFrame({"actual":[0,10,20]})
    estimates = np.array([1,10,25])
    measured = interval(2,rows,estimates)
    assert measured["n"]==3 and measured["empirical"]==pytest.approx(2/3)
    assert measured["width"]==pytest.approx(11/3)
    assert interval(None,rows,estimates)["empirical"] is None


def test_outlook_validates_exact_days_and_returns_no_price(monkeypatch):
    class Connection:
        def __enter__(self):
            return self
        def __exit__(self,*exc):
            return None
        def execute(self,statement):
            return SimpleNamespace(one=lambda:(date(2024,10,1),42))
    monkeypatch.setattr(market_api,"engine",lambda:SimpleNamespace(connect=lambda:Connection()))
    monkeypatch.setattr(market_api,"replay_days",lambda:{tuple(SERIES.values()):[1,7]})
    body=market_api.PriceOutlookInput(**SERIES,horizon_days=7)
    from_days=market_api.outlook(body,ISSUE)
    from_date=market_api.outlook(market_api.PriceOutlookInput(**SERIES,target_date=date(2024,11,11)),ISSUE)
    assert from_date==from_days
    assert from_days.status=="unavailable" and from_days.archive_age_days==34 and from_days.archive_record_count==42
    assert "predicted_modal" not in from_days.model_dump()
    with pytest.raises(market_api.HTTPException) as error:
        market_api.outlook(market_api.PriceOutlookInput(**SERIES,horizon_days=2),ISSUE)
    assert error.value.status_code==422
    client=TestClient(create_app())
    assert client.post("/api/v1/markets/outlook",json={**SERIES,"horizon_days":7,"target_date":"2026-12-17"}).status_code==422
    assert client.get("/api/v1/markets/archive-comparison",params={k:SERIES[k] for k in ("commodity_id","variety_id","grade")}|
                      {"first_market_id":"a","second_market_id":"a","observation_date":"2024-10-01"}).status_code==422
    assert client.get("/api/v1/markets/research").status_code==404
