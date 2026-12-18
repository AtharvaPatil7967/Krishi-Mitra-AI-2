"""Only these adapters may run. All user-visible facts originate in validated service outputs."""

from datetime import UTC, date, datetime

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.agents.contracts import (
    Card,
    Exposure,
    Market,
    Place,
    Replay,
    SchemeQuery,
    Screening,
    Simulation,
    Trace,
)
from app.forecasting.service import forecast
from app.schemas.contracts import (
    DiscoveryQuery,
    ForecastRequest,
    PriceQuery,
    Provenance,
    RiskRequest,
)
from app.schemas.knowledge import EvidenceQuery, EvidenceResult, SchemeResult
from app.services import markets, official_mandi, rag_service, risk_service, selling_service, weather
from app.services.preprocessing import canonical
from app.vision.service import info


def result(name, cards, record=None, empty="No matching verified evidence was found."):
    return Trace(
        tool=name,
        status="ok" if cards else "no_evidence",
        cards=cards,
        record_id=record,
        detail="" if cards else empty,
    )


def published_market(a):
    try:
        page = official_mandi.latest_prices(
            100, 0, market=a.reported_market or a.market, commodity=a.crop,
            variety=a.variety, grade=a.grade,
        )
        rows = page.items
        if not rows and a.market.casefold() == "pune":
            district = official_mandi.latest_prices(
                100, 0, district="Pune", commodity=a.crop, variety=a.variety, grade=a.grade,
            )
            labels = sorted({item.market.strip() for item in district.items})
            if labels:
                return Trace(tool="market", status="clarification",
                             detail="Which exact mandi in Pune district? " + ", ".join(labels[:7]) + ".")
        if not rows:
            return None
        locations = {(item.state, item.district, item.market) for item in rows}
        if len(locations) > 1 or page.next_offset is not None:
            return Trace(tool="market", status="clarification",
                         detail="Several published series match. Provide the exact mandi, variety and grade.")
        ids = official_mandi.source_ids({str(item.source_url) for item in rows})
    except (SQLAlchemyError, HTTPException):
        return None

    cards = []
    for item in rows[:3]:
        unit = "INR per quintal" if item.unit == "INR_PER_QUINTAL" else "INR per kg"
        freshness = item.freshness.replace("_", " ")
        source_id = ids.get(str(item.source_url))
        if source_id is None:
            continue
        cards.append(Card(
            kind="official", title=f"{item.commodity} · {item.market}",
            text=f"Official published observation on {item.observed_on}, {freshness}. "
                 f"Modal {item.modal} {unit} (minimum {item.minimum}, maximum {item.maximum}). "
                 f"{item.district}, {item.state}. Variety {item.variety}, grade {item.grade}. "
                 f"Resource unit confirmed. {item.attribution}.",
            data=item.model_dump(mode="json"),
            sources=[Provenance(
                source_id=source_id, source_url=item.source_url, license=str(item.license_url),
                collected_at=item.retrieved_at, observed_on=item.observed_on,
                freshness={"reported_today":"fresh","delayed":"stale"}.get(item.freshness,"unknown"),
                freshness_policy=item.cadence,
            )],
        ))
    return result("market", cards, rows[0].publication_id) if cards else None


def market(a, cache):
    if not (a.on or a.archive_only):
        published = published_market(a)
        if published:
            return published
    official_status = (
        "" if a.on or a.archive_only else
        " No matching published official price is available. Provisional research prices require separate access approval."
    )
    match = markets.discovery("markets", DiscoveryQuery(q=a.market, limit=100)).items
    exact = [m for m in match if m.name.casefold() == a.market.casefold()]
    if len(exact) != 1:
        names = ", ".join(x.name for x in match[:7])
        return Trace(
            tool="market",
            status="clarification",
            detail="Which exact archived mandi? "
            + (names or "Check the stored market names.") + official_status,
        )
    crop_id = canonical(a.crop)
    response = markets.prices(
        PriceQuery(
            commodity_id=crop_id,
            market_id=exact[0].id,
            variety_id=canonical(a.crop, a.variety) if a.variety else None,
            grade=a.grade,
            start_date=a.on or date.min,
            end_date=a.on or date.today(),
            limit=3,
        )
    )
    if not response.items:
        return result("market", [], empty="No matching archived observation was found." + official_status)
    names = {
        v.id: v.name
        for v in markets.discovery("varieties", DiscoveryQuery(limit=100)).items
    }
    latest = response.items[0]
    cards = []
    for item in response.items:
        if item.observed_on != latest.observed_on:
            break
        cards.append(
            Card(
                kind="historical",
                title=f"{a.crop.title()} · {exact[0].name}",
                text=f"Archived observation on {item.observed_on}. Modal INR {item.modal} per quintal "
                f"(minimum {item.minimum}, maximum {item.maximum}). Variety {names.get(item.variety_id, item.variety_id or 'unrecorded')}, "
                f"grade {item.grade or 'unrecorded'}." + official_status,
                data=item.model_dump(mode="json", exclude={"provenance"}),
                sources=[item.provenance],
            )
        )
    return result("market", cards, latest.observation_id)


