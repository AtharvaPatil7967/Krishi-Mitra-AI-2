"""Farm transactions and exact shared-context projections."""
from datetime import datetime
from decimal import Decimal
from uuid import uuid4
from zoneinfo import ZoneInfo

from fastapi import HTTPException

from app.farm.auth import sql
from app.farm.contracts import Cycle, OwnedFarmContext, ProfileFields

IST = ZoneInfo("Asia/Kolkata")
AREA = {"ha": Decimal(10000), "acre": Decimal("4046.8564224"), "m2": Decimal(1)}


def today():
    return datetime.now(IST).date()


def one(result):
    row = result.mappings().first()
    if row is None:
        raise HTTPException(404, "Farm record was not found.")
    data = dict(row)
    data.pop("owner_id", None)
    return data


def profile(db, lock=False):
    return one(sql(db, "SELECT * FROM farm_state.profile" + (" FOR UPDATE" if lock else "")))


def update_profile(db, item):
    check_revision(profile(db, lock=True), item.revision)
    return one(sql(db, """UPDATE farm_state.profile
        SET display_name=:display_name, language=:language, state=:state, district=:district,
            revision=revision+1,updated_at=now() RETURNING *""", **item.model_dump(exclude={'revision'})))


def owned(db, table, key, lock=False):
    assert table in {"farms", "plots", "cycles"}
    return one(sql(db, f"SELECT * FROM farm_state.{table} WHERE id=:id" + (" FOR UPDATE" if lock else ""), id=key))


def check_revision(row, revision):
    if row["revision"] != revision:
        raise HTTPException(409, "This record changed. Reload it before saving again.")


def editable(row):
    if row.get("archived") or row.get("status") == "archived":
        raise HTTPException(409, "Archived records are read-only.")


def farms(db):
    return [public(row) for row in sql(db, """SELECT * FROM farm_state.farms
        ORDER BY archived,lower(name),id LIMIT 30""").mappings()]


def public(row):
    return {key:value for key,value in row.items() if key != "owner_id"}


def create_farm(db, item):
    profile(db, lock=True)
    if sql(db,"SELECT count(*) FROM farm_state.farms").scalar_one() >= 30:
        raise HTTPException(409, "This account has reached its 30-farm record limit.")
    return one(sql(db, """INSERT INTO farm_state.farms(id,name,state,district,locality,area,area_unit)
        VALUES(:id,:name,:state,:district,:locality,:area,:area_unit) RETURNING *""", id=uuid4(), **item.model_dump()))


def update_farm(db, key, item):
    row = owned(db, "farms", key, lock=True)
    editable(row)
    check_revision(row, item.revision)
    used = sql(db, """SELECT coalesce(sum(area_m2),0) FROM farm_state.plots
        WHERE farm_id=:id AND NOT archived""", id=key).scalar_one()
    if item.area * AREA[item.area_unit] < used:
        raise HTTPException(422, "Farm area cannot be smaller than the total area of its active plots.")
    return one(sql(db, """UPDATE farm_state.farms SET name=:name,state=:state,district=:district,locality=:locality,
        area=:area,area_unit=:area_unit,revision=revision+1,updated_at=now() WHERE id=:id RETURNING *""",
        id=key, **item.model_dump(exclude={'revision'})))


def archive_farm(db, key, revision):
    row = owned(db,"farms",key,lock=True)
    check_revision(row, revision)
    editable(row)
    if sql(db,"SELECT EXISTS (SELECT 1 FROM farm_state.plots WHERE farm_id=:id AND NOT archived)",id=key).scalar_one():
        raise HTTPException(409, "Archive this farm's active plots first.")
    return one(sql(db,"UPDATE farm_state.farms SET archived=true,revision=revision+1,updated_at=now() WHERE id=:id RETURNING *",id=key))


def plots(db, farm_id):
    owned(db,"farms",farm_id)
    return [public(row) for row in sql(db, """SELECT * FROM farm_state.plots WHERE farm_id=:farm
        ORDER BY archived,lower(name),id LIMIT 40""",farm=farm_id).mappings()]


