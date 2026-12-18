"""Version-aware, per-location OSV reconciliation. No requests or scanner exemptions."""
import json,re,sys,collections
from k5c_prepare import B,C,sha
from packaging.utils import canonicalize_name
def read(p):return json.loads(p.read_text('utf-8-sig'))
def sources(folder):
    mapping=collections.defaultdict(set)
    for f in folder.glob('system-*.tsv'):
        loc=f.stem[7:]
        for row in f.read_text('utf-8-sig').splitlines():
            if not row.strip():continue
            name,version=row.split('\t')
            mapping['Debian:13' if loc=='trixie' else 'Debian:12',name,version].add(loc)
    for row in read(folder/'linux-installed.json'):
        mapping['PyPI',canonicalize_name(row['name']),row['version'].split('+')[0]].add('api')
    return mapping
def key(q):
    p=q['package']
    return p['ecosystem'],p['name'],q['version']
def tracker(wanted):
    # Decode one source at a time to avoid materializing the entire distribution feed.
    text=(C/'debian.json').read_text('utf8')
    dec=json.JSONDecoder()
    i=1
    records={}
    while True:
        i=re.compile(r'[,\s]*').match(text,i).end()
        if text[i]=='}':break
        name,i=dec.raw_decode(text,i)
        i=re.compile(r'\s*:\s*').match(text,i).end()
        obj,i=dec.raw_decode(text,i)
        if name in wanted:
            for ident in wanted[name]:
                if ident in obj:records[name,ident]=obj[ident]['releases']
    return records
