"""Windows workstation storage report and capacity checks. No cleanup or network pulls."""
from __future__ import annotations
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import stat
import subprocess

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent / "Krishi_Mitra_Work"
GIB = 2**30


def assess(free, required, warn, reserve):
    if not all(math.isfinite(x) and x >= 0 for x in (free, required, warn, reserve)) or not warn >= reserve > 0:
        raise ValueError("Use nonnegative finite sizes and warning >= reserve > 0")
    remaining = free-required
    return "block" if remaining < reserve else "warning" if remaining < warn else "ok"


def capacity(c=0, d=0, c_warn=15, d_warn=25, c_floor=10, d_floor=15, *, usage=shutil.disk_usage):
    result = {}
    for disk, amount, warn, floor in (("C", c, c_warn, c_floor), ("D", d, d_warn, d_floor)):
        space = usage(disk+":/")
        result[disk] = dict(free=space.free, used=space.used, plannedGiB=amount,
                            warningGiB=warn, reserveGiB=floor,
                            state=assess(space.free/GIB, amount, warn, floor))
    return result


def require(c=0, d=0):
    status=capacity(c,d)
    if any(disk['state']=='block' for disk in status.values()):
        raise RuntimeError("Insufficient projected disk headroom. No cleanup performed.")
    if any(disk['state']=='warning' for disk in status.values()):
        print("Storage warning. Review capacity before parallel operations.")
    return status


def redirected(path):
    return path.is_symlink() or bool(getattr(path.lstat(),'st_file_attributes',0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def directory_size(path, suffix=None):
    """Logical file lengths, never traverse junctions. Report omissions."""
    total=skipped=0
    if not path.exists():
        return dict(bytes=None, skipped=0)
    pending=[path]
    while pending:
        p=pending.pop()
        try:
            if redirected(p):
                skipped+=1
            elif p.is_dir():
                pending.extend(p.iterdir())
            elif p.is_file() and (not suffix or p.suffix==suffix):
                total+=p.stat().st_size
        except OSError:
            skipped+=1
    return dict(bytes=total, skipped=skipped)


def docker_metrics(local):
    # Only query the local Linux Desktop pipe, never an inherited remote context.
    cli=local/'Programs/DockerDesktop/resources/bin/docker.exe'
    vhd=[]
    roots=[local/'Docker/wsl', WORK/'DockerStorage', WORK/'DockerData']
    for root in roots:
        if root.is_dir() and not redirected(root):
            for disk in root.rglob('*.vhdx'):
                if disk.is_file() and not redirected(disk) and disk.resolve().is_relative_to(root.resolve()):
                    vhd.append(dict(drive=disk.drive, name=disk.name, bytes=disk.stat().st_size,
                                    location=str(disk).replace(str(local), '%LOCALAPPDATA%')))
    result=dict(disks=vhd, status='unavailable', metrics=[])
    if cli.is_file():
        env={k:v for k,v in os.environ.items() if not k.upper().startswith(('DOCKER_', 'COMPOSE_'))}
        env['DOCKER_CONFIG']=str(ROOT/'.local/evaluations/phase-k5c/anonymous')
        try:
            proc=subprocess.run([str(cli),'--host','npipe:////./pipe/dockerDesktopLinuxEngine',
                                 'system','df','--format','{{json .}}'],capture_output=True,
                                 timeout=30,env=env,check=True)
            result.update(metrics=[{key:x[key] for key in ('Type','TotalCount','Active','Size','Reclaimable')}
                           for x in map(json.loads,proc.stdout.splitlines())],status='available')
        except (OSError,subprocess.SubprocessError,KeyError,ValueError):
            pass
    return result


def report():
    local=Path(os.environ['LOCALAPPDATA'])
    stores={'projectModels':ROOT/'models','projectData':ROOT/'data','newModels':WORK/'models',
        'newData':WORK/'datasets','workBackups':WORK/'backups','backupBase':ROOT/'.local/backups',
        'evaluations':ROOT/'.local/evaluations','temporary':WORK/'Temp','builds':WORK/'Builds',
        'checkpoints':WORK/'checkpoints','experiments':WORK/'experiments','npm':WORK/'NpmCache',
        'pip':WORK/'PipCache','torch':WORK/'Torch','huggingface':WORK/'HuggingFace','additional':WORK/'Cache',
        'sharedPip':local/'pip/Cache','sharedNpm':local/'npm-cache','inputs':ROOT/'.local/build-inputs'}
    totals={k:directory_size(p) for k,p in stores.items()}
    totals['encryptedArchives']=directory_size(ROOT/'.local','.kmbackup')
    return dict(workspace=str(WORK), docker=docker_metrics(local), logical=totals)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for disk,warn,floor in (('c',15,10),('d',25,15)):
        for suffix,value in (('required',0),('warn',warn),('floor',floor)):
            p.add_argument('--'+disk+'-'+suffix,type=float,default=value,help='GiB')
    p.add_argument('--preflight',action='store_true',help='Fast capacity check, return 2 if blocked')
    a=p.parse_args()
    drives=capacity(a.c_required,a.d_required,a.c_warn,a.d_warn,a.c_floor,a.d_floor)
    result={} if a.preflight else report()
    print(json.dumps(dict(drives=drives,**result),indent=2))
    if any(d['state']=='block' for d in drives.values()):
        raise SystemExit(2)


if __name__=='__main__':
    main()