def replay(a, cache):
    matches = [
        o
        for o in selling_service.options().options
        if (
            o.commodity.casefold(),
            o.market.casefold(),
            o.variety.casefold(),
            str(o.grade).casefold(),
            o.horizon_days,
        )
        == (
            a.crop.casefold(),
            a.market.casefold(),
            a.variety.casefold(),
            a.grade.casefold(),
            a.days,
        )
    ]
    if len(matches) != 1 or a.on not in matches[0].origins:
        return result(
            "forecast",
            [],
            empty="No approved replay for that exact series, origin and horizon.",
        )
    opt = matches[0]
    f = forecast(
        ForecastRequest(
            commodity_id=opt.commodity_id,
            market_id=opt.market_id,
            variety_id=opt.variety_id,
            grade=opt.grade,
            origin_date=a.on,
            horizon_days=a.days,
        )
    )
    card = Card(
        kind="historical",
        title=f"{a.crop.title()} · {a.market} · {a.variety} · {a.grade}",
        data=f.model_dump(
            mode="json",
            include={
                "origin_date",
                "target_date",
                "predicted_modal",
                "unit",
                "model_version",
                "evaluation_id",
                "interval",
            },
        ),
        text=f"Historical replay from {f.origin_date} for {f.target_date}: INR {f.predicted_modal} per quintal. "
        f"Model {f.model_version}. Calibrated interval unavailable.",
        sources=f.sources,
    )
    return result("forecast", [card], f.forecast_id)


def selling(a, cache):
    s = selling_service.compare(a.scenario)
    manual = s.inputs.mode == "manual"
    card = Card(
        kind="hypothetical" if manual else "historical",
        title="Hypothetical comparison" if manual else "Historical replay comparison",
        data=s.model_dump(
            mode="json",
            include={
                "price_source",
                "currency",
                "inputs",
                "now",
                "later",
                "difference_inr",
                "target_date",
                "break_even_future_price",
            },
        ),
        text=f"{s.origin_date} to {s.target_date}, {s.inputs.quantity} {s.inputs.quantity_unit}. "
        f"Estimated net now INR {s.now.net_inr:.2f}; later INR {s.later.net_inr:.2f}; difference INR {s.difference_inr:.2f}. "
        f"Prices per quintal INR {s.now.price_inr_per_quintal} and {s.later.price_inr_per_quintal}. "
        f"Total costs INR {s.now.total_cost_inr} and {s.later.total_cost_inr}. Storage loss {s.inputs.storage_loss_percent}%. "
        "Actual returns depend on the assumptions.",
        sources=s.sources,
    )
    return result("selling", [card], s.simulation_id)


def snapshot(a, cache):
    key = (a.latitude, a.longitude, a.days)
    if key not in cache:
        cache[key] = weather.fetch_weather(*key)
    return cache[key]


def outlook(a, cache):
    w = snapshot(a, cache)
    now = datetime.now(UTC)
    points = [p for p in w.points if p.valid_at >= now]
    if weather.freshness(w, now) != "fresh" or not points:
        return result(
            "weather",
            [],
            empty="A fresh forecast with future hourly coverage is unavailable.",
        )
    p = points[0]
    card = Card(
        kind="forecast",
        title=f"{w.provider} forecast · {a.latitude}, {a.longitude}",
        data={
            "hour": p.model_dump(mode="json"),
            "location": w.location.model_dump(),
            "retrieved_at": w.issued_at.isoformat(),
            "provider": w.provider,
            "forecast_end": points[-1].valid_at.isoformat(),
            "freshness": "fresh",
        },
        text=f"First upcoming hour {p.valid_at.isoformat()}: {p.temperature_c:g} °C and {p.rainfall_mm:g} mm precipitation "
        f"in the preceding hour. Available through {points[-1].valid_at.isoformat()}. "
        f"Retrieved {w.issued_at.isoformat()}. Forecast model data.",
        sources=w.sources,
    )
    return result("weather", [card], w.snapshot_id)


