"""Associate the local patch layers with the verified Linux serving volume."""
from k5c_prepare import C,ROOT,sha
from k5b_runtime import docker,read,save
from pathlib import Path
import shutil,json
D=C/'patched'
def prepare():
    assert __debug__
    plan=read(C/'plan.json')
    bases=read(C/'bases.json')
    for part in ['api','web','database']:
        obj=read(D/(part+'-image.json'))
        assert docker('image','inspect','--format','{{.Id}}',obj['tag']).decode().strip()==obj['id']
    bases[plan['images']['POSTGRES_IMAGE']]=dict(digest=obj['tag'],id=obj['id'],parent=obj['parent'])
    save(D/'bases.json',bases)
    save(D/'plan.json',plan)
    for name in ['inventory/npm.json','system-node.tsv','binaries-node.tsv','native.log']:
        (D/name).parent.mkdir(exist_ok=True)
        shutil.copyfile(C/name,D/name)
    api=read(D/'api-image.json')['id']
    def offline(*args):
        return docker('run','--rm','--pull','never','--network','none','--cap-drop','ALL','--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=32m','--entrypoint','python',api,*args)
    (D/'linux-installed.json').write_bytes(offline('-m','pip','list','--disable-pip-version-check','--format','json'))
    assert read(D/'linux-installed.json')==read(C/'linux-installed.json')
    assert b'No broken requirements' in offline('-m','pip','check')
    offline('-c',"""import filelock,torch,torchvision,catboost,faiss,xgboost
assert torch.version.cuda is None and filelock.__version__=='4.3.0'
a,b=[filelock.FileLock('/tmp/lk') for _ in range(2)]
with a:
    try:b.acquire(timeout=0)
    except filelock.Timeout:pass
    else:raise RuntimeError()
with b:assert b.is_locked
""")
    print('Dependency and lock checks passed')
if __name__=='__main__':prepare()

