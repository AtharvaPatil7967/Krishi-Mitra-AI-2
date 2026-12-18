"""Explicit private evidence selections, repeatable-read previews and reviewed HTML downloads."""
import base64
from datetime import date, datetime, timezone
from decimal import Decimal
from hashlib import sha256
from html import escape
import json
from typing import Annotated, Literal
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import Field, JsonValue, field_validator, model_validator

from app.environment import records, weather_view
from app.environment.api import CHANGE, ERRORS, Picked
from app.farm.auth import connection, sql
from app.farm.service import today
from app.schemas.contracts import Contract

router = APIRouter(prefix="/api/v1/farm/evidence/{farm_id}/{plot_id}/{cycle_id}", tags=["Private damage evidence"])
Kind = Literal["observation","photograph","irrigation","expense","harvest"]
LIMITATION = ("Private evidence organization report. The farmer reported the event. "
              "This document is not an official damage assessment or insurance certification. "
              "Eligibility, causation, settlement and policy requirements require independent review.")


class EvidenceLink(Contract):
    kind: Kind
    id: UUID


class DamageEventInput(Contract):
    request_id: UUID
    start: date
    end: date
    category: Literal["excess_rainfall","dry_conditions","flooding","wind_damage","visible_symptoms","other"]
    description: Annotated[str, Field(min_length=1,max_length=1000)]
    affected_m2: Annotated[Decimal, Field(gt=0,max_digits=16,decimal_places=4)] | None = None
    selected: list[EvidenceLink] = Field(default_factory=list,max_length=30)
    pune_weather_replay: bool = False

    @model_validator(mode="after")
    def validate_event(self):
        keys = {(item.kind,item.id) for item in self.selected}
        if self.end < self.start or not self.description.strip():
            raise ValueError("Enter an ordered date range and a damage description.")
        if len(keys)!=len(self.selected) or sum(kind=="photograph" for kind,_ in keys)>4:
            raise ValueError("Select each record once and up to four photographs.")
        return self


class EvidenceReceipt(Contract):
    id: UUID


class EvidenceCandidate(EvidenceReceipt):
    day: date
    summary: str


class DamageEventSummary(EvidenceReceipt):
    day: date
    category: str
    created_at: datetime


class PrivateEvidenceReport(Contract):
    report_id: UUID
    recorded_at: datetime
    farm: str
    plot: str
    crop: str
    context: dict[str,str]
    farmer_report: dict[str,JsonValue]
    chronology: list[dict[str,JsonValue]]
    checklist: dict[str,Literal["attached","missing","review_required","not_applicable"]]
    limitations: str


class PrivateEvidencePreview(Contract):
    report: PrivateEvidenceReport
    digest: str


class EvidenceApproval(Contract):
    reviewed: Literal[True]

    @field_validator("reviewed",mode="before")
    @classmethod
    def explicit_review(cls,value):
        if value is not True:
            raise ValueError("Confirm review before exporting.")
        return value
    digest: str = Field(pattern=r"^[a-f0-9]{64}$")


# SQL identifiers come exclusively from this fixed registry. RLS and cycle filters apply to every read.
SOURCES = {
    "observation": ("farm_environment.observations","observed_on","NOT archived","created_at,updated_at,condition,symptoms,notes,revision"),
    "photograph": ("farm_environment.observations","observed_on","NOT archived AND photo IS NOT NULL","created_at,updated_at,revision"),
    "irrigation": ("farm_environment.irrigation","occurred_on","NOT archived","created_at,updated_at,litres,method,cost_inr,revision"),
    "expense": ("farm_finance.expense_latest","occurred_on","action <> 'reversed'","recorded_at,revision,category,amount_inr,paid_on"),
    "harvest": ("farm_finance.inventory_events","occurred_on","kind='harvest'","recorded_at,quantity,unit,damaged_kg"),
}


def canonical(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,default=str,separators=(",",":"))


def scope(db,pick):
    parents = records.authorise(db,pick)
    if not sql(db,"SELECT to_regclass('farm_environment.damage_events')").scalar():
        raise HTTPException(503,"Private damage records require the separately activated evidence migration.")
    return parents


