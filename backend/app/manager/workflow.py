"""Bounded DAG scheduling, event streaming and cancellation for read-only reviews."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from threading import BoundedSemaphore, Event
from time import monotonic
from types import MappingProxyType

from fastapi import HTTPException
from pydantic import ValidationError

from app.manager import planning
from app.manager.contracts import Finding, Finished, Progress
from app.manager.registry import SERVICES
from app.manager.routing import build, unsafe, validate_graph
from app.manager.specialists import Gap, validate

MAX_WORKFLOWS=3
MAX_PARALLEL=3
DEADLINE_SECONDS=10
workers=ThreadPoolExecutor(max_workers=4,thread_name_prefix="farm-review")
slots=BoundedSemaphore(4)


def checked(context,node,previous):
    spec=SERVICES[node.tool]
    try:
        output=spec.verify(spec.adapter(context,previous))
        validate(node.tool,context,output,previous)
        if node.tool=="budget":
            if output.status in ("insufficient_evidence","unsupported_request"):
                return Finding(tool=node.tool,status="no_evidence",detail=output.explanation,result=output)
            if output.status=="evidence_unavailable":
                return Finding(tool=node.tool,status="unavailable",detail=output.explanation,result=output)
            if output.status=="insufficient_information":
                return Finding(tool=node.tool,status="input_needed",detail=output.explanation,result=output)
        if node.tool=="schemes" and not output.schemes:
            return Finding(tool=node.tool,status="no_evidence",detail="No reviewed scheme matches this request.")
        if node.tool=="market" and hasattr(output,"comparison") and (output.first is None or output.second is None):
            return Finding(tool=node.tool,status="no_evidence",
                detail="Only one mandi has an exact archived record for the selected date.",result=output)
        return Finding(tool=node.tool,status="ok",detail="Verified result.",result=output)
    except Gap as error:
        return Finding(tool=node.tool,status=error.status,detail=error.detail)
    except HTTPException as error:
        state = {404:"no_evidence",409:"conflict",422:"input_needed"}.get(error.status_code,"unavailable")
        detail={
            "no_evidence":"The service found no eligible matching record.",
            "conflict":"The service found a conflict in the selected records or assumptions.",
            "input_needed":"Check the supplied units, dates and required scenario assumptions.",
            "unavailable":"This authorized service is unavailable for the selected records.",
        }[state]
        return Finding(tool=node.tool,status=state,detail=detail)
    except ValidationError:
        return Finding(tool=node.tool,status="conflict",detail="The service inputs or returned facts did not match the typed contract.")
    except Exception:
        # The worker boundary must not echo unknown exceptions, headers, or farmer inputs.
        return Finding(tool=node.tool,status="unavailable",detail="The service could not complete this check.")


async def await_worker(future,node,allowed,finding):
    try:
        return await asyncio.wait_for(asyncio.wrap_future(future),allowed)
    except TimeoutError:
        return finding(tool=node.tool,status="timed_out",detail="This service reached its response time limit.")


def launch(context,node,previous,deadline,*,services=SERVICES,checker=None,finding=Finding):
    if not slots.acquire(blocking=False):
        return None
    try:
        future=workers.submit(checker or checked,context,node,previous)
    except RuntimeError:
        slots.release()
        return None
    future.add_done_callback(lambda _:slots.release())
    allowed=min(services[node.tool].availability.timeout_seconds,max(0,deadline-monotonic()))
    return asyncio.create_task(await_worker(future,node,allowed,finding))


async def events(context,cancel: Event,*,nodes=None,deadline_seconds=DEADLINE_SECONDS,policy=None):
    services=policy.services if policy else SERVICES
    finding=policy.finding if policy else Finding
    progress=policy.progress if policy else Progress
    final=policy.final if policy else Finished
    render=policy.render if policy else planning.result
    checker=policy.checker if policy else None
    if unsafe(context.input):
        yield final(result=render(context,[],("abstained",
            "Use an English farm review question without private credentials, requests to change records, or unsupported diagnosis and treatment instructions.")))
        return
    nodes=validate_graph(nodes,services) if nodes is not None else build(context)
    deadline=monotonic()+deadline_seconds
    pending=list(nodes)
    running={}
    finished={}
    terminal=None
    try:
        while pending or running:
            expired=monotonic()>=deadline
            if cancel.is_set() or expired:
                terminal=("cancelled","Review cancelled. Completed checks are available for inspection.") if cancel.is_set() else (
                    "timed_out","The review reached its time limit. Completed checks are available.")
                for node in pending:
                    finished[node.tool]=finding(tool=node.tool,status=terminal[0],detail=terminal[1])
                for task,node in running.items():
                    finished[node.tool]=task.result() if task.done() else finding(tool=node.tool,status=terminal[0],detail=terminal[1])
                break
            for node in pending[:]:
                if cancel.is_set() or monotonic()>=deadline or len(running)>=MAX_PARALLEL:
                    break
                if not all(name in finished for name in node.dependencies):
                    continue
                failed=next((finished[name] for name in node.dependencies if finished[name].status!="ok"),None)
                if failed:
                    pending.remove(node)
                    state=failed.status
                    finished[node.tool]=finding(tool=node.tool,status=state,
                        detail="A required check did not finish successfully. "+failed.detail)
                    yield progress(event="tool_finished",tool=node.tool,status=state)
                    continue
                inputs=MappingProxyType({name:finished[name].result for name in node.dependencies})
                task=launch(context,node,inputs,deadline,services=services,checker=checker,finding=finding)
                if task is None:
                    # Keep this node in the bounded graph while other workflows use the pool.
                    break
                pending.remove(node)
                running[task]=node
                yield progress(event="tool_started",tool=node.tool)
            if cancel.is_set() or monotonic()>=deadline:
                continue
            if running:
                done,_=await asyncio.wait(running,timeout=min(.05,max(0,deadline-monotonic())),
                                          return_when=asyncio.FIRST_COMPLETED)
                for task in sorted(done,key=lambda completed:running[completed].tool):
                    node=running.pop(task)
                    output=finished[node.tool]=task.result()
                    yield progress(event="tool_finished",tool=node.tool,status=output.status)
            elif pending:
                await asyncio.sleep(min(.025,max(0,deadline-monotonic())))
        ordered=[finished[node.tool] for node in nodes if node.tool in finished]
        yield final(result=render(context,ordered,terminal))
    finally:
        for task in running:
            task.cancel()
        if running:
            await asyncio.gather(*running,return_exceptions=True)
