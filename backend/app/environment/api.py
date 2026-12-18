"""Read-only water scenarios, explicit environmental writes and private photo access."""
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, Response, UploadFile
from pydantic import ValidationError

from app.api.v1.router import ERRORS, guarded
from app.environment import records, weather_view
from app.environment.contracts import (
    EnvironmentContext, FarmPlan, IrrigationCorrection, IrrigationHistory, IrrigationInput, IrrigationRecord,
    ObservationCorrection, ObservationInput, ObservationRecord, Plan, ReportedWeather, RiskView, EnvironmentalSelection, WaterResult, WeatherView,
)
from app.environment.water import calculate
from app.farm.auth import connection, mutation, sql
from app.farm.contracts import Crop, Stage
from app.finance.calculations import ZERO
from app.finance.contracts import EventDate
from app.finance.service import summary
from app.schemas.contracts import Contract
from app.vision.preprocessing import MAX_BYTES

router=APIRouter(prefix="/api/v1",tags=["Water and crop environment"])
CYCLE="/farm/environment/{farm_id}/{plot_id}/{cycle_id}"
CHANGE=[Depends(mutation)]
Limit=Annotated[int,Query(ge=1,le=50)]
Offset=Annotated[int,Query(ge=0,le=1000)]


class RiskInput(Contract):
    crop: Crop
    stage: Stage = "unknown"
    snapshot_id: UUID | None = None
    reported: ReportedWeather | None = None


def selection(farm_id: UUID,plot_id: UUID,cycle_id: UUID):
    return EnvironmentalSelection(farm_id=farm_id,plot_id=plot_id,cycle_id=cycle_id)


Picked=Annotated[EnvironmentalSelection,Depends(selection)]


def schema(db):
    if not sql(db,"SELECT to_regnamespace('farm_environment') IS NOT NULL").scalar():
        raise HTTPException(503,"Private environmental histories need the separately activated environmental schema.")


def date_range(from_on,to_on):
    if from_on and to_on and from_on>to_on:
        raise HTTPException(422,"Choose an end date on or after the starting date.")


@router.get("/environment/weather",response_model=WeatherView,responses=ERRORS)
def weather(snapshot_id: UUID | None=None,replay: bool=False):
    if snapshot_id is not None and replay:
        raise HTTPException(422,"Select a saved snapshot or the pinned replay.")
    return guarded(lambda:weather_view.read(snapshot_id,replay))


@router.post("/environment/risk",response_model=RiskView,responses=ERRORS)
def risk(body: RiskInput):
    if body.reported is not None and body.snapshot_id is not None:
        raise HTTPException(422,"Review a farmer observation or a weather snapshot separately.")
    view=guarded(lambda:weather_view.read(body.snapshot_id)) if body.snapshot_id else None
    return weather_view.review(body.crop,body.stage,view,body.reported)


@router.post("/environment/irrigation/plan",response_model=WaterResult,responses=ERRORS)
def water_plan(body: Plan):
    return calculate(body)


def farm_plan(request,body):
    with connection(request,snapshot=True) as db:
        view=records.context(db,body.selection)
        if view.crop!=body.crop or body.stage not in ("unknown",view.stage):
            raise HTTPException(422,"Use the selected crop cycle's identity and reported stage.")
        if body.area is not None:
            from app.farm.service import AREA
            if body.area.amount*AREA[body.area.unit]>view.cultivated_area_m2:
                raise HTTPException(422,"The assumed area exceeds the selected cultivated area.")
        budget=None
        if body.budget_source=="recorded_remaining":
            if not sql(db,"SELECT to_regnamespace('farm_finance') IS NOT NULL").scalar():
                raise HTTPException(503,"Recorded budgets need the separately activated finance schema.")
            amount=summary(db,body.selection.cycle_id).budget.remaining_inr
            budget=max(ZERO,amount) if amount is not None else None
    return calculate(body.model_copy(update={"stage":view.stage}),view.cultivated_area_m2,budget)


