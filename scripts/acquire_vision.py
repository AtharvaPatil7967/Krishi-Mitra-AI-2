"""Bounded, pinned new image acquisition; never downloads full PlantVillage archive."""
import json,sys,hashlib,time
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
import httpx
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.vision.dataset import CLASSES,NEGATIVE,leaf_group,split_groups
E=ROOT/'data/raw/images/evidence';OUT=ROOT/'data/raw/images';OUT.mkdir(parents=True,exist_ok=True)

def bootstrap():
    config=json.loads((ROOT/'docs/DISEASE_SOURCES.json').read_text());E.mkdir(parents=True,exist_ok=True)
    hf=config['hf_revision'];pd=config['plantdoc_revision']
    files={'official_train.txt':f'https://huggingface.co/datasets/mohanty/PlantVillage/resolve/{hf}/splits/color_train.txt','official_test.txt':f'https://huggingface.co/datasets/mohanty/PlantVillage/resolve/{hf}/splits/color_test.txt','leafmap_hf.txt':f'https://huggingface.co/datasets/mohanty/PlantVillage/resolve/{hf}/leaf_grouping/leaf-map.json','pd_tree.txt':f'https://api.github.com/repos/pratikkayal/PlantDoc-Dataset/git/trees/{pd}?recursive=1'}
    with httpx.Client(timeout=30,follow_redirects=True) as client:
        for name,url in files.items():
            if not (E/name).exists():
                response=client.get(url);response.raise_for_status();(E/name).write_bytes(response.content)
    if not (E/'pv_tree.txt').exists():(E/'pv_tree.txt').write_text(json.dumps({'sha':config['pv_revision']}))
    if not (E/'hf_meta.txt').exists():(E/'hf_meta.txt').write_text(json.dumps({'sha':hf}))
    if json.loads((E/'pd_tree.txt').read_bytes()).get('truncated'):raise ValueError('PlantDoc file tree incomplete')

def acquire():
    bootstrap()
    pv=json.loads((E/'pv_tree.txt').read_bytes())['sha'];hf=json.loads((E/'hf_meta.txt').read_bytes())['sha'];pd=json.loads((E/'pd_tree.txt').read_bytes())
    mapping=json.loads((E/'leafmap_hf.txt').read_bytes());records=[];counts={};missing=0
    for split in ['train','test']:
        paths=(E/('official_'+split+'.txt')).read_text().splitlines()
        for path in paths:
            label=path.split('/')[-2]
            if label not in CLASSES+NEGATIVE:continue
            counts[label+':'+split]=counts.get(label+':'+split,0)+1
            group=leaf_group(path,mapping)
            if group is None:missing+=1;continue
            records.append(dict(label=label,official_split=split,leaf_id=group,source_path=path,source='PlantVillage'))
    records=split_groups(records)
    # Explicit exact disease mappings only; ambiguous healthy Tomato leaf excluded.
    matches={'Potato leaf early blight':'Potato___Early_blight','Potato leaf late blight':'Potato___Late_blight','Tomato Early blight leaf':'Tomato___Early_blight','Tomato leaf late blight':'Tomato___Late_blight','Tomato leaf bacterial spot':'Tomato___Bacterial_spot'}
    for folder,label in matches.items():
        files=sorted([r for r in pd['tree'] if r['type']=='blob' and r['path'].startswith('test/'+folder+'/')],key=lambda r:r['path'])[:15]
        records.extend(dict(label=label,official_split='test',split='external',leaf_id='plantdoc:'+r['path'],source_path=r['path'],source='PlantDoc') for r in files)
    def download(row):
        repo,revision=('spMohanty/PlantVillage-Dataset',pv) if row['source']=='PlantVillage' else ('pratikkayal/PlantDoc-Dataset',pd['sha'])
        url=f'https://raw.githubusercontent.com/{repo}/{revision}/'+quote(row['source_path'],safe='/')
        path=OUT/row['source']/hashlib.sha256(url.encode()).hexdigest();path.parent.mkdir(exist_ok=True)
        if not path.exists():
            for attempt in range(3):
                try:
                    r=httpx.get(url,timeout=30,follow_redirects=True);r.raise_for_status();path.write_bytes(r.content);break
                except httpx.HTTPError:
                    if attempt==2:raise
                    time.sleep(1+attempt)
        return {**row,'path':str(path.relative_to(ROOT)),'url':url,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'downloaded_at':datetime.now(timezone.utc).isoformat()}
    with ThreadPoolExecutor(max_workers=6) as executor:downloaded=list(executor.map(download,records))
    manifest={'pv_revision':pv,'hf_revision':hf,'plantdoc_revision':pd['sha'],'capture_dates':'unknown','licenses':{'PlantVillage':'CC BY-SA 3.0 publisher card; original paper clarification applies to trained algorithms','PlantDoc':'CC BY 4.0 publisher LICENSE.txt'},'available_class_counts':counts,'unmapped_leaf_images_excluded':missing,'records':downloaded}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2));print('downloaded',len(downloaded),'bytes',sum(r['bytes'] for r in downloaded),flush=True)
if __name__=='__main__':acquire()