def plot_area(db, farm, item, existing=None):
    used = sql(db, """SELECT coalesce(sum(area_m2),0) FROM farm_state.plots
        WHERE farm_id=:farm AND NOT archived AND id<>:omit""",
        farm=farm["id"], omit=existing or uuid4()).scalar_one()
    if used + item.area * AREA[item.area_unit] > farm["area_m2"]:
        raise HTTPException(422, "The combined active plot area exceeds the farm area.")


def plot_for_write(db, plot_id):
    before = owned(db, "plots", plot_id)
    farm = owned(db, "farms", before["farm_id"], lock=True)
    editable(farm)
    plot = owned(db, "plots", plot_id, lock=True)
    editable(plot)
    return farm,plot


def create_plot(db, farm_id, item):
    farm = owned(db, "farms", farm_id, lock=True)
    editable(farm)
    if sql(db,"SELECT count(*) FROM farm_state.plots WHERE farm_id=:farm",farm=farm_id).scalar_one() >= 40:
        raise HTTPException(409, "This farm has reached its 40-plot record limit.")
    plot_area(db,farm,item)
    return one(sql(db, """INSERT INTO farm_state.plots(id,farm_id,name,area,area_unit,soil,irrigation,notes)
        VALUES(:id,:farm,:name,:area,:area_unit,:soil,:irrigation,:notes) RETURNING *""",
        id=uuid4(),farm=farm_id,**item.model_dump()))


def update_plot(db, key, item):
    farm,plot = plot_for_write(db,key)
    check_revision(plot,item.revision)
    plot_area(db,farm,item,key)
    largest = sql(db, """SELECT max(cultivated_area_m2) FROM farm_state.cycles
        WHERE plot_id=:plot AND status IN ('planned','active')""",plot=key).scalar_one()
    if largest is not None and item.area * AREA[item.area_unit] < largest:
        raise HTTPException(422,"Plot area cannot be smaller than the area recorded for its current crop cycle.")
    return one(sql(db, """UPDATE farm_state.plots SET name=:name,area=:area,area_unit=:area_unit,
        soil=:soil,irrigation=:irrigation,notes=:notes,revision=revision+1,updated_at=now()
        WHERE id=:id RETURNING *""",id=key,**item.model_dump(exclude={'revision'})))


def archive_plot(db, key, revision):
    _,plot = plot_for_write(db,key)
    check_revision(plot,revision)
    if sql(db,"SELECT EXISTS (SELECT 1 FROM farm_state.cycles WHERE plot_id=:id AND status IN ('planned','active'))",id=key).scalar_one():
        raise HTTPException(409, "Complete or archive this plot's current crop cycle first.")
    return one(sql(db,"UPDATE farm_state.plots SET archived=true,revision=revision+1,updated_at=now() WHERE id=:id RETURNING *",id=key))


def cycle_projection(row, as_of):
    end = row["completed_on"] or as_of
    sowing = row["sowing_date"]
    return Cycle(**public(row), age_days=(end-sowing).days if sowing<=end else None, age_as_of=end)


def cycles(db, plot_id, limit, offset):
    owned(db,"plots",plot_id)
    as_of = today()
    return [cycle_projection(row,as_of) for row in sql(db, """SELECT * FROM farm_state.cycles WHERE plot_id=:plot
        ORDER BY (status IN ('planned','active')) DESC,sowing_date DESC,id LIMIT :limit OFFSET :offset""",
        plot=plot_id,limit=limit,offset=offset).mappings()]


def check_current_cycle(db, plot, item, *, exclude=None):
    if item.cultivated_area_m2 is not None and item.cultivated_area_m2 > plot["area_m2"]:
        raise HTTPException(422,"Cultivated area cannot exceed the plot area.")
    if item.status == "active" and item.sowing_date > today():
        raise HTTPException(422,"An active crop cannot have a future sowing date.")
    if item.status in ("planned","active") and sql(db, """SELECT EXISTS (SELECT 1 FROM farm_state.cycles
        WHERE plot_id=:plot AND id<>:omit AND status IN ('planned','active'))""",
        plot=plot["id"],omit=exclude or uuid4()).scalar_one():
        raise HTTPException(409,"This plot already has a planned or active crop cycle.")


