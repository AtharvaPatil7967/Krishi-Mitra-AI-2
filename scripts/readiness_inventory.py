"""Inventory first-party inputs and locally installed dependency versions offline."""
import hashlib
import importlib.metadata as metadata
import json
from pathlib import Path
import platform
import subprocess
from urllib.parse import unquote, urlsplit

from packaging.utils import parse_wheel_filename, canonicalize_name
from packaging.requirements import Requirement

ROOT=Path(__file__).resolve().parents[1]


def inspect():
    source={}
    files=subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z"],cwd=ROOT)
    for name in sorted(files.decode().split("\0")):
        if not name or name.startswith((".env",".local/")):
            continue
        path=ROOT/name
        if path.is_file() and path.resolve().is_relative_to(ROOT):
            source[name]=hashlib.sha256(path.read_bytes()).hexdigest()
    candidate={}
    for line in (ROOT/"deploy/windows-cp313.lock").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        name,_,url,checksum=line.split()
        package,version,_,_=parse_wheel_filename(unquote(urlsplit(url).path.split("/")[-1]))
        assert canonicalize_name(name)==package and checksum.startswith("--hash=sha256:")
        assert len(bytes.fromhex(checksum.split(":")[-1]))==32
        assert metadata.version(name)==str(version),name
        candidate[name]=str(version)
    differences=[]
    development=(ROOT/"backend/requirements.lock").read_text().splitlines()
    for line in development:
        if not line or line.startswith("#"):
            continue
        dependency=Requirement(line)
        try:
            installed=metadata.version(dependency.name)
        except metadata.PackageNotFoundError:
            installed=None
        if not installed or installed not in dependency.specifier:
            differences.append(dependency.name)
    packages=json.loads((ROOT/"frontend/package-lock.json").read_bytes())["packages"]
    installed=0
    for name,info in packages.items():
        if not name:
            continue
        path=ROOT/"frontend"/name/"package.json"
        if not path.exists() and info.get("optional"):
            continue
        assert json.loads(path.read_bytes())["version"]==info["version"],name
        installed+=1
    return dict(source=source,python=platform.python_version(),candidate=candidate,
                development_differences=differences,node=subprocess.check_output(["node","-v"],text=True).strip(),
                postgres=subprocess.check_output([ROOT/".local/pgsql/bin/postgres.exe","--version"],text=True).strip(),
                frontend_packages=installed)


if __name__=="__main__":
    result=inspect()
    target=ROOT/".local/evaluations/phase-k1"
    target.mkdir(parents=True,exist_ok=True)
    (target/"inventory.json").write_text(json.dumps(result,indent=2))
    print({key:len(value) if key in ("source","candidate") else value for key,value in result.items()})

