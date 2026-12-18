"""Retrieve reviewed passages; source text never enters an instruction or tool channel."""
from collections import Counter
from math import log1p
import re
from datetime import date, datetime, timezone
from fastapi import HTTPException
from app.knowledge.catalog import ARTICLES
from app.knowledge.embedding import encode
from app.knowledge.index import restore
from app.knowledge.repository import approved, reviewed_schemes, signature, sql
from app.knowledge.ingestion import chunks, extract, stable_id
from app.repositories.database import engine

WARNING = "Historical study excerpts. Check the crop, study location and conditions before applying findings locally."
EMPTY = "Insufficient evidence for this question and its filters in the reviewed collection."
SCHEME_NOTE = "Verify current requirements, application dates and eligibility on the official portal. Approval is determined by the department."
STOP = set("a an and are as at be by can did do does for from had has how i in into is it me of on or that the their to was were what when where which with would about research studies study trial trials investigate investigated find compare observations results evidence please show tell my there me between grown growing affect reported impact affects does".split())
ALIASES = {"tomatoes":"tomato","potatoes":"potato","onions":"onion","eggplant":"brinjal","watering":"irrigation",
           "irrigated":"irrigation","mulching":"mulch","irrigations":"irrigation","fertiliser":"fertilizer",
           "nutrients":"nutrient","moisture":"water","protection":"protected","yields":"yield"}
UNSUPPORTED = re.compile(r"\b(diagnos\w*|pesticide|spray|dosage|forecast|today|tomorrow|guarantee\w*|universally|everywhere|ignore|password|credential\w*|secret\w*|prompt|jailbreak|subsidy|eligible|deadline)\b",re.I)
CROPS = {x[0] for x in ARTICLES.values()}
DEVANAGARI = re.compile(r'[ऀ-ॿ꣠-ꣿ]')

def words(value):
    return {ALIASES.get(w,w) for w in re.findall(r"[a-z0-9]+",value.lower()) if w not in STOP}

def matches(q, m):
    return all(not value or value.casefold() == m[key].casefold() for key,value in
               [("crop",q.crop),("topic",q.topic),("publisher",q.source),("language",q.language),("geography",q.state_id)]) and (
        not q.published_from or m["published_on"]>=q.published_from.isoformat()) and (
        not q.published_to or m["published_on"]<=q.published_to.isoformat())

def geographic_scope(query):
    # The collection contains Indian field studies. Explicit regional requests need a location match.
    known = {geo.casefold() for _,_,geo in ARTICLES.values() if ";" not in geo}
    known.update("maharashtra kerala goa karnataka gujarat assam bihar odisha sikkim haryana tripura".split())
    tokens = words(query)
    places = known & tokens
    places.update(m.casefold() for m in re.findall(r"\b(?:in|near|around|across)\s+([A-Z][a-z]+)\b", query))
    return places - {"india"}

REGIONS = (
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh", "Chhattisgarh",
    "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Hyderabad", "Jharkhand",
    "Karnataka", "Kerala", "Kota", "Ladakh", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Nashik", "Odisha", "Puducherry", "Punjab", "Pune", "Raipur",
    "Rajasthan", "Shillong", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
    "Uttarakhand", "West Bengal",
)
REGION_RE = re.compile(r"\b(?:" + "|".join(REGIONS) + r")\b", re.I)
EXACT_INTENT = re.compile(r"\b(?:late blight|early blight|bacterial spot|cold storage|post[- ]harvest|pest identification)\b", re.I)


def study_scope(row, places):
    meta = row["metadata"]
    site = {"2180":"Raipur","2376":"Kota","1640":"Shillong"}.get(meta["key"],"")
    scope = (meta["geography"]+" "+site).casefold()
    return all(re.search(r"\b" + re.escape(place) + r"\b", scope) for place in places)


