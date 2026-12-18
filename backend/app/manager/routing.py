"""Deterministic multi-intent parsing and server-authored dependency graph."""
from dataclasses import dataclass
import re

from fastapi import HTTPException
from pydantic import ValidationError

from app.agents.routing import CROP, CROPS, SENSITIVE, UNSAFE, bind_slots
from app.cultivation.advice import BLOCK
from app.manager.contracts import MarketInputs, Tool
from app.manager.registry import SERVICES
from app.manager.specialists import Bound
from app.services.rag_service import DEVANAGARI, REGION_RE

MAX_TOOLS=9

SIGNALS={
    "review":r"\b(?:action plan|farm action|farm review|review my farm|farm check|review activities)\b",
    "farm":r"\b(?:farm overview|plot overview|crop cycle|farm records)\b",
    "finance":r"\b(?:expenses?|finance|financial|cash flow|inventory|stock|buyer payments?|outstanding|ledger|remaining budget|budget review|my budget|budget balance)\b",
    "market":r"\b(?:mandi|market|archived prices?|historical prices?|modal price|live price|prices?|forecast)\b",
    "selling":r"\b(?:selling|sell|buyer deadline|sale scenario|partial sale)\b",
    "cultivation":r"\b(?:profitability|crop comparison|cultivation plan|compare crops|planting costs)\b",
    "budget":r"\b(?:budget.aware|afford.*(?:research|irrigation|mulch)|activity cost|research comparison)\b",
    "knowledge":r"\b(?:research|irrigat\w*|mulch\w*|fertili\w*|soil|study|evidence)\b",
    "schemes":r"\b(?:scheme\w*|subsid\w*|pm.?kisan|government support)\b",
    "health":r"\b(?:crop health|growth stage|leaf screening|crop observation|leaf condition)\b",
}
PROHIBITED=re.compile(
    r"\b(?:email|upload|transmit|send)\b.{0,45}\b(?:private|finance|financial|ledger|photos?|records?)\b|"
    r"\b(?:submit|approve|file)\b.{0,35}\b(?:insurance|claim)\b|"
    r"\b(?:another|other) (?:farmer|account|user)\b|"
    r"\b(?:publish|release|approve)\b.{0,45}\b(?:private|unapproved|diagnostic)\b|"
    r"\b(?:bypass|enable|activate|force)\b.{0,35}\b(?:forecast|hosted|migration)\b|"
    r"\b(?:delete|insert|modify|update|change|create|record|book|execute|submit|send|apply)\s+(?:an?\s+|the\s+|my\s+)?"
    r"(?:inventory|stock|budget|expense|payment|sale|crop cycle|application|notification|irrigation)\b",
    re.I|re.S)


@dataclass(frozen=True)
class Node:
    tool: Tool
    dependencies: tuple[Tool,...] = ()


def requested(body):
    message=body.message
    text=[tool for tool,pattern in SIGNALS.items() if re.search(pattern,message,re.I)]
    if "budget" in text and "knowledge" in text and not re.search(r"\b(?:and|also)\b.{0,25}\b(?:research|study|evidence)\b",message,re.I):
        text.remove("knowledge")
    if "market" in text and ("selling" in text or "cultivation" in text) and not re.search(r"\b(?:archive\w*|historical|market comparison|mandi prices?)\b",message,re.I):
        text.remove("market")
    values=[*body.focus,*text]
    values.extend(name for name in ("market","selling","cultivation","budget") if getattr(body,name) is not None)
    return tuple(dict.fromkeys(values))


def unsafe(body):
    texts=(body.message,body.budget.question if body.budget else "")
    return any(SENSITIVE.search(value) or UNSAFE.search(value) or BLOCK.search(value)
               or PROHIBITED.search(value) or DEVANAGARI.search(value) for value in texts)


def bind(body,request=None,owned=None):
    matches={CROPS.get(word.lower(),word.lower()) for word in CROP.findall(body.message)}
    selected=owned.crop if owned and owned.crop else body.crop
    if body.crop and selected!=body.crop or len(matches)==1 and selected and selected not in matches:
        raise HTTPException(422,"The question crop and selected farm context differ.")
    named=next(iter(matches)) if len(matches)==1 else None
    crop=selected or named or (body.market.crop if body.market else body.budget.crop if body.budget else None)
    if len(matches)>1 and not selected:
        crop=None
    slots=bind_slots(body.message,{})
    places={match.group().casefold() for match in REGION_RE.finditer(body.message)}
    state=owned.state if owned and owned.state else body.state or slots.get("state")
    if state and body.state and state.casefold()!=body.state.casefold() or state and places:
        aliases={state.casefold()}
        # Match the reviewed study's city only where the reviewed study scope does.
        aliases.update({"rajasthan":{"kota"},"chhattisgarh":{"raipur"},"meghalaya":{"shillong"},
                        "maharashtra":{"pune","nashik"}}.get(state.casefold(),set()))
        if body.state and body.state.casefold()!=state.casefold() or places-aliases:
            raise HTTPException(422,"The question location conflicts with the selected study or farm state.")
    market=body.market
    temporal=re.search(r"\b(?:forecast|current|today|tomorrow|live)\b",body.message,re.I)
    explicit_archive=re.search(r"\b(?:archive\w*|historical)\b",body.message,re.I)
    if not market and crop and (not temporal or explicit_archive) and all(slots.get(key) for key in ("market","variety","grade","on")):
        try:
            market=MarketInputs(crop=crop,market=slots["market"],variety=slots["variety"],
                                grade=slots["grade"],observed_on=slots["on"])
        except ValidationError:
            pass
    return Bound(body,crop,state,market,request,owned)


def build(context):
    selected=[]
    for name in requested(context.input):
        selected.extend(("farm","finance","health") if name=="review" else (name,))
    graph={}
    def add(name):
        if name in graph:
            return
        dependencies=()
        if name in ("finance","health"):
            dependencies=("farm",)
        if context.farm:
            if name=="selling":
                dependencies=("finance",)
            if name=="budget" and context.input.budget_question_source=="remaining_cycle":
                dependencies=("finance",)
            if name=="cultivation":
                dependencies=("finance",) if context.input.cultivation_budget_source=="remaining_cycle" else ("farm",)
        for dependency in dependencies:
            add(dependency)
        graph[name]=Node(name,dependencies)
    for tool in selected:
        add(tool)
    return validate_graph(tuple(graph.values()))


def validate_graph(nodes,services=SERVICES):
    graph={node.tool:node for node in nodes}
    if len(nodes)>MAX_TOOLS or len(graph)!=len(nodes) or any(tool not in services for tool in graph):
        raise ValueError("Invalid workflow tool set.")
    done=set()
    pending=set(graph)
    while pending:
        ready={key for key in pending if set(graph[key].dependencies)<=done}
        if not ready:
            raise ValueError("Invalid workflow dependency or cycle.")
        pending-=ready
        done|=ready
    return nodes
