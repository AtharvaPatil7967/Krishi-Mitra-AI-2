"""Synthetic users on a dedicated database in the disposable deployment cluster."""
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine,event,text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

from app.core.config import Settings
from app.farm import auth,service
from app.main import create_app

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'deploy'))
from farm_database import grant_farm_runtime
sys.path.remove(str(ROOT/'deploy'))
PATH = "/api/v1/farm"
HEADERS = {"Origin":"http://127.0.0.1:5173","X-KM-Farm":"1"}
PASSWORD = "synthetic fixture passphrase"
FARM = {"name":"Synthetic holding","area":"1","area_unit":"acre","state":"Maharashtra"}


@pytest.fixture(scope="module")
def farm_database():
    setting = os.environ.get("KM_TEST_DATABASE_URL")
    if not setting or not os.environ.get("KM_STAGE13_PACKAGE"):
        pytest.skip("Farm integration requires the disposable PostgreSQL rehearsal")
    url = make_url(setting)
    assert url.host == "127.0.0.1" and url.port == 55439 and url.database == "krishi_stage3_test"
    name = "krishi_farm_test_" + uuid4().hex
    control = create_engine(url.set(database="postgres"),isolation_level="AUTOCOMMIT")
    admin = create_engine(url.set(database=name))
    runtime = create_engine(url.set(database=name),pool_size=1,max_overflow=3)

    @event.listens_for(runtime,"connect")
    def actor(conn,_):
        conn.execute("SET ROLE km_runtime")
        conn.commit()

    with control.connect() as db:
        db.execute(text("CREATE DATABASE " + name))
    config = Config(str(ROOT/'backend/alembic.ini'))
    try:
        with admin.begin() as db:
            config.attributes['connection'] = db
            command.upgrade(config,"head")
            grant_farm_runtime(db.connection.driver_connection,"km_runtime")
        yield admin,runtime,config,url.set(database=name).render_as_string(hide_password=False)
    finally:
        runtime.dispose()
        admin.dispose()
        with control.connect() as db:
            db.execute(text("DROP DATABASE " + name))
        control.dispose()


@pytest.fixture
def env(farm_database,monkeypatch):
    admin,runtime,config,url = farm_database
    monkeypatch.setattr(auth,"farm_engine",lambda _:runtime)
    auth.ATTEMPTS.clear()
    app = create_app(Settings(farm_database_url=url))
    return app,admin,runtime,config


def client(app):
    return TestClient(app,base_url="http://127.0.0.1:8000",headers=HEADERS)


def register(c, name=None):
    name = name or "test." + uuid4().hex[:12]
    data = {"username":name,"password":PASSWORD}
    r = c.post(PATH+"/auth/register",json={**data,"display_name":"Synthetic farmer"})
    assert r.status_code==202,r.text
    r = c.post(PATH+"/auth/login",json=data)
    assert r.status_code==200,r.text
    return data,r


def create_tree(c):
    farm = c.post(PATH+"/farms",json=FARM)
    assert farm.status_code==201,farm.text
    assert farm.json()["area_m2"]=="4046.8564224"
    f = farm.json()["id"]
    plot = c.post(PATH+f"/farms/{f}/plots",json={"name":"Synthetic plot","area":"2000.000001","area_unit":"m2"})
    assert plot.status_code==201,plot.text
    p = plot.json()["id"]
    sow = (service.today()-timedelta(days=5)).isoformat()
    cycle = c.post(PATH+f"/plots/{p}/cycles",json={"crop":"potato","sowing_date":sow,"stage":"sown","status":"active"})
    assert cycle.status_code==201,cycle.text
    assert cycle.json()["age_days"]==5 and cycle.json()["stage"]=="sown"
    return farm.json(), plot.json(), cycle.json()


