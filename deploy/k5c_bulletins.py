"""Resolve public Debian umbrella bulletins to their underlying identifiers."""
import json,re
from k5c_fetch import C,get
ids=set()
for phase in ('prior','candidate'):
    for row in json.loads((C/(phase+'-triage.json')).read_bytes()):
        if re.fullmatch('D[LS]A-[0-9]+-[0-9]+',row['id']):ids.add(row['id'])
assert 0<len(ids)<80
for ident in sorted(ids):
    p='bulletin-'+ident+'.json'
    obj=json.loads(get(p,'https://api.osv.dev/v1/vulns/'+ident))
    assert obj['id']==ident
print(len(ids))

