"""Local metadata only. Existing project data and weights stay in place."""
from hashlib import sha256
import json
from pathlib import Path
from l0_storage import ROOT, WORK, redirected, require

TEMPLATES={
    "dataset":dict(dataset_id=None,version=None,source=None,source_revision=None,
        collected_utc=None,license=None,license_url=None,permitted_use=[],attribution=None,
        consent_reference=None,retention_end=None,geography=None,units=None,
        sha256=None,bytes=None,split_protocol=None,review="pending",redistribution=False),
    "model":dict(model_id=None,version=None,architecture=None,runtime=None,source=None,
        upstream_revision=None,license=None,input_dataset_hashes=[],artifact_sha256=None,bytes=None,
        validation_report=None,limitations=[],allowed_use="research only",promotion=False),
    "experiment":dict(run_id=None,utc=None,hypothesis=None,code_sha256=None,lock_sha256=None,
        data_sha256=[],model_sha256=[],seed=None,split=None,hardware=None,memory_limit_mib=None,
        disk_budget_gib=None,metrics={},errors=[],outputs=[],review="pending")
}


def digest(path):
    h=sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def catalog(folder):
    records={}
    def visit(directory):
        if redirected(directory):
            raise ValueError("Redirected directory")
        for p in sorted(directory.iterdir()):
            if redirected(p):
                raise ValueError("Redirected file")
            if p.is_dir():
                visit(p)
            elif p.is_file() and p.name!='.gitkeep':
                records[p.relative_to(ROOT).as_posix()]=dict(bytes=p.stat().st_size,sha256=digest(p))
    visit(folder)
    return dict(algorithm='sha256',files=records,inventory_sha256=sha256(
        json.dumps(records,sort_keys=True,separators=(',',':')).encode()).hexdigest())


def write_once(path,data):
    blob=json.dumps(data,sort_keys=True,indent=2).encode()
    if path.exists():
        if redirected(path) or path.read_bytes()!=blob:
            raise FileExistsError('Preserve existing evidence and choose a new version')
    else:
        with path.open('xb') as f:f.write(blob)


def main():
    require(d=0.1)
    for path in (WORK,WORK/'datasets',WORK/'datasets/manifests',WORK/'models',WORK/'experiments'):
        if redirected(path) or not path.is_dir():
            raise ValueError('Initialize a dedicated workspace first')
    for name,folder in [('dataset','datasets/manifests'),('model','models'),('experiment','experiments')]:
        write_once(WORK/folder/(name+'.template.json'),TEMPLATES[name])
    data=catalog(ROOT/'data')
    data['review_references']=['docs/HISTORICAL_SOURCE.json','docs/DISEASE_SOURCES.json',
        'docs/RAG_SOURCE_VERIFICATION.md','data/processed/images/splits.json','data/raw/**/*.manifest.json']
    data['scope']='Existing inventory only. No new approval for training, redistribution or participant data.'
    models=catalog(ROOT/'models')
    models['scope']='Pinned research artifacts only. Active pointers remain in Project/models.'
    for path,doc in [(WORK/'datasets/manifests/l0-existing.json',data),(WORK/'models/l0-existing.json',models)]:
        write_once(path,doc)
        print(path.parent.name,len(doc['files']),sum(x['bytes'] for x in doc['files'].values()),doc['inventory_sha256'])


if __name__=='__main__':
    main()

