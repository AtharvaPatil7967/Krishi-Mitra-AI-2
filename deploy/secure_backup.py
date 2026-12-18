"""Bounded local Windows rehearsal. Only authenticated archives reach pg_restore."""
from datetime import datetime,timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
from time import perf_counter
from uuid import uuid4
from zipfile import ZipFile,ZIP_STORED

ROOT=Path(__file__).resolve().parents[1]
LIMIT=128*1024*1024


def transform(mode,identifier,payload,negative=False):
    if len(payload)>LIMIT:
        raise ValueError('Rehearsal size exceeded')
    process=subprocess.run(['pwsh.exe','-NoProfile','-NonInteractive','-File',str(ROOT/'deploy/protect_backup.ps1'),
                            '-Mode',mode,'-Id',identifier],input=payload,capture_output=True,timeout=90)
    if negative:
        if process.returncode!=42 or process.stdout:
            raise RuntimeError('Invalid archive accepted')
        return
    if process.returncode or not process.stdout:
        raise RuntimeError('Authenticated backup operation failed')
    return process.stdout


def recoverable(run,dump):
    identifier=uuid4().hex
    package=run/'package'
    release=json.loads((package/'release.json').read_bytes())
    if release['migration']!='0008':
        raise ValueError('Unsupported schema')
    stream=BytesIO()
    manifest=dict(id=identifier,created=datetime.now(timezone.utc).isoformat(),revision='0008',
        encryption='AES-256-GCM / DPAPI CurrentUser / v1',files={},models=release['model_versions'],
        index=release['index_version'],application=release['source_state_sha256'],status='restore verification required')
    with ZipFile(stream,'w',ZIP_STORED) as z:
        def put(name,data):
            if stream.tell()+len(data)>LIMIT:
                raise ValueError('Over rehearsal limit')
            manifest['files'][name]=dict(bytes=len(data),sha256=sha256(data).hexdigest())
            z.writestr(name,data)
        put('database.dump',dump)
        for name,expected in release['files'].items():
            path=(package/name).resolve()
            if not path.is_relative_to(package.resolve()):
                raise ValueError('Package path')
            data=path.read_bytes()
            if sha256(data).hexdigest()!=expected:
                raise ValueError('Artifact changed')
            put('package/'+name,data)
        put('package/release.json',(package/'release.json').read_bytes())
        for name in ('windows-cp313.lock','nginx.private.conf.example'):
            put('configuration/'+name,(ROOT/'deploy'/name).read_bytes())
        z.writestr('manifest.json',json.dumps(manifest))
    start=perf_counter()
    encrypted=transform('seal',identifier,stream.getvalue())
    target=run/(identifier+'.kmbackup')
    with target.open('xb') as handle:
        handle.write(encrypted)
    elapsed=perf_counter()-start
    saved=target.read_bytes()
    if saved!=encrypted:
        raise RuntimeError('Backup write failure')
    for mode,bad in [('wrong-key',saved),('open',saved[:-1]),('open',saved[:12]+bytes([saved[12]^1])+saved[13:])]:
        transform(mode,identifier,bad,True)
    start=perf_counter()
    with ZipFile(BytesIO(transform('open',identifier,saved))) as z:
        if json.loads(z.read('manifest.json'))!=manifest or sorted(z.namelist())!=sorted([*manifest['files'],'manifest.json']):
            raise ValueError('Inventory mismatch')
        for name,info in manifest['files'].items():
            data=z.read(name)
            if len(data)!=info['bytes'] or sha256(data).hexdigest()!=info['sha256']:
                raise ValueError('Restore verification failed')
        recovered=z.read('database.dump')
    return recovered,dict(backup_id=identifier,encrypted_bytes=len(saved),archive_sha256=sha256(saved).hexdigest(),
        encryption_seconds=round(elapsed,3),decrypt_verify_seconds=round(perf_counter()-start,3),
        files=len(manifest['files']),negative_checks=3)

