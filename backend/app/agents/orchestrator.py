"""One bounded tool round and one optional extractive composition round per turn."""

import asyncio
import logging
import re
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from threading import BoundedSemaphore
from time import monotonic

from fastapi import HTTPException
from pydantic import ValidationError

from app.agents.context import sessions
from app.agents.contracts import Reply, Trace
from app.agents.provider import Config, Gateway, ProviderFailure, Responses, evidence_cards, render_selection
from app.agents.routing import Plan, SENSITIVE, UNSAFE, prepare, route
from app.services.rag_service import DEVANAGARI
from app.agents.tools import REGISTRY, execute

log = logging.getLogger(__name__)
workers = ThreadPoolExecutor(max_workers=4, thread_name_prefix="agri-tool")
slots = BoundedSemaphore(4)


async def perform(plan, cache, deadline):
    if plan.args is None:
        return Trace(tool=plan.name, status="clarification", detail=plan.question)
    remaining = deadline - monotonic()
    if remaining <= 0 or not slots.acquire(blocking=False):
        return Trace(
            tool=plan.name,
            status="unavailable",
            detail="Service busy or turn deadline reached.",
        )
    future = workers.submit(execute, plan.name, plan.args, cache)
    future.add_done_callback(lambda _: slots.release())
    try:
        trace = await asyncio.wait_for(asyncio.wrap_future(future), min(12, remaining))
        for card in trace.cards:
            material = " ".join(
                [card.title, card.text, *[c.title for c in card.citations]]
            )
            if UNSAFE.search(material) or re.search(
                r"\bsk-[A-Za-z0-9_-]{8,}", material
            ):
                return Trace(
                    tool=plan.name,
                    status="no_evidence",
                    detail="The returned evidence requires review.",
                )
        return trace
    except TimeoutError:
        return Trace(
            tool=plan.name,
            status="unavailable",
            detail="Service reached its time limit. Please retry.",
        )
    except ValidationError:
        return Trace(
            tool=plan.name,
            status="clarification",
            detail="Please check the supplied dates, units and numeric limits.",
        )
    except HTTPException as e:
        if e.status_code in (404, 409, 422):
            return Trace(
                tool=plan.name,
                status="no_evidence",
                detail="No supported service record matches these inputs.",
            )
    except Exception as error:  # noqa: BLE001 - isolate service failures at the tool boundary
        log.warning(
            "agent_service_failure tool=%s category=%s", plan.name, type(error).__name__
        )
    return Trace(
        tool=plan.name,
        status="unavailable",
        detail="Service unavailable or timed out. Please retry.",
    )


def resolve_provider_calls(calls, candidates, limit):
    allowed = {plan.name: plan for plan in candidates}
    agreed, call_ids, names = [], set(), set()
    if not isinstance(calls, list) or not 1 <= len(calls) <= limit:
        raise ProviderFailure("invalid_tool")
    for call in calls:
        if not isinstance(call, tuple) or len(call) != 2:
            raise ProviderFailure("invalid_tool")
        call_id, plan = call
        if (not isinstance(call_id, str) or not 1 <= len(call_id) <= 120 or call_id in call_ids
                or not isinstance(plan, Plan) or not isinstance(plan.name, str)
                or plan.name in names or allowed.get(plan.name) != plan):
            raise ProviderFailure("invalid_tool")
        agreed.append((call_id, allowed[plan.name]))
        call_ids.add(call_id)
        names.add(plan.name)
    return agreed


