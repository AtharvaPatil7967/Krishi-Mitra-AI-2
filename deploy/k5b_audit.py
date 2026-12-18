"""OSV version lookups for public distributions only."""
from datetime import datetime, timezone
import json,re
from k5b_inputs import api,plan,LAB
from packaging.version import Version
from packaging.utils import canonicalize_name

def run():
    pairs={('PyPI',canonicalize_name(k),v.split('+')[0]) for k,v in plan['python'].items()}
    pairs.update(('npm',k.split('node_modules/')[-1],v['version']) for k,v in plan['npm'].items())
    for k in ('xgboost','soupsieve'):
        pairs.add(('PyPI',k,{'xgboost':'3.2.0','soupsieve':'2.10'}[k]))
    if (LAB/'linux-installed.json').exists():
        pairs.update(('PyPI',canonicalize_name(v['name']),v['version'].split('+')[0]) for v in json.loads((LAB/'linux-installed.json').read_bytes()))
    inventory={}
    for f in LAB.glob('system-*.tsv'):
        for line in f.read_text('utf-8-sig').splitlines():
            if not line.strip():continue
            name,ver=line.split('\t')
            if re.fullmatch('[A-Za-z0-9.+-]+',name):
                inventory.setdefault((name,ver),[]).append(f.stem[7:])
                pairs.add(('Debian:13' if f.stem=='system-trixie' else 'Debian:12',name,ver))
    queries=[dict(package=dict(ecosystem=e,name=k),version=v) for e,k,v in sorted(pairs)]
    hits=[]
    for i in range(0,len(queries),50):
        batch=queries[i:i+50]
        response=api.post('https://api.osv.dev/v1/querybatch',json={'queries':batch}).raise_for_status().json()['results']
        assert len(batch)==len(response)
        for q,row in zip(batch,response):
            for page in range(10):
                for v in row.get('vulns',[]):
                    hits.append(dict(query=q,id=v['id']))
                if not row.get('next_page_token'):break
                nxt=dict(q,page_token=row['next_page_token'])
                row=api.post('https://api.osv.dev/v1/querybatch',json={'queries':[nxt]}).raise_for_status().json()['results'][0]
            else:raise RuntimeError('Advisory limit reached')
    details={}
    (LAB/'osv-index.json').write_text(json.dumps(dict(queries=queries,hits=hits),indent=2))
    for id in sorted({v['id'] for v in hits}):
        if not re.fullmatch('[a-zA-Z0-9-]+',id):raise ValueError()
        if not id.startswith('GHSA-') and len(details)>35:continue
        path=LAB/('advisory-'+id+'.json')
        if not path.exists():
            path.write_bytes(api.get('https://api.osv.dev/v1/vulns/'+id).raise_for_status().content)
        entry=json.loads(path.read_bytes())
        details[id]=dict(summary=entry.get('summary',''),severity=entry.get('database_specific',{}).get('severity','unrated'),
                         vectors=entry.get('severity',[]),aliases=entry.get('aliases',[]),modified=entry['modified'],
                         fixes=sorted({ev['fixed'] for aff in entry.get('affected',[]) for rng in aff.get('ranges',[]) for ev in rng.get('events',[]) if 'fixed' in ev}))
    (LAB/'audit.json').write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),queries=queries,hits=hits,details=details),indent=2))
    print('OSV',len(queries),len(hits),len(details))
if __name__=='__main__':run()