def inventory(db,pick,item,farm):
    entries = []
    images = {}
    for link in item.selected:
        table,day,where,columns = SOURCES[link.kind]
        row = sql(db,f"SELECT id,{day} AS day,{columns} FROM {table} WHERE cycle_id=:cycle AND id=:id AND {where}",
                  cycle=pick.cycle_id,id=link.id).mappings().first()
        if row is None:
            raise HTTPException(409,"A selected record is unavailable for this crop cycle. Review the evidence selection.")
        entry = dict(row,kind=link.kind,source=table,verification="Farmer record")
        if link.kind=="photograph":
            data = records.photo(db,pick,link.id)
            entry.update(sha256=sha256(data).hexdigest(),verification="Private derivative checksum; capture time unverified")
            images[str(link.id)] = data
        entries.append(entry)
    if item.pune_weather_replay:
        replay = weather_view.pinned()
        if (farm["state"] or "").casefold()!="maharashtra" or (farm["district"] or "").casefold()!="pune" or not replay:
            raise HTTPException(422,"Dated weather replay requires an eligible Pune location and verified archive.")
        local = ZoneInfo("Asia/Kolkata")
        points = [p for p in replay.points if item.start<=p.valid_at.astimezone(local).date()<=item.end]
        if not points:
            raise HTTPException(422,"The dated Pune replay has no targets during this event.")
        entries.append(dict(kind="weather",id=replay.snapshot_id,day=points[0].valid_at.astimezone(local).date(),
            source=replay.sources[0].source_url,recorded_at=replay.issued_at,sha256=weather_view.PIN,
            verification="Dated Pune forecast replay. Farm conditions unverified.",
            targets=[p.model_dump(mode="json") for p in points]))
    return sorted(entries,key=lambda x:(x["day"],x["kind"],str(x["id"]))),images


@router.get("/candidates",responses=ERRORS,response_model=list[EvidenceCandidate])
def candidates(request: Request,pick: Picked,kind: Kind,offset: Annotated[int,Field(ge=0,le=100000)]=0):
    with connection(request,snapshot=True) as db:
        scope(db,pick)
        table,day,where,_ = SOURCES[kind]
        summary = {"observation":"condition","photograph":"coalesce(plant_tag,condition)","expense":"concat(category,' · INR ',amount_inr)",
                   "harvest":"concat(quantity,' ',unit)","irrigation":"concat(method,' · ',litres,' L')"}[kind]
        return [dict(row) for row in sql(db,f"SELECT id,{day} AS day,{summary} AS summary FROM {table} WHERE cycle_id=:cycle AND {where} "
            f"ORDER BY {day} DESC,id LIMIT 50 OFFSET :offset",cycle=pick.cycle_id,offset=offset).mappings()]


@router.get("",responses=ERRORS,response_model=list[DamageEventSummary])
def events(request: Request,pick: Picked):
    with connection(request,snapshot=True) as db:
        scope(db,pick)
        return [dict(row) for row in sql(db,"SELECT id,created_at,details->>'start' AS day,details->>'category' AS category "
            "FROM farm_environment.damage_events WHERE cycle_id=:cycle ORDER BY created_at DESC,id",cycle=pick.cycle_id).mappings()]


@router.post("",dependencies=CHANGE,responses=ERRORS,response_model=EvidenceReceipt)
def create(request: Request,pick: Picked,body: DamageEventInput):
    with connection(request) as db:
        farm,plot,cycle = scope(db,pick)
        records.mutable(db,pick)
        payload = body.model_dump(mode="json")
        prior = sql(db,"SELECT id,details,cycle_id FROM farm_environment.damage_events WHERE request_id=:key",
                    key=body.request_id).mappings().first()
        if prior:
            if prior["details"]!=payload or prior["cycle_id"]!=pick.cycle_id:
                raise HTTPException(409,"Request identifier already used for different evidence.")
            return {"id":prior["id"]}
        if body.start<cycle["sowing_date"] or body.end>today():
            raise HTTPException(422,"Choose event dates between sowing and today.")
        if body.affected_m2 and body.affected_m2>(cycle["cultivated_area_m2"] or plot["area_m2"]):
            raise HTTPException(422,"Reported area exceeds the selected cultivated area.")
        inventory(db,pick,body,farm)
        if sql(db,"SELECT count(*) FROM farm_environment.damage_events").scalar_one()>=1000:
            raise HTTPException(409,"Private damage event limit reached.")
        event = uuid4()
        sql(db,"INSERT INTO farm_environment.damage_events(cycle_id,id,request_id,details) "
            "VALUES (:cycle,:id,:key,CAST(:payload AS jsonb))",cycle=pick.cycle_id,id=event,key=body.request_id,payload=canonical(payload))
        return {"id":event}


