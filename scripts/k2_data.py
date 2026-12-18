"""Recheck physical evidence and split boundaries before computation."""
from collections import Counter,defaultdict
from itertools import combinations
from k2_common import BASE,ROOT,RAG,STUDY,digest,read,experiment


def run():
    images=ROOT/'data/processed/images/splits.json'
    rows=read(images)['records']
    paths=[images,STUDY/'profile.json',STUDY/'study.json',STUDY/'final_predictions.csv',
           RAG/'index.faiss',RAG/'position-map.json',BASE/'phase-b-work/banu-deb-v1.zip',
           ROOT/'backend/app/knowledge/approved.json',ROOT/'backend/tests/test_environment.py',
           ROOT/'backend/tests/test_cultivation.py',ROOT/'backend/tests/test_plant_series.py']
    paths.extend(ROOT/'docs'/name for name in ['AGENTIC_AI_DEVELOPMENT_CASES.json','RAG_PART1_DEVELOPMENT.json',
                 'ENHANCEMENT_D_DEVELOPMENT.json','RAG_EVAL_CASES.json','DISEASE_SOURCES.json','HISTORICAL_SOURCE.json'])
    for item in read(ROOT/'docs/HISTORICAL_SOURCE.json')['files']:
        path=ROOT/item['file']
        if path.is_file():
            assert digest(path)==item['sha256']
            paths.append(path)
    assert digest(STUDY/'final_predictions.csv')==read(STUDY/'study.json')['predictions_sha256']
    assert digest(RAG/'index.faiss')==read(RAG/'baseline.json')['artifact_sha256']
    assert digest(BASE/'phase-b-work/banu-deb-v1.zip')=='549c7f3343422fa2b77b6fb2c5009a52215aa00626b2646435ba19f4826f8192'
    for row in rows:
        path=(ROOT/row['path']).resolve()
        assert path.is_relative_to(ROOT/'data') and digest(path)==row['sha256']
    crossings={}
    for key in ['sha256','pixel_hash','leaf_id','duplicate_component']:
        groups=defaultdict(set)
        for row in rows:
            if row.get(key) is not None:
                groups[row[key]].add(row['split'])
        crossings[key]=sum(len(v)>1 for v in groups.values())
    near=sum(a['split']!=b['split'] and (int(a['dhash'])^int(b['dhash'])).bit_count()<=4
             for a,b in combinations(rows,2))
    profile=read(STUDY/'profile.json')
    partitions={}
    for p in paths:
        if p.name in ('RAG_PART1_DEVELOPMENT.json','ENHANCEMENT_D_DEVELOPMENT.json','RAG_EVAL_CASES.json'):
            data=read(p)
            items=data.get('queries',data.get('cases',[])) if isinstance(data,dict) else data
            if p.name=='RAG_EVAL_CASES.json':
                items=[{'q':row[0]} for group in data.values() if isinstance(group,list) for row in group if isinstance(row,list)]
            partitions[p.name]={str(q.get('q',q.get('question',''))).casefold().strip() for q in items}-{''}
    return dict(files={p.relative_to(ROOT).as_posix():digest(p) for p in paths},images=len(rows),
        split_counts=Counter(r['split'] for r in rows),classes=Counter(r['split']+'/'+r['label'] for r in rows),
        bytes=sum(r['bytes'] for r in rows),missing_leaf_ids=sum(not r.get('leaf_id') for r in rows),
        cross_split=crossings,near_pairs=near,archive={k:v for k,v in profile.items() if k!='series'},
        missing_calendar_days=sum(s['missing_calendar_days'] for s in profile['series']),
        duplicates=sum(s['duplicate_dates_excess'] for s in profile['series']),
        question_counts={k:len(v) for k,v in partitions.items()},
        question_overlap={a+' vs '+b:len(partitions[a]&partitions[b]) for a,b in combinations(partitions,2)})


if __name__=='__main__':
    experiment('data',run)

