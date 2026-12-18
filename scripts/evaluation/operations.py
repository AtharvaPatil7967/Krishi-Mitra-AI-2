from datetime import UTC, datetime
import re
from sqlalchemy import text

from .evidence import derived, source

def inventory(s):
    from app.repositories.database import engine
    from app.schemas.contracts import WeatherResponse
    from app.services.weather import freshness
    now=datetime.now(UTC)
    with engine().connect().execution_options(isolation_level='REPEATABLE READ') as db:
        db.execute(text('SET TRANSACTION READ ONLY'))
        def query(sql):
            return [list(row) for row in db.execute(text(sql))]
        counts=query("""SELECT count(*), count(distinct market_id), count(distinct commodity_id),
            count(distinct (commodity_id,market_id,variety_id,grade)),min(observed_on),max(observed_on)
            FROM price_observations""")[0]
        series=query("""SELECT c.name,l.name,v.name,p.grade,min(observed_on)::text,max(observed_on)::text,
            count(*),max(observed_on)-min(observed_on)+1-count(distinct observed_on)
            FROM price_observations p JOIN commodities c ON c.id=p.commodity_id JOIN locations l ON l.id=p.market_id
            LEFT JOIN varieties v ON v.id=p.variety_id GROUP BY c.name,l.name,v.name,p.grade ORDER BY 1,2,3,4""")
        lineage=query("""SELECT DISTINCT s.name,s.url,s.license,s.access_status,a.checksum,a.collected_at::text
            FROM price_observations p JOIN acquisitions a ON a.id=p.acquisition_id JOIN sources s ON s.id=a.source_id ORDER BY 1,5""")
        docs=query("""SELECT d.catalog_key,d.enabled,v.metadata->>'crop',v.metadata->>'topic',v.metadata->>'geography',
            v.metadata->>'language',v.metadata->>'license',v.metadata->>'verified_at',v.metadata->>'url'
            FROM knowledge_documents d LEFT JOIN knowledge_versions v ON v.document_id=d.id AND v.current ORDER BY 1""")
        passages=query('SELECT count(*) FROM knowledge_vectors')[0][0]
        payload=db.scalar(text("SELECT payload FROM weather_snapshots WHERE payload->>'data_kind'='forecast' ORDER BY collected_at DESC LIMIT 1"))
    key=derived(s,'postgres-inventory',[counts,series,lineage,docs,passages],now.date(),'Alembic 0002','Read-only archive snapshot','data coverage')
    for name,value in zip(('observations','markets','commodities','series'),counts):
        s.metric(name,value,'archive inventory',key)
    if counts[-1]:
        s.metric('observation age',(now.date()-counts[-1]).days,'archive inventory',key,context=f'{counts[-2]} through {counts[-1]}')
    s.metric('trading-day gaps',None,'archive inventory',key,status='unavailable',context='No verified trading calendar')
    s.table('Observed series',['Commodity','Market','Variety','Grade','First','Last','Rows','Absent calendar dates'],series,key)
    s.table('Acquisition lineage',['Source','URL','License','Access at verification','Acquisition SHA-256','Collection time'],lineage,key)
    s.table('Knowledge coverage',['Article','Enabled','Crop','Topic','Geography','Language','License','Verified','Source URL'],
            [[a,'Yes' if b else 'Withdrawn',*rest] for a,b,*rest in docs],key)
    s.metric('approved documents',sum(bool(r[1] and r[2]) for r in docs),'archive inventory',key)
    s.metric('indexed passages',passages,'archive inventory',key)
    path='data/processed/mandi/import-summary.json'
    report=source(s,path,'2026-11-18','Stage 3 importer','Final historical partitions','data coverage')
    s.table('Acquisition quality',['Partition','Raw slice','Accepted','Rejected','Duplicate','Conflicts'],
        [[r[k] for k in ('file','raw_count','accepted_count','rejected_count','duplicates','conflicting_rows')] for r in report],path)
    if payload:
        model=WeatherResponse.model_validate(payload)
        row=[str(model.sources[0].collected_at),freshness(model,now),len(model.points),
             ', '.join(model.points[0].model_dump().keys()),str(model.sources[0].source_url)]
        weather_key=derived(s,'postgres-weather-snapshot',row,now.date(),'Open-Meteo forecast','Most recent stored forecast','data coverage')
        s.table('Last stored weather forecast',['Retrieved UTC','Freshness at capture','Hourly points','Fields','Source'],[row],weather_key)
    else: s.notes+=' No persisted forecast available.'

def reliability(s):
    from fastapi.testclient import TestClient
    from app.main import create_app
    path='docs/RELIABILITY_TEST_REPORT.md'; scope='historical benchmark'
    report=source(s,path,'2026-11-19','Stage 11 local benchmark','Windows i5-12500H, single TestClient process','performance')
    rows=[]
    for line in report.splitlines():
        fields=[v.strip() for v in line.strip('|').split('|')]
        if len(fields)==5 and re.fullmatch(r'\d+\.\d+',fields[1]):
            name,*values=fields
            first,median,p95,errors=map(float,values)
            rows.append([name,first,median,p95,int(errors)])
            s.metric('median latency',median,scope,path,12,name)
            s.metric('p95 latency',p95,scope,path,12,name)
    if len(rows)!=5 or 'All 77 requests completed without timeout' not in report: raise ValueError('Benchmark record changed')
    s.table('Recorded laptop benchmark',['Operation','First ms','Warm median ms','Warm p95 ms','Errors'],rows,path)
    for name,num in [('requests',77),('errors',0),('timeouts',0)]: s.metric(name,num,scope,path,77)
    app=create_app()
    with TestClient(app) as client:
        response=client.get('/api/v1/health/database')
        for path_name in ('/health','/api/v1/evaluation/summary'): client.get(path_name)
    totals=dict(app.state.request_totals)
    key=derived(s,'runner-process-counters',totals,datetime.now(UTC).date(),'Stage 11 boundary','Three local diagnostic requests','service reliability')
    for field,name in [('requests','requests'),('errors','errors'),('rejected_capacity','capacity rejections')]:
        s.metric(name,totals[field],'runner process',key)
    s.metric('database available',int(response.is_success),'runner process',key,1)
    s.notes+=' The process sample includes the reserved evaluation route returning HTTP 501.'
    for name in ('provider errors','timeouts','deployment-wide requests'):
        s.metric(name,None,'runner process',key,status='unavailable')

def readiness(s):
    args=('2026-11-19','Stage 11 reviewer decision','Release gates','security/readiness')
    path='docs/SECURITY_FINDINGS.md'; tracker=source(s,path,*args)
    rows=[[col.strip() for col in line.strip('|').split('|')] for line in tracker.splitlines() if line.startswith('| S11-')]
    s.table('Security findings',['ID','Severity and area','Treatment','Verification','Remaining risk'],rows,path)
    path='docs/RELEASE_READINESS_CHECKLIST.md'; decision=source(s,path,*args)
    for phrase in ('**Conditionally ready**','**Blocked on the current configuration**','**Blocked**'):
        if phrase not in decision: raise ValueError('Readiness review required')
    s.table('Open acceptance gates',['Area','Evidence still required'],[
        ['Infrastructure','Private ingress and TLS, independently authenticated off-host restore'],
        ['Data quality','Verified current mandi feed and representative trading calendars'],
        ['AI model quality','External discrimination and unknown-crop rejection; larger retrieval set; actual hosted evaluation'],
        ['Agricultural validity','Field diagnosis, exposure-to-loss outcomes and prospective forecast validation'],
        ['Farmer experience','Field usability, Hindi/Marathi and low-bandwidth device evaluation']],path)
