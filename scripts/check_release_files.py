"""Scan tracked and nonignored candidate files. Report only paths and finding types."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
patterns = {
    'private key material': re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
    'provider key pattern': re.compile(rb'\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}'),
    'cloud access identifier': re.compile(rb'\bAKIA[A-Z0-9]{16}\b'),
    'GitHub token pattern': re.compile(rb'\bgh[pousr]_[A-Za-z0-9]{32,}'),
}
names = subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'], cwd=ROOT)
paths = [ROOT / name.decode('utf-8') for name in names.split(b'\0') if name]
findings = []
for path in paths:
    if not path.is_file():
        continue
    if path.name == '.env' or path.suffix.lower() in ('.dump','.pt','.safetensors','.faiss','.pem','.log'):
        findings.append((path.relative_to(ROOT), 'private or generated artifact'))
    contents = path.read_bytes()
    for kind, rule in patterns.items():
        if rule.search(contents):
            findings.append((path.relative_to(ROOT), kind))
for path, kind in findings:
    print(kind, path)
print('Candidate files:', len(paths), 'findings:', len(findings))
raise SystemExit(bool(findings))
