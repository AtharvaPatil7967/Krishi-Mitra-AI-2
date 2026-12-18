"""Environmental specialists on the existing bounded farm-review scheduler."""
from dataclasses import dataclass
from datetime import UTC, datetime
from threading import Event
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import Field
from starlette.concurrency import run_in_threadpool

from app.api.v1.router import ERRORS
from app.environment import records, weather_view
from app.environment.api import schema
from app.environment.contracts import FarmPlan, Plan, EnvironmentalSelection, WaterResult, WeatherView
from app.environment.water import calculate
from app.farm.service import AREA
from app.farm.auth import connection, mutation
from app.farm.contracts import Crop, Region
from app.finance.calculations import ZERO
from app.manager import api, routing, specialists, workflow
from app.manager.contracts import (
    Activity, FarmInputs, Finding, HealthFacts, ManualInputs, Payload, Progress, Tool, ToolAvailability, WorkflowResult,
)
from app.manager.registry import SERVICES, Service
from app.schemas.contracts import Contract

EnvironmentalTool=Tool | Literal["weather","irrigation"]
Focus=Literal["farm","finance","weather","irrigation","health","knowledge"]


class ReviewInput(Contract):
    message: str = Field(default="",max_length=1000)
    crop: Crop | None=None
    state: Region | None=None
    focus: list[Focus] = Field(default_factory=list,max_length=6)
    replay: bool=False
    snapshot_id: UUID | None=None
    water_plan: Plan | None=None


class OwnedReviewInput(ReviewInput):
    selection: EnvironmentalSelection
    budget_source: Literal["manual","recorded_remaining"]="manual"


class HealthSummary(Contract):
    recorded: HealthFacts
    condition_reports: list[dict[str,str | bool | None]]
    history_available: bool
    limitation: str


class EnvFinding(Finding):
    tool: EnvironmentalTool
    result: WeatherView | WaterResult | HealthSummary | Payload | None = None


class EnvActivity(Activity):
    source_tool: EnvironmentalTool


class EnvProgress(Progress):
    tool: EnvironmentalTool


class ReviewResult(WorkflowResult):
    activities: list[EnvActivity]
    tools: list[EnvFinding]


class Finished(Contract):
    event: Literal["finished"]="finished"
    result: ReviewResult


class EnvToolInfo(ToolAvailability):
    tool: EnvironmentalTool


class EnvironmentalCapabilities(Contract):
    tools: list[EnvToolInfo]
    max_parallel: int
    deadline_seconds: float


@dataclass(frozen=True)
class Bound:
    body: ReviewInput | OwnedReviewInput
    base: specialists.Bound

    @property
    def input(self):
        return self.base.input


def weather_check(ctx,_):
    return weather_view.read(ctx.body.snapshot_id,ctx.body.replay)


def water_check(ctx,previous):
    plan=ctx.body.water_plan
    if plan is None:
        raise specialists.Gap("input_needed","Supply a water plan with entered ET₀, crop coefficient and water resources.")
    if ctx.base.crop and plan.crop!=ctx.base.crop:
        raise specialists.Gap("conflict","The entered water plan crop differs from the selected crop.")
    if ctx.base.farm:
        source=ctx.body.budget_source
        view=ctx.base.farm
        ledger=previous.get("finance")
        budget=None
        if source=="recorded_remaining":
            if not ledger:
                raise specialists.Gap("unavailable","The owned budget is unavailable.")
            budget=max(ZERO,ledger.remaining_budget_inr) if ledger.remaining_budget_inr is not None else None
        owned_plan=FarmPlan.model_validate({**plan.model_dump(),"selection":ctx.body.selection,"budget_source":source})
        with connection(ctx.base.request,snapshot=True) as db:
            field=records.context(db,owned_plan.selection)
        if owned_plan.stage not in ("unknown",field.stage):
            raise specialists.Gap("conflict","The scenario stage differs from the farmer-reported crop stage.")
        if plan.area and plan.area.amount*AREA[plan.area.unit]>field.cultivated_area_m2:
            raise specialists.Gap("conflict","The calculation area exceeds the recorded cultivated area.")
        return calculate(owned_plan.model_copy(update={"stage":field.stage}),field.cultivated_area_m2,budget)
    return calculate(plan)


