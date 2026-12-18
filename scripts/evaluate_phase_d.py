"""Run bounded retrieval comparisons over a private rebuilt index in memory."""
import argparse
from datetime import UTC, datetime
import json
import platform
import subprocess
from uuid import UUID, uuid4
from hashlib import sha256
from math import log2
from pathlib import Path
from statistics import mean, median
import sys
from time import perf_counter
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from app.knowledge.embedding import MODEL,assets
from app.knowledge.index import build,fingerprint,restore
from app.schemas.knowledge import EvidenceQuery
from app.services.rag_service import rank,reviewed_passages,verify_hits

BASELINE='cb413254a96b1b85509cb7292ea1fe953c83839e7bab0c099c1fa9582086b856'


def resolve_alias(entries, text, language, kind):
    """Operator helper. Reviewed exact aliases only, with no collision resolution guess."""
    def normalized(value):
        return unicodedata.normalize('NFC',value.strip()).casefold()
    matches = {r['canonical_id'] for r in entries
               if r['language']==language and r['kind']==kind and r['review_state']=='approved'
               and r.get('reviewer') and r.get('review_date') and r.get('evidence')
               and normalized(r['alias'])==normalized(text)}
    return next(iter(matches)) if len(matches)==1 else None


def trial(index, rows, cases, prefer_body):
    outcomes=[]
    for case in cases:
        q=EvidenceQuery(q=case['q'],limit=3)
        start=perf_counter()
        hits=rank(q,index,rows,prefer_body=prefer_body)
        verify_hits(hits)
        ms=round(1000*(perf_counter()-start),3)
        judgments = []
        for _,r in hits:
            label = 'out_of_scope'
            if r['metadata']['key']==case['expected']:
                label='direct' if r['start_pos'] in case['support'] else 'document_only'
            judgments.append(dict(document=r['metadata']['key'],passage=r['id'],version=r['vid'],
                publisher=r['metadata']['publisher'],published=r['metadata']['published_on'],
                reviewed=r['metadata']['verified_at'],region=r['metadata']['geography'],
                offsets=[r['start_pos'],r['end_pos']],support=label))
        outcomes.append(dict(id=case['id'],expected=case['expected'],hits=judgments,ms=ms))
    yes=[r for r in outcomes if r['expected']]
    no=[r for r in outcomes if not r['expected']]
    ranks=[next((i for i,hit in enumerate(r['hits'],1) if hit['document']==r['expected']),0) for r in yes]
    return dict(answerable=len(yes),unsupported=len(no),
                document_recall1=mean(r==1 for r in ranks),
                document_recall3=mean(bool(r) for r in ranks),
                precision3=mean(bool(r)/3 for r in ranks),
                mrr=mean(1/r if r else 0 for r in ranks),
                passage_recall3=mean(any(h['support']=='direct' for h in r['hits']) for r in yes),
                passage_ndcg3=mean(next((1/log2(i+1) for i,h in enumerate(r['hits'],1) if h['support']=='direct'),0) for r in yes),
                abstained=sum(not r['hits'] for r in no),
                direct_passages=sum(h['support']=='direct' for r in outcomes for h in r['hits']),
                citations_checked=sum(len(r['hits']) for r in outcomes),
                median_ms=median(r['ms'] for r in outcomes),max_ms=max(r['ms'] for r in outcomes),
                outcomes=outcomes)


def run():
    started=perf_counter()
    _,weights=assets()
    load_ms=round(1000*(perf_counter()-started),3)
    rows=[]
    for pid,(doc,version,meta,part) in sorted(reviewed_passages().items()):
        rows.append(dict(id=pid,did=doc,vid=version,metadata=meta,title=meta['title'],body=part['text'],
                         start_pos=part['start'],end_pos=part['end'],page=part['page'],heading=part['heading']))
    from app.knowledge.ingestion import stable_id
    for row in rows:
        row['sid']=stable_id('publisher:'+row['metadata']['url'])
    ids=[r['id'] for r in rows]
    blob=build(rows)
    version=fingerprint(blob,ids)
    if version!=BASELINE:
        raise ValueError('Approved corpus does not reproduce the pinned historical index')
    index=restore(blob,ids,MODEL,version)
    raw=(ROOT/'docs/ENHANCEMENT_D_DEVELOPMENT.json').read_bytes()
    cases=json.loads(raw)['queries']
    return dict(index=version,embedding=MODEL,configuration='semantic-and-body-ranking-v1',questions_sha256=sha256(raw).hexdigest(),
                index_bytes=len(blob),embedding_bytes=weights.nbytes,embedding_load_ms=load_ms,
                semantic=trial(index,rows,cases,False),body_first=trial(index,rows,cases,True),
                language_status={'English independent':'not evaluated','Hindi':'not evaluated','Marathi':'not evaluated',
                                 'Code-mixed':'not evaluated','Actual hosted':'not evaluated'})


def private_dashboard(base_id, result):
    from evaluate_system import BASE, render, verified
    from evaluation.evidence import derived, digest
    from evaluation.schema import Section, Snapshot

    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass',
                    '-File',str(ROOT/'scripts/evaluation/protect_report.ps1')],check=True)
    original=verified(BASE/str(base_id))
    now=datetime.now(UTC)
    section=Section(name='Phase D retrieval development',
                    notes='Eight curated English development questions. Existing corpus and index. Candidate reranking is private. Independent language and hosted evaluation remain unavailable.')
    key=derived(section,'phase-d-curated-experiment',result,now.date(),result['embedding'],
                'Phase D English development questions '+result['questions_sha256'],'retrieval quality')
    section.table('Ranking comparison',
                  ['Configuration','Answerable','Document Recall@3','Precision@3','MRR','Passage Recall@3','Direct excerpts','Returned citations','Abstained','Unsupported','Median ms'],
                  [[name,r['answerable'],r['document_recall3'],r['precision3'],r['mrr'],r['passage_recall3'],
                    r['direct_passages'],r['citations_checked'],r['abstained'],r['unsupported'],r['median_ms']]
                   for name,r in ((name,result[name]) for name in ('semantic','body_first'))],key)
    section.table('Independent and hosted scope',['Evaluation','Status'],
                  [[language,status.upper()] for language,status in result['language_status'].items()],key)
    record=original.model_dump()
    run_id=uuid4()
    record.update(run_id=run_id,captured_at=now,generated_with={'Python':platform.python_version()},
                  inherited_from=original.run_id,sections=[*record['sections'],section])
    snapshot=Snapshot.model_validate(record)
    folder=BASE/str(run_id)
    folder.mkdir()
    raw=snapshot.model_dump_json(indent=2).encode()
    (folder/'snapshot.json').write_bytes(raw)
    (folder/'snapshot.sha256').write_text(digest(raw))
    (folder/'phase-d-retrieval.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    render(folder,verified(folder))
    return folder.name


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--dashboard-from',type=UUID,help='Create a new private snapshot using a verified Stage 12 run')
    args=cli.parse_args()
    result=run()
    if args.dashboard_from:
        print('Phase D dashboard run:',private_dashboard(args.dashboard_from,result))
    else:
        print(json.dumps(result,indent=2,ensure_ascii=False))
