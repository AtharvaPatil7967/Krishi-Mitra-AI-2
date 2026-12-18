"""CPU frozen-transfer experiment. Select on validation only; test/external once."""
import argparse
import os,sys,json,hashlib,time,copy
from pathlib import Path
from datetime import datetime,timezone
from uuid import uuid4
ROOT=Path(__file__).resolve().parents[1];os.environ['TORCH_HOME']=str(ROOT/'.local/torch');sys.path.insert(0,str(ROOT/'backend'))
import torch
import numpy as np
from sklearn.metrics import classification_report,confusion_matrix,accuracy_score,f1_score
from app.vision.preprocessing import decode,transform
from app.vision.dataset import CLASSES
from app.vision.model import backbone,color_features
from vision_phase_b import HISTORICAL_SHA, audit as audit_field, checked_bytes, historical_bank

def report(y,p):
    return {'matched_class_macro_f1':float(f1_score(y,p,labels=np.unique(y),average='macro',zero_division=0)),'accuracy':float(accuracy_score(y,p)),'macro_f1':float(f1_score(y,p,labels=list(range(len(CLASSES))),average='macro',zero_division=0)),'classes':classification_report(y,p,labels=list(range(len(CLASSES))),target_names=CLASSES,output_dict=True,zero_division=0),'confusion_matrix':confusion_matrix(y,p,labels=list(range(len(CLASSES)))).tolist()}

def train_head(x,y,valid_x,valid_y):
    mean=x.mean(0);scale=x.std(0).clip(.001);x=torch.tensor((x-mean)/scale);vx=torch.tensor((valid_x-mean)/scale);y=torch.tensor(y);vy=torch.tensor(valid_y)
    torch.manual_seed(42);head=torch.nn.Linear(x.shape[1],len(CLASSES));opt=torch.optim.AdamW(head.parameters(),lr=.003,weight_decay=.01)
    best=float('inf');checkpoint=None;patience=0;history=[]
    generator=torch.Generator().manual_seed(42)
    for epoch in range(150):
        head.train()
        for batch in torch.randperm(len(y),generator=generator).split(32):
            opt.zero_grad();loss=torch.nn.functional.cross_entropy(head(x[batch]),y[batch]);loss.backward();opt.step()
        head.eval()
        with torch.no_grad():value=float(torch.nn.functional.cross_entropy(head(vx),vy))
        history.append(value)
        if value<best-.0001:best=value;checkpoint=copy.deepcopy(head.state_dict());patience=0
        else:patience+=1
        if patience>=15:break
    head.load_state_dict(checkpoint)
    return head,mean,scale,history

def selective(prob,labels,unknown_prob):
    confidence=prob.max(1);correct=prob.argmax(1)==labels;negative=unknown_prob.max(1)
    candidates=[]
    for threshold in np.unique(np.concatenate([confidence,negative,[1.000001]])):
        keep=confidence>=threshold;false_accept=float((negative>=threshold).mean())
        accuracy=float(correct[keep].mean()) if keep.any() else 0
        if keep.sum()>=10 and accuracy>=.9 and false_accept<=.1:candidates.append((int(keep.sum()),float(threshold),accuracy,false_accept))
    if not candidates:return {'threshold':1.000001,'validation_coverage':0,'validation_selective_accuracy':None,'validation_ood_false_accept':0,'reason':'No feasible validation operating point; abstain all'}
    count,threshold,accuracy,fa=max(candidates,key=lambda c:(c[0],-c[1]))
    return {'threshold':threshold,'validation_coverage':count/len(labels),'validation_selective_accuracy':accuracy,'validation_ood_false_accept':fa,'reason':'Max coverage with >=90% selective accuracy, <=10% OOD false acceptance, >=10 accepted validation images'}

