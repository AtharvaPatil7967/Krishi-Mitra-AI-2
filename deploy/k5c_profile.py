"""Standalone read-only timing probe, executed over stdin in the isolated API."""
import os,sys,time,asyncio,json,threading,statistics,hashlib
from pathlib import Path
from collections import defaultdict
clock=time.perf_counter
start=clock()
sys.path.insert(0,'/package/backend')
dsn=Path('/run/secrets/runtime').read_text().strip()
os.environ.update(KM_DATABASE_URL=dsn,KM_FARM_DATABASE_URL=dsn)
from app.core.loopback import install
install()
from app.services import rag_service as rag
from app.schemas.knowledge import EvidenceQuery
from app.manager import workflow as wf,routing,contracts
from app.environment.review import ENV_SERVICES
from sqlalchemy import event
from app.repositories.database import engine
from app.farm.auth import derive
from app.knowledge import embedding
out={'imports':round(1000*(clock()-start),2),'tools':sorted(ENV_SERVICES),'threads':os.getenv('OMP_NUM_THREADS')}
assert len(ENV_SERVICES)==11
times=defaultdict(list)
def timed(name,fn):
    def wrapper(*a,**kw):
        t=clock()
        try:return fn(*a,**kw)
        finally:times[name].append((clock()-t)*1000)
    return wrapper
def wrap(obj,key):
    setattr(obj,key,timed(key,getattr(obj,key)))
for key in ('rank','matches','encode','sql','verify_hits','lexical_scores','extract','chunks','search'):wrap(rag,key)
for key in ('read_bytes','resolve'):wrap(Path,key)
for key in ('build','checked'):wrap(wf,key)
wrap(wf.planning,'result')
wrap(routing,'bind')
real=rag.restore
class Index:
    def __init__(self,idx):self.search=timed('dense',idx.search)
def restore(*a,**kw):return Index(real(*a,**kw))
rag.restore=timed('restore',restore)
q=EvidenceQuery(q='potato irrigation')
def measure(fn,n=6):
    results=[]
    for i in range(n):
        times.clear()
        timed('total',fn)()
        results.append({key:[round(sum(vals),4),len(vals)] for key,vals in times.items()})
    return results
def lookup():
    r=rag.search(q)
    assert r['passages']
    out['citations']=hashlib.sha256(json.dumps(r['passages'],sort_keys=True,default=str).encode()).hexdigest()
out['rag']=measure(lookup)
assert not rag.search(EvidenceQuery(q='forecast today'))['passages']
original=rag.rank
rag.rank=lambda *a,**kw:original(*a,**kw,method='rrf')
out['experimental_rrf']=measure(lambda:rag.search(q),3)
rag.rank=original
out['asset_cache']=list(embedding.assets.cache_info())
body=contracts.ManualInputs(message='What tomato soil water and irrigation results were reported?',focus=['market','knowledge'],market=dict(crop='tomato',market='Pune (Pimpri)',second_market='Pune (Moshi)',variety='local',grade='FAQ',observed_on='2024-10-06'))
@event.listens_for(engine(),'before_cursor_execute')
def before(conn,cursor,stmt,args,context,many):context.tick=clock()
@event.listens_for(engine(),'after_cursor_execute')
def after(conn,cursor,stmt,args,context,many):times['db'].append((clock()-context.tick)*1000)
async def review():
    context=routing.bind(body)
    async for frame in wf.events(context,threading.Event()):pass
    assert frame.result.status=='complete' and len(frame.result.tools)==2
out['manager']=measure(lambda:asyncio.run(review()))
out['derive']=measure(lambda:derive('synthetic-latency-only',bytes(range(16))))
print(json.dumps(out))

