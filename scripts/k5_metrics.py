"""Aggregate structured events from the isolated packaged service, excluding browser fixtures."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
import re
from statistics import median

ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'.local/evaluations/phase-k5'


def latency(values):
    return {'n':len(values),'median_ms':median(values),
            'p95_ms':sorted(values)[ceil(.95*len(values))-1],'maximum_ms':max(values)}


def collect():
    raw=(LAB/'regression-repeat.log').read_text('utf-8-sig')
    pre=raw.split('Synthetic study account verified',1)[0]
    package=re.search(r'Verified native rehearsal: ([a-f0-9]{32}) ',pre)[1]
    root=ROOT/'.local/staging'/package
    if not all(word in pre for word in ('Verified restricted staging identity','Verified compatible prior K4',
            'Verified encrypted recovery startup','Verified local TLS','Verified manager live loopback')):
        raise ValueError('Missing smoke evidence')
    rows=re.findall(r'^([0-9-]{10} [0-9:]{8},\d{3}) INFO app.core.boundary: request id=[a-f0-9-]{36} status=(\d+) duration_ms=(\d+)\s*$',pre,re.M)
    stamps=[datetime.strptime(row[0],'%Y-%m-%d %H:%M:%S,%f') for row in rows]
    duration=(max(stamps)-min(stamps)).total_seconds()
    codes=Counter(int(row[1]) for row in rows)
    events=Counter(re.findall(r' INFO security.audit: event=(\w+) ',pre))
    auth_failed=len(re.findall(r' INFO security.audit: event=login id=[a-f0-9-]{36} status=401',pre))
    market=re.search(r'^benchmark market (\[.+?\]) median_ms',pre,re.M)[1]
    observed=re.findall(r'\(200, ([\d.]+)\)',market)
    if len(observed)!=5:
        raise ValueError('Market smoke not verified')
    load=lambda name:json.loads((root/(name+'.json')).read_bytes())
    archive=load('recovery')
    blob=root/(archive['backup_id']+'.kmbackup')
    if sha256(blob.read_bytes()).hexdigest()!=archive['archive_sha256']:
        raise ValueError('Changed recovery archive')
    planner=load('planner-http-benchmark')
    results=dict(release=package,status_counts=codes,seconds=duration,request_rate=round(len(rows)/duration,3),
        totals=latency([int(row[2]) for row in rows]),security_events=events,failed_logins=auth_failed,
        http_errors=sum(n for code,n in codes.items() if code>=400),server_errors=sum(n for code,n in codes.items() if code>=500),
        market=latency([float(x) for x in observed]),startup_seconds=[float(x) for x in re.findall(r'Startup to readiness \(seconds\) ([\d.]+)',pre)],
        planner=Counter(r['http_status'] for r in planner['requests']),resources=load('resources'),
        private_photo=load('environment-benchmark')['workloads']['private_photo'],
        auth=load('farm-benchmark')['login'],sessions=load('security'),tls=load('tls'),recovery=archive,
        workloads=load('readiness-load'),manager=load('manager-benchmark')['workloads'],
        api_peak_bytes=int(re.search(r'API peak working set \(bytes\) (\d+)',pre)[1]),
        postmaster_peak_bytes=int(re.search(r'PostgreSQL postmaster peak\(bytes\).*?: (\d+)',pre)[1]),
        container_runtime=None,external_monitoring=False)
    (LAB/'metrics.json').write_text(json.dumps(results,indent=2))
    print('Packaged smoke',len(rows),'requests',results['server_errors'],'server errors')
    return results


if __name__=='__main__':
    collect()

