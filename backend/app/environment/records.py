"""Owner authorizations, idempotent creation and bounded private derivatives."""
import io
import json
from hashlib import sha256
from uuid import uuid4

from fastapi import HTTPException
from PIL import Image

from app.environment.contracts import EnvironmentContext, IrrigationHistory, IrrigationRecord, ObservationRecord
from app.farm.auth import sql
from app.farm.service import owned, today
from app.vision.preprocessing import ImageError, decode

PHOTO_LIMIT=20*1024*1024
COUNT_LIMIT=1000
COMMON="id,request_id,revision,archived,created_at,updated_at,correction_reason"
IRRIGATION=COMMON+",occurred_on,amount,unit,litres,method,duration_minutes,observed_rainfall_mm,cost_inr,notes"
OBSERVATIONS=COMMON+",observed_on,condition,symptoms,notes,follow_up_on,follows_id,plant_tag,(photo IS NOT NULL) AS has_photo"
PROJECTIONS={"irrigation":IRRIGATION,"observations":OBSERVATIONS}


def authorise(db,pick):
    farm=owned(db,"farms",pick.farm_id)
    plot=owned(db,"plots",pick.plot_id)
    cycle=owned(db,"cycles",pick.cycle_id)
    if plot["farm_id"]!=pick.farm_id or cycle["plot_id"]!=pick.plot_id:
        raise HTTPException(404,"Owned farm, plot or crop cycle not found.")
    return farm,plot,cycle


def context(db,pick):
    farm,plot,cycle=authorise(db,pick)
    return EnvironmentContext(farm_name=farm["name"],plot_name=plot["name"],crop=cycle["crop"],stage=cycle["stage"],
        cultivated_area_m2=cycle["cultivated_area_m2"] or plot["area_m2"],soil=plot["soil"],irrigation=plot["irrigation"],
        state=farm["state"],district=farm["district"])


def mutable(db,pick):
    farm,plot,cycle=authorise(db,pick)
    if farm["archived"] or plot["archived"] or cycle["status"]=="archived":
        raise HTTPException(409,"Archived farms, plots and crop cycles are read-only.")
    # Serialize quota and duplicate-request checks across the owner's two record streams.
    sql(db,"SELECT pg_advisory_xact_lock(hashtextextended(farm_state.owner()::text,61743))")


def photo_bytes(data,mime):
    if not mime:
        raise HTTPException(422,"Choose a JPEG, PNG or WebP photograph.")
    try:
        image=decode(data,mime)
    except ImageError as error:
        raise HTTPException(422,str(error)) from None
    image.thumbnail((1280,1280),Image.Resampling.LANCZOS)
    out=io.BytesIO()
    image.save(out,format="JPEG",quality=82,optimize=True)
    value=out.getvalue()
    if len(value)>1048576:
        raise HTTPException(413,"The private image derivative is too large.")
    return value


def view(table,row):
    data=dict(row)
    if table=="irrigation":
        data["applied"]={"amount":data.pop("amount"),"unit":data.pop("unit")}
        return IrrigationRecord(**data)
    return ObservationRecord(**data)


def existing(db,table,pick,record_id,lock=False):
    row=sql(db,f"SELECT {PROJECTIONS[table]} FROM farm_environment.{table} WHERE id=:id AND cycle_id=:cycle"
        + (" FOR UPDATE" if lock else ""),id=record_id,cycle=pick.cycle_id).mappings().first()
    if row is None:
        raise HTTPException(404,"Owned environmental record not found.")
    return row


def check_dates(db,table,pick,item):
    day=item.occurred_on if table=="irrigation" else item.observed_on
    cycle=owned(db,"cycles",pick.cycle_id)
    if day>today() or day<cycle["sowing_date"]:
        raise HTTPException(422,"Choose a record date on or after sowing and no later than today.")
    if table=="observations" and item.follows_id:
        prior=existing(db,table,pick,item.follows_id)
        if prior["archived"] or day<prior["observed_on"]:
            raise HTTPException(422,"A follow-up must refer to an earlier visible observation on this crop cycle.")


def columns(table,item):
    data=item.model_dump(exclude={"request_id"})
    if table=="irrigation":
        applied=data.pop("applied")
        data.update(amount=applied["amount"],unit=applied["unit"])
    return data


