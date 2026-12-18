"""Derive a pinned CPU deployment candidate without replacing the prior lock."""
import json,shutil,hashlib
from pathlib import Path
from release_guard import ROOT,sha
B=ROOT/'.local/evaluations/phase-k5b'
C=B.with_name('phase-k5c')
prior=ROOT/'.local/build-inputs/k5b/wheelhouse'
dest=ROOT/'.local/build-inputs/k5c/wheelhouse'
patch='filelock-4.3.0-py3-none-any.whl'
pin='f933f39f7e01249a4a49b9abab30edc6d4b874624c3de5dd0b0d137aa8adb979'
base='sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3'
def prepare():
    if not __debug__:raise ValueError()
    assert sha(prior/'linux-cpu.lock')=='9717c6d25896f65339e9c630c9f958144105e9c6e40b378a0a063a1652bc0e37'
    assert sha(C/patch)==pin
    dest.mkdir(exist_ok=True,parents=True)
    files={sha(p):p for p in prior.glob('*.whl')}
    files[pin]=C/patch
    lines=[]
    for line in (prior/'linux-cpu.lock').read_text().splitlines():
        if not line.strip():continue
        name=line.split('==')[0]
        if name in ('pytest','pluggy','iniconfig'):continue
        if name=='filelock':line='filelock==4.3.0 --hash=sha256:'+pin
        f=files[line.split('sha256:')[1]]
        shutil.copyfile(f,dest/f.name)
        lines.append(line)
    assert len(lines)==len(list(dest.glob('*.whl')))==74
    (dest/'linux-cpu.lock').write_text('\n'.join(lines)+'\n',encoding='ascii',newline='\n')
    plan=json.loads((B/'plan.json').read_bytes())
    bases=json.loads((B/'bases.json').read_bytes())
    key='python:3.13-slim-bookworm'
    bases[key]=dict(id=base,digest='python@'+base,bytes=180811995,os='linux',arch='amd64')
    plan['images']['CPU_BASE']=key
    plan['python']=dict(line.split(' ')[0].split('==') for line in lines)
    plan['locks']['.local/build-inputs/k5c/wheelhouse/linux-cpu.lock']=sha(dest/'linux-cpu.lock')
    for name,obj in [('plan',plan),('bases',bases)]:
        (C/(name+'.json')).write_text(json.dumps(obj,indent=2))
    (C/'anonymous').mkdir(exist_ok=True)
    print('candidate',len(lines),sha(dest/'linux-cpu.lock'))
if __name__=='__main__':prepare()

