"""Pinned source files and sanitized derived evidence."""
import hashlib
import json
from pathlib import Path
from .schema import Evidence

ROOT=Path(__file__).resolve().parents[2]
PINS=Path(__file__).with_name('pins.json')
def digest(raw):
    return hashlib.sha256(raw).hexdigest()
def content(section,identifier,raw,day,model,dataset,category):
    section.evidence[identifier]=Evidence(identifier=identifier,sha256=digest(raw),date=day,
        model=model,dataset=dataset,category=category)
    return identifier
# These two files are living operator decisions. Stage 12 uses the reviewed Stage 11 bytes.
def source_file(key):
    if key in ('docs/SECURITY_FINDINGS.md','docs/RELEASE_READINESS_CHECKLIST.md'):
        return ROOT/'docs/history/stage11'/Path(key).name
    return ROOT/key

def source(section,path,day,model,dataset,category):
    raw=source_file(path).read_bytes()
    expected=json.loads(PINS.read_bytes()).get(path)
    if digest(raw)!=expected:
        raise ValueError('Source identity or digest mismatch: '+path)
    content(section,path,raw,day,model,dataset,category)
    return json.loads(raw) if path.endswith('.json') else raw.decode('utf-8')
def derived(section,key,value,day,model,dataset,category):
    content(section,key,json.dumps(value,sort_keys=True,default=str).encode(),day,model,dataset,category)
    return key
