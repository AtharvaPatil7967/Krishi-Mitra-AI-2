"""Typed local account and farmer record endpoints."""
from uuid import UUID, uuid4
from secrets import token_urlsafe

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response

from app.farm import service
from app.farm.auth import (COOKIE, clear_session, connection, matches, mutation,
                           password_hash, rate_limit, security_available, set_session, sql, token_digest)
from app.farm.contracts import (Account, Acknowledgement, Credentials, Cycle, CycleCreate, CycleEdit,
                                Farm, OwnedFarmContext, FarmEdit, FarmFields, Overview, Plot, PlotEdit,
                                PlotFields, ProfileEdit, Registration, Revision)

router = APIRouter(prefix="/api/v1/farm", tags=["My Farm"])
CHANGE = [Depends(mutation)]


@router.post("/auth/register", response_model=Acknowledgement, status_code=202, dependencies=CHANGE)
def register(request: Request, item: Registration):
    if request.app.state.settings.managed_cloud:
        raise HTTPException(403, "Registration is closed for managed staging.")
    rate_limit(request,item.username)
    with connection(request, authenticated=False) as db:
        hashed = password_hash(item.password.get_secret_value())
        sql(db,"SELECT farm_state.register(:id,:username,:hash,:name,:language)",id=uuid4(),
            username=item.username.lower(),hash=hashed,name=item.display_name,language=item.language)
    return {"message":"Registration received. Sign in with your username and password."}


@router.post("/auth/login", response_model=Account, dependencies=CHANGE)
def login(request: Request, response: Response, item: Credentials):
    rate_limit(request,item.username)
    with connection(request, authenticated=False) as db:
        record = sql(db,"SELECT * FROM farm_state.credential(:username)",username=item.username.lower()).first()
        if not matches(item.password.get_secret_value(), record.password_hash if record else None):
            raise HTTPException(401,"Check your username and password.")
        token = token_urlsafe(32)
        digest = token_digest(token)
        old=token_digest(request.cookies.get(COOKIE))
        if security_available(db):
            if not sql(db,"SELECT farm_state.login_checked(:id,:stored,:digest,:old)",
                       id=record.id,stored=record.password_hash,digest=digest,old=old).scalar_one():
                raise HTTPException(401,"Check your username and password.")
        else:
            sql(db,"SELECT farm_state.start_session(:id,:digest,CAST(:old AS text))",id=record.id,digest=digest,old=old)
        sql(db,"SELECT set_config('km.farm_session',:digest,true)",digest=digest)
        result = service.profile(db)
    set_session(response,request,token)
    return result


@router.post("/auth/logout", response_model=Acknowledgement, dependencies=CHANGE)
def logout(request: Request, response: Response):
    with connection(request, authenticated=False) as db:
        sql(db,"SELECT farm_state.logout()")
    clear_session(response,request)
    return {"message":"Signed out."}


@router.get("/account", response_model=Account)
def account(request: Request):
    with connection(request) as db:
        return service.profile(db)


@router.put("/account", response_model=Account, dependencies=CHANGE)
def put_account(request: Request,item: ProfileEdit):
    with connection(request) as db:
        return service.update_profile(db,item)


@router.get("/overview", response_model=Overview)
def overview(request: Request):
    with connection(request) as db:
        return service.overview(db)


@router.get("/farms", response_model=list[Farm])
def farms(request: Request):
    with connection(request) as db:
        return service.farms(db)


@router.post("/farms", response_model=Farm, status_code=201, dependencies=CHANGE)
def new_farm(request: Request,item: FarmFields):
    with connection(request) as db:
        return service.create_farm(db,item)


@router.get("/farms/{farm_id}", response_model=Farm)
def farm(request: Request,farm_id: UUID):
    with connection(request) as db:
        return service.owned(db,"farms",farm_id)


@router.put("/farms/{farm_id}", response_model=Farm, dependencies=CHANGE)
def put_farm(request: Request,farm_id: UUID,item: FarmEdit):
    with connection(request) as db:
        return service.update_farm(db,farm_id,item)


@router.post("/farms/{farm_id}/archive", response_model=Farm, dependencies=CHANGE)
def archive_farm(request: Request,farm_id: UUID,item: Revision):
    with connection(request) as db:
        return service.archive_farm(db,farm_id,item.revision)


@router.get("/farms/{farm_id}/plots", response_model=list[Plot])
def plots(request: Request,farm_id: UUID):
    with connection(request) as db:
        return service.plots(db,farm_id)


@router.post("/farms/{farm_id}/plots", response_model=Plot, status_code=201, dependencies=CHANGE)
def new_plot(request: Request,farm_id: UUID,item: PlotFields):
    with connection(request) as db:
        return service.create_plot(db,farm_id,item)


@router.get("/plots/{plot_id}", response_model=Plot)
def plot(request: Request,plot_id: UUID):
    with connection(request) as db:
        return service.owned(db,"plots",plot_id)


@router.put("/plots/{plot_id}", response_model=Plot, dependencies=CHANGE)
def put_plot(request: Request,plot_id: UUID,item: PlotEdit):
    with connection(request) as db:
        return service.update_plot(db,plot_id,item)


@router.post("/plots/{plot_id}/archive", response_model=Plot, dependencies=CHANGE)
def archive_plot(request: Request,plot_id: UUID,item: Revision):
    with connection(request) as db:
        return service.archive_plot(db,plot_id,item.revision)


@router.get("/plots/{plot_id}/cycles", response_model=list[Cycle])
def cycles(request: Request,plot_id: UUID,limit: int = Query(50,ge=1,le=100),offset: int = Query(0,ge=0,le=100000)):
    with connection(request) as db:
        return service.cycles(db,plot_id,limit,offset)


@router.post("/plots/{plot_id}/cycles", response_model=Cycle, status_code=201, dependencies=CHANGE)
def new_cycle(request: Request,plot_id: UUID,item: CycleCreate):
    with connection(request) as db:
        return service.create_cycle(db,plot_id,item)


@router.get("/cycles/{cycle_id}", response_model=Cycle)
def cycle(request: Request,cycle_id: UUID):
    with connection(request) as db:
        return service.cycle_projection(service.owned(db,"cycles",cycle_id),service.today())


@router.put("/cycles/{cycle_id}", response_model=Cycle, dependencies=CHANGE)
def put_cycle(request: Request,cycle_id: UUID,item: CycleEdit):
    with connection(request) as db:
        return service.update_cycle(db,cycle_id,item)


@router.post("/cycles/{cycle_id}/archive", response_model=Cycle, dependencies=CHANGE)
def archive_cycle(request: Request,cycle_id: UUID,item: Revision):
    with connection(request) as db:
        return service.archive_cycle(db,cycle_id,item.revision)


@router.get("/context/{farm_id}", response_model=OwnedFarmContext)
def context(request: Request,farm_id: UUID,plot_id: UUID | None = None,cycle_id: UUID | None = None):
    with connection(request) as db:
        return service.farm_context(db,farm_id,plot_id,cycle_id)
