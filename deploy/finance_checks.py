"""Synthetic package checks and timing probes. No real farmer records are used."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from decimal import Decimal
import json
from secrets import token_urlsafe
from statistics import median
from time import perf_counter
from uuid import uuid4
from zoneinfo import ZoneInfo

import psycopg


def timed(call):
    started = perf_counter()
    result = call()
    return result, round((perf_counter() - started) * 1000, 2)


def finance_checks(client, runtime, run, benchmark):
    prefix = "/api/v1/farm"
    headers = {"Origin": "http://127.0.0.1:18130", "X-KM-Farm": "1"}
    user = {"username": "finance." + uuid4().hex[:16], "password": token_urlsafe(24)}
    date = datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()
    measures = {}

    def call(path, *, method="GET", item=None, name=None, status=200):
        response, duration = timed(lambda: client.request(method, prefix+path, json=item, headers=headers))
        if response.status_code != status:
            message = response.json().get("error", {}).get("message", "")
            raise RuntimeError(f"Finance probe {method} {name or 'workflow'} returned {response.status_code}: {message}")
        if name:
            measures.setdefault(name, []).append(duration)
        return response.json()

    call("/auth/register", method="POST", item={**user, "display_name":"Synthetic finance probe"}, status=202)
    call("/auth/login", method="POST", item=user, name="login_http")
    farm = call("/farms", method="POST", item={"name":"Synthetic financial holding","area":"1","area_unit":"ha"}, status=201)
    plot = call(f"/farms/{farm['id']}/plots", method="POST", item={"name":"Synthetic plot","area":"1","area_unit":"ha"}, status=201)
    cycle = call(f"/plots/{plot['id']}/cycles", method="POST", item={"crop":"potato","sowing_date":date,"status":"active"}, status=201)
    root = f"/cycles/{cycle['id']}/finance"

    def save(path, item, name=None):
        return call(root+path, method="POST", item={"request_id":str(uuid4()), **item}, name=name)

    samples = 5 if benchmark else 1
    for index in range(samples):
        save("/budget", {"allocated_inr":"250", "expected_revision":index}, "budget_update")
        save("/expenses", {"category":"seeds","amount_inr":"20.50","occurred_on":date,"paid_on":date}, "expense_create")
        save("/harvests", {"quantity":"1.05","unit":"quintal","damaged":"0.05","occurred_on":date}, "harvest_create")
        save("/sales", {"quantity":"60","unit":"kg","price_unit":"quintal","unit_price_inr":"50",
                       "occurred_on":date,"transport_inr":"4.50","costs_paid_on":date,
                       "initial_payment":{"occurred_on":date,"amount_inr":"12"}}, "sale_create")
        call(root+"/transactions", name="transaction_list")
        summary = call(root+"/summary", name="summary")
        estimate = call(root+"/scenario", method="POST", item={"cultivation_inr":"33","expected_quantity":"1",
                        "quantity_unit":"quintal","assumed_price_inr":"0.50","price_unit":"kg"}, name="scenario")
        assert Decimal(estimate["estimate"]["profit_inr"]) == 17
        assert Decimal(summary["inventory"]["available_kg"]) == 40*(index+1)
        assert Decimal(summary["totals"]["recorded_profit_inr"]) == 5*(index+1)
        assert Decimal(summary["totals"]["outstanding_inr"]) == 18*(index+1)
        assert Decimal(summary["totals"]["recorded_cash_flow_inr"]) == -13*(index+1)

    # Dashboard first view fetches summary and its transaction preview together.
    if benchmark:
        with ThreadPoolExecutor(max_workers=4) as pool:
            for _ in range(5):
                _, duration = timed(lambda: list(pool.map(call,(root+"/summary",root+"/transactions?limit=8"))))
                measures.setdefault("dashboard_http", []).append(duration)
            parallel, parallel_batch_ms = timed(lambda: list(pool.map(lambda _: timed(lambda: call(root+"/summary"))[1],range(8))))
        # Measure bound operations on synthetic credentials. Session inserts are rolled back.
        from app.farm.auth import matches, token_digest
        for _ in range(3):
            with psycopg.connect(**runtime) as db:
                record, duration = timed(lambda: db.execute("SELECT * FROM farm_state.credential(%s)", (user["username"],)).fetchone())
                measures.setdefault("auth_credential_sql", []).append(duration)
                valid, duration = timed(lambda: matches(user["password"], record[1]))
                assert valid
                measures.setdefault("auth_scrypt", []).append(duration)
                _, duration = timed(lambda: db.execute("SELECT farm_state.login_checked(%s,%s,%s,NULL)",
                                                       (record[0],record[1],token_digest(token_urlsafe(32)))))
                measures.setdefault("auth_session_sql", []).append(duration)
                db.rollback()
            call("/auth/login", method="POST", item=user, name="login_http")
        stats = {name:{"n":len(values),"median_ms":round(median(values),2),"max_ms":max(values)} for name,values in measures.items()}
        report = {"stats":stats, "concurrent_summary_ms":parallel, "concurrent_batch_ms":parallel_batch_ms, "sample_cycles":1, "samples_per_write":samples}
        (run/"finance-benchmark.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
        print("Synthetic finance benchmark",json.dumps(report),flush=True)
    call("/auth/logout", method="POST", item={})
    call(root+"/summary", status=401)
    print("Verified synthetic financial package workflow and recorded totals",flush=True)
    return user
