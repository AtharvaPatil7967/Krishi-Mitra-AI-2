"""Reliability measurement only; never calibrates or retunes on final tests."""
import sys,json
from pathlib import Path
import numpy as np
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.vision.service import artifact_files,load
from app.vision.preprocessing import decode,transform
from app.vision.dataset import CLASSES
from app.vision.model import color_features
folder,meta=artifact_files();model,head,mean,scale=load(folder.name,meta['weights_sha256']);rows=json.loads((ROOT/'data/processed/images/splits.json').read_text())['records'];results={}
for split in ['validation','test','external']:
    selected=[r for r in rows if r['split']==split and r['label'] in CLASSES];probabilities=[]
    with torch.inference_mode():
        for i in range(0,len(selected),16):
            images=torch.stack([transform(decode((ROOT/r['path']).read_bytes())) for r in selected[i:i+16]])
            if meta['selected']=='mobilenet_v3_small':features=model(images)
            else:features=torch.tensor(np.stack([color_features(decode((ROOT/r['path']).read_bytes())) for r in selected[i:i+16]]))
            probabilities.append(torch.softmax(head((features-mean)/scale),1).numpy())
    probabilities=np.concatenate(probabilities);labels=np.array([CLASSES.index(r['label']) for r in selected]);confidence=probabilities.max(1);correct=probabilities.argmax(1)==labels;ece=0
    if split in ('test','external'):
        counts=np.zeros((len(CLASSES),len(CLASSES)),dtype=int)
        np.add.at(counts,(labels,probabilities.argmax(1)),1)
        if counts.tolist()!=meta[split]['raw']['confusion_matrix']:
            raise ValueError('Saved confusion matrix disagrees with current CPU inference')
    for low in np.arange(0,1,.1):
        keep=(confidence>=low)&(confidence<(low+.1) if low<.9 else confidence<=1)
        if keep.any():ece+=keep.mean()*abs(correct[keep].mean()-confidence[keep].mean())
    results[split]={'n':len(selected),'ECE_10_bins':float(ece),'multiclass_brier':float(((probabilities-np.eye(len(CLASSES))[labels])**2).sum(1).mean()),'note':'Raw uncalibrated softmax; small-sample ECE is descriptive, not calibration certification.'}
(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'docs/DISEASE_CALIBRATION.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
