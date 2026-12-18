"""Bounded public CVE enrichment for candidate and prior KEVs."""
from k5c_fetch import C,allowed,get
import json,time,re
allowed.add('services.nvd.nist.gov')
ids=sorted({row['canonical'] for phase in ('candidate','prior')
    for row in json.loads((C/(phase+'-triage.json')).read_bytes())
    if (phase=='candidate' or row['kev']) and re.fullmatch('CVE-[0-9]+-[0-9]+',row['canonical'])})
assert len(ids)<=400
output={}
for n in range(0,len(ids),100):
    if n:time.sleep(7)
    path='nvd-'+str(n)+'.json'
    url='https://services.nvd.nist.gov/rest/json/cves/2.0?cveIds='+','.join(ids[n:n+100])
    response=json.loads(get(path,url))
    for item in response['vulnerabilities']:
        data=item['cve']
        assert data['id'] in ids
        metrics=data.get('metrics',{})
        scores=[(v['cvssData']['baseScore'],v['cvssData']['baseSeverity']) for k in ('cvssMetricV40','cvssMetricV31','cvssMetricV30') for v in metrics.get(k,[])]
        if scores:output[data['id']]=max(scores)
(C/'severity.json').write_text(json.dumps(output,indent=2))
print('CVSS found',len(output),len(ids))

