"""Derive a portable read-only release without changing approved material."""
import json,hashlib,re,shutil
from release_guard import ROOT,sha,verify_manifest
lab=ROOT/'.local/evaluations/phase-k5b'
before=ROOT/'.local/staging/145b4a5a3e5d4c2591ba7d9553745a7a/package'
after=lab/'package'
def derive():
    assert sha(before/'release.json')=='d2823dd678927a232b3f49a39502544bd306ab61b3f13188e54390488a8849c9'
    release=verify_manifest(before)
    key='data/knowledge/review.json'
    review=json.loads((before/key).read_bytes())
    for k,v in review.items():
        path=v.replace('\\','/')
        assert re.fullmatch('[0-9]+/[a-f0-9]{64}/metadata.json',path) and path.split('/')[0]==k
        assert 'data/knowledge/'+path in release['files']
        review[k]=path
    replacement=json.dumps(review,sort_keys=True,indent=2).encode()
    if not after.exists():
        for name in release['files']:
            target=after/name
            target.parent.mkdir(exist_ok=True,parents=True)
            if name==key:target.write_bytes(replacement)
            else:shutil.copyfile(before/name,target)
    release['files'][key]=hashlib.sha256(replacement).hexdigest()
    release['source_state_sha256']=hashlib.sha256(json.dumps(release['files'],sort_keys=True).encode()).hexdigest()
    expected=json.dumps(release,indent=2).encode()
    if not (after/'release.json').exists():(after/'release.json').write_bytes(expected)
    assert (after/'release.json').read_bytes()==expected and verify_manifest(after)==release
    return sha(after/'release.json')
if __name__=='__main__':print(derive())

