"""Offline Phase K checks. Called only within the ephemeral native rehearsal."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from hashlib import sha256
import json
from math import ceil
import os
import subprocess
from statistics import median
from time import perf_counter
from uuid import uuid4

import psycopg
from psycopg import sql


def measure(run, jobs):
    results = {}
    for name, action in jobs.items():
        values = []
        for _ in range(5):
            started = perf_counter()
            action()
            values.append(round(1000*(perf_counter()-started), 2))
        results[name] = dict(n=len(values), median=median(values),
                             p95=sorted(values)[ceil(.95*len(values))-1], maximum=max(values), errors=0)
    with ThreadPoolExecutor(max_workers=3) as pool:
        requests = [pool.submit(jobs["summary"]) for _ in range(6)]
        for request in requests:
            request.result()
    results["parallel_summary"] = dict(completed=len(requests), workers=3)
    names=["summary","home","irrigation","knowledge","evidence","history"]*2
    def exercise(name):
        start=perf_counter()
        jobs[name]()
        return round(1000*(perf_counter()-start),2)
    with ThreadPoolExecutor(max_workers=3) as pool:
        latencies=list(pool.map(exercise,names))
    results["mixed"]=dict(n=len(names),workers=3,errors=0,median=median(latencies),
                          p95=sorted(latencies)[ceil(.95*len(names))-1],maximum=max(latencies))
    (run/"readiness-load.json").write_text(json.dumps(results,indent=2))


def trade(call, scope, day, finance, archive):
    from test_planner import split_case
    from test_collective import example
    stock = {"request_id":str(uuid4()),"quantity":"1","unit":"quintal","occurred_on":day}
    receipt = call("POST",finance+"/harvests",json=stock).json()
    assert call("POST",finance+"/harvests",json=stock).json()==receipt
    summary = lambda: call("GET",finance+"/summary").json()
    before = summary()
    assert Decimal(before["inventory"]["available_kg"])==100
    planner="/api/v1/decisions/selling-planner"
    reference=call("GET",planner+"/reference",params={"kind":"archive","reference_id":archive["observation_id"]}).json()
    assert reference["source"]=="archived_what_if" and reference["unit"]=="INR_PER_QUINTAL"
    assert reference["observed_on"]==archive["observed_on"]
    selling=lambda:call("POST",planner,json=split_case()).json()
    assert selling()["status"]=="optimal"
    plan=example(capacity_kg=60).model_dump(mode="json")
    plan["participants"][0]["crop"]="tomato"
    plan["participants"][1]["crop"]="tomato"
    for person in plan["participants"]:
        person.update(earliest=day,latest=day)
    route=scope.replace("/environment/","/collective-selling/")
    collective=lambda:call("POST",route,json=plan).json()
    assert Decimal(collective()["total_kg"])==103
    assert summary()==before
    sale={"request_id":str(uuid4()),"quantity":"60","unit":"kg","price_unit":"kg","unit_price_inr":"10","occurred_on":day}
    identifier=call("POST",finance+"/sales",json=sale).json()["id"]
    payment={"request_id":str(uuid4()),"occurred_on":day,"amount_inr":"400"}
    path=finance+"/sales/"+identifier+"/payments"
    assert call("POST",path,json=payment).json()==call("POST",path,json=payment).json()
    after=summary()
    assert Decimal(after["inventory"]["available_kg"])==40
    assert Decimal(after["totals"]["outstanding_inr"])==200
    assert Decimal(after["totals"]["recorded_profit_inr"])==Decimal("579.50")
    assert Decimal(collective()["total_kg"])==43
    return {"summary":summary,"selling":selling,"collective":collective},after


def fingerprint(db):
    # Aggregate all owner rows as disposable administrator, including embedded bytea photos.
    tables=db.execute("""SELECT schemaname,tablename FROM pg_tables
        WHERE schemaname IN ('farm_state','farm_environment','farm_finance')
        OR (schemaname='public' AND tablename IN ('knowledge_index','knowledge_vectors','price_observations'))
        ORDER BY 1,2""").fetchall()
    result={}
    for namespace,table in tables:
        query=sql.SQL("SELECT count(*),md5(string_agg(h,',' ORDER BY h)) FROM "
                      "(SELECT md5(to_jsonb(t)::text) h FROM {}.{} t) hashes").format(
                          sql.Identifier(namespace),sql.Identifier(table))
        result[namespace+"."+table]=db.execute(query).fetchone()
    assert result["farm_environment.damage_events"][0]>0
    assert result["public.price_observations"][0]==35479
    assert db.execute("SELECT version_num FROM alembic_version").fetchone()==("0008",)
    assert db.execute("SELECT count(*) FROM farm_environment.observations WHERE photo IS NOT NULL").fetchone()[0]>0
    return result


def recovery(pg,config,run):
    if (config["host"],config["port"],config["dbname"],config["user"])!=("127.0.0.1",55439,"km_rehearsal","km_admin"):
        raise RuntimeError("Disposable database required")
    target="km_recovered_"+uuid4().hex[:12]
    with psycopg.connect(**config,autocommit=True) as db:
        assert db.execute("SELECT current_database(),inet_server_port()").fetchone()==("km_rehearsal",55439)
        before=fingerprint(db)
        db.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(target)))
    env={**os.environ,"PGHOST":config["host"],"PGPORT":"55439","PGUSER":"km_admin","PGPASSWORD":config["password"]}
    from secure_backup import recoverable
    started=perf_counter()
    dump=pg("pg_dump","-Fc","km_rehearsal",env=env,stdout=subprocess.PIPE).stdout
    saved=perf_counter()
    recovered,security=recoverable(run,dump)
    restoring=perf_counter()
    pg("pg_restore","--exit-on-error","--single-transaction","-d",target,env=env,input=recovered)
    elapsed=perf_counter()-restoring
    verifying=perf_counter()
    with psycopg.connect(**{**config,"dbname":target}) as db:
        assert before==fingerprint(db)
        assert db.execute("SELECT has_table_privilege('km_runtime','farm_environment.damage_events','UPDATE')").fetchone()==(False,)
    result=dict(tables=len(before),backup_seconds=round(saved-started,3),restore_seconds=round(elapsed,3),
                bytes=len(dump),sha256=sha256(dump).hexdigest(),verification_seconds=round(perf_counter()-verifying,3),**security)
    (run/"recovery.json").write_text(json.dumps(result,indent=2))
    print("Verified populated private recovery",result,flush=True)
    return target