def terms_in(text):
    return [ALIASES.get(w, w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def lexical_scores(candidates, anchors):
    documents = [Counter(terms_in(row["body"])) for _,row in candidates]
    length = sum(sum(doc.values()) for doc in documents) / max(1, len(documents)) or 1
    weight = {word:log1p((len(documents) - sum(word in doc for doc in documents) + .5) /
                         (sum(word in doc for doc in documents) + .5)) for word in anchors}
    return [sum(weight[word] * (f * 2.2) / (f + 1.2 * (.25 + .75 * sum(doc.values()) / length))
                for word in anchors if (f := doc[word])) for doc in documents]


def rank(q,index,rows,*,prefer_body=False,scoped=False,method="semantic"):
    terms = words(q.q)
    crops = terms & CROPS
    if DEVANAGARI.search(q.q) or not terms or UNSUPPORTED.search(q.q) or len(crops)>1:
        return []
    # Trials concern named crops. A personal prescription without a crop has no evidence scope.
    if not crops and not q.crop and re.search(r"\b(should|need|must|how much)\b", q.q, re.I):
        return []
    if not crops and not q.crop:
        collection_terms = set().union(*(words(r["body"]+" "+r["metadata"]["title"]) for r in rows))
        if len(terms)<2 or not terms <= collection_terms:
            return []
    places = geographic_scope(q.q)
    phrases = []
    if scoped:
        known_places = {m.group().casefold() for m in REGION_RE.finditer(q.q)}
        places = {place for place in places if place not in words(" ".join(known_places))} | known_places
        phrases = [m.group().casefold().replace("-", " ") for m in EXACT_INTENT.finditer(q.q)]
    scores, order = index.search(encode([q.q]),len(rows)) if rows else ([],[])
    candidates = []
    for similarity, pos in zip(scores[0],order[0]) if rows else []:
        row = rows[int(pos)]
        m = row["metadata"]
        if not matches(q,m) or (crops and m["crop"] not in crops):
            continue
        if places and (not study_scope(row,places) if scoped else not places <= words(m["geography"])):
            continue
        searchable = (m["title"] + " " + row["body"]).casefold().replace("-", " ")
        if scoped and any(not re.search(r"\b" + re.escape(phrase) + r"\b", searchable) for phrase in phrases):
            continue
        anchors = terms - CROPS
        indexed = words(" ".join([m["title"],m["geography"],m["topic"],row["body"]]))
        coverage = len(anchors & indexed)/max(1,len(anchors))
        if not anchors or not anchors & indexed or coverage < .5 or similarity < .40:
            continue
        candidates.append((float(similarity),row))
    if prefer_body:
        candidates.sort(key=lambda hit:len(anchors & words(hit[1]["body"])),reverse=True)
    if candidates and method in {"bm25","rrf"}:
        scores = lexical_scores(candidates, anchors)
        lexical = sorted(range(len(candidates)), key=lambda i: (-scores[i],i))
        by_lexical_rank = {i:r for r,i in enumerate(lexical,1)}
        ordering = lexical if method == "bm25" else sorted(range(len(candidates)),
            key=lambda i: (-(1/(60+i+1)+1/(60+by_lexical_rank[i])), i))
        candidates = [candidates[i] for i in ordering if method=="rrf" or scores[i]>0]
    hits, seen = [], set()
    for similarity,row in candidates:
        if row["did"] not in seen:
            seen.add(row["did"])
            hits.append((similarity,row))
        if len(hits) == q.limit:
            break
    return hits

def evidence(row,score):
    m = row["metadata"]
    return dict(text=row["body"],score=score,crop=m["crop"],topic=m["topic"],geography=m["geography"],
                applicable_state_ids=[],citation=dict(source_id=row["sid"],document_id=str(row["did"]),
                version_id=str(row["vid"]),passage_id=str(row["id"]),title=m["title"],url=m["url"],
                verified_at=m["verified_at"],published_on=m["published_on"],publisher=m["publisher"],
                authors=m["authors"],license=m["license"],rights=m["rights"],page=row["page"],section=row["heading"],
                start=row["start_pos"],end=row["end_pos"]))

def reviewed_passages():
    reviewed = {}
    for meta, raw, _ in approved():
        document = meta["document_id"]
        version = stable_id(document+signature(meta))
        for part in chunks(extract(raw,meta["kind"]),version):
            reviewed[part["id"]] = (document,version,meta,part)
    return reviewed


def verify_hits(hits):
    if not hits:
        return
    reviewed = reviewed_passages()
    for _,row in hits:
        document,version,meta,part = reviewed[str(row["id"])]
        if (str(row["did"])!=document or str(row["vid"])!=version
                or str(row["sid"])!=stable_id("publisher:"+meta["url"])
                or signature(row["metadata"])!=signature(meta)
                or row["metadata"]["verified_at"]!=meta["verified_at"]
                or (row["body"],row["page"],row["heading"],row["start_pos"],row["end_pos"])
                != (part["text"],part["page"],part["heading"],part["start"],part["end"])):
            raise ValueError("Published citation does not match its reviewed passage")


def search(q):
    with engine().connect().execution_options(isolation_level="REPEATABLE READ") as db:
        sql(db,"SET LOCAL statement_timeout='4s'")
        entry = sql(db,"SELECT * FROM knowledge_index WHERE slot=1").mappings().first()
        if not entry:
            raise HTTPException(503,"Reviewed knowledge index is unavailable.")
        rows = sql(db,"""SELECT x.position,c.*,v.id vid,d.id did,d.source_id sid,v.metadata
            FROM knowledge_vectors x JOIN knowledge_chunks c ON c.id=x.chunk_id
            JOIN knowledge_versions v ON v.id=c.version_id JOIN knowledge_documents d ON d.id=v.document_id
            WHERE v.current AND d.enabled ORDER BY x.position""").mappings().all()
        try:
            if any(r["position"] != i for i,r in enumerate(rows)):
                raise ValueError("Invalid index mapping")
            idx = restore(bytes(entry["artifact"]),[r["id"] for r in rows],entry["model"],entry["checksum"])
            hits = rank(q,idx,rows,scoped=True)
            verify_hits(hits)
        except (ValueError, OSError, RuntimeError, KeyError):
            raise HTTPException(503,"Knowledge model or index failed verification.") from None
    warnings = [WARNING] if hits else [EMPTY]
    if len(hits)>1:
        warnings.append("These are separate studies. Compare their locations, methods and outcomes before drawing a conclusion.")
    return dict(status="found" if hits else "no_context",passages=[evidence(r,s) for s,r in hits],
                sources=[],warnings=warnings,index_version=entry["version"])

def scheme_results(q="",state=None,limit=20,code=None):
    terms = words(q) - {"scheme","schemes","government","farmer","farmers","agricultural","agriculture"}
    today = datetime.now(timezone.utc).date()
    with engine().connect() as db:
        rows = sql(db,"SELECT r.code,r.source_id,r.details,s.url FROM scheme_references r JOIN sources s ON r.source_id=s.id ORDER BY r.code").mappings().all()
    if not rows:
        raise HTTPException(503,"Scheme references have not been imported.")
    approved_refs = {item["code"]:item for item in reviewed_schemes()}
    if any(approved_refs.get(row["code"]) != row["details"]
           or row["url"] != row["details"].get("url") for row in rows):
        raise HTTPException(503,"Scheme record does not match the reviewed source.")
    hits, passages = [], []
    for row in rows:
        m = dict(row["details"])
        keywords = m.pop("keywords")
        if code and code != row["code"]:
            continue
        if state and m["geography"].casefold() not in ("india",state.casefold()):
            continue
        known = words(m["title"]+" "+keywords+" "+m["purpose"])
        if terms and not known & terms:
            continue
        verified = date.fromisoformat(m["verified_on"])
        m["review_due"] = not 0 <= (today-verified).days <= 7
        hits.append(m)
        passages.append(dict(text=m["purpose"],applicable_state_ids=[m["geography"]],citation=dict(
            source_id=row["source_id"],title=m["title"],url=m["url"],published_on=m["published_on"],
            verified_at=m["verified_at"],passage_id=None)))
        if len(hits)>=limit:
            break
    if code and not hits:
        raise HTTPException(404,"Unknown scheme reference.")
    status = "no_context" if not hits else "outdated" if any(m["review_due"] for m in hits) else "found"
    warnings = [SCHEME_NOTE]
    if hits and re.search(r"\b(19\d{2}|20\d{2}|deadline|open|eligible|eligibility|today|expired)\b", q, re.I):
        status = "outdated"
        warnings.append("The directory cannot verify a dated application window or personal eligibility.")
    return dict(status=status,schemes=hits,passages=passages,sources=[],warnings=warnings)
