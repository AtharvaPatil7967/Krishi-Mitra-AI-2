"""Read-only timings. Restrict to the isolated K6 project or local CPU kernels."""
import json, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
K=ROOT/'.local/evaluations/phase-k6'


def cpu():
    sys.path[:0]=[str(ROOT/'backend'),str(ROOT/'scripts')]
    from app.core.loopback import install
    install()
    start=time.perf_counter()
    import torch
    torch.set_num_threads(2)
    from app.vision.service import prewarm
    from run_market_research import peak_rss
    imports=time.perf_counter()-start
    spans=[]
    for _ in range(12):
        t=time.perf_counter()
        prewarm()
        spans.append(round((time.perf_counter()-t)*1000,3))
    return dict(import_ms=imports*1000,prewarm_ms=spans,rss=peak_rss())


def database():
    from k6_runtime import k
    k.init()
    k.identity()
    assert k.data['default_gateway']
    # Fixed public series fixture. No farm identifiers or row values in evidence.
    query="""EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)
        SELECT observed_on,modal FROM price_observations
        WHERE market_id='4d3fd4b4380bc91a8de43d87dcbe8563'
        AND commodity_id='259e6ad9bd9d7556f63889577b42e8ae'
        AND variety_id='d570e8446077b8ccf35d0f73cf0bda2f'
        AND grade='FAQ' AND observed_on='2024-10-06';"""
    plans=[]
    for _ in range(8):
        plan=json.loads(k.sql(query))[0]
        assert plan['Plan']['Actual Rows']>=1
        plans.append(plan)
    return plans


if __name__=='__main__':
    mode=sys.argv[1]
    result={'cpu':cpu,'database':database}[mode]()
    with (K/('profile-'+mode+'.json')).open('x') as out:
        json.dump(result,out,indent=2)

