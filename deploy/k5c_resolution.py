"""Trace a reviewed version finding through patch, runtime, and advisory evidence."""
from k5c_prepare import C,sha
from k5b_runtime import read,save
from k5c_debian import D,packages
from collections import Counter
def binary_inventory(folder,image):
    rows=(folder/('binaries-'+image+'.tsv')).read_text('utf-8-sig').splitlines()
    return {r[2]:dict(source=r[0],version=r[1],binary_version=r[3]) for x in rows if (r:=x.split('\t')) and len(r)==4}
def resolve():
    pre=read(C/'candidate-triage.json')
    post=read(D/'candidate-triage.json')
    assert __debug__ and len(pre)==518
    patches={}
    for location in ['slim','trixie','postgres']:
        old=binary_inventory(C,location)
        new=binary_inventory(D,location)
        assert old.keys()==new.keys()
        changed={name:dict(before=old[name],after=new[name]) for name in old if new[name]!=old[name]}
        assert sorted(k.split(':')[0] for k in changed)==packages(location)
        patches[location]=changed
    fixes=[]
    for r in pre:
        if r['classification']!='confirmed applicable' or not r['runtime']:continue
        exposure={}
        for name in r['runtime']:
            changes=[p['after']['version'] for p in patches[name].values() if p['before']['source']==r['package'] and p['before']['version']==r['version']]
            assert changes and len(set(changes))==1
            assert not any(s['id']==r['id'] and s['package']==r['package'] and name in s['runtime'] for s in post)
            exposure[name]=changes[0]
        fixes.append(dict(id=r['id'],package=r['package'],before=r['version'],after=exposure,severity=r['nvd']))
    scores=Counter(x['severity'] for x in fixes)
    assert len(fixes)==26 and scores['HIGH']==9
    assert not any(x['kev'] and x['runtime'] for x in post)
    assert not any(x['package']=='filelock' for x in post)
    out=dict(fixed=fixes,by_severity=dict(scores),changed=patches,scan=sha(D/'audit.json'),inventory=sha(D/'candidate-triage.json'))
    save(D/'resolution.json',out)
    priority=[x for x in post if x['runtime'] and x['nvd'] in ('CRITICAL','HIGH') and x['classification']!='duplicate advisory']
    save(D/'priority.json',priority)
    print('Updated',sum(map(len,patches.values())),'binaries. Fixed version matches',dict(scores),'Remaining priority rows',len(priority))
if __name__=='__main__':resolve()