def create_cycle(db, plot_id, item):
    _,plot = plot_for_write(db,plot_id)
    check_current_cycle(db,plot,item)
    return cycle_projection(one(sql(db, """INSERT INTO farm_state.cycles(id,plot_id,crop,variety,sowing_date,
        expected_harvest_date,stage,status,cultivated_area_m2,notes)
        VALUES(:id,:plot,:crop,:variety,:sowing_date,:expected_harvest_date,:stage,:status,:cultivated_area_m2,:notes)
        RETURNING *""",id=uuid4(),plot=plot_id,**item.model_dump())), today())


TRANSITIONS = {"planned":{"planned","active"}, "active":{"active","completed"}, "completed":{"completed"}}


def update_cycle(db, key, item):
    before = owned(db,"cycles",key)
    _,plot = plot_for_write(db,before["plot_id"])
    row = owned(db,"cycles",key,lock=True)
    check_revision(row,item.revision)
    editable(row)
    day = today()
    if item.status not in TRANSITIONS[row["status"]]:
        raise HTTPException(409,"This lifecycle change is unavailable. Use Archive crop cycle to archive.")
    completed_on = row["completed_on"]
    if item.status == "completed":
        completed_on = completed_on or day
        if item.sowing_date > completed_on:
            raise HTTPException(422,"Completion cannot precede sowing.")
    check_current_cycle(db,plot,item,exclude=key)
    return cycle_projection(one(sql(db, """UPDATE farm_state.cycles SET crop=:crop,variety=:variety,
        sowing_date=:sowing_date,expected_harvest_date=:expected_harvest_date,completed_on=:completed,
        stage=:stage,status=:status,cultivated_area_m2=:cultivated_area_m2,notes=:notes,
        revision=revision+1,updated_at=now() WHERE id=:id RETURNING *""",
        id=key,completed=completed_on,**item.model_dump(exclude={'revision'}))), day)


def archive_cycle(db, key, revision):
    before = owned(db,"cycles",key)
    # An already completed cycle can be archived even after the plot itself was archived.
    plot = owned(db,"plots",before["plot_id"])
    owned(db,"farms",plot["farm_id"],lock=True)
    row = owned(db,"cycles",key,lock=True)
    check_revision(row,revision)
    editable(row)
    return cycle_projection(one(sql(db, """UPDATE farm_state.cycles SET status='archived',
        revision=revision+1,updated_at=now() WHERE id=:id RETURNING *""",id=key)), today())


def overview(db):
    items = farms(db)
    counts = sql(db, """SELECT
        (SELECT count(*) FROM farm_state.plots WHERE NOT archived) AS plot_count,
        (SELECT count(*) FROM farm_state.cycles WHERE status IN ('planned','active')) AS current_cycle_count,
        (SELECT count(*) FROM farm_state.cycles WHERE status='completed') AS completed_cycle_count
    """).mappings().one()
    as_of = today()
    current = sql(db, """SELECT * FROM farm_state.cycles WHERE status IN ('planned','active')
        ORDER BY sowing_date DESC,id LIMIT 12""").mappings()
    archived = sql(db, """SELECT * FROM farm_state.cycles WHERE status='completed'
        ORDER BY completed_on DESC,id LIMIT 12""").mappings()
    return dict(profile=profile(db),farms=items,recorded_area_m2=sum(
        (row["area_m2"] for row in items if not row["archived"]),Decimal(0)),**counts,
        current_cycles=[cycle_projection(row,as_of) for row in current],
        recent_completed_cycles=[cycle_projection(row,as_of) for row in archived])


def farm_context(db, farm_id, plot_id=None, cycle_id=None):
    farm = owned(db,"farms",farm_id)
    plot = owned(db,"plots",plot_id) if plot_id else None
    cycle = owned(db,"cycles",cycle_id) if cycle_id else None
    if (plot and plot["farm_id"] != farm_id) or (cycle and (not plot or cycle["plot_id"] != plot_id)):
        raise HTTPException(404,"Farm record was not found.")
    account = profile(db)
    return OwnedFarmContext(profile=ProfileFields(**{key:account[key] for key in ProfileFields.model_fields}),
                       farm=farm,plot=plot,cycle=cycle_projection(cycle,today()) if cycle else None)