async def chat(body, request_id, config=None, provider_factory=Responses):
    configuration_error = False
    try:
        cfg = config or Config()
    except ValidationError:
        cfg = Config.model_construct()
        configuration_error = True
    deadline = monotonic() + cfg.llm_timeout_seconds
    with sessions.turn(body) as session:
        traces = []
        warnings = (
            ["Invalid provider settings. Using local tools."]
            if configuration_error
            else []
        )
        mode = "tool_assisted"
        provider: Gateway | None = None
        composition_origin = "local_tools"
        gateway_ready = cfg.enabled and (cfg.llm_allow_network or provider_factory is not Responses)
        private_input = bool(body.screening or body.scenario or body.farm_context)
        answer = ""
        status = "abstained"
        if body.reset:
            status, answer = "answered", "A new conversation is ready."
        elif body.language != "en" or DEVANAGARI.search(body.message):
            answer = "The evaluated assistant currently supports English questions."
        elif SENSITIVE.search(body.message) or UNSAFE.search(body.message):
            answer = "Please ask an agricultural question using only the crop, location and relevant farm assumptions."
        else:
            bound, plans = route(body, session)
            selected = plans
            calls = []
            if gateway_ready and not private_input:
                provider = provider_factory(cfg, deadline)
                candidates = plans or [
                    prepare(n, body.message, bound, body) for n in REGISTRY
                ]
                try:
                    # Leave time for deterministic tools if routing stalls.
                    remaining = max(0, deadline - monotonic())
                    async with asyncio.timeout(min(6, remaining / 2)):
                        proposed = await provider.select(body.message, deepcopy(candidates))
                    calls = resolve_provider_calls(proposed, candidates, cfg.llm_max_tool_calls)
                    selected = [p for _, p in calls]
                    if plans and {p.name for p in plans} != {p.name for p in selected}:
                        calls = []
                        selected = plans
                        warnings.append(
                            "Using the local plan to cover all explicitly requested services."
                        )
                except (ProviderFailure, TimeoutError) as exc:
                    warnings.append("Hosted routing unavailable. Using local tools.")
                    log.info("agent_provider request=%s category=%s", request_id, type(exc).__name__)
            if len(selected) > cfg.llm_max_tool_calls:
                answer = "Please split this request into fewer services."
            elif not selected:
                answer = "I can check archived prices, replay forecasts, selling assumptions, weather, crop research, schemes or leaf screening. Which would help?"
            else:
                cache = {}
                for plan in selected:
                    trace = await perform(plan, cache, deadline)
                    traces.append(trace)
                    log.info(
                        "agent_tool request=%s tool=%s status=%s",
                        request_id,
                        trace.tool,
                        trace.status,
                    )
                    if trace.status == "unavailable" and (
                        monotonic() >= deadline or "time limit" in trace.detail
                    ):
                        break
                pending = next((t for t in traces if t.status == "clarification"), None)
                ok = any(t.status == "ok" for t in traces)
                status = (
                    "clarification" if pending else "answered" if ok else "abstained"
                )
                session.pending = pending.tool if pending else None
                session.slots = bound
                session.history.append(tuple(t.tool for t in traces))
                answer = (
                    " ".join(t.detail for t in traces if t.detail)
                    or "Here is the evidence returned by the requested services."
                )
                if provider and calls and len(calls) == len(traces) and ok:
                    try:
                        async with asyncio.timeout(max(0, deadline - monotonic())):
                            selected_ids = await provider.compose(calls, traces)
                        composed = render_selection(selected_ids, traces)
                        if composed:
                            answer = composed + (
                                "\n\n" + answer if any(t.detail for t in traces) else ""
                            )
                            mode = "hosted_extractive"
                            composition_origin = ("hosted_selection" if provider_factory is Responses
                                                  else "mock_transport")
                        else:
                            status = "clarification" if pending else "abstained"
                            answer = (
                                "The available passages do not support a hosted answer."
                                + (" " + pending.detail if pending else "")
                            )
                            warnings.append(
                                "Retrieved material is shown for source review."
                            )
                    except (ProviderFailure, TimeoutError):
                        warnings.append(
                            "Hosted composition unavailable. Showing validated tool evidence."
                        )
        cards = [c for t in traces for c in t.cards]
        citations = {
            (str(c.source_id), c.passage_id): c
            for card in cards
            for c in card.citations
        }
        sources = {
            (str(s.source_id), s.observed_on, s.collected_at): s
            for card in cards
            for s in card.sources
        }
        return Reply(
            conversation_id=session.id,
            session_token=session.token,
            status=status,
            answer=answer,
            citations=list(citations.values()),
            tools=traces,
            sources=list(sources.values()),
            warnings=warnings,
            provider_status=(
                "invalid_configuration"
                if configuration_error
                else "unavailable"
                if any(w.startswith("Hosted ") and "unavailable" in w for w in warnings)
                else "configured"
                if gateway_ready and not private_input
                else "disabled"
            ),
            request_id=request_id,
            mode=mode,
            usage=(provider.usage or None) if provider else None,
            citation_bindings=[reference for trace in traces for reference, _ in evidence_cards(trace)],
            composition_origin=composition_origin,
        )
