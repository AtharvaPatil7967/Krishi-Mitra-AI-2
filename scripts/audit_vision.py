"""Exact/pixel/near-duplicate and leaf-group safeguards before any training."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.vision.preprocessing import decode,hashes
from app.vision.dataset import CLASSES

def audit():
    manifest=json.loads((ROOT/'data/raw/images/manifest.json').read_text());rows=[];excluded=[]
    for row in manifest['records']:
        try:
            raw=(ROOT/row['path']).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('checksum mismatch')
            image=decode(raw);pixel,dhash=hashes(image);rows.append({**row,'pixel_hash':pixel,'dhash':dhash,'width':image.width,'height':image.height})
        except ValueError as e:excluded.append({**row,'reason':str(e)})
    # Union all detected duplicate/near-duplicate components; test membership has priority.
    parents=list(range(len(rows)))
    def root(i):
        while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
        return i
    def union(a,b):parents[root(a)]=root(b)
    pairs=[]
    for i,a in enumerate(rows):
        for j in range(i):
            b=rows[j]
            if (a['source']==b['source']=='PlantVillage' and a['leaf_id']==b['leaf_id']) or a['pixel_hash']==b['pixel_hash'] or (a['dhash']^b['dhash']).bit_count()<=4:
                union(i,j)
                if a['split']!=b['split']:pairs.append([i,j])
    components={}
    for i in range(len(rows)):components.setdefault(root(i),[]).append(i)
    keep=[]
    for component in components.values():
        splits={rows[i]['split'] for i in component}
        # Independent external images overlapping any internal image are excluded from external evaluation.
        external_overlap='external' in splits and len(splits)>1
        priority='test' if 'test' in splits else ('validation' if 'validation' in splits else 'train')
        seen_pixels=set()
        for i in component:
            row=rows[i]
            if (external_overlap and row['split']=='external') or (row['split']!='external' and row['split']!=priority) or row['pixel_hash'] in seen_pixels:
                excluded.append({**row,'reason':'duplicate_or_group_overlap'});continue
            seen_pixels.add(row['pixel_hash']);keep.append({**row,'duplicate_component':root(i)})
    report={'acquired':len(manifest['records']),'kept':len(keep),'excluded':excluded,'cross_partition_candidate_pairs':len(pairs),'near_duplicate_rule':'64-bit difference hash Hamming<=4, conservative automatic exclusion; does not guarantee semantic identity','counts':dict(Counter(r['split']+':'+r['label'] for r in keep)),'records':keep}
    out=ROOT/'data/processed/images';out.mkdir(parents=True,exist_ok=True);(out/'splits.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k not in ['records','excluded']},indent=2))
if __name__=='__main__':audit()
