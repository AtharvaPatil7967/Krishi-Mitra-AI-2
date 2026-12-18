"""Owner-selected plant history and non-diagnostic photo quality checks."""
from hashlib import sha256
from io import BytesIO
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request
from PIL import Image, ImageFilter, ImageStat
from pydantic import Field

from app.environment import records
from app.environment.api import CHANGE, CYCLE, ERRORS, Limit, Offset, Picked, date_range, schema
from app.environment.contracts import ObservationRecord
from app.farm.auth import connection, sql
from app.finance.contracts import EventDate
from app.schemas.contracts import Contract

router = APIRouter(prefix="/api/v1",tags=["Private plant history"])


class PhotoPair(Contract):
    ids: list[UUID] = Field(min_length=1,max_length=2)


class CaptureQuality(Contract):
    id: UUID
    width: int
    height: int
    brightness: float
    edge_variance: float
    warnings: list[str]
    sha256: str


class PlantComparison(Contract):
    identity: Literal["same farmer-identified plant","different farmer-identified plants","unknown plant identity"]
    photos: list[CaptureQuality]
    duplicate: bool
    same_day: bool
    irrigation_dates: list[EventDate]
    limitation: str


def quality(identifier,data):
    try:
        with Image.open(BytesIO(data)) as image:
            gray=image.convert("L")
            gray.thumbnail((320,320))
            light=ImageStat.Stat(gray).mean[0]
            edges=gray.filter(ImageFilter.FIND_EDGES)
            edges=edges.crop((1,1,edges.width-1,edges.height-1))
            score=ImageStat.Stat(edges).var[0]
            warnings=[]
            if light<40 or light>220:
                warnings.append("Check lighting.")
            if score<40:
                warnings.append("Low detail. Check focus and background.")
            if min(image.size)<128:
                warnings.append("Small image. Consider a closer capture.")
            return CaptureQuality(id=identifier,width=image.width,height=image.height,
                brightness=round(light,2),edge_variance=round(score,2),warnings=warnings,sha256=sha256(data).hexdigest())
    except (OSError,ValueError,ZeroDivisionError):
        raise HTTPException(422,"Unreadable private photograph.") from None


def identity(tags):
    if len(tags)!=2 or any(not tag or not tag.startswith("plant:") or not tag[6:].strip() for tag in tags):
        return "unknown plant identity"
    return "same farmer-identified plant" if tags[0]==tags[1] else "different farmer-identified plants"


@router.get(CYCLE+"/series",responses=ERRORS,response_model=list[ObservationRecord])
def series(request: Request,pick: Picked,plant: Annotated[str,Query(min_length=1,max_length=54)],
           from_on: EventDate|None=None,to_on: EventDate|None=None,offset: Offset=0,limit: Limit=20):
    date_range(from_on,to_on)
    with connection(request,snapshot=True) as db:
        schema(db)
        records.authorise(db,pick)
        rows=sql(db,f"""SELECT {records.OBSERVATIONS} FROM farm_environment.observations
            WHERE cycle_id=:cycle AND NOT archived AND plant_tag=:tag
            AND (CAST(:first AS date) IS NULL OR observed_on>=:first)
            AND (CAST(:last AS date) IS NULL OR observed_on<=:last)
            ORDER BY observed_on,created_at,id LIMIT :limit OFFSET :offset""",
            cycle=pick.cycle_id,tag="plant:"+plant.strip(),first=from_on,last=to_on,limit=limit,offset=offset)
        return [records.view("observations",row) for row in rows.mappings()]


@router.post(CYCLE+"/compare",responses=ERRORS,dependencies=CHANGE,response_model=PlantComparison)
def compare(request: Request,pick: Picked,body: PhotoPair):
    if len(set(body.ids))!=len(body.ids):
        raise HTTPException(422,"Choose distinct observations.")
    with connection(request,snapshot=True) as db:
        schema(db)
        records.authorise(db,pick)
        rows=[records.existing(db,"observations",pick,key) for key in body.ids]
        rows.sort(key=lambda row:(row["observed_on"],row["created_at"],row["id"]))
        photos=[quality(row["id"],records.photo(db,pick,row["id"])) for row in rows]
        first,last=rows[0]["observed_on"],rows[-1]["observed_on"]
        days=sql(db,"""SELECT DISTINCT occurred_on FROM farm_environment.irrigation
            WHERE cycle_id=:cycle AND NOT archived AND occurred_on BETWEEN :first AND :last ORDER BY occurred_on""",
            cycle=pick.cycle_id,first=first,last=last).scalars().all()
        return PlantComparison(identity=identity([row["plant_tag"] for row in rows]),photos=photos,
            duplicate=len({p.sha256 for p in photos})<len(photos),same_day=len(rows)==2 and first==last,
            irrigation_dates=days,limitation="Identity and dates are farmer reported. Image differences cannot establish disease, progression or treatment effects.")