@router.post("/farm/environment/irrigation/plan",response_model=WaterResult,responses=ERRORS,dependencies=CHANGE)
def owned_plan(request: Request,body: FarmPlan):
    return farm_plan(request,body)


@router.get(CYCLE+"/context",response_model=EnvironmentContext,responses=ERRORS)
def farm_context(request: Request,pick: Picked):
    with connection(request,snapshot=True) as db:
        return records.context(db,pick)


@router.get(CYCLE+"/irrigation",response_model=IrrigationHistory,responses=ERRORS)
def irrigation_history(request: Request,pick: Picked,from_on: EventDate | None=None,to_on: EventDate | None=None,
                       limit: Limit=20,offset: Offset=0):
    date_range(from_on,to_on)
    with connection(request,snapshot=True) as db:
        schema(db)
        return records.list_records(db,"irrigation",pick,from_on,to_on,offset,limit)


@router.post(CYCLE+"/irrigation",response_model=IrrigationRecord,responses=ERRORS,dependencies=CHANGE)
def create_irrigation(request: Request,pick: Picked,body: IrrigationInput):
    with connection(request) as db:
        schema(db)
        return records.create(db,"irrigation",pick,body)


@router.put(CYCLE+"/irrigation/{record_id}",response_model=IrrigationRecord,responses=ERRORS,dependencies=CHANGE)
def revise_irrigation(request: Request,pick: Picked,record_id: UUID,body: IrrigationCorrection):
    with connection(request) as db:
        schema(db)
        return records.revise(db,"irrigation",pick,record_id,body)


@router.get(CYCLE+"/observations",response_model=list[ObservationRecord],responses=ERRORS)
def observation_history(request: Request,pick: Picked,from_on: EventDate | None=None,to_on: EventDate | None=None,
                        limit: Limit=20,offset: Offset=0):
    date_range(from_on,to_on)
    with connection(request,snapshot=True) as db:
        schema(db)
        return records.list_records(db,"observations",pick,from_on,to_on,offset,limit)


@router.post(CYCLE+"/observations",response_model=ObservationRecord,responses=ERRORS,dependencies=CHANGE)
def create_observation(request: Request,pick: Picked,body: ObservationInput):
    with connection(request) as db:
        schema(db)
        return records.create(db,"observations",pick,body)


@router.post(CYCLE+"/observations/with-photo",response_model=ObservationRecord,responses=ERRORS,dependencies=CHANGE)
def create_observation_with_photo(request: Request,pick: Picked,payload: Annotated[str,Form(max_length=2048)],
                                  image: Annotated[UploadFile,File()]):
    with connection(request,snapshot=True) as db:
        schema(db)
        records.authorise(db,pick)
    try:
        body=ObservationInput.model_validate_json(payload)
    except ValidationError:
        raise HTTPException(422,"Review the observation dates and entered fields.") from None
    data=image.file.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES:
        raise HTTPException(413,"The photo exceeds 5 MiB.")
    clean=records.photo_bytes(data,image.content_type)
    with connection(request) as db:
        return records.create(db,"observations",pick,body,clean)


@router.put(CYCLE+"/observations/{record_id}",response_model=ObservationRecord,responses=ERRORS,dependencies=CHANGE)
def revise_observation(request: Request,pick: Picked,record_id: UUID,body: ObservationCorrection):
    with connection(request) as db:
        schema(db)
        return records.revise(db,"observations",pick,record_id,body)


@router.get(CYCLE+"/observations/{record_id}/photo",response_class=Response,
            responses={**ERRORS,200:{"content":{"image/jpeg":{"schema":{"type":"string","format":"binary"}}}}})
def photo(request: Request,pick: Picked,record_id: UUID):
    with connection(request,snapshot=True) as db:
        schema(db)
        data=records.photo(db,pick,record_id)
    return Response(data,media_type="image/jpeg",headers={"Content-Disposition":'inline; filename="crop-observation.jpg"'})
