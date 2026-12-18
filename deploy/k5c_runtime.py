"""Re-use the guarded K.5B runner with distinct projects and a read-only Linux volume."""
import json,sys,hashlib,shutil,re
import k5b_runtime as k
from k5c_prepare import C,B
k.prefix='km5c'
k.LAB=C
k.ENV.update(DOCKER_CONFIG=str(C/'anonymous'))
k.extra_compose=('-f',str(C/'linux.yaml'))
def seed():
    assert __debug__ and k.sha(k.SOURCE/'release.json')==k.PIN and not (C/'pin').exists()
    prior=k.verify_manifest(k.SOURCE)
    release=C/'package'
    if release.exists():raise RuntimeError('Preserve prior release')
    for name in prior['files']:
        if name.startswith('web/'):continue
        path=release/name
        path.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(k.SOURCE/name,path)
    shutil.copytree(k.ROOT/'frontend/dist',release/'web')
    files={p.relative_to(release).as_posix():k.sha(p) for p in release.rglob('*') if p.is_file()}
    assert all(files[name]==v for name,v in prior['files'].items() if not name.startswith('web/'))
    prior.update(files=files,source_state_sha256=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest())
    k.save(release/'release.json',prior)
    k.verify_manifest(release)
    pin=k.sha(release/'release.json')
    volume='km5c-assets-'+pin[:16]
    assert not k.docker('volume','ls','--filter','name=^'+volume+'$','-q').strip()
    assert k.docker('volume','create','--label','km.k5c='+pin,volume).decode().strip()==volume
    image=k.read(C/'api-image.json')['id']
    # Populate a new root-owned volume only, with no network, secrets or host write access.
    k.docker('run','--rm','--pull','never','--network','none','--read-only','--cap-drop','ALL','--security-opt','no-new-privileges',
        '--user','0:0','--mount',f'type=bind,src={release},dst=/input,readonly','--mount',f'type=volume,src={volume},dst=/package,volume-nocopy',
        '--entrypoint','sh',image,'-ec','test -z "$(ls -A /package)"; umask 022; cp -R /input/. /package/; chmod -R a-w,a+rX /package')
    (C/'linux.yaml').write_text(f"""services:
  api:
    build:
      dockerfile: deploy/k5c.Dockerfile
    volumes: !override
      - type: volume
        source: release
        target: /package
        read_only: true
        volume: {{nocopy: true}}
volumes:
  release:
    external: true
    name: {volume}
""")
    (C/'pin').write_text(pin)
    print('Portable candidate',pin)
def configure():
    k.SOURCE=C/'package'
    k.PIN=(C/'pin').read_text().strip()
    assert re.fullmatch('[a-f0-9]{64}',k.PIN)
    volume='km5c-assets-'+k.PIN[:16]
    assert k.info_volume(volume)==k.PIN
    original=k.topology
    def topology(config):
        original(config)
        mount=config['services']['api']['volumes'][0]
        assert mount['type']=='volume' and mount['source']=='release' and config['volumes']['release']['name']==volume
        assert config['services']['api']['build']['dockerfile']=='deploy/k5c.Dockerfile'
    k.topology=topology
k.info_volume=lambda name:json.loads(k.docker('volume','inspect',name))[0]['Labels']['km.k5c']
if __name__=='__main__' and sys.argv[1]=='seed':seed()
else:
    configure()
    if k.os.getenv('KM_K5C_PATCHED')=='1':
        k.LAB=C/'patched'
        k.prefix='km5cp'
        db=k.read(k.LAB/'database-image.json')
        assert k.docker('image','inspect','--format','{{.Id}}',db['tag']).decode().strip()==db['id']
    if __name__=='__main__':k.main()

