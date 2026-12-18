"""Single-transaction publication. Readers use one repeatable-read snapshot."""
import json
from pathlib import Path
from uuid import uuid4
from sqlalchemy import text
from app.knowledge.catalog import ARTICLES, BASE, DATA, LICENSE
from app.knowledge.embedding import MODEL
from app.knowledge.index import build, fingerprint
from app.knowledge.ingestion import chunks, digest, extract, stable_id
from app.repositories.database import engine

HERE = Path(__file__).parent
def sql(db, stmt, **params):
    return db.execute(text(stmt), params)

def source(db, url, name, license, verified):
    sid = stable_id("publisher:" + url)
    return sql(db, """INSERT INTO sources(id,url,name,license,access_status,verified_at,freshness_policy)
        VALUES(:id,:url,:name,:license,'verified',:verified,'{"mode":"reviewed_snapshot"}')
        ON CONFLICT(url) DO UPDATE SET verified_at=excluded.verified_at,license=excluded.license
        RETURNING id""", id=sid, url=url, name=name, license=license, verified=verified).scalar_one()

def signature(meta):
    return digest(json.dumps({k:v for k,v in meta.items() if k not in ("verified_at","response_sha256")},
                             sort_keys=True, ensure_ascii=False).encode())

def approved():
    manifest = json.loads((DATA/"review.json").read_bytes())
    pins = json.loads((HERE/"approved.json").read_bytes())
    for key in ARTICLES:
        path = (DATA / manifest[key]).resolve()
        if not path.is_relative_to((DATA/key).resolve()):
            raise ValueError("Invalid manifest path")
        m = json.loads(path.read_bytes())
        raw = path.with_name("abstract.html").read_bytes()
        if (m["key"] != key or m["url"] != BASE+key or m["license"] != LICENSE
            or digest(raw) != m["checksum"] or signature(m) != pins[key]):
            raise ValueError("Source or rights changed; editorial review required for "+key)
        yield m, raw, str(path.relative_to(DATA))

def import_document(db, meta, raw, path):
    m = meta
    if sql(db,'SELECT enabled FROM knowledge_documents WHERE id=:id',id=m['document_id']).scalar() is False:
        return
    sid = source(db,m["url"],m["publisher"],m["license"],m["verified_at"])
    checksum = signature(m)
    aid = sql(db, """INSERT INTO acquisitions(id,source_id,collected_at,checksum,schema_version,manifest_uri,request_metadata)
        VALUES(:id,:sid,:at,:hash,'abstract-v1',:path,'{}')
        ON CONFLICT(source_id,checksum) DO UPDATE SET checksum=excluded.checksum RETURNING id""",
        id=stable_id(str(sid)+checksum),sid=sid,at=m["verified_at"],hash=checksum,path="data/knowledge/"+path).scalar_one()
    did = m["document_id"]
    sql(db,"""INSERT INTO knowledge_documents(id,source_id,catalog_key) VALUES(:id,:sid,:key)
        ON CONFLICT(id) DO NOTHING""",id=did,sid=sid,key=m["key"])
    version = stable_id(did+checksum)
    sql(db,"UPDATE knowledge_versions SET current=false WHERE document_id=:did AND current",did=did)
    sql(db,"""INSERT INTO knowledge_versions(id,document_id,acquisition_id,metadata,current)
        VALUES(:id,:did,:aid,CAST(:meta AS jsonb),true) ON CONFLICT(id) DO UPDATE SET current=true,metadata=excluded.metadata""",
        id=version,did=did,aid=aid,meta=json.dumps(m))
    sql(db,"DELETE FROM knowledge_chunks WHERE version_id=:id",id=version)
    for part in chunks(extract(raw,m["kind"]),version):
        sql(db,"""INSERT INTO knowledge_chunks(id,version_id,heading,page,start_pos,end_pos,body)
            VALUES(:id,:version,:heading,:page,:start,:end,:text)""",version=version,**part)

def reviewed_schemes():
    return json.loads((HERE/"schemes.json").read_bytes())

def import_schemes(db):
    for row in reviewed_schemes():
        sid = source(db,row["url"],row["department"],"Curated factual reference only",row["verified_at"])
        sql(db,"""INSERT INTO scheme_references VALUES(:code,:sid,CAST(:doc AS jsonb))
            ON CONFLICT(code) DO UPDATE SET details=excluded.details,source_id=excluded.source_id""",
            code=row["code"],sid=sid,doc=json.dumps(row))

ACTIVE = """FROM knowledge_chunks c JOIN knowledge_versions v ON v.id=c.version_id
    JOIN knowledge_documents d ON d.id=v.document_id WHERE d.enabled AND v.current"""

def publish(operation, key=None):
    if operation not in {"import","rebuild","disable","enable","delete"}:
        raise ValueError("Unknown operation")
    run = uuid4()
    with engine().begin() as db:
        sql(db,"INSERT INTO knowledge_runs(id,operation,status) VALUES(:id,:op,'running')",id=run,op=operation)
    try:
        with engine().begin() as db:
            sql(db,"SELECT pg_advisory_xact_lock(8741308)")
            sql(db,"DELETE FROM knowledge_vectors")
            if operation == "import":
                for doc in approved():
                    import_document(db,*doc)
                import_schemes(db)
            elif operation != "rebuild":
                if key not in ARTICLES:
                    raise ValueError("Unknown catalog key")
                if operation == "delete":
                    # Keep a disabled tombstone so a later full import cannot silently republish it.
                    sql(db,"DELETE FROM knowledge_versions WHERE document_id=(SELECT id FROM knowledge_documents WHERE catalog_key=:key)",key=key)
                result = sql(db,"UPDATE knowledge_documents SET enabled=:enabled WHERE catalog_key=:key",
                             enabled=operation=="enable",key=key)
                if result.rowcount != 1:
                    raise ValueError("Document has not been imported")
                if operation == "enable":
                    # Recheck the current review pin on reactivation, including deleted versions.
                    doc = next(d for d in approved() if d[0]["key"] == key)
                    import_document(db,*doc)
            rows = sql(db,"SELECT c.id,c.body,v.metadata->>'title' AS title "+ACTIVE+" ORDER BY c.id").mappings().all()
            blob = build(rows)
            ids = [r["id"] for r in rows]
            version = fingerprint(blob,ids)
            sql(db,"""INSERT INTO knowledge_index(slot,version,model,checksum,artifact) VALUES(1,:v,:m,:v,:b)
                ON CONFLICT(slot) DO UPDATE SET version=excluded.version, model=excluded.model,
                checksum=excluded.checksum,artifact=excluded.artifact,published_at=now()""",v=version,m=MODEL,b=blob)
            if ids:
                db.execute(text("INSERT INTO knowledge_vectors VALUES(:i,:id)"),[dict(i=i,id=id_) for i,id_ in enumerate(ids)])
            sql(db,"UPDATE knowledge_runs SET finished_at=now(),status='success',detail=:v WHERE id=:id",v=version,id=run)
        return dict(version=version,chunks=len(ids),index_bytes=len(blob))
    except Exception as exc:
        with engine().begin() as db:
            sql(db,"UPDATE knowledge_runs SET finished_at=now(),status='failed',detail=:err WHERE id=:id",
                err=type(exc).__name__,id=run)
        raise