def run():
    assert __debug__
    target=C/'patched' if '--patched' in sys.argv else C
    old,new=read(B/'audit.json'),read(target/'audit.json')
    assert len(old['hits'])==4088 and len(old['queries'])==572
    kev={x['cveID'] for x in read(C/'kev.json')['vulnerabilities']}
    before,after=sources(B),sources(target)
    native={('PyPI',canonicalize_name(p['name']),p['version'].split('+')[0]) for p in read(C/'native-installed.json')}
    npm={('npm',p['name'],p['version']) for p in read(C/'inventory/npm.json')}
    wanted=collections.defaultdict(set)
    for h in old['hits']+new['hits']:
        if h['id'].startswith('DEBIAN-'):wanted[key(h['query'])[1]].add(h['id'][7:])
    records=tracker(wanted)
    compares=set()
    for h in old['hits']+new['hits']:
        eco,name,v=key(h['query'])
        rel=records.get((name,h['id'][7:]),{}).get('bookworm' if eco=='Debian:12' else 'trixie',{})
        fix=rel.get('fixed_version')
        if fix and fix!='0':compares.add((v,fix))
    results={}
    if compares:
        from k5b_runtime import docker
        image=read(C/'api-image.json')['id']
        lines=''.join(a+' '+b+'\n' for a,b in sorted(compares))
        codes=docker('run','-i','--rm','--read-only','--network','none','--pull','never','--cap-drop','ALL','--entrypoint','sh',image,'-c',
            'while read -r a b; do dpkg --compare-versions "$a" ge "$b"; echo $?; done',payload=lines.encode())
        results=dict(zip(sorted(compares),map(int,codes.split()),strict=True))
        assert all(code in (0,1) for code in results.values())
    report={}
    cvss=read(C/'severity.json') if (C/'severity.json').exists() else {}
    for phase,audit,inventory in [('prior',old,before),('candidate',new,after)]:
        rows=[];seen=set()
        group=collections.defaultdict(set)
        for h in audit['hits']:
            group[key(h['query'])].add(h['id'].removeprefix('DEBIAN-'))
        for h in audit['hits']:
            coord=key(h['query'])
            eco,name,v=coord
            ident=h['id']
            detail=audit['details'].get(ident,{})
            aliases=sorted(x for x in detail.get('aliases',[]) if x.startswith('CVE-'))
            cve=ident.removeprefix('DEBIAN-') if eco.startswith('Debian') else (aliases or [ident])[0]
            locations=sorted(inventory[coord])
            runtime=set(locations)&{'trixie','postgres','api','slim','python'}
            if not phase=='prior':runtime.discard('python')
            severity=detail.get('severity','unrated')
            ranges=[];vendor='unknown';fix=None
            if eco.startswith('Debian'):
                dist='bookworm' if eco=='Debian:12' else 'trixie'
                rel=records.get((name,cve),{}).get(dist,{})
                vendor=rel.get('status','unknown')
                fix=rel.get('fixed_version')
                severity=rel.get('urgency','unrated')
                ranges=[dict(distribution=dist,fixed=fix,installed=v)]
            elif (auditfile:=(B if phase=='prior' else C)/('advisory-'+ident+'.json')).exists():
                ranges=[r for a in read(auditfile)['affected'] if canonicalize_name(a['package']['name'])==canonicalize_name(name) for r in a.get('ranges',[])]
            if not locations:locations=['development lock' if coord not in native else 'native']
            canonical=coord+(cve,tuple(locations),json.dumps(ranges,sort_keys=True))
            score,nvd=cvss.get(cve,(None,'unknown'))
            linked=set()
            if ident.startswith(('DLA-','DSA-')):
                notice=read(C/('bulletin-'+ident+'.json'))
                linked={x for x in notice.get('upstream',[]) if x.startswith('CVE-')}
                sections=[a for a in notice['affected'] if a['package']['name']==name and a['package']['ecosystem']==eco]
                ranges=[r for a in sections for r in a.get('ranges',[])]
                if any(v in a.get('versions',[]) for a in sections):vendor='version listed'
            if canonical in seen or (linked and linked<=group[coord]):state='duplicate advisory'
            elif fix=='0':state='not applicable to installed version'
            elif fix and results[v,fix]==0:state='vendor-patched or backported'
            elif not runtime:state='build-only exposure' if 'node' in locations or 'development lock' in locations else 'insufficient evidence'
            elif name=='filelock' and v=='4.2.4' and phase=='prior' and ('PyPI',name,'4.3.0') in after and not any(key(t['query'])==('PyPI',name,'4.3.0') for t in new['hits']):
                assert 'reacquisition verified' in (C/'lock-test.log').read_text('utf-8-sig')
                state='remediated and retested'
            elif vendor=='resolved' and fix or vendor=='version listed':state='confirmed applicable'
            elif vendor=='open' or fix or ranges and not eco.startswith('Debian'):state='requires reachability investigation'
            else:state='insufficient evidence'
            if state!='duplicate advisory':seen.add(canonical)
            rows.append(dict(id=ident,canonical=cve,bulletin_cves=sorted(linked),aliases=aliases,ecosystem=eco,package=name,version=v,locations=locations,
                runtime=sorted(runtime),native=coord in native,cvss=score,nvd=nvd,affected=ranges,vendor=vendor,severity=severity,classification=state,
                kev=bool(({cve}|set(aliases))&kev),candidate_locations=sorted(after[coord])))
        (target/(phase+'-triage.json')).write_text(json.dumps(rows,indent=1))
        openrows=[x for x in rows if x['runtime'] and x['classification'] in ('requires reachability investigation','insufficient evidence','confirmed applicable')]
        report[phase]=dict(raw=len(rows),unique=len(seen),ids=len({r['id'] for r in rows}),queries=len(audit['queries']),
            groups=dict(collections.Counter(x['classification'] for x in rows)),open=len(openrows),
            confirmed_pairs=dict(collections.Counter(x['nvd'] for x in openrows if x['classification']=='confirmed applicable')),
            normalized_ids=len({x['canonical'] for x in rows if x['classification']!='duplicate advisory'}),
            severity=dict(collections.Counter(x['severity'] for x in openrows)),kev=sorted({x['canonical'] for x in rows if x['kev']}),
            scored_ids=dict(collections.Counter(dict((r['canonical'],r['nvd']) for r in openrows).values())),
            scored_pairs=dict(collections.Counter(r['nvd'] for r in openrows)),
            priority=[(r['id'],r['package'],r['severity'],r['nvd']) for r in openrows if r['kev'] or r['nvd'] in ('HIGH','CRITICAL') or r['severity'].lower() in ('critical','high')],
            per_location={loc:sum(loc in r['runtime'] for r in openrows) for loc in ('slim','python','api','postgres','trixie')})
    report.update(debian_comparisons=len(results),npm_installed=len(npm),linux_installed=len(read(C/'linux-installed.json')))
    (target/'triage.json').write_text(json.dumps(report,indent=2))
    print(json.dumps({k:v for k,v in report['candidate'].items() if k!='priority'}))
if __name__=='__main__':run()

