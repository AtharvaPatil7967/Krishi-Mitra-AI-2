"""Pure grouping helpers shared by acquisition/audit tests."""
import hashlib
from pathlib import Path
CLASSES=['Potato___Early_blight','Potato___Late_blight','Potato___healthy','Tomato___Bacterial_spot','Tomato___Early_blight','Tomato___Late_blight','Tomato___healthy']
NEGATIVE=['Apple___healthy','Corn_(maize)___Common_rust_','Pepper,_bell___healthy']

def leaf_group(path,mapping):
    label=path.split('/')[-2];identifier=Path(path).stem.replace('_final_masked','').split('___')[-1].split('copy')[0].strip().lower()
    matches=[s for s in mapping.get(identifier,[]) if s.startswith(label+':::')]
    if len(matches)!=1:return None
    return matches[0]

def rank(value):return hashlib.sha256(('stage5-seed42:'+value).encode()).hexdigest()

def split_groups(records):
    # Never move an official test image into development partitions.
    groups={}
    for r in records:groups.setdefault((r['label'],r['official_split'],r['leaf_id']),[]).append(r)
    result=[]
    for label in sorted(set(r['label'] for r in records)):
        for source in ['train','test']:
            keys=sorted([k for k in groups if k[0]==label and k[1]==source],key=lambda k:rank(k[2]))
            cut=max(1,int(len(keys)*.8))
            assigned={'train':[],'validation':[],'test':[]}
            for i,key in enumerate(keys):
                split='test' if source=='test' else ('train' if i<cut else 'validation')
                assigned[split].extend({**r,'split':split} for r in groups[key])
            for split,rows in assigned.items():
                cap={'train':100,'validation':30,'test':50}[split]
                if label in NEGATIVE:
                    if split=='train':continue
                    cap=20
                # Whole selected groups; may exceed cap by one leaf-group size.
                chosen=[];seen=set()
                for row in rows:
                    if len(chosen)>=cap and row['leaf_id'] not in seen:continue
                    seen.add(row['leaf_id']);chosen.append(row)
                result.extend(chosen)
    return result
