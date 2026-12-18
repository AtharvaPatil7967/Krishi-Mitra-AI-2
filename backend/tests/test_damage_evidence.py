"""Private synthetic evidence cases on the isolated migration chain."""
from datetime import timedelta
from hashlib import sha256
from io import BytesIO
import json
from uuid import uuid4

from PIL import Image
import pytest
from sqlalchemy import text
from app.farm.service import today
from test_environment import private
from test_farm import client,create_tree,env,farm_database,register


@pytest.fixture
def evidence(private,env):
    app,owner,pick,environment=private
    with env[1].begin() as db:
        db.execute(text("GRANT SELECT,INSERT ON farm_environment.damage_events TO km_runtime"))
    root=environment.replace("/environment/","/evidence/")
    day=today().isoformat()
    damage=dict(request_id=str(uuid4()),start=day,end=day,category="other",description="Farmer <strong>note</strong>")
    return app,owner,root,environment,damage


def test_empty_selected_records_and_review(evidence):
    _,owner,root,_,damage=evidence
    event=owner.post(root,json=damage).json()["id"]
    assert owner.post(root,json=damage).json()["id"]==event
    assert owner.post(root,json={**damage,"description":"changed"}).status_code==409
    preview=owner.get(f"{root}/{event}/preview").json()
    assert preview["report"]["chronology"]==[]
    assert preview["report"]["checklist"]["photograph"]=="missing"
    export=f"{root}/{event}/export"
    assert owner.post(export,json={"reviewed":1,"digest":preview["digest"]}).status_code==422
    assert owner.post(export,json={"reviewed":False,"digest":preview["digest"]}).status_code==422
    assert owner.post(export,json={"reviewed":True,"digest":"0"*64}).status_code==409
    result=owner.post(export,json={"reviewed":True,"digest":preview["digest"]})
    assert result.status_code==200 and "&lt;strong&gt;" in result.text
    assert "assessment" in result.text and "no-store" in result.headers["cache-control"]
    assert owner.post(root,json={**damage,"request_id":str(uuid4()),"affected_m2":"3000"}).status_code==422
    assert owner.post(root,json={**damage,"request_id":str(uuid4()),"pune_weather_replay":True}).status_code==422


def test_photo_and_cultivation_selection(evidence):
    _,owner,root,environment,damage=evidence
    day=damage["start"]
    water={"request_id":str(uuid4()),"occurred_on":(today()-timedelta(days=1)).isoformat(),
           "applied":{"amount":"2.5","unit":"m3"},"method":"drip","cost_inr":"31.75"}
    irrigation=owner.post(environment+"/irrigation",json=water).json()["id"]
    note={"request_id":str(uuid4()),"observed_on":day,"condition":"uncertain"}
    buf=BytesIO()
    Image.new("RGB",(90,90),(20,70,40)).save(buf,format="PNG")
    obs=owner.post(environment+"/observations/with-photo",data={"payload":json.dumps(note)},
        files={"image":("example.png",buf.getvalue(),"image/png")}).json()["id"]
    image=owner.get(f"{environment}/observations/{obs}/photo").content
    event=owner.post(root,json={**damage,"selected":[{"kind":"photograph","id":obs},{"kind":"irrigation","id":irrigation}]}).json()["id"]
    preview=owner.get(f"{root}/{event}/preview").json()
    first,second=preview["report"]["chronology"]
    assert first["kind"]=="irrigation" and first["cost_inr"]=="31.75"
    assert second["sha256"]==sha256(image).hexdigest()
    export=f"{root}/{event}/export"
    approval={"reviewed":True,"digest":preview["digest"]}
    assert "data:image/jpeg;base64," in owner.post(export,json=approval).text
    change={"expected_revision":1,"reason":"Synthetic correction","updated":{**water,"cost_inr":"32.00"}}
    assert owner.put(environment+"/irrigation/"+irrigation,json=change).status_code==200
    assert owner.post(export,json=approval).status_code==409


def test_foreign_scope_references_and_logout(evidence):
    app,owner,root,environment,damage=evidence
    other=client(app)
    register(other)
    f,p,c=create_tree(other)
    other_root="/api/v1/farm/evidence/"+"/".join(x["id"] for x in (f,p,c))
    event=owner.post(root,json=damage).json()["id"]
    preview=root+"/"+event+"/preview"
    assert other.get(preview).status_code==404
    assert other.get(other_root+"/"+event+"/preview").status_code==404
    assert other.get(other_root.replace(p["id"],root.split("/")[-2])+"/candidates?kind=expense").status_code==404
    assert other.post(other_root,json={**damage,"selected":[{"kind":"expense","id":str(uuid4())}]}).status_code==409
    digest=owner.get(preview).json()["digest"]
    assert other.post(root+"/"+event+"/export",json={"reviewed":True,"digest":digest}).status_code==404
    owner.post("/api/v1/farm/auth/logout",json={})
    assert owner.get(preview).status_code==401



def test_only_selected_expense_and_harvest(evidence):
    _,owner,root,_,damage=evidence
    finance="/api/v1/farm/cycles/"+root.split("/")[-1]+"/finance"
    def save(path,**data):
        r=owner.post(finance+path,json=dict(request_id=str(uuid4()),occurred_on=damage["start"],**data))
        assert r.status_code==200,r.text
        return r.json()["id"]
    expense=save("/expenses",category="seeds",amount_inr="110.09")
    excluded=save("/expenses",category="labour",amount_inr="808")
    harvest=save("/harvests",quantity="1.25",unit="quintal",damaged="0.05")
    result=owner.post(root,json={**damage,"selected":[{"kind":"expense","id":expense},{"kind":"harvest","id":harvest}]})
    preview=owner.get(root+"/"+result.json()["id"]+"/preview")
    rows=preview.json()["report"]["chronology"]
    assert excluded not in preview.text and len(rows)==2
    assert rows[0]["amount_inr"]=="110.09" and rows[1]["quantity"]=="1.25"