def test_auth_profile_csrf_session_fixation_expiry_and_logout(env):
    app,admin,_,_ = env
    a = client(app)
    assert a.get(PATH+"/account").status_code==401
    data,logged = register(a)
    cookie=logged.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=strict" in cookie and "Path=/api/v1/farm" in cookie
    assert PASSWORD not in logged.text and "password_hash" not in logged.text
    assert a.put(PATH+"/account",headers={"Origin":"https://example.org"},json={}).status_code==403
    assert a.put(PATH+"/account",json={"display_name":"Saved name","language":"mr","state":"Maharashtra","revision":1}).status_code==200
    assert a.get(PATH+"/account").json()["language"]=="mr"
    assert a.put(PATH+"/account",json={"display_name":"Stale name","revision":1}).status_code==409
    dup = a.post(PATH+"/auth/register",json={**data,"display_name":"Other name"})
    assert dup.status_code==202 and "received" in dup.json()["message"]
    wrong = a.post(PATH+"/auth/login",json={**data,"password":"wrong synthetic password"})
    unknown = a.post(PATH+"/auth/login",json={**data,"username":"absent-fixture"})
    assert wrong.status_code==unknown.status_code==401 and wrong.json()["error"]==unknown.json()["error"]
    old=a.cookies[auth.COOKIE]
    assert a.post(PATH+"/auth/login",json=data).status_code==200
    assert a.cookies[auth.COOKIE]!=old
    b=client(app)
    b.cookies.set(auth.COOKIE,old)
    assert b.get(PATH+"/account").status_code==401
    with admin.begin() as db:
        db.execute(text("UPDATE farm_state.sessions SET expires_at=now()-interval '1 second' WHERE token_hash=:token"),
                   {"token":auth.token_digest(a.cookies[auth.COOKIE])})
    assert a.get(PATH+"/account").status_code==401
    assert a.post(PATH+"/auth/login",json=data).status_code==200
    old=a.cookies[auth.COOKIE]
    assert a.post(PATH+"/auth/logout",json={}).status_code==200
    b.cookies.set(auth.COOKIE,old)
    assert b.get(PATH+"/overview").status_code==401


def test_owned_relationships_area_and_lifecycle(env):
    app,_,_,_=env
    a=client(app); register(a)
    f,p,c=create_tree(a)
    farm,plot,cycle=f["id"],p["id"],c["id"]
    assert a.post(PATH+f"/farms/{farm}/plots",json={"name":"Too large","area":"1","area_unit":"acre"}).status_code==422
    assert a.post(PATH+f"/farms/{farm}/plots",json={"name":"synthetic plot","area":"1","area_unit":"m2"}).status_code==409
    assert a.post(PATH+f"/plots/{plot}/cycles",json={"crop":"tomato","sowing_date":service.today().isoformat()}).status_code==409
    assert a.post(PATH+f"/plots/{plot}/archive",json={"revision":1}).status_code==409
    assert a.post(PATH+f"/farms/{farm}/archive",json={"revision":1}).status_code==409
    future=(service.today()+timedelta(days=7)).isoformat()
    assert a.put(PATH+f"/cycles/{cycle}",json={"revision":1,"crop":"potato","sowing_date":future,
                 "stage":"sown","status":"completed"}).status_code==422
    complete=a.put(PATH+f"/cycles/{cycle}",json={"revision":1,"crop":"potato","sowing_date":c["sowing_date"],
                      "stage":"harvest","status":"completed"})
    assert complete.status_code==200 and complete.json()["completed_on"]==service.today().isoformat()
    next_cycle=a.post(PATH+f"/plots/{plot}/cycles",json={"crop":"tomato","sowing_date":future})
    assert next_cycle.status_code==201 and next_cycle.json()["age_days"] is None
    assert len(a.get(PATH+f"/plots/{plot}/cycles").json())==2
    for crop in ('onion','cabbage','brinjal'):
        extra = a.post(PATH+f"/farms/{farm}/plots",json={"name":crop,"area":"400","area_unit":"m2"})
        assert extra.status_code==201
        other_plot = extra.json()["id"]
        crop_record = a.post(PATH+f"/plots/{other_plot}/cycles",json={"crop":crop,"sowing_date":future})
        assert crop_record.status_code==201 and crop_record.json()["crop"]==crop
        assert a.post(PATH+f"/cycles/{crop_record.json()['id']}/archive",json={"revision":1}).status_code==200
        assert a.post(PATH+f"/plots/{other_plot}/archive",json={"revision":1}).status_code==200
    assert a.post(PATH+f"/plots/{plot}/cycles",json={"crop":"wheat","sowing_date":future}).status_code==422
    assert a.post(PATH+f"/cycles/{next_cycle.json()['id']}/archive",json={"revision":1}).status_code==200
    assert a.post(PATH+f"/plots/{plot}/archive",json={"revision":1}).json()["archived"]
    assert a.post(PATH+f"/farms/{farm}/archive",json={"revision":1}).json()["archived"]
    assert a.get(PATH+f"/cycles/{cycle}").json()["status"]=="completed"


