"""Fetch only named public artifacts. No project data or credentials in network requests."""
import hashlib, json, os, re, sys, time, shutil
from pathlib import Path
from urllib.parse import urlsplit,unquote
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
import httpx,truststore,ssl
from packaging.tags import cpython_tags,compatible_tags
from packaging.utils import parse_wheel_filename,canonicalize_name

ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'.local/evaluations/phase-k5b'
DIR=ROOT/'.local/build-inputs/k5b/wheelhouse'
plan=json.loads((LAB/'plan.json').read_bytes())
platforms=[f'manylinux_2_{n}_x86_64' for n in range(36,16,-1)]+['manylinux2014_x86_64','manylinux2010_x86_64','manylinux1_x86_64','linux_x86_64']
tags=list(cpython_tags((3,13),platforms=platforms))+list(compatible_tags((3,13),'cp313',platforms=platforms))
allowed={'download.pytorch.org','download-r2.pytorch.org','files.pythonhosted.org','pypi.org','api.osv.dev','security-tracker.debian.org'}
def validate(req):
    if req.url.scheme!='https' or req.url.host not in allowed or req.url.username or req.url.password:
        raise ValueError('Invalid host')
api=httpx.Client(trust_env=False,timeout=55,follow_redirects=True,event_hooks={'request':[validate]},
                 verify=truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT))
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a' and 'href' in dict(attrs):
            self.links.append(dict(attrs))

def metadata(item):
    name,ver=item
    files=[]
    if name in ('torch','torchvision'):
        page=Links()
        page.feed(api.get('https://download.pytorch.org/whl/cpu/'+name+'/').raise_for_status().text)
        for link in page.links:
            url=link['href']
            parsed=urlsplit(url)
            if parsed.hostname in allowed and '/whl/cpu/' in parsed.path:
                files.append((unquote(parsed.path.split('/')[-1]),url.split('#')[0],parsed.fragment.removeprefix('sha256='),None))
    else:
        res=api.get('https://pypi.org/pypi/'+name+'/'+ver+'/json').raise_for_status().json()
        for f in res['urls']:
            if not f['yanked']:
                files.append((f['filename'],f['url'],f['digests']['sha256'],f['size']))
    choices=[]
    for file,url,sha,size in files:
        if not file.endswith('.whl') or not re.fullmatch('[a-f0-9]{64}',sha):continue
        try: n,v,_,supported=parse_wheel_filename(file)
        except ValueError:continue
        if n!=canonicalize_name(name) or str(v)!=ver or not supported.intersection(tags):continue
        choices.append((min(tags.index(t) for t in supported if t in tags),dict(name=name,version=ver,url=url,filename=file,sha256=sha,bytes=size)))
    if not choices:raise ValueError('No compatible hashed wheel')
    return min(choices,key=lambda v:v[0])[1]

def wheels():
    from l0_storage import require
    require(d=1)
    DIR.mkdir(parents=True,exist_ok=True)
    path=LAB/'resolved.json'
    index=json.loads(path.read_bytes()) if path.exists() else {}
    with ThreadPoolExecutor(4) as pool:
        jobs={k:pool.submit(metadata,(k,v)) for k,v in plan['python'].items() if k not in index}
        for name,job in jobs.items():
            try:index[name]=job.result()
            except Exception as exc:print('Unresolved',name,type(exc).__name__,flush=True)
    path.write_text(json.dumps(index,indent=2))
    print('Resolved',len(index),'expected',len(plan['python']),flush=True)
    require(d=sum(v['bytes'] for v in index.values())/2**30+1)
    for name,v in index.items():
        dest=DIR/v['filename']
        if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()==v['sha256']:continue
        require(d=max(v['bytes']/2**30, 0.625))
        tmp=LAB/(name+'.part')
        for attempt in range(3):
            try:
                hasher=hashlib.sha256()
                with api.stream('GET',v['url']) as res,tmp.open('wb') as f:
                    res.raise_for_status()
                    for chunk in res.iter_bytes(1024**2):
                        f.write(chunk)
                        hasher.update(chunk)
                        if f.tell()>640*1024**2:raise ValueError('Wheel size exceeded')
                if hasher.hexdigest()!=v['sha256']:raise ValueError('Hash mismatch')
                tmp.replace(dest)
                print(name,dest.stat().st_size,flush=True)
                break
            except Exception as exc:
                print(name,type(exc).__name__,flush=True)
                time.sleep(2)
        else:raise RuntimeError('Download failed '+name)
    if set(index)!=set(plan['python']):raise ValueError('Incomplete set')
    (DIR/'linux-cpu.lock').write_text(''.join(f"{k}=={v['version']} --hash=sha256:{v['sha256']}\n" for k,v in sorted(index.items())))
if __name__=='__main__':wheels()

