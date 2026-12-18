"""Actual final service policy on held-out/public images; no training or threshold tuning."""
import sys,json,time,hashlib
from pathlib import Path
from collections import defaultdict
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.vision.service import predict,artifact_files
from app.vision.dataset import CLASSES
from app.services.preprocessing import canonical
rows=json.loads((ROOT/'data/processed/images/splits.json').read_text())['records'];totals=defaultdict(lambda:dict(n=0,accepted=0,correct=0))
for row in rows:
    if row['split'] not in ['test','external']:continue
    supported=row['label'] in CLASSES;name=row['split'] if supported else 'unsupported_test'
    raw=(ROOT/row['path']).read_bytes()
    with Image.open(ROOT/row['path']) as image:mime=Image.MIME[image.format]
    crop=canonical(row['label'].split('___')[0]) if supported else None
    result=predict(raw,mime,crop);target=totals[name];target['n']+=1
    if result.status=='classified':
        target['accepted']+=1;target['correct']+=int(supported and result.crop_id==crop and result.disease_id==row['label'].split('___')[1])
for row in totals.values():
    row['coverage']=row['accepted']/row['n'];row['selective_accuracy']=row['correct']/row['accepted'] if row['accepted'] else None
report={'policy':'Actual API service with caller-provided correct crop for supported images, optional crop absent for unknown crops; confidence, training-derived quality bound and crop-consistency gates; no retuning','results':dict(totals)}
(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'docs/DISEASE_SERVICE_EVALUATION.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