def create(db,table,pick,item,photo=None):
    mutable(db,pick)
    check_dates(db,table,pick,item)
    digest=sha256(item.model_dump_json().encode()+ (photo or b"")).hexdigest()
    prior=sql(db,f"SELECT id,cycle_id,request_hash FROM farm_environment.{table} WHERE request_id=:key",
        key=item.request_id).mappings().first()
    if prior:
        if prior["request_hash"]!=digest or prior["cycle_id"]!=pick.cycle_id:
            raise HTTPException(409,"This request ID already belongs to another record.")
        return view(table,existing(db,table,pick,prior["id"]))
    if sql(db,f"SELECT count(*) FROM farm_environment.{table}").scalar_one()>=COUNT_LIMIT:
        raise HTTPException(409,"The private history has reached its record limit.")
    if photo is not None:
        stored=sql(db,"SELECT coalesce(sum(octet_length(photo)),0) FROM farm_environment.observations").scalar_one()
        if stored+len(photo)>PHOTO_LIMIT:
            raise HTTPException(409,"The private photo quota is full.")
    data=columns(table,item)
    data.update(cycle_id=pick.cycle_id,id=uuid4(),request_id=item.request_id,request_hash=digest)
    if table=="observations":
        data["photo"]=photo
    keys=",".join(data)
    values=",".join(":"+key for key in data)
    row=sql(db,f"INSERT INTO farm_environment.{table} ({keys}) VALUES ({values}) RETURNING {PROJECTIONS[table]}",
        **data).mappings().one()
    return view(table,row)


def revise(db,table,pick,record_id,change):
    mutable(db,pick)
    row=existing(db,table,pick,record_id,lock=True)
    if row["archived"] or row["revision"]!=change.expected_revision:
        raise HTTPException(409,"The record was archived or has changed. Refresh before editing.")
    data={"archived":change.archive,"correction_reason":change.reason}
    if change.updated:
        day="occurred_on" if table=="irrigation" else "observed_on"
        immutable=(day,) if table=="irrigation" else (day,"follows_id")
        if any(row[key]!=getattr(change.updated,key) for key in immutable):
            raise HTTPException(422,"Original record dates and follow-up links are preserved.")
        corrections=columns(table,change.updated)
        for key in immutable:
            del corrections[key]
        data.update(corrections)
    assignments=",".join(key+"=:"+key for key in data)
    result=sql(db,f"""UPDATE farm_environment.{table} SET {assignments},revision=revision+1,updated_at=now()
        WHERE id=:record AND cycle_id=:cycle RETURNING {PROJECTIONS[table]}""",record=record_id,
        cycle=pick.cycle_id,**data).mappings().one()
    return view(table,result)


def list_records(db,table,pick,from_on,to_on,offset,limit):
    authorise(db,pick)
    date_key="occurred_on" if table=="irrigation" else "observed_on"
    scope=f"""cycle_id=:cycle AND NOT archived
        AND (CAST(:lower AS date) IS NULL OR {date_key}>=:lower)
        AND (CAST(:upper AS date) IS NULL OR {date_key}<=:upper)"""
    params={"cycle":pick.cycle_id,"lower":from_on,"upper":to_on}
    rows=sql(db,f"SELECT {PROJECTIONS[table]} FROM farm_environment.{table} WHERE {scope}"
        f" ORDER BY {date_key} DESC,created_at DESC,id LIMIT :limit OFFSET :offset",
        limit=limit,offset=offset,**params).mappings()
    items=[view(table,row) for row in rows]
    if table=="observations":
        return items
    total=sql(db,f"SELECT count(*),coalesce(sum(litres),0),sum(cost_inr) FROM farm_environment.irrigation WHERE {scope}",
              **params).one()
    return IrrigationHistory(items=items,total_applied_l=total[1],total_reported_cost_inr=total[2],count=total[0])


def photo(db,pick,record_id):
    authorise(db,pick)
    data=sql(db,"SELECT photo FROM farm_environment.observations WHERE id=:id AND cycle_id=:cycle AND NOT archived",
        id=record_id,cycle=pick.cycle_id).scalar()
    if data is None:
        raise HTTPException(404,"Private photo not found.")
    return bytes(data)
