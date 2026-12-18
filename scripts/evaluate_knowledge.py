"""Select chunking on development examples and score the published service separately."""
import argparse
import json
from math import ceil
import sys
from pathlib import Path
from statistics import mean, median
from time import perf_counter
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
from app.knowledge.catalog import ROOT
from app.knowledge.embedding import MODEL, assets
from app.knowledge.index import build, fingerprint, restore
from app.knowledge.ingestion import chunks, extract
from app.knowledge.repository import approved, sql
from app.services.rag_service import rank, search, scheme_results
from app.schemas.knowledge import EvidenceQuery
from app.repositories.database import engine

CASES = json.loads((ROOT/"docs/RAG_EVAL_CASES.json").read_bytes())
K = 3
def summary(records):
    positive = [r for r in records if r["expected"]]
    negative = [r for r in records if not r["expected"]]
    def good(r): return set(r["returned"]) & set(r["expected"])
    def rr(r): return next((1/i for i,v in enumerate(r["returned"],1) if v in r["expected"]),0)
    return dict(recall_at_3=mean(len(good(r))/len(r["expected"]) for r in positive),
                precision_at_3=mean(len(good(r))/K for r in positive),
                mrr=mean(rr(r) for r in positive),abstention=mean(not r["returned"] for r in negative))

def development():
    result = []
    for size,overlap in [(75,0),(110,1),(150,1),(250,0)]:
        rows = []
        for m,raw,_ in approved():
            for c in chunks(extract(raw,"html"),m["document_id"],size,overlap):
                rows.append(dict(metadata=m,did=m["document_id"],title=m["title"],body=c["text"],id=c["id"]))
        blob = build(rows)
        ids = [r["id"] for r in rows]
        idx = restore(blob,ids,MODEL,fingerprint(blob,ids))
        records = []
        for query,expected in CASES["development"]:
            hits = rank(EvidenceQuery(q=query,limit=K),idx,rows)
            records.append(dict(expected=expected,returned=[r["metadata"]["key"] for _,r in hits]))
        result.append(dict(size=size,overlap=overlap,chunks=len(rows),**summary(records)))
    return result

def evaluate(persist=True):
    reviewed = {m["url"]:(m,extract(raw,"html")[0].text) for m,raw,_ in approved()}
    records, times, citations = [], [], []
    for query,expected,*filters in CASES["held_out"]:
        q = EvidenceQuery(q=query,limit=K,**(filters[0] if filters else {}))
        start = perf_counter()
        res = search(q)
        times.append(1000*(perf_counter()-start))
        returned = []
        for hit in res["passages"]:
            c = hit["citation"]
            m,body = reviewed[c["url"]]
            returned.append(m["key"])
            citations.append(c["document_id"]==m["document_id"] and c["title"]==m["title"]
                             and body[c["start"]:c["end"]]==hit["text"])
        records.append(dict(query=query,expected=expected,returned=returned))
    schemes = []
    for query,expected in CASES["schemes"]:
        found = scheme_results(query)["schemes"]
        schemes.append(dict(query=query,expected=expected,returned=found[0]["code"] if found else None))
    with engine().begin() as db:
        idx = sql(db,"SELECT version,octet_length(artifact) bytes FROM knowledge_index WHERE slot=1").mappings().one()
        report = dict(model=MODEL,index_version=idx["version"],index_bytes=idx["bytes"],
                      embedding_matrix_bytes=assets()[1].nbytes,held_out=records,metrics=summary(records),
                      citations_resolved=sum(citations),citations_checked=len(citations),schemes=schemes,
                      median_service_ms=median(times),p95_service_ms=sorted(times)[ceil(.95*len(times))-1],
                      max_service_ms=max(times),generation="disabled")
        if persist:
            sql(db,"INSERT INTO knowledge_evaluations(id,index_version,metrics) VALUES(:id,:v,CAST(:m AS jsonb))",
            id=uuid4(),v=idx["version"],m=json.dumps(report))
    return report

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("split",choices=["development","held-out"])
    args=parser.parse_args()
    report=development() if args.split=="development" else evaluate()
    out=ROOT/"docs"/("RAG_"+args.split.upper().replace("-","_")+".json")
    out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(out)