def health_check(ctx,_):
    recorded=specialists.health(ctx.base,{})
    try:
        with connection(ctx.base.request,snapshot=True) as db:
            schema(db)
            items=records.list_records(db,"observations",ctx.body.selection,None,None,0,5)
    except HTTPException as error:
        if error.status_code!=503:
            raise
        return HealthSummary(recorded=recorded,condition_reports=[],history_available=False,
                             limitation="The private observation schema is unavailable. The recorded stage remains visible.")
    return HealthSummary(recorded=recorded,condition_reports=[
        {"id":str(item.id),"observed_on":item.observed_on.isoformat(),"condition":item.condition,
         "has_photo":item.has_photo,"follow_up_on":item.follow_up_on.isoformat() if item.follow_up_on else None}
        for item in items],history_available=True,
        limitation="Condition and photo presence come from farmer reports. Image data and notes stay in the private timeline.")


def spec(name,adapter,inputs,output,secs,need,evidence):
    return Service(adapter,(inputs,),(output,),EnvToolInfo(tool=name,permission="public_or_owned",needs=need,
        timeout_seconds=secs,evidence=evidence,modes=["manual","owned"]))


ENV_SERVICES={**SERVICES,
    "health":spec("health",health_check,EnvironmentalSelection,HealthSummary,3,"Owned crop cycle","Farmer reports and research-only screening limits"),
    "weather":spec("weather",weather_check,ReviewInput,WeatherView,3,"Pinned replay or selected saved snapshot","Validated timestamps and source classification"),
    "irrigation":spec("irrigation",water_check,Plan,WaterResult,4,"Explicit research inputs and selected water and budget limits",
                       "Decimal water balance and current plot scope")}


def checked(ctx,node,previous):
    if node.tool not in ("weather","irrigation","health"):
        return EnvFinding.model_validate(workflow.checked(ctx.base,node,previous).model_dump())
    try:
        entry=ENV_SERVICES[node.tool]
        output=entry.verify(entry.adapter(ctx,previous))
        state="ok"
        detail="Review-ready information."
        if node.tool=="weather":
            detail=output.note
            if output.availability in ("missing","provider_disabled"):
                state="unavailable"
        if node.tool=="irrigation" and all(row.gross_required_l is None for row in output.scenarios):
            state="input_needed"
            detail="Enter the missing weather, water and crop assumptions."
        if node.tool=="health":
            detail=output.limitation
        return EnvFinding(tool=node.tool,status=state,detail=detail,result=output)
    except specialists.Gap as error:
        return EnvFinding(tool=node.tool,status=error.status,detail=error.detail)
    except (HTTPException,ValueError) as error:
        status="unavailable" if isinstance(error,HTTPException) and error.status_code!=422 else "input_needed"
        return EnvFinding(tool=node.tool,status=status,detail="The selected environmental data or assumptions could not be verified.")
    except Exception:
        return EnvFinding(tool=node.tool,status="unavailable",detail="The environmental check could not complete.")


NAMES={"weather":"Review the weather source and dates","irrigation":"Review the water estimate and available resources",
       "health":"Review reported crop conditions","finance":"Review remaining seasonal budget",
       "farm":"Review crop and plot context","knowledge":"Review applicable crop research"}