def review(db,pick,event_id):
    farm,plot,cycle = scope(db,pick)
    event = sql(db,"SELECT created_at,details FROM farm_environment.damage_events WHERE cycle_id=:cycle AND id=:id",
                cycle=pick.cycle_id,id=event_id).mappings().first()
    if event is None:
        raise HTTPException(404,"Private damage event unavailable.")
    body = DamageEventInput.model_validate(event["details"])
    entries,images = inventory(db,pick,body,farm)
    kinds = {e["kind"] for e in entries}
    report = dict(report_id=event_id,recorded_at=event["created_at"],farm=farm["name"],plot=plot["name"],crop=cycle["crop"],
        context=pick.model_dump(mode="json"),farmer_report=body.model_dump(mode="json",exclude={"selected","request_id","pune_weather_replay"}),
        chronology=entries,checklist={"farm_and_crop":"attached","description":"attached",
            **{kind:"attached" if kind in kinds else "missing" for kind in SOURCES},
            "weather":"attached" if "weather" in kinds else "missing","policy_documents":"review_required",
            "official_assessment":"not_applicable"},limitations=LIMITATION)
    return report,sha256(canonical(report).encode()).hexdigest(),images


@router.get("/{event_id}/preview",responses=ERRORS,response_model=PrivateEvidencePreview)
def preview(request: Request,pick: Picked,event_id: UUID):
    with connection(request,snapshot=True) as db:
        report,digest,_ = review(db,pick,event_id)
        return {"report":json.loads(canonical(report)),"digest":digest}


def render(report,images,generated):
    def fields(mapping):
        return "<dl>"+"".join("<dt>"+escape(str(k).replace("_"," "))+"</dt><dd>"+
            escape(canonical(v) if isinstance(v,(dict,list)) else str(v) if v is not None else "Unrecorded")+"</dd>"
            for k,v in mapping.items())+"</dl>"
    sections = []
    for entry in report["chronology"]:
        fragment = fields(entry)
        if entry["kind"]=="photograph":
            data = base64.b64encode(images[str(entry["id"])]).decode("ascii")
            fragment += '<img width="320" alt="Selected farmer photograph" src="data:image/jpeg;base64,'+data+'">'
        sections.append(fragment)
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="referrer" content="no-referrer">'
            '<meta http-equiv="Content-Security-Policy" content="default-src &#39;none&#39;; img-src data:">'
            '<title>Private crop damage evidence</title><main><h1>Private crop damage evidence</h1><p>'+escape(LIMITATION)+
            '</p><p>Farmer reviewed for export · '+escape(generated.isoformat())+'</p>'+
            fields({k:report[k] for k in ("report_id","recorded_at","farm","plot","crop")})+
            '<h2>Farmer-reported event</h2>'+fields(report["farmer_report"])+
            '<h2>Selected evidence in date order</h2>'+("".join(sections) or "<p>No supporting records selected.</p>")+
            '<h2>General documentation checklist</h2>'+fields(report["checklist"])+'</main></html>')


@router.post("/{event_id}/export",dependencies=CHANGE,responses=ERRORS,response_class=Response)
def export(request: Request,pick: Picked,event_id: UUID,body: EvidenceApproval):
    with connection(request,snapshot=True) as db:
        report,digest,images = review(db,pick,event_id)
        if digest!=body.digest:
            raise HTTPException(409,"The evidence changed. Review a fresh preview before export.")
        return Response(render(report,images,datetime.now(timezone.utc)),media_type="text/html",
            headers={"Content-Disposition":f'attachment; filename="crop-evidence-{event_id}.html"',"Cache-Control":"no-store"})

