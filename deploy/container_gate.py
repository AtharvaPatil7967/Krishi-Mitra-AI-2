"""Local-only container preflight. No registry, downloader, builder or deployment."""
import json
from pathlib import Path
import re
import subprocess
from hashlib import sha256
from release_guard import LAB,ROOT,topology,sha,source_check

def check_pins(images):
    if set(images)!={'POSTGRES_IMAGE','CPU_BASE','NGINX_BASE','NODE_BASE'}:
        raise ValueError('Four local image identities required')
    for image in images.values():
        if not re.fullmatch(r'[a-z0-9][a-z0-9._:/-]*@sha256:[0-9a-f]{64}',image):
            raise ValueError('Use approved content digests')

def audit(approval,client):
    topology(json.loads((LAB/'compose.json').read_text('utf-8-sig')))
    candidate=json.loads((LAB/'candidate.json').read_bytes())
    if approval.get('scope')!='local-disposable-build' or approval.get('source')!=candidate['source_sha256']:
        raise ValueError('Missing local build approval for this source')
    if approval.get('release')!=candidate['manifest_sha256']:
        raise ValueError('Release approval mismatch')
    entries=source_check()
    if (entries!=json.loads((LAB/'sources.json').read_bytes())
            or sha256(json.dumps(entries,sort_keys=True).encode()).hexdigest()!=approval['source']):
        raise ValueError('Source changed')
    check_pins(approval['images'])
    for value in approval['images'].values():
        meta=subprocess.check_output([client,'--host','npipe:////./pipe/dockerDesktopLinuxEngine',
            'image','inspect','--format','{{.Os}}/{{.Architecture}}',value],stderr=subprocess.DEVNULL)
        if meta.strip()!=b'linux/amd64':
            raise ValueError('Wrong local architecture')
    for key in ('wheelhouse','npmcache'):
        directory=Path(approval[key]).resolve(strict=True)
        if not directory.is_relative_to((ROOT/'.local/build-inputs').resolve()) or directory.name!=key:
            raise ValueError('Unexpected build input location')
        entries={}
        for member in directory.rglob('*'):
            if member.is_symlink() or member.resolve()!=member:
                raise ValueError('Build input link')
            if member.is_file():
                if member.suffix in {'.key','.log','.env','.pem'} or member.name=='.npmrc':
                    raise ValueError('Unsafe build input')
                entries[member.relative_to(directory).as_posix()]=sha(member)
        if not entries or entries!=approval[key+'_inventory']:
            raise ValueError('Unapproved dependency inventory')
        if key=='wheelhouse' and 'linux-cpu.lock' not in entries:
            raise ValueError('Linux CPU lock missing')
    return 'local inputs checked, release remains blocked'

if __name__=='__main__':
    import os
    path=LAB/'approved-inputs.json'
    if not path.exists():
        raise SystemExit('BLOCKED: missing reviewed local Linux build inputs and image digests')
    print(audit(json.loads(path.read_bytes()),Path(os.environ['LOCALAPPDATA'])/'Programs/DockerDesktop/resources/bin/docker.exe'))