def render(ctx,findings,terminal):
    values=[]
    for item in findings:
        if item.status=="cancelled":
            continue
        missing=[]
        if item.tool=="weather" and item.status!="ok":
            missing=["Select a dated replay or an eligible saved weather snapshot."]
        if item.tool=="irrigation" and item.result:
            missing=list(dict.fromkeys(value for option in item.result.scenarios for value in option.missing))
        values.append(EnvActivity(title=NAMES[item.tool],reason=item.detail,category="information",
            priority="review",source_tool=item.tool,cycle_id=ctx.base.farm.cycle_id if ctx.base.farm else None,
            prerequisites=missing,review_timing="Check before making a field decision.",
            limitation="Environmental previews do not diagnose crop damage, control equipment or save financial records."))
    known={result.status for result in findings}
    if terminal:
        state,detail=terminal
    elif known=={"ok"}:
        state,detail="complete","Environmental review prepared from the selected information."
    elif "conflict" in known:
        state,detail="review_required","Review incompatible crop, plot or resource assumptions."
    elif "ok" in known:
        state,detail="partial","Some checks were available. Review the missing scope before acting."
    else:
        state,detail="needs_information","Provide an eligible weather reference or complete the manual assumptions."
    return ReviewResult(status=state,explanation=detail,as_of=datetime.now(UTC),activities=values,tools=findings)


@dataclass(frozen=True)
class Policy:
    services=ENV_SERVICES
    checker=staticmethod(checked)
    render=staticmethod(render)
    finding=EnvFinding
    progress=EnvProgress
    final=Finished


async def events(ctx,cancel:Event):
    body=ctx.body
    selected=list(body.focus)
    text=body.message.casefold()
    if body.replay or body.snapshot_id or any(word in text for word in ("weather","rainfall","temperature")):
        selected.append("weather")
    if body.water_plan or any(word in text for word in ("irrigation","water budget","water plan")):
        selected.append("irrigation")
    if any(word in text for word in ("photo","crop condition","observation")):
        selected.append("health")
    if "research" in text or "evidence" in text:
        selected.append("knowledge")
    nodes={}
    def add(name):
        if name in nodes: return
        deps=("farm",) if name in ("health","finance") else ()
        if name=="irrigation" and ctx.base.farm:
            deps=("finance",) if body.budget_source=="recorded_remaining" else ("farm",)
        for dependency in deps: add(dependency)
        nodes[name]=routing.Node(name,deps)
    for name in selected: add(name)
    async for item in workflow.events(ctx,cancel,nodes=tuple(nodes.values()),policy=Policy()):
        yield item


router=APIRouter(prefix="/api/v1",tags=["Environmental Action Center"])


@router.get("/environment/review/capabilities",response_model=EnvironmentalCapabilities,responses=ERRORS)
def capabilities():
    return EnvironmentalCapabilities(tools=[EnvToolInfo.model_validate(spec.availability.model_dump()) for spec in ENV_SERVICES.values()],
                        max_parallel=workflow.MAX_PARALLEL,deadline_seconds=workflow.DEADLINE_SECONDS)


@router.post("/environment/review",response_model=ReviewResult,responses=api.STREAMING)
async def manual(request: Request,body: ReviewInput,stream: bool=False):
    if body.replay and body.snapshot_id:
        raise HTTPException(422,"Select one weather input.")
    base=routing.bind(ManualInputs(message=body.message,crop=body.crop,state=body.state,focus=["farm"]))
    return await api.response(request,Bound(body,base),stream,events)


@router.post("/farm/environment/review",response_model=ReviewResult,responses=api.STREAMING,dependencies=[Depends(mutation)])
async def owned(request: Request,body: OwnedReviewInput,stream: bool=False):
    if body.replay and body.snapshot_id:
        raise HTTPException(422,"Select one weather input.")
    pick=body.selection
    binding=FarmInputs(message=body.message,crop=body.crop,state=body.state,focus=["farm"],plot_id=pick.plot_id,
                       selection={"farm_id":pick.farm_id,"cycle_id":pick.cycle_id})
    facts=await run_in_threadpool(specialists.owned_facts,request,binding)
    base=routing.bind(binding,request,facts)
    return await api.response(request,Bound(body,base),stream,events)
