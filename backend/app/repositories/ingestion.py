import hashlib,json
from datetime import datetime,timezone,date
from uuid import uuid4,uuid5,NAMESPACE_URL
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import insert
from app.repositories.database import engine
from app.repositories import tables as t
from app.services.preprocessing import canonical
ROOT=__import__('pathlib').Path(__file__).resolve().parents[3]

def upsert(c,table,values,key='id'):
    c.execute(insert(table).values(**values).on_conflict_do_nothing())
    return values.get(key)

def save_acquisition(name,url,license,payload,params,kind,coverage,records=None,report=None):
    now=datetime.now(timezone.utc);raw=json.dumps(payload,sort_keys=True).encode();digest=hashlib.sha256(raw).hexdigest()
    folder=ROOT/'data/raw'/kind;folder.mkdir(parents=True,exist_ok=True)
    path=folder/(digest+'.json');path.write_bytes(raw)
    sid=uuid5(NAMESPACE_URL,url);aid=uuid5(sid,digest)
    safe_params={k:v for k,v in params.items() if 'key' not in k.lower()}
    manifest={'source_url':url,'request_parameters':safe_params,'resource_id':url.rsplit('/',1)[-1],'fetched_at':now.isoformat(),'coverage':coverage,'record_count':len(records) if records is not None else len(payload.get('hourly',{}).get('time',[])),'response_status':200,'sha256':digest}
    mpath=folder/(digest+'.manifest.json')
    if not mpath.exists():mpath.write_text(json.dumps(manifest,indent=2))
    with engine().begin() as c:
        upsert(c,t.sources,dict(id=sid,name=name,url=url,license=license,access_status='verified',verified_at=now,freshness_policy={'mode':'unknown' if kind=='mandi' else 'fetch_cache_900_seconds'}))
        upsert(c,t.acquisitions,dict(id=aid,source_id=sid,collected_at=now,coverage_start=date.fromisoformat(coverage[0]) if coverage[0] else None,coverage_end=date.fromisoformat(coverage[1]) if coverage[1] else None,checksum=digest,schema_version='stage3-v1',manifest_uri=str(mpath.relative_to(ROOT)),request_metadata=safe_params))
        if records is not None:
            # Lock imports to avoid concurrent revision allocation; reuse all canonical rows.
            c.execute(sa.text("SELECT pg_advisory_xact_lock(830031)"))
            entities={t.locations:{},t.commodities:{},t.varieties:{}}
            for record in records:
                row=record['raw'];state=canonical(row['state']);district=canonical(row['state'],row['district'])
                for id,name,kind,parent in [(state,row['state'],'state',None),(district,row['district'],'district',state),(record['market_id'],row['market'],'market',district)]:entities[t.locations][id]=dict(id=id,name=name,kind=kind,parent_id=parent)
                entities[t.commodities][record['commodity_id']]=dict(id=record['commodity_id'],name=row['commodity'].strip().casefold())
                if record['variety_id']:entities[t.varieties][record['variety_id']]=dict(id=record['variety_id'],commodity_id=record['commodity_id'],name=row['variety'].strip().casefold())
            # Parents must exist before child location batches.
            locs=list(entities[t.locations].values())
            for kind in ['state','district','market']:
                values=[r for r in locs if r['kind']==kind]
                if values:c.execute(insert(t.locations).on_conflict_do_nothing(),values)
            for table in [t.commodities,t.varieties]:
                if entities[table]:c.execute(insert(table).on_conflict_do_nothing(),list(entities[table].values()))
            existing=c.execute(sa.select(t.prices.c.record_hash,t.prices.c.id,t.prices.c.source_record_key,t.prices.c.revision)).all()
            known={r.record_hash:r.id for r in existing};revisions={}
            for r in existing:revisions[r.source_record_key]=max(revisions.get(r.source_record_key,0),r.revision)
            new=[];lineage=[]
            for record in records:
                r=dict(record);r.pop('raw');digest=r['record_hash']
                if digest not in known:
                    oid=uuid5(sid,digest);known[digest]=oid
                    key=r['source_record_key'];revisions[key]=revisions.get(key,0)+1
                    r['observed_on']=date.fromisoformat(r['observed_on'])
                    new.append(dict(id=oid,acquisition_id=aid,revision=revisions[key],**r))
                lineage.append(dict(acquisition_id=aid,observation_id=known[digest]))
            for values,table in [(new,t.prices),(lineage,t.links)]:
                for start in range(0,len(values),1000):c.execute(insert(table).on_conflict_do_nothing(),values[start:start+1000])
        if report is not None:upsert(c,t.quality,dict(id=uuid5(aid,'quality'),acquisition_id=aid,report=report))
    return sid,aid,now
