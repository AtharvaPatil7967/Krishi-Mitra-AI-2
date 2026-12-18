"""Capacity probes only. Fitting requires a separately approved local state dictionary."""
from time import perf_counter
from statistics import median
from k2_common import ROOT,digest,experiment
import torch
from torchvision import models
from train_vision import train_head

NAMES=('mobilenet_v3_small','mobilenet_v3_large','efficientnet_v2_s','convnext_tiny')


def configure(name,path=None,sha=None):
    if name not in NAMES:
        raise ValueError('Unknown model')
    net=getattr(models,name)(weights=None)
    if path is not None:
        if not sha or digest(path)!=sha:
            raise ValueError('Unverified weights')
        net.load_state_dict(torch.load(path,map_location='cpu',weights_only=True))
    net.classifier=torch.nn.Flatten(1)
    return net.eval().requires_grad_(False)


def candidate(name,path,sha,train,validation):
    """Frozen feature loader uses labeled, preprocessed train and validation batches only."""
    import numpy as np
    if path is None:
        raise ValueError('Approved pretrained artifact required')
    net=configure(name,path,sha)
    def features(loader,expected):
        x,y=[],[]
        for split,batch,labels in loader:
            if split!=expected or batch.shape[1:]!=(3,224,224) or not all(0<=v<7 for v in labels):
                raise ValueError('Invalid development input')
            x.append(net(batch).detach().numpy())
            y.extend(labels)
        return np.concatenate(x),np.asarray(y,dtype=np.int64)
    return train_head(*features(train,'train'),*features(validation,'validation'))


def run():
    torch.manual_seed(42)
    torch.set_num_threads(2)
    rows={}
    with torch.inference_mode():
        sample=torch.zeros(1,3,224,224)
        for name in NAMES:
            model=configure(name)
            shape=model(sample).shape
            times=[]
            for _ in range(5):
                start=perf_counter()
                model(sample)
                times.append((perf_counter()-start)*1000)
            rows[name]=dict(parameters=sum(x.numel() for x in model.parameters()),features=shape[1],
                            median_ms=median(times),max_ms=max(times))
            del model
    return dict(synthetic_sizing=rows,trained=False,
                cache=[x.name for x in (ROOT/'.local/torch/hub/checkpoints').glob('*.pth')])


if __name__=='__main__':
    experiment('candidates',run)

