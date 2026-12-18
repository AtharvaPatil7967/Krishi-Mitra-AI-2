"""Two signed public security repositories, isolated acquisition, offline patch layers."""
import sys,json,hashlib,re,shutil,time,subprocess,os
from k5c_prepare import C,ROOT,sha
from k5b_runtime import docker,read,save,ENV,CLI
D=C/'patched'
base=read(C/'bases.json')
specs={'slim':('bookworm','python:3.13-slim-bookworm','api','10001:10001',{'glibc','libzstd','pam','shadow','util-linux','zlib'}),
'postgres':('bookworm','postgres:16-bookworm','database','postgres',{'pam','shadow','zlib'}),
'trixie':('trixie','nginx:stable-trixie','web','101:101',{'glibc','libheif','libzstd','shadow'})}
def packages(name):
    rows=[line.split('\t') for line in (C/('binaries-'+name+'.tsv')).read_text('utf-8-sig').splitlines() if line.strip()]
    return sorted(x[2].split(':')[0] for x in rows if x[0] in specs[name][-1])
def fetch():
    for suite in ('bookworm','trixie'):
        out=D/('public-'+suite)
        out.mkdir(exist_ok=True,parents=True)
        names=sorted(set(p for k,s in specs.items() if s[0]==suite for p in packages(k)))
        assert all(re.fullmatch('[a-z0-9+.-]+',p) for p in names)
        im=base[specs['slim' if suite=='bookworm' else 'trixie'][1]]['digest']
        task="""set -eu
printf 'deb https://deb.debian.org/debian-security %s-security main\\n' "$1" > /tmp/security.list
shift
cfg='-o Dir::Etc::sourcelist=/tmp/security.list -o Dir::Etc::sourceparts=- -o Acquire::Retries=1 -o Acquire::https::Timeout=25 -o Acquire::Languages=none -o APT::Update::Error-Mode=any'
apt-get $cfg update
sha256sum /var/lib/apt/lists/*InRelease
cd /tmp
apt-get $cfg download "$@"
sha256sum *.deb
cp *.deb /out/
"""
        with (D/(suite+'.log')).open('wb') as log:
            r=subprocess.run([str(CLI),'run','--rm','--pull','never','--cpus','1','--memory','384m','--security-opt','no-new-privileges','--mount',f'type=bind,src={out},dst=/out','--entrypoint','sh',im,'-ec',task,'sh',suite,*names],env=ENV,stdout=log,stderr=log,timeout=210)
        assert not r.returncode,suite
        log=(D/(suite+'.log')).read_text()
        pins={p.name:sha(p) for p in out.glob('*.deb')}
        assert sorted(x.split('_')[0] for x in pins)==names and all(f'{v}  {k}' in log for k,v in pins.items())
        save(D/(suite+'.json'),pins)
        print(suite,len(pins),sum(p.stat().st_size for p in out.glob('*.deb')),flush=True)
def build(name):
    suite,ref,part,uid,_=specs[name]
    # Only small package delta layers. Re-use the unchanged parent by verified local ID.
    if shutil.disk_usage('C:/').free<12*1024**3:raise RuntimeError('Insufficient space for delta')
    parent=base[ref] if name=='postgres' else read(C/(part+'-image.json'))
    image=parent.get('tag',parent.get('digest'))
    assert docker('image','inspect','--format','{{.Id}}',image).decode().strip()==parent['id']
    pins=read(D/(suite+'.json'))
    folder=ROOT.parent/'Krishi_Mitra_Work'/'Builds'/('patch-'+name)
    folder.mkdir(exist_ok=True)
    lines=[]
    for pkg in packages(name):
        file,=[f for f in pins if f.startswith(pkg+'_')]
        src=D/('public-'+suite)/file
        assert sha(src)==pins[file]
        file=pkg+'.deb'
        shutil.copyfile(src,folder/file)
        lines.append(pins[src.name]+'  '+file)
    assert len(list(folder.iterdir()))==len(lines) or set(f.name for f in folder.iterdir())=={x.split('  ')[1] for x in lines}|{'SHA256SUMS'}
    (folder/'SHA256SUMS').write_text('\n'.join(lines)+'\n',newline='\n')
    tag='km-k5c-'+part+':patched'
    args=['build','--network','none','--pull=false','--progress','plain','--build-arg','PARENT='+image,'--build-arg','ACCOUNT='+uid,'-f',str(ROOT/'deploy/k5c_delta.Dockerfile'),'-t',tag,str(folder)]
    start=time.perf_counter()
    with (D/(name+'-build.log')).open('wb') as log:
        r=subprocess.run([str(CLI),*args],env={**ENV,'PATH':str(CLI.parent)+';'+ENV['PATH'],'DOCKER_BUILDKIT':'1'},stdout=log,stderr=log,timeout=200)
    assert r.returncode==0,name
    data=json.loads(docker('image','inspect',tag))[0]
    assert data['Config']['User']==uid
    save(D/(part+'-image.json'),dict(id=data['Id'],tag=tag,size=data['Size'],user=uid,seconds=time.perf_counter()-start,parent=parent['id']))
    print(name,data['Size'],flush=True)
    inv=docker('run','--rm','--pull','never','--network','none','--read-only','--cap-drop','ALL','--entrypoint','dpkg-query',tag,'-W','-f=${source:Package}\\t${source:Version}\\t${binary:Package}\\t${Version}\\n')
    (D/('binaries-'+name+'.tsv')).write_bytes(inv)
    (D/('system-'+name+'.tsv')).write_bytes(b'\n'.join(b'\t'.join(v.split(b'\t')[:2]) for v in inv.splitlines()))
if __name__=='__main__':
    if not __debug__:raise ValueError()
    if sys.argv[1]=='fetch':fetch()
    else:
        for n in sys.argv[1:]:build(n)

