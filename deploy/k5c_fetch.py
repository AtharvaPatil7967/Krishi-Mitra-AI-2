"""Bounded public advisory and patch inputs. No environment proxies or project uploads."""
from k5b_inputs import api,allowed,ROOT
from datetime import datetime,timezone
import hashlib,json,sys
C=ROOT/'.local/evaluations/phase-k5c'
allowed.add('www.cisa.gov')
def get(name,url,pin=None):
    payload=api.get(url,timeout=160).raise_for_status().content
    digest=hashlib.sha256(payload).hexdigest()
    if pin and pin!=digest:raise ValueError('Digest mismatch')
    (C/name).write_bytes(payload)
    with (C/'downloads.jsonl').open('a') as out:
        print(json.dumps(dict(name=name,url=url,bytes=len(payload),sha256=digest,utc=datetime.now(timezone.utc).isoformat())),file=out)
    print(name,len(payload),digest,flush=True)
    return payload
if __name__=='__main__':
    if 'wheel' in sys.argv:
        obj=json.loads(get('filelock.json','https://pypi.org/pypi/filelock/4.3.0/json'))
        f,=[x for x in obj['urls'] if x['filename']=='filelock-4.3.0-py3-none-any.whl' and not x['yanked']]
        get(f['filename'],f['url'],f['digests']['sha256'])
    if 'kev' in sys.argv:get('kev.json','https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json')
    if 'debian' in sys.argv:get('debian.json','https://security-tracker.debian.org/tracker/data/json')

