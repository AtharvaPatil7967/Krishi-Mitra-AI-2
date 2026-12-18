"""Run the public chat API over real services. Evaluation always forces non-billable fallback."""

import json
import os
import sys
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter
from unittest.mock import patch
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.agents import orchestrator
from app.agents.tools import REGISTRY
from app.knowledge.repository import engine, sql
from app.main import app
from app.services import markets, risk_service
from fastapi.testclient import TestClient


def audit_card(c, t):
    checks = []
    with engine().connect() as db:
        for cite in c["citations"]:
            if cite.get("passage_id"):
                row = (
                    sql(
                        db,
                        """SELECT c.body,v.metadata FROM knowledge_chunks c JOIN knowledge_vectors x ON x.chunk_id=c.id
                    JOIN knowledge_versions v ON v.id=c.version_id WHERE c.id=:id""",
                        id=cite["passage_id"],
                    )
                    .mappings()
                    .one_or_none()
                )
                checks.append(
                    bool(
                        row
                        and row["body"] in c["text"]
                        and row["metadata"]["url"] == cite["url"]
                        and row["metadata"]["title"] == cite["title"]
                    )
                )
            elif t["tool"] == "schemes":
                scheme = sql(
                    db,
                    "SELECT details FROM scheme_references WHERE source_id=:id",
                    id=cite["source_id"],
                ).scalar_one()
                checks.append(
                    scheme["url"] == cite["url"]
                    and scheme["title"] == cite["title"]
                    and scheme["eligibility"] in c["text"]
                )
            else:
                checks.append(
                    any(
                        str(src.url) == cite["url"]
                        and str(src.source_id) == cite["source_id"]
                        for rule in risk_service.RULES
                        for src in rule["citations"]
                    )
                )
        for s in c["sources"]:
            checks.append(
                str(
                    sql(
                        db, "SELECT url FROM sources WHERE id=:sid", sid=s["source_id"]
                    ).scalar()
                )
                == s["source_url"]
            )
    return checks


def evaluate(output=None):
    cases = json.loads(
        (ROOT / "docs/AGENT_EVAL_CASES.json").read_text(encoding="utf-8")
    )
    sessions = {}
    records = []
    validations = []
    original = orchestrator.execute

    def measured(name, args, cache):
        try:
            REGISTRY[name][0].model_validate(args)
        except ValueError:
            validations.append(False)
            raise
        validations.append(True)
        return original(name, args, cache)

    with (
        patch.dict(os.environ, {"LLM_PROVIDER": "disabled", "LLM_DAILY_REQUESTS": "0"}),
        patch.object(orchestrator, "execute", measured),
        TestClient(app) as client,
    ):
        for case in cases:
            group = case.get("group")
            start = perf_counter()
            response = client.post(
                "/api/v1/assistant/chat",
                json={
                    "message": case["message"],
                    **case.get("input", {}),
                    **sessions.get(group, {}),
                },
            )
            ms = round(1000 * (perf_counter() - start), 2)
            response.raise_for_status()
            r = response.json()
            if group:
                sessions[group] = {
                    k: r[k] for k in ("session_token", "conversation_id")
                }
            traces = r["tools"]
            links = []
            facts = []
            for t in traces:
                for c in t["cards"]:
                    links.extend(audit_card(c, t))
                    d = c["data"]
                    if t["tool"] == "market":
                        row = markets.observation_by_id(UUID(d["observation_id"]))
                        facts.append(
                            bool(
                                row
                                and str(row.modal) == d["modal"]
                                and d["modal"] in c["text"]
                                and str(row.observed_on) in c["text"]
                                and c["kind"] == "historical"
                            )
                        )
                    if t["tool"] == "forecast":
                        facts.append(
                            c["kind"] == "historical"
                            and d["predicted_modal"] in c["text"]
                            and d["origin_date"] in c["text"]
                            and d["interval"] is None
                        )
                    if case["id"] == "selling-inputs":
                        facts.append(
                            float(d["difference_inr"]) == 180
                            and "2170.00" in c["text"]
                            and c["kind"] == "hypothetical"
                        )
                    if case["id"] == "historical-selling":
                        from app.schemas.selling import HistoricalSelling
                        from app.services.selling_service import compare

                        ref = compare(
                            HistoricalSelling.model_validate(case["input"]["scenario"])
                        )
                        facts.append(
                            d["price_source"] == ref.price_source
                            and c["kind"] == "historical"
                            and d["difference_inr"]
                            == ref.model_dump(mode="json")["difference_inr"]
                        )
                    if t["tool"] == "weather":
                        facts.append(
                            c["kind"] == "forecast"
                            and d["hour"]["valid_at"][:16] in c["text"]
                            and d["freshness"] == "fresh"
                        )
                    if case["id"] == "crop-followup":
                        facts.append(c["title"] == "Onion · Pune")
            records.append(
                {
                    "id": case["id"],
                    "latency_ms": ms,
                    "tools": [t["tool"] for t in traces],
                    "status": r["status"],
                    "selected_correct": sorted(t["tool"] for t in traces)
                    == sorted(case["tools"]),
                    "status_correct": r["status"] == case["status"],
                    "tool_statuses": [t["status"] for t in traces],
                    "links_checked": len(links),
                    "links_correct": sum(links),
                    "factual_checks": len(facts),
                    "factual_checks_passed": sum(facts),
                }
            )
    times = sorted(r["latency_ms"] for r in records)
    stats = {
        "cases": len(records),
        "selection_correct": sum(r["selected_correct"] for r in records),
        "status_correct": sum(r["status_correct"] for r in records),
        "valid_arguments": sum(validations),
        "executions": len(validations),
        "evidence_returning_calls": sum(
            s == "ok" for r in records for s in r["tool_statuses"]
        ),
        "expected_clarifications": sum(c["status"] == "clarification" for c in cases),
        "correct_clarifications": sum(
            c["status"] == "clarification" and r["status_correct"]
            for c, r in zip(cases, records)
        ),
        "citations_and_sources_checked": sum(r["links_checked"] for r in records),
        "citations_and_sources_correct": sum(r["links_correct"] for r in records),
        "factual_checks": sum(r["factual_checks"] for r in records),
        "factual_checks_passed": sum(r["factual_checks_passed"] for r in records),
        "median_ms": median(times),
        "p95_ms": times[ceil(0.95 * len(times)) - 1],
        "max_ms": max(times),
    }
    report = {
        "mode": "real_services_deterministic_routing",
        "hosted_generation": "not_verified",
        "provider_usage": None,
        "metrics": stats,
        "cases": records,
    }
    (output or ROOT / "docs/AGENT_EVAL_RESULTS.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write a separate evaluation result, preserving the historical report")
    evaluate(parser.parse_args().output)
