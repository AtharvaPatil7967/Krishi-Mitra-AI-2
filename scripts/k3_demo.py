"""Fixed-target, synthetic demonstration. Reset by starting a new rehearsal."""
import argparse
import hashlib
from io import BytesIO
import json
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BACKUP='42f73fb08e8747ef88ab169fa0a13613'
PIN='2115107ffa5e77160225cc9953a3968e8b68949ece154b1579755a49d97dbc0d'


def check_manifest(raw):
    if hashlib.sha256(raw).hexdigest()!=PIN:
        raise ValueError('Backup manifest changed')
    counts=json.loads(raw)['counts']
    if (counts['migration']!='0004' or counts['price_observations']!=35479 or
            counts['knowledge_vectors']!=20 or counts['official_mandi.latest_reported']!=0 or
            any(n for k,n in counts.items() if k.startswith('farm_'))):
        raise ValueError('Expected empty farm state and verified archive')


def prepare():
    from PIL import Image,ImageDraw
    check_manifest((ROOT/'.local/backups'/BACKUP/'manifest.json').read_bytes())
    subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',
                    str(ROOT/'scripts/evaluation/protect_report.ps1')],check=True)
    folder=ROOT/'.local/evaluations/phase-k3/practice-images'
    for path in (folder.parent,folder):
        if path.is_symlink() or path.is_junction():
            raise ValueError('Unexpected directory link')
        path.mkdir(exist_ok=True)
    for phase in (1,2):
        path=folder/f'practice-{phase}.png'
        image=Image.new('RGB',(640,480),(50*phase,80,55))
        draw=ImageDraw.Draw(image)
        draw.ellipse((170,50,470,390),fill=(60,145,80))
        draw.line((320,65,320,425),fill='white',width=6)
        draw.text((25,30),f'SYNTHETIC PRACTICE {phase} - NO DIAGNOSIS',fill='white')
        expected=BytesIO()
        image.save(expected,format='PNG')
        if not path.exists():
            with path.open('xb') as f:
                f.write(expected.getvalue())
        if path.is_symlink() or path.read_bytes()!=expected.getvalue():
            raise ValueError('Unexpected practice image')
        with Image.open(path) as check:
            if check.size!=(640,480) or check.format!='PNG':
                raise ValueError('Practice image changed')
            check.verify()
    print('Verified empty-farm backup manifest and two synthetic practice images.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check-only',action='store_true')
    args=parser.parse_args()
    prepare()
    if not args.check_only:
        if not sys.stdin.isatty() or not sys.stdout.isatty():
            raise SystemExit('Use a private interactive terminal without redirection')
        subprocess.run([sys.executable,'-u','deploy/rehearse.py',BACKUP,'--study-demo','--hold'],cwd=ROOT,check=True)