def test_cross_owner_reads_writes_context_pool_and_rollback(env):
    app,admin,runtime,config=env
    a,b=client(app),client(app); register(a); data,account=register(b)
    f,p,c=create_tree(a); register(b,data["username"])
    other=b.post(PATH+"/farms",json={**FARM,"name":"Second holding"}).json()
    assert [row["id"] for row in b.get(PATH+"/farms").json()]==[other["id"]]
    farm,plot,cycle=f["id"],p["id"],c["id"]
    assert b.get(PATH+"/account").json()["id"]==account.json()["id"]
    assert b.get(PATH+"/account/"+a.get(PATH+"/account").json()["id"]).status_code==404
    for path in (f"/farms/{farm}",f"/plots/{plot}",f"/cycles/{cycle}",f"/context/{farm}?plot_id={plot}&cycle_id={cycle}"):
        assert b.get(PATH+path).status_code==404,path
    assert a.get(PATH+f"/context/{farm}?plot_id={plot}&cycle_id={cycle}").json()["provenance"]["crop_and_stage"]=="farmer_reported"
    assert b.put(PATH+f"/farms/{farm}",json={**FARM,"revision":1}).status_code==404
    assert b.put(PATH+f"/plots/{plot}",json={"name":"Name","area_unit":"m2","area":"1","revision":1}).status_code==404
    assert b.put(PATH+f"/cycles/{cycle}",json={"crop":"potato","sowing_date":c["sowing_date"],"status":"active","revision":1}).status_code==404
    assert b.post(PATH+f"/farms/{farm}/archive",json={"revision":1}).status_code==404
    assert b.post(PATH+f"/farms/{farm}/plots",json={"name":"Name","area_unit":"m2","area":"1"}).status_code==404
    assert b.post(PATH+f"/plots/{plot}/cycles",json={"crop":"potato","sowing_date":c["sowing_date"]}).status_code==404
    assert b.post(PATH+"/farms",json={**FARM,"owner_id":a.get(PATH+"/account").json()["id"]}).status_code==422
    assert b.post("/api/v1/assistant/chat",json={"message":"Show my farm","farm_context":{"crop":"potato","farm_id":farm}}).status_code==422
    assert b.get(PATH+f"/export?farm_id={farm}").status_code==404
    assert b.get("/api/v1/evaluation/summary",params={"farm_id":farm}).status_code==501
    with runtime.begin() as db:
        assert db.scalar(text("SELECT count(*) FROM farm_state.farms"))==0
        db.execute(text("SELECT set_config('km.farm_session',:token,true)"),{"token":auth.token_digest(b.cookies[auth.COOKIE])})
        assert [str(x) for x in db.scalars(text("SELECT id FROM farm_state.farms"))]==[other["id"]]
    with runtime.begin() as db:
        assert db.scalar(text("SELECT count(*) FROM farm_state.farms"))==0
        db.execute(text("SELECT set_config('km.farm_session',:token,true)"),{"token":auth.token_digest(a.cookies[auth.COOKIE])})
        assert [str(x) for x in db.scalars(text("SELECT id FROM farm_state.farms"))]==[farm]
    with runtime.begin() as db, pytest.raises(DBAPIError):
        db.execute(text("SELECT password_hash FROM farm_state.accounts"))
    with admin.connect() as db:
        original_revision = db.scalar(text("SELECT version_num FROM alembic_version"))
    with pytest.raises(DBAPIError,match="Farm downgrade blocked"):
        with admin.begin() as db:
            config.attributes["connection"]=db
            command.downgrade(config,"0003")
    with admin.connect() as db:
        assert db.scalar(text("SELECT version_num FROM alembic_version"))==original_revision


def test_concurrent_plot_capacity_is_serialized(env):
    app,_,_,_=env
    a=client(app); register(a)
    farm=a.post(PATH+"/farms",json={**FARM,"area":"100","area_unit":"m2"}).json()
    token=a.cookies[auth.COOKIE]
    def add(i):
        b=client(app); b.cookies.set(auth.COOKIE,token)
        return b.post(PATH+f"/farms/{farm['id']}/plots",json={"name":f"Plot {i}","area_unit":"m2","area":"60"}).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(add,range(2)))==[201,422]


def test_rate_limit_and_secure_cookie(env,monkeypatch):
    app,_,_,_=env
    a=client(app)
    monkeypatch.setattr(auth,"MAX_ATTEMPTS_PER_MINUTE",2)
    data,_=register(a)
    assert a.post(PATH+"/auth/login",json=data).status_code==429
    from fastapi import Response
    response=Response()
    from types import SimpleNamespace
    req=SimpleNamespace(url=SimpleNamespace(scheme="https"))
    auth.set_session(response,req,"synthetic")
    assert "Secure" in response.headers["set-cookie"]