def training_rows(bundle_path, image_root):
    path = ROOT / 'data/processed/images/splits.json'
    source = path.read_bytes()
    if hashlib.sha256(source).hexdigest() != HISTORICAL_SHA:
        raise ValueError('Historical split identity changed')
    manifest = json.loads(source)
    rows = manifest['records']
    if bundle_path is None:
        return manifest, rows, None

    raw = bundle_path.read_bytes()
    field = json.loads(raw)
    if {row['partition'] for row in field['images']} != {'train', 'development'}:
        raise ValueError('Field training accepts train and development only; keep calibration and external files with the evaluator')
    for partition in ('train', 'development'):
        if not any(row['partition'] == partition and row['label'] in CLASSES for row in field['images']):
            raise ValueError('Both field partitions require supported reference labels')
    historical = json.loads((ROOT/'data/raw/images/manifest.json').read_bytes())
    bank = historical_bank(ROOT, historical['records'], rows)
    audit_field(field, image_root, {item[0]:item for item in bank})
    new_rows = [{**row, 'scope':'field', 'split':'train' if row['partition']=='train' else 'validation'}
                for row in field['images']]
    return manifest, [row for row in rows if row['split'] in ('train','validation')] + new_rows, hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'.local/vision-candidates')
    parser.add_argument('--field-manifest', type=Path)
    parser.add_argument('--image-root', type=Path)
    args = parser.parse_args()
    if (args.field_manifest is None) != (args.image_root is None):
        parser.error('Provide both --field-manifest and --image-root together')
    manifest, rows, field_sha = training_rows(args.field_manifest, args.image_root)
    destination = args.output.resolve()
    if not destination.is_relative_to((ROOT/'.local').resolve()):
        parser.error('Store challenger artifacts under .local')
    torch.set_num_threads(2);torch.manual_seed(42);np.random.seed(42);torch.use_deterministic_algorithms(True)
    model=backbone(True)
    run=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid4().hex[:8];folder=destination/run;folder.mkdir(parents=True)
    tensors=[];colors=[];qualities=[]
    for row in rows:
        root = args.image_root if row.get('scope')=='field' else ROOT
        raw = checked_bytes(root, row['path'].replace(chr(92),'/'), row['sha256'])
        image=decode(raw);tensors.append(transform(image));colors.append(color_features(image));qualities.append(float(np.asarray(image,dtype=float).std()/255))
    features=[]
    with torch.inference_mode():
        for i in range(0,len(tensors),16):
            features.append(model(torch.stack(tensors[i:i+16])).numpy());print('features',i,len(rows),flush=True) if i%160==0 else None
    matrices={'color_baseline':np.stack(colors),'mobilenet_v3_small':np.concatenate(features)}
    labels=np.array([CLASSES.index(r['label']) if r['label'] in CLASSES else -1 for r in rows]);indices={s:np.array([i for i,r in enumerate(rows) if r['split']==s and labels[i]>=0]) for s in ['train','validation','test','external']}
    ood={s:np.array([i for i,r in enumerate(rows) if r['split']==s and labels[i]<0]) for s in ['validation','test']}
    candidates={};heads={};outputs={};metadata={'version':run,'classes':CLASSES,'dataset_manifest_sha256':hashlib.sha256((ROOT/'data/processed/images/splits.json').read_bytes()).hexdigest(),'counts':manifest['counts'],'architectures':{},'seed':42,'batch_size':32,'head_max_epochs':150,'head_lr':.003,'patience':15,'frozen_backbone':True,'augmentation':'none; deterministic frozen feature extraction, no augmentation on validation/test','calibration':'uncalibrated softmax; threshold selection is not probability calibration','input_size':224,'mean':[.485,.456,.406],'std':[.229,.224,.225],'pretrained_weights':'MobileNet_V3_Small_Weights.IMAGENET1K_V1','license':'CC BY-SA 3.0; PlantVillage authors; includes trained algorithm per original paper','dataset_source':'https://huggingface.co/datasets/mohanty/PlantVillage'}
    metadata['field_manifest_sha256'] = field_sha
    metadata['partition_counts'] = {split: sum(row['split']==split for row in rows)
                                    for split in ('train','validation','test','external')}
    metadata['quality_std_min']=min(qualities[i] for i in indices['train'])
    metadata['quality_policy']='Abstain below minimum pixel standard deviation measured in training images; not a calibrated blur detector.'
    for name,x in matrices.items():
        tr,va=indices['train'],indices['validation'];head,mean,scale,history=train_head(x[tr],labels[tr],x[va],labels[va]);heads[name]=(head,mean,scale)
        with torch.inference_mode():prob=torch.softmax(head(torch.tensor((x-mean)/scale)),1).numpy()
        outputs[name]=prob;candidates[name]=report(labels[va],prob[va].argmax(1));metadata['architectures'][name]={'validation':candidates[name],'epochs':len(history),'validation_loss':history}
        print(name,'validation F1',candidates[name]['macro_f1'],flush=True)
    selected=max(candidates,key=lambda n:candidates[n]['macro_f1']);metadata['selected']=selected;prob=outputs[selected];head,mean,scale=heads[selected]
    # Historical reproduction may replay existing tests. Field training never extracts or scores their features.
    if field_sha is None:
        for name in matrices:
            te=indices['test'];metadata['architectures'][name]['internal_test']=report(labels[te],outputs[name][te].argmax(1))
    operating=selective(prob[indices['validation']],labels[indices['validation']],prob[ood['validation']]);metadata['abstention']=operating
    for split in (('test','external') if field_sha is None else ()):
        ix=indices[split];keep=prob[ix].max(1)>=operating['threshold'];correct=prob[ix].argmax(1)==labels[ix]
        metadata[split]={'raw':report(labels[ix],prob[ix].argmax(1)),'accepted':int(keep.sum()),'n':len(ix),'coverage':float(keep.mean()),'selective_accuracy':float(correct[keep].mean()) if keep.any() else None}
    if field_sha is None:
        metadata['ood_test']={'n':len(ood['test']),'false_accept_rate':float((prob[ood['test']].max(1)>=operating['threshold']).mean())}
    torch.save({'backbone':model.state_dict(),'head':head.state_dict(),'mean':torch.tensor(mean),'scale':torch.tensor(scale)},folder/'weights.pt')
    # Measure warm CPU preprocessing+forward on actual test images, not feature-cache time.
    times=[]
    benchmark_split = 'test' if field_sha is None else 'validation'
    for i in indices[benchmark_split][:20]:
        row = rows[i]
        root = args.image_root if row.get('scope')=='field' else ROOT
        start=time.perf_counter();image=decode(checked_bytes(root,row['path'].replace(chr(92),'/'),row['sha256']))
        with torch.inference_mode():f=model(transform(image).unsqueeze(0))[0] if selected=='mobilenet_v3_small' else torch.tensor(color_features(image));head((f-torch.tensor(mean))/torch.tensor(scale))
        times.append((time.perf_counter()-start)*1000)
    metadata['latency_ms']={'median':float(np.median(times)),'p95':float(np.percentile(times,95)),'n':len(times),'scope':'warm decode/transform/forward, two CPU threads; excludes upload/cold load'}
    import importlib.metadata
    metadata['packages']={name:importlib.metadata.version(name) for name in ['torch','torchvision','pillow','numpy','scikit-learn']}
    metadata['code_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'backend/app/vision').glob('*.py')}
    metadata['research_only']=True
    metadata['weights_sha256']=hashlib.sha256((folder/'weights.pt').read_bytes()).hexdigest();metadata['test_examples']=[rows[int(i)] for i in indices['test'][:5]]
    (folder/'metadata.json').write_text(json.dumps(metadata,indent=2,allow_nan=False));pointer={'run':run,'metadata_sha256':hashlib.sha256((folder/'metadata.json').read_bytes()).hexdigest()}
    (ROOT/'models/vision/active.json').write_text(json.dumps(pointer));(ROOT/'docs/DISEASE_RUN.json').write_text(json.dumps(pointer,indent=2))
    print(json.dumps({key:metadata[key] for key in ('selected','abstention','latency_ms')}),flush=True)
if __name__=='__main__':main()
