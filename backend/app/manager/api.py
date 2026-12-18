"""Typed JSON, progressive NDJSON, and opaque on-demand cancellation."""
import asyncio
from secrets import token_urlsafe
from threading import Event

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from starlette.concurrency import run_in_threadpool

from app.api.v1.router import ERRORS
from app.farm.auth import mutation
from app.manager.contracts import Cancellation, CancellationReceipt, Capabilities, FarmInputs, ManualInputs, Started, WorkflowResult
from app.manager.registry import SERVICES
from app.manager.routing import MAX_TOOLS, bind
from app.manager.specialists import owned_facts
from app.manager.workflow import DEADLINE_SECONDS, MAX_PARALLEL, MAX_WORKFLOWS, events

router=APIRouter(prefix="/api/v1",tags=["Farm action reviews"])
PUBLIC="/decisions/farm-manager"
PRIVATE="/farm/manager/review"
NDJSON="application/x-ndjson"
STREAMING={**ERRORS,200:{"content":{NDJSON:{"schema":{
    "type":"string","description":"One Started event, followed by tool progress and one Finished event, each on its own JSON line."
}}}}}
active: dict[str, Event]={}


async def watch(request,flag):
    while not flag.is_set():
        if await request.is_disconnected():
            flag.set()
            return
        await asyncio.sleep(.1)


async def response(request,context,stream,event_source=events):
    if len(active)>=MAX_WORKFLOWS:
        raise HTTPException(429,"Farm reviews are busy. Retry shortly.",headers={"Retry-After":"1"})
    token=token_urlsafe(24)
    cancel=active[token]=Event()
    if stream:
        async def send():
            try:
                yield Started(cancellation_token=token).model_dump_json()+"\n"
                async with asyncio.timeout(DEADLINE_SECONDS+1):
                    async for item in event_source(context,cancel):
                        yield item.model_dump_json()+"\n"
            finally:
                cancel.set()
                active.pop(token,None)
        return StreamingResponse(send(),media_type=NDJSON,headers={"X-Accel-Buffering":"no"})
    watcher=asyncio.create_task(watch(request,cancel))
    try:
        async for item in event_source(context,cancel):
            if item.event=='finished':
                return item.result
    finally:
        watcher.cancel()
        await asyncio.gather(watcher,return_exceptions=True)
        cancel.set()
        active.pop(token,None)


@router.get(PUBLIC+"/capabilities",response_model=Capabilities,responses=ERRORS)
def capabilities():
    return Capabilities(tools=[entry.availability for entry in SERVICES.values()],
        max_tools=MAX_TOOLS,max_parallel=MAX_PARALLEL,deadline_seconds=DEADLINE_SECONDS)


@router.post(PUBLIC,response_model=WorkflowResult,responses=STREAMING)
async def manual(request: Request,body: ManualInputs,stream: bool=False):
    return await response(request,bind(body),stream)


@router.post(PRIVATE,response_model=WorkflowResult,responses=STREAMING,dependencies=[Depends(mutation)])
async def farm(request: Request,body: FarmInputs,stream: bool=False):
    view=await run_in_threadpool(owned_facts,request,body)
    return await response(request,bind(body,request,view),stream)


@router.post(PUBLIC+"/cancel",response_model=CancellationReceipt,responses=ERRORS,status_code=202)
async def cancel(body: Cancellation):
    # Capability is issued per active stream. Uniform receipt reveals nothing about other runs.
    pending=active.get(body.token.get_secret_value())
    if pending is not None:
        pending.set()
    return CancellationReceipt()
