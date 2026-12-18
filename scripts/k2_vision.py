"""Frozen checkpoint, historical confidence diagnostics and fixed operating points."""
from time import perf_counter
from statistics import median
import sys
from k2_common import OUT, ROOT, read, experiment
import numpy as np
import torch
from PIL import Image
import evaluate_vision_screening as baseline
from app.vision.service import predict,artifact_files
from app.vision.dataset import CLASSES


def diagnostics(rows,y,raw,scaled,policy):
    known=y>=0
    hit=raw.argmax(1)==y
    accepted=np.array([policy[i][1] is not None for i in range(len(rows))])
    curves={}
    for name,scores in [('raw',raw),('temperature',scaled)]:
        confidence=scores.max(1)
        bins=[]
        for i in range(10):
            group=known & (np.minimum((confidence*10).astype(int),9)==i)
            if group.any():
                bins.append([i,int(group.sum()),float(confidence[group].mean()),float(hit[group].mean())])
        curves[name]=bins
    risks=[]
    for cut in [0,.5,.7,.8,.85,.9,.95,.99]:
        keep=raw.max(1)>=cut
        support=known & keep
        risks.append([cut,float(support.sum()/known.sum()),float(1-hit[support].mean()) if support.any() else None,
                      float(keep[~known].mean()) if (~known).any() else None])
    details=[]
    for i,row in enumerate(rows):
        if row['split']!='external':
            continue
        with Image.open(ROOT/row['path']) as image:
            a=np.asarray(image.convert('L').resize((128,128)),dtype=float)
        details.append(dict(id=row['sha256'],actual=row['label'],predicted=CLASSES[raw[i].argmax()],
            accepted=bool(accepted[i]),brightness=float(a.mean()),detail=float(np.abs(np.diff(a)).mean()),
            landscape=row['width']>row['height'],confidence=float(raw[i].max())))
    return dict(reliability=curves,risk_coverage=risks,external_details=details,
        class_coverage={label:float(accepted[y==i].mean()) for i,label in enumerate(CLASSES) if (y==i).any()},
        macro_present=float(np.mean([2*((y==i)&hit).sum()/((y==i).sum()+((raw.argmax(1)==i)&known).sum())
                                     for i in np.unique(y[known])])))


def run():
    torch.set_num_threads(2)
    torch.manual_seed(42)
    output=OUT/'screening.json'
    sys.argv=[sys.argv[0],str(output)]
    baseline.main(diagnostics)
    result=read(output)
    folder,meta=artifact_files()
    times=[]
    for r in result['external']['external_details']:
        path=ROOT/'data/raw/images/PlantDoc'/r['id']
        if not path.exists():
            row=next(x for x in read(ROOT/'data/processed/images/splits.json')['records'] if x['sha256']==r['id'])
            path=ROOT/row['path']
        payload=path.read_bytes()
        with Image.open(path) as im:
            mime=Image.MIME[im.format]
        start=perf_counter()
        from app.services.preprocessing import canonical
        response=predict(payload,mime,canonical(r['actual'].split('___')[0]) if r['actual'] in CLASSES else None)
        times.append((perf_counter()-start)*1000)
        assert (response.status=='classified')==r['accepted']
    result.update(inference_ms=dict(n=len(times),median=median(times),p95=sorted(times)[int(.95*len(times))],maximum=max(times)),
                  weights_bytes=(folder/'weights.pt').stat().st_size,threshold=meta['abstention']['threshold'])
    return result


if __name__=='__main__':
    experiment('vision',run)

