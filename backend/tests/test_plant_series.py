from datetime import timedelta
import io
import json
from time import perf_counter
from uuid import uuid4

from fastapi import HTTPException
from PIL import Image,ImageDraw,ImageFilter
import pytest
from app.environment.series import identity,quality
from app.farm.service import today
from test_environment import private
from test_farm import client,env,farm_database,register


def encode(image):
    stream=io.BytesIO()
    image.save(stream,format="PNG")
    return stream.getvalue()


def test_technical_controls():
    for value in [10,245]:
        assert "Check lighting." in quality(uuid4(),encode(Image.new("L",(160,160),value))).warnings
    target=Image.new("L",(256,256),100)
    draw=ImageDraw.Draw(target)
    for x in range(0,240,16):
        draw.rectangle((x,30,x+5,220),fill=200)
    for sample in (target,target.rotate(14,fillcolor=100)):
        assert not quality(uuid4(),encode(sample)).warnings
    assert quality(uuid4(),encode(target.filter(ImageFilter.GaussianBlur(10)))).warnings
    with pytest.raises(HTTPException):
        quality(uuid4(),b"broken")
    assert identity(["row1","row1"])=="unknown plant identity"
    assert identity([None,"plant:A"])=="unknown plant identity"
    assert identity(["plant:A","plant:B"])=="different farmer-identified plants"


def test_private_series(private):
    app,owner,_,root=private
    photo=encode(Image.new("RGB",(160,160),"green"))
    ids=[]
    for day,tag in [(0,"plant:A"),(2,"plant:A"),(1,"plant:B")]:
        payload=dict(request_id=str(uuid4()),observed_on=(today()-timedelta(days=day)).isoformat(),
                     plant_tag=tag,condition="uncertain")
        result=owner.post(root+"/observations/with-photo",data={"payload":json.dumps(payload)},
                          files={"image":("fixture.png",photo,"image/png")})
        ids.append(result.json()["id"])
    start=perf_counter()
    history=owner.get(root+"/series?plant=A")
    print("series_ms",round((perf_counter()-start)*1000,2))
    assert [row["id"] for row in history.json()]==[ids[1],ids[0]]
    route=root+"/compare"
    result=owner.post(route,json={"ids":ids[:2]}).json()
    assert result["identity"]=="same farmer-identified plant" and result["duplicate"]
    assert [p["id"] for p in result["photos"]]==[ids[1],ids[0]]
    assert "cannot establish disease" in result["limitation"]
    assert owner.post(route,json={"ids":ids[1:]}).json()["identity"].startswith("different")
    assert owner.post(route,json={"ids":[str(uuid4())]}).status_code==404
    assert owner.post(route,json={"ids":ids[:2],"diagnose":True}).status_code==422
    other=client(app)
    register(other)
    assert other.get(root+"/series?plant=A").status_code==404
    assert other.post(route,json={"ids":ids[:2]}).status_code==404

