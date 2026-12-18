"""Package smoke and repeatable, matched local assistant comparison."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from decimal import Decimal
import json
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter

ROOT=Path(__file__).resolve().parents[1]
OLD="/api/v1/assistant/chat"
NEW="/api/v1/decisions/farm-manager"


def metrics(ms):
    values=sorted(ms)
    return {"n":len(values),"median_ms":round(median(values),2),"p95_ms":values[ceil(.95*len(values))-1],"max_ms":values[-1]}


def make_call(client,path,body,**kwargs):
    start=perf_counter()
    response=client.post(path,json=body,**kwargs)
    elapsed=round((perf_counter()-start)*1000,2)
    response.raise_for_status()
    return response.json(),elapsed


def comparison(client):
    cases=json.loads((ROOT/"docs/AGENTIC_AI_DEVELOPMENT_CASES.json").read_bytes())["cases"]
    records=[]
    for case in cases:
        record={"id":case["id"],"category":case["category"],"requested":case["tools"],"expected":case["expected"]}
        for label,path in (("scoped_assistant",OLD),("farm_manager",NEW)):
            answer,ms=make_call(client,path,{"message":case["message"]})
            tools=[t["tool"] for t in answer["tools"]]
            completed=[t["tool"] for t in answer["tools"] if t["status"]=="ok"]
            findings={t["tool"]:t.get("result") for t in answer["tools"] if t["status"]=="ok"}
            verified=(not completed or all(findings[name] for name in completed)) if label=="farm_manager" else (
                all(t["cards"] for t in answer["tools"] if t["status"]=="ok"))
            wanted=set(case["tools"])
            record[label]=dict(tools=tools,completed=completed,matched=sorted(wanted&set(tools)),
                exact_routing=wanted==set(tools),task_complete=wanted<=set(completed) if case["expected"]=="answer" else not completed,
                structured_evidence=verified,duplicate_dispatches=len(tools)-len(set(tools)),latency_ms=ms)
        records.append(record)
    result={"cases":records}
    for label in ("scoped_assistant","farm_manager"):
        rows=[case[label] for case in records]
        matched=sum(len(row["matched"]) for row in rows)
        proposed=sum(len(row["tools"]) for row in rows)
        wanted=sum(len(row["requested"]) for row in records)
        result[label]=dict(cases=len(records),exact_route=sum(row["exact_routing"] for row in rows),matched=matched,
            proposed=proposed,required=wanted,
            precision=round(matched/proposed,4),recall=round(matched/wanted,4),
            task_completion=sum(row["task_complete"] for row in rows),
            missing_or_abstention_cases=sum(row["expected"]=="abstain" for row in records),
            correct_abstention=sum(record["expected"]=="abstain" and record[label]["task_complete"] for record in records),
            redundant_calls=sum(row["duplicate_dispatches"] for row in rows),calls_per_request=round(proposed/len(records),3),
            structured_success_cases=sum(bool(row["completed"]) and row["structured_evidence"] for row in rows),
            latency=metrics([row["latency_ms"] for row in rows]))
    return result


def check_manager(client,run,benchmark):
    from test_cultivation import comparison_fixture, question_fixture
    from test_planner import split_case

    capabilities=client.get(NEW+"/capabilities").json()
    assert len(capabilities["tools"])==9 and all(item["operation"]=="read_only" for item in capabilities["tools"])
    manual, _=make_call(client,NEW,{"selling":split_case(),"focus":["selling"]})
    assert manual["status"]=="complete" and len(manual["tools"])==1
    assert Decimal(manual["tools"][0]["result"]["plan"]["totals"]["cash_by_deadline_inr"])==400
    assert manual["provider"]=="disabled_for_workflow"
    research, _=make_call(client,NEW,{"budget":question_fixture(),"focus":["budget"]})
    evidence=research["tools"][0]["result"]["options"][0]["evidence"]
    assert research["status"]=="complete" and evidence[0]["geography"]=="Rajasthan"
    assert evidence[0]["citation"]["url"].endswith("/2376") and evidence[0]["citation"]["license"]
    archive={"crop":"tomato","market":"Pune (Pimpri)","second_market":"Pune (Moshi)","variety":"local",
             "grade":"FAQ","observed_on":"2024-10-06"}
    pair,_=make_call(client,NEW,{"market":archive,"focus":["market"]})
    match=pair["tools"][0]["result"]
    assert pair["status"]=="complete" and match["status"]=="historical_archive"
    assert all(match[key]["observed_on"]=="2024-10-06" and match[key]["provenance"] for key in ("first","second"))
    partial,_=make_call(client,NEW,{"market":{**archive,"second_market":"Pune (Manjri)"},"focus":["market"]})
    assert partial["status"]=="partial" and partial["tools"][0]["result"]["second"] is None
    forecast,_=make_call(client,NEW,{"market":{**archive,"observed_on":"2100-01-01"},"focus":["market"]})
    assert forecast["tools"][0]["status"]=="unavailable" and forecast["tools"][0]["result"] is None
    denied,_=make_call(client,NEW,{"message":"Publish unapproved private market prices","focus":["market"]})
    assert denied["status"]=="abstained" and denied["tools"]==[]
    assert client.post(NEW,json={"message":"Market","evidence_id":"fabricated"}).status_code==422
    assert client.post("/api/v1/farm/manager/review",json={"selection":{"farm_id":"aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"},
        "focus":["review"]},headers={"Origin":"http://127.0.0.1:18130","X-KM-Farm":"1"}).status_code==401

    payload=comparison_fixture("tomato")
    payload["candidates"].extend(comparison_fixture(crop)["candidates"][0] for crop in ("cabbage","potato","onion","brinjal"))
    study="What tomato soil water and irrigation results were reported?"
    multi={"market":archive,"cultivation":payload,"focus":["market","cultivation","knowledge"],"message":study}
    with client.stream("POST",NEW,params={"stream":"true"},json=multi) as response:
        response.raise_for_status()
        frames=response.iter_lines()
        started=json.loads(next(frames))
        assert started["event"]=="started"
        receipt=client.post(NEW+"/cancel",json={"token":started["cancellation_token"]})
        assert receipt.status_code==202
        final=[json.loads(line) for line in frames][-1]
        assert final["event"]=="finished" and final["result"]["status"]=="cancelled"
    print("Verified manager live loopback smoke, research provenance, archive comparison and stream cancellation",flush=True)
    if not benchmark:
        return
    compare=comparison(client)
    single={"focus":["market"],"market":archive}
    manual_readings=[make_call(client,NEW,single)[1] for _ in range(5)]
    multi_readings=[make_call(client,NEW,multi)[1] for _ in range(5)]
    sequential=[]
    for _ in range(5):
        start=perf_counter()
        for request in [single,{"cultivation":payload,"focus":["cultivation"]},{"message":study,"focus":["knowledge"]}]:
            make_call(client,NEW,request)
        sequential.append(round((perf_counter()-start)*1000,2))
    with ThreadPoolExecutor(max_workers=3) as pool:
        concurrent=list(pool.map(lambda _:make_call(client,NEW,deepcopy(multi)),range(6)))
    concurrent_status=dict((state,sum(answer["status"]==state for answer,_ in concurrent))
                           for state in sorted({answer["status"] for answer,_ in concurrent}))
    overhead=[make_call(client,NEW,{"message":"Explain this"})[1] for _ in range(5)]
    summary=dict(comparison=compare,workloads={"routing_without_tools_http":metrics(overhead),
        "single_archive_http":metrics(manual_readings),"bounded_parallel_http":metrics(multi_readings),
        "equivalent_sequential_http":metrics(sequential),"concurrent_multi_http":metrics([ms for _,ms in concurrent])},
        concurrent_status=concurrent_status,concurrent_workers=3,stream_cancellation="validated")
    (run/"manager-benchmark.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print("Synthetic manager benchmark",json.dumps({k:v for k,v in summary.items() if k!="comparison"}),flush=True)
    print("Matched manager and existing assistant",json.dumps({k:v for k,v in compare.items() if k!="cases"}),flush=True)
