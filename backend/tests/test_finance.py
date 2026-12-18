"""Independent ledger expectations on synthetic users in the disposable PostgreSQL cluster."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from uuid import uuid4

from alembic import command
import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.farm import auth, service as farm
from app.finance.calculations import calculate_scenario
from app.finance.contracts import ProfitabilityInput
from test_farm import client, env, farm_database, register, create_tree
from farm_database import grant_finance_runtime

ROOT = "/api/v1/farm"


@pytest.fixture(scope="module")
def finance_grants(farm_database):
    admin, *_ = farm_database
    with admin.begin() as db:
        grant_finance_runtime(db.connection.driver_connection, "km_runtime")


@pytest.fixture
def finance_env(env, finance_grants):
    return env


def season(app):
    owner = client(app)
    register(owner)
    holding, _, cycle = create_tree(owner)
    return owner, holding, cycle, f"{ROOT}/cycles/{cycle['id']}/finance"


def post(owner, path, **data):
    data.setdefault("request_id",str(uuid4()))
    return owner.post(path,json=data)


def assert_amount(value, expected):
    assert Decimal(value) == Decimal(expected)


def add_stock(owner, root, **data):
    result = post(owner,root+"/harvests",**data)
    assert result.status_code == 200, result.text
    return result.json()["id"]


def test_budget_history_alerts_expense_corrections_and_filters(finance_env):
    app, *_ = finance_env
    owner, _, _, root = season(app)
    day = farm.today().isoformat()
    summary = owner.get(root+"/summary").json()
    assert summary["alerts"] == ["no_budget","no_expenses"]
    assert summary["roi_percent"] is summary["break_even_inr_per_kg"] is None
    assert owner.post(root+"/budget",headers={"Origin":"https://example.invalid"},
                      json={"request_id":str(uuid4()),"allocated_inr":"10","expected_revision":0}).status_code == 403
    assert post(owner,root+"/budget",allocated_inr="100",estimated_future_inr="30",
                expected_revision=0,alert_percent=70).status_code == 200
    request_id = str(uuid4())
    expense = {"request_id":request_id,"category":"labour","amount_inr":"80.55","occurred_on":day}
    first = owner.post(root+"/expenses",json=expense)
    assert first.status_code == 200, first.text
    retry = owner.post(root+"/expenses",json=expense)
    assert retry.json() == first.json()
    assert owner.post(root+"/expenses",json={**expense,"amount_inr":"81"}).status_code == 409
    assert post(owner,root+"/expenses",category="seeds",amount_inr="0",occurred_on=day).status_code == 422
    assert post(owner,root+"/expenses",category="seeds",amount_inr="2",occurred_on=day,currency="USD").status_code == 422
    assert post(owner,root+"/expenses",category="seeds",amount_inr="2",occurred_on=day,owner_id=str(uuid4())).status_code == 422
    after = owner.get(root+"/summary").json()
    assert after["alerts"] == ["budget_near"]
    assert_amount(after["budget"]["remaining_inr"],"19.45")
    assert_amount(after["totals"]["recorded_profit_inr"],"-80.55")
    assert_amount(after["totals"]["recorded_cash_flow_inr"],"0")
    assert post(owner,root+"/budget",allocated_inr="60",expected_revision=0).status_code == 409
    assert post(owner,root+"/budget",allocated_inr="60",expected_revision=1,reason="Revised plan").status_code == 200
    assert [version["revision"] for version in owner.get(root+"/budget").json()] == [2,1]
    assert owner.get(root+"/summary").json()["alerts"] == ["budget_exceeded"]
    assert post(owner,root+"/expenses",category="seeds",amount_inr="1",occurred_on=day).status_code == 200
    assert len(owner.get(root+"/expenses",params={"category":"labour","from_on":day,"to_on":day}).json()) == 1
    assert owner.get(root+"/expenses",params={"from_on":day,"to_on":"1900-01-01"}).status_code == 422
    key = root+"/expenses/"+first.json()["id"]
    corrected = owner.put(key,json={"request_id":str(uuid4()),"expected_revision":1,"reason":"Amount on receipt",
                                   "category":"labour","amount_inr":"72.55","occurred_on":day,"paid_on":day})
    assert corrected.status_code == 200, corrected.text
    assert_amount(owner.get(root+"/summary").json()["totals"]["paid_expenses_inr"],"72.55")
    assert post(owner,key+"/reverse",expected_revision=1,reason="Stale record").status_code == 409
    assert post(owner,key+"/reverse",expected_revision=2,reason="Wrong cycle").status_code == 200
    history = owner.get(key+"/history").json()
    assert [row["action"] for row in history] == ["reversed","corrected","created"]
    remaining = owner.get(root+"/summary").json()
    assert_amount(remaining["totals"]["recorded_expenses_inr"],"1")
    assert_amount(remaining["budget"]["original"]["allocated_inr"],"100")
    assert len(owner.get(root+"/transactions",params={"kind":"expense","limit":1}).json()) == 1


def test_stock_sale_payments_cost_link_and_cash_flow(finance_env):
    app, *_ = finance_env
    owner, holding, _, root = season(app)
    day = farm.today().isoformat()
    add_stock(owner,root,kind="opening",occurred_on=day,quantity="6.5",unit="kg")
    add_stock(owner,root,occurred_on=day,quantity="1.105",unit="quintal",damaged="0.105")
    add_stock(owner,root,occurred_on=day,quantity="21.25",unit="kg",damaged="1.25")
    add_stock(owner,root,kind="loss",occurred_on=day,quantity="1",unit="kg")
    assert post(owner,root+"/harvests",kind="opening",occurred_on=day,quantity="1",unit="kg").status_code == 409
    assert post(owner,root+"/harvests",occurred_on=day,quantity="1",unit="kg",damaged="2").status_code == 422
    linked = post(owner,root+"/expenses",occurred_on=day,paid_on=day,amount_inr="16.50",category="transportation").json()["id"]
    assert post(owner,root+"/expenses",occurred_on=day,amount_inr="100",category="seeds").status_code == 200
    sale_data = {"occurred_on":day,"quantity":"50.75","unit":"kg","unit_price_inr":"1250","price_unit":"quintal",
                 "linked_expense_ids":[linked],"market_fees_inr":"3.50","costs_paid_on":day,
                 "initial_payment":{"occurred_on":day,"amount_inr":"200"}}
    assert post(owner,root+"/sales",**sale_data,transport_inr="16.50").status_code == 422
    sale = post(owner,root+"/sales",**sale_data)
    assert sale.status_code == 200, sale.text
    sale_id = sale.json()["id"]
    assert post(owner,root+"/sales",**sale_data).status_code == 409
    book = owner.get(root+"/sales").json()[0]
    assert book["price_provenance"] == "farmer_reported" and book["payment_status"] == "partial"
    for field,value in {"gross_inr":"634.38","paid_inr":"200","selling_costs_inr":"20","outstanding_inr":"434.38"}.items():
        assert_amount(book[field],value)
    summary = owner.get(root+"/summary").json()
    for field,value in {"recorded_profit_inr":"514.38","net_sales_inr":"614.38","recorded_cash_flow_inr":"180",
                        "selling_expenses_inr":"20","cultivation_expenses_inr":"100"}.items():
        assert_amount(summary["totals"][field],value)
    for field,value in {"harvested_kg":"131.75","damaged_kg":"11.75","available_kg":"74.75"}.items():
        assert_amount(summary["inventory"][field],value)
    assert "payment_pending" in summary["alerts"]
    payments = root+"/sales/"+sale_id+"/payments"
    assert post(owner,payments,occurred_on=day,amount_inr="434.39").status_code == 409
    first = owner.get(payments).json()[0]["id"]
    assert post(owner,payments,occurred_on=day,amount_inr="434.38").status_code == 200
    assert owner.get(root+"/sales").json()[0]["payment_status"] == "paid"
    assert post(owner,root+f"/payments/{first}/reverse",reason="Wrong payment").status_code == 200
    assert_amount(owner.get(root+"/sales").json()[0]["outstanding_inr"],"200")
    assert next(row for row in owner.get(payments).json() if row["id"]==first)["reversed_at"]
    farm_total = owner.get(f"{ROOT}/farms/{holding['id']}/finance/summary").json()
    assert farm_total["cycle_count"]==1
    assert_amount(farm_total["totals"]["recorded_expenses_inr"],"120")
    context = owner.get(root+"/context").json()
    assert context["provenance"]=="derived_from_farmer_reported_records"
    assert "buyer" not in context and "notes" not in context
    market = owner.get(f"{ROOT}/cycles/{context['cycle_id']}/market-context")
    assert market.status_code==200
    assert_amount(market.json()["cultivation_expenses_inr"],"100")
    assert_amount(market.json()["selling_expenses_inr"],"20")
    assert_amount(market.json()["available_inventory_kg"],"74.75")
    scenario = owner.post(root+"/scenario",json={"cultivation_inr":"100","expected_quantity":"1","quantity_unit":"quintal",
                  "assumed_price_inr":"1","price_unit":"kg","recovery_additional_inr":"600"}).json()
    assert_amount(scenario["recovery_required_inr"],"85.62")
    assert_amount(scenario["recovery_price_inr_per_price_unit"],"1.15")


def test_inventory_timeline_writes_are_atomic_and_serialized(finance_env):
    app, *_ = finance_env
    owner, _, cycle,root = season(app)
    today = farm.today().isoformat()
    on_sowing = cycle["sowing_date"]
    amount = {"occurred_on":today,"quantity":"60","unit":"kg","unit_price_inr":"2","price_unit":"kg"}
    add_stock(owner,root,occurred_on=today,quantity="100",unit="kg")
    assert post(owner,root+"/sales",**{**amount,"occurred_on":on_sowing}).status_code==409
    assert post(owner,root+"/sales",**amount,transport_inr="5",
                initial_payment={"occurred_on":today,"amount_inr":"121"}).status_code==409
    assert owner.get(root+"/expenses").json()==[] and owner.get(root+"/sales").json()==[]
    bearer = owner.cookies[auth.COOKIE]
    def submit(_):
        contender = client(app)
        contender.cookies.set(auth.COOKIE,bearer)
        return post(contender,root+"/sales",**amount).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(submit,range(2)))==[200,409]
    add_stock(owner,root,occurred_on=on_sowing,quantity="30",unit="kg")
    assert post(owner,root+"/sales",**{**amount,"quantity":"35","occurred_on":on_sowing}).status_code==409
    add_stock(owner,root,kind="loss",occurred_on=today,quantity="1.5",unit="kg")
    assert_amount(owner.get(root+"/inventory").json()["available_kg"],"68.5")
    duplicate = str(uuid4())
    def retry(_):
        contender = client(app)
        contender.cookies.set(auth.COOKIE,bearer)
        result = post(contender,root+"/sales",**{**amount,"quantity":"10","request_id":duplicate})
        assert result.status_code==200,result.text
        return result.json()["id"]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert len(set(pool.map(retry,range(2))))==1
    assert_amount(owner.get(root+"/inventory").json()["available_kg"],"58.5")


def test_finance_cross_account_expiry_database_permissions_and_downgrade(finance_env):
    app, admin, runtime, config = finance_env
    a,holding,cycle,root=season(app)
    b,_,other,broot=season(app)
    day=farm.today().isoformat()
    add_stock(a,root,occurred_on=day,quantity="1",unit="quintal")
    assert post(a,root+"/budget",allocated_inr="10",expected_revision=0).status_code==200
    exp=post(a,root+"/expenses",category="seeds",amount_inr="5",occurred_on=day).json()["id"]
    sid=post(a,root+"/sales",occurred_on=day,quantity="1",unit="kg",unit_price_inr="10",price_unit="kg").json()["id"]
    payment=post(a,root+f"/sales/{sid}/payments",occurred_on=day,amount_inr="1").json()["id"]
    for suffix in ("/budget","/summary","/expenses","/harvests","/inventory","/context","/transactions","/sales",f"/sales/{sid}/payments",f"/expenses/{exp}"):
        assert b.get(root+suffix).status_code==404
    assert b.get(f"{ROOT}/farms/{holding['id']}/finance/summary").status_code==404
    assert b.get(f"{ROOT}/cycles/{uuid4()}/finance/summary").status_code==404
    assert b.get(broot+f"/expenses/{exp}").status_code==404
    assert post(b,root+"/expenses",category="seeds",amount_inr="2",occurred_on=day).status_code==404
    assert post(b,broot+f"/payments/{payment}/reverse",reason="Other account").status_code==404
    assert post(b,root+f"/expenses/{exp}/reverse",expected_revision=1,reason="Other account").status_code==404
    assert post(b,broot+f"/sales/{sid}/payments",occurred_on=day,amount_inr="1").status_code==404
    assert b.get(root+"/export").status_code==404
    assert b.get(f"{ROOT}/cycles/{cycle['id']}/market-context").status_code==404
    assert b.post("/api/v1/assistant/chat",json={"message":"Show my farm money","financial_context":{"cycle_id":cycle["id"]}}).status_code==422
    with runtime.begin() as db:
        assert db.scalar(text("SELECT count(*) FROM farm_finance.sales"))==0
        db.execute(text("SELECT set_config('km.farm_session',:digest,true)"),{"digest":auth.token_digest(b.cookies[auth.COOKIE])})
        assert db.scalar(text("SELECT count(*) FROM farm_finance.sales"))==0
    with pytest.raises(DBAPIError), runtime.begin() as db:
        db.execute(text("UPDATE farm_finance.expenses SET notes=NULL WHERE false"))
    with pytest.raises(DBAPIError), runtime.begin() as db:
        db.execute(text("DELETE FROM farm_finance.payments WHERE false"))
    with admin.connect() as db:
        starting_revision=db.scalar(text("SELECT version_num FROM alembic_version"))
    with pytest.raises(DBAPIError,match="Financial downgrade blocked"), admin.begin() as db:
        config.attributes["connection"]=db
        command.downgrade(config,"0004")
    with admin.begin() as db:
        assert db.scalar(text("SELECT version_num FROM alembic_version"))==starting_revision
        db.execute(text("UPDATE farm_state.sessions SET expires_at=now()-interval '1 second' WHERE token_hash=:token"),
                   {"token":auth.token_digest(b.cookies[auth.COOKIE])})
    assert b.get(broot+"/summary").status_code==401
    assert a.put(f"{ROOT}/cycles/{cycle['id']}",json={"revision":1,"crop":"potato",
        "sowing_date":cycle["sowing_date"],"status":"completed","stage":"harvest"}).status_code==200
    assert post(a,root+"/budget",allocated_inr="20",expected_revision=1).status_code==200
    assert a.post(f"{ROOT}/cycles/{cycle['id']}/archive",json={"revision":2}).status_code==200
    assert a.get(root+"/summary").status_code==200
    assert post(a,root+"/expenses",category="seeds",amount_inr="2",occurred_on=day).status_code==409


@pytest.mark.parametrize(("inputs","revenue","cost","profit","breakeven"),[
    (dict(cultivation_inr="0",expected_quantity="0",assumed_price_inr="0"),"0","0","0",None),
    (dict(cultivation_inr="280",expected_quantity="1.5",assumed_price_inr="2",
          quantity_loss_percent="20",selling_inr="4",storage_inr="8"),"240","292","-52","2.44"),
    (dict(cultivation_inr="5",expected_quantity="0.001",assumed_price_inr="0.05"),"0.01","5","-4.99","50.00"),
])
def test_scenario_independent_decimal_examples(inputs,revenue,cost,profit,breakeven):
    data=ProfitabilityInput(**inputs,quantity_unit="quintal",price_unit="kg")
    result=calculate_scenario(data,Decimal(0),Decimal(0))
    assert result.estimate.revenue_inr==Decimal(revenue)
    assert result.estimate.cost_inr==Decimal(cost)
    assert result.estimate.profit_inr==Decimal(profit)
    assert result.estimate.break_even_inr_per_price_unit==(Decimal(breakeven) if breakeven else None)
    assert len(result.sensitivity)==6 and result.recovery_price_inr_per_price_unit is None
