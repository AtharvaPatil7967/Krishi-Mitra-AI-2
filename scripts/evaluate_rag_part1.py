"""Compare approved-index retrieval and private rechunking using development judgments."""
from datetime import UTC, datetime
from hashlib import sha256
import json
from math import log2
from pathlib import Path
from statistics import mean, median
import sys
from time import perf_counter
from uuid import UUID, uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'backend'))
from app.knowledge.embedding import MODEL, assets
from app.knowledge.index import build, fingerprint, restore
from app.knowledge.ingestion import chunks, extract, stable_id
from app.knowledge.repository import approved
from app.schemas.knowledge import EvidenceQuery
from app.services.rag_service import rank, verify_hits

PRIVATE = ROOT/'.local/evaluations/phase-d-part1'
K = (1,3,5,10)


def rows_for(size, overlap):
    rows = []
    for meta, raw, _ in approved():
        doc = meta['document_id']
        for p in chunks(extract(raw,meta['kind']),doc,size,overlap):
            rows.append(dict(id=p['id'],did=doc,metadata=meta,title=meta['title'],body=p['text'],
                             start_pos=p['start'],end_pos=p['end'],page=p['page'],heading=p['heading']))
    return sorted(rows,key=lambda row:row['id'])


def trial(rows, index, cases, scoped, method='semantic', body_first=False, pinned=True):
    outcomes = []
    for case in cases:
        start = perf_counter()
        hits = rank(EvidenceQuery(q=case['q'],limit=10),index,rows,scoped=scoped,
                    method=method,prefer_body=body_first)
        if pinned:
            verify_hits(hits)
        elapsed = (perf_counter()-start)*1000
        doc_rank = support_rank = None
        for i,(_,hit) in enumerate(hits,1):
            if hit['metadata']['key']==case['expected']:
                doc_rank = doc_rank or i
                if ((pinned and hit['start_pos'] in case.get('support',[])) or
                        (case.get('anchor') and case['anchor'].casefold() in hit['body'].casefold())):
                    support_rank = support_rank or i
        outcomes.append(dict(id=case['id'],expected=case['expected'],documents=[r['metadata']['key'] for _,r in hits],
                             doc_rank=doc_rank,support_rank=support_rank,ms=elapsed))
    positives = [r for r in outcomes if r['expected']]
    negatives = [r for r in outcomes if not r['expected']]
    metrics = {}
    for k in K:
        hits = sum(r['doc_rank'] is not None and r['doc_rank']<=k for r in positives)
        direct = sum(r['support_rank'] is not None and r['support_rank']<=k for r in positives)
        metrics[str(k)] = dict(document_hits=hits,recall=hits/len(positives),precision=hits/(len(positives)*k),
                               direct_passage_hits=direct,passage_recall=direct/len(positives),
                               ndcg=mean(1/log2(r['doc_rank']+1) if r['doc_rank'] and r['doc_rank']<=k else 0 for r in positives))
    return dict(answerable=len(positives),unsupported=len(negatives),abstained=sum(not r['documents'] for r in negatives),
                metrics=metrics,mrr=mean(1/r['doc_rank'] if r['doc_rank'] else 0 for r in positives),
                median_ms=median(r['ms'] for r in outcomes),max_ms=max(r['ms'] for r in outcomes),outcomes=outcomes)


def run():
    baseline = json.loads((PRIVATE/'baseline.json').read_bytes())
    stored = (PRIVATE/'position-map.json').read_bytes()
    blob = (PRIVATE/'index.faiss').read_bytes()
    if sha256(stored).hexdigest()!=baseline['position_map_sha256'] or sha256(blob).hexdigest()!=baseline['artifact_sha256']:
        raise ValueError('Baseline evidence changed')
    rows = json.loads(stored)
    index = restore(blob,[r['id'] for r in rows],MODEL,baseline['version'])
    files = ['ENHANCEMENT_D_DEVELOPMENT.json','RAG_PART1_DEVELOPMENT.json']
    inputs = {name:(ROOT/'docs'/name).read_bytes() for name in files}
    cases = [q for raw in inputs.values() for q in json.loads(raw)['queries']]
    start = perf_counter()
    _, weights = assets()
    cold_assets_ms = (perf_counter()-start)*1000
    results = {name:trial(rows,index,cases,scoped,method,body) for name,scoped,method,body in (
               ('previous_dense',False,'semantic',False),('scoped_dense',True,'semantic',False),
               ('scoped_body_first',True,'semantic',True),('scoped_bm25',True,'bm25',False),
               ('scoped_rrf',True,'rrf',False))}
    chunk_cases = [case for case in cases if case.get('anchor') or not case['expected']]
    chunk_results = {'active_150_overlap1':trial(rows,index,chunk_cases,True)}
    for size,overlap in ((80,0),(110,1),(210,1)):
        started = perf_counter()
        draft = rows_for(size,overlap)
        payload = build(draft)
        ids = [r['id'] for r in draft]
        draft_index = restore(payload,ids,MODEL,fingerprint(payload,ids))
        entry = trial(draft,draft_index,chunk_cases,True,pinned=False)
        entry.update(passages=len(draft),bytes=len(payload),build_ms=(perf_counter()-started)*1000-sum(o['ms'] for o in entry['outcomes']))
        chunk_results[f'candidate_{size}_overlap{overlap}'] = entry
    result = dict(baseline=baseline,cases={name:sha256(raw).hexdigest() for name,raw in inputs.items()},
                  cold_assets_ms=cold_assets_ms,embedding_array_bytes=weights.nbytes,
                  rankings=results,chunking=chunk_results,independent_holdout='Unavailable')
    (PRIVATE/'comparison.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result


if __name__=='__main__':
    result=run()
    print(json.dumps({k: {x:y for x,y in v.items() if x!='outcomes'}
                      for k,v in result['rankings'].items()}))