def exposure(a, cache):
    if a.crop.casefold() != "tomato":
        return result(
            "risk",
            [],
            empty="Reviewed temperature exposure rules currently cover tomato only.",
        )
    w = snapshot(a, cache)
    r = risk_service.evaluate(
        RiskRequest(
            snapshot_id=w.snapshot_id,
            crop_id=canonical(a.crop),
            growth_stage=a.stage,
            days=a.days,
        ),
        w,
        datetime.now(UTC),
    )
    if r.freshness != "fresh":
        return result(
            "risk",
            [],
            empty="Fresh forecast evidence is unavailable for these indicators.",
        )
    cards = [
        Card(
            kind="exposure",
            title=s.title,
            text=f"{s.state}: {s.explanation} {s.limitation} "
            f"Window {s.evaluation_start.isoformat()} to {s.evaluation_end.isoformat()}.",
            data=s.model_dump(
                mode="json",
                include={
                    "rule_id",
                    "rule_version",
                    "state",
                    "measurements",
                    "evaluation_start",
                    "evaluation_end",
                },
            ),
            citations=s.citations,
            sources=r.sources,
        )
        for s in r.signals
    ]
    return result("risk", cards, w.snapshot_id)


def knowledge(a, cache):
    r = EvidenceResult.model_validate(rag_service.search(a))
    cards = [
        Card(
            kind="research",
            title=p.citation.title,
            text=f"{p.geography} · Historical study excerpt. {p.text}",
            data={
                "geography": p.geography,
                "crop": p.crop,
                "topic": p.topic,
                "index_version": r.index_version,
            },
            citations=[p.citation],
        )
        for p in r.passages
    ]
    trace = result(
        "knowledge",
        cards,
        empty="Insufficient evidence in the reviewed collection for the requested crop, topic or location.",
    )
    if cards:
        trace.detail = " ".join(r.warnings)
    return trace


def schemes(a, cache):
    r = SchemeResult.model_validate(rag_service.scheme_results(a.query, a.state, 3))
    cards = [
        Card(
            kind="scheme",
            title=s.title,
            text=" ".join(
                filter(
                    None,
                    [
                        s.department + " · " + s.geography + ".",
                        s.benefits,
                        s.eligibility,
                        s.documents,
                        s.application,
                        f"Reviewed {s.verified_on}. Application window unverified.",
                        *r.warnings,
                    ],
                )
            ),
            data=s.model_dump(mode="json"),
            citations=[p.citation],
        )
        for s, p in zip(r.schemes, r.passages, strict=True)
    ]
    return result("schemes", cards)


def disease(a, cache):
    data = info()
    if a.report:
        report = a.report
        valid_labels = {(c["crop_id"], c["disease_id"]) for c in data["classes"]}
        accepted = report.outcome == "predicted"
        if (
            report.model_version != data["model_version"]
            or (accepted and (report.crop_id, report.disease_id) not in valid_labels)
            or (not accepted and report.disease_id is not None)
        ):
            return result(
                "disease",
                [],
                empty="The supplied result does not match the current screening model and supported labels.",
            )
        label = (
            "reported model label " + report.disease_id
            if accepted
            else "screening abstained"
        )
        return result(
            "disease",
            [
                Card(
                    kind="screening",
                    title="Shared screening result",
                    data={
                        "outcome": report.outcome,
                        "model_version": report.model_version,
                        "basis": "user_supplied_result",
                    },
                    text=f"From the screening result you shared: {label}. Model {report.model_version}. "
                    f"Measured external field-image accuracy {data['external_accuracy']:.1%}. "
                    "The image was not re-examined. A research label cannot confirm a diagnosis or determine treatment.",
                )
            ],
            report.inference_id,
        )
    return result(
        "disease",
        [
            Card(
                kind="screening",
                title="Research leaf screening",
                data={
                    k: data[k]
                    for k in (
                        "model_version",
                        "research_only",
                        "external_accuracy",
                        "crops",
                    )
                },
                text=f"Use Leaf image screening on this dashboard for an upload. Model {data['model_version']}; "
                f"measured external field-image accuracy {data['external_accuracy']:.1%}. An individual result "
                "requires the upload workflow. A model label cannot establish a diagnosis or treatment.",
            )
        ],
    )


REGISTRY = {
    "market": (Market, market),
    "forecast": (Replay, replay),
    "selling": (Simulation, selling),
    "weather": (Place, outlook),
    "risk": (Exposure, exposure),
    "knowledge": (EvidenceQuery, knowledge),
    "schemes": (SchemeQuery, schemes),
    "disease": (Screening, disease),
}


def execute(name, arguments, cache):
    if name not in REGISTRY:
        raise ValueError("Unknown assistant tool")
    schema, handler = REGISTRY[name]
    return handler(schema.model_validate(arguments), cache)
