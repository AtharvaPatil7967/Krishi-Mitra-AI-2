"""Pinned newly acquired historical source; bounded download/filter/validation/import."""
import argparse,hashlib,json,sys
from pathlib import Path
from datetime import datetime,timezone
import httpx
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from app.services.preprocessing import clean_records
from app.repositories.ingestion import save_acquisition
TARGETS=['Tomato','Onion','Potato','Cabbage','Brinjal']
REQUIRED=['State','District','Market','Commodity','Variety','Grade','Arrival_Date','Min_Price','Max_Price','Modal_Price']

def convert(row):
    record={k.lower():row[k] for k in REQUIRED}
    record['arrival_date']=row['Arrival_Date'].strftime('%d/%m/%Y')
    return record

def inspect_file(path):
    file=pq.ParquetFile(path)
    if any(c not in file.schema_arrow.names for c in REQUIRED):raise ValueError('Missing historical columns')
    selected=[];minimum=None;maximum=None;mh=0
    for batch in file.iter_batches(batch_size=65536):
        lo=pc.min(batch.column('Arrival_Date')).as_py();hi=pc.max(batch.column('Arrival_Date')).as_py()
        minimum=lo if minimum is None else min(minimum,lo);maximum=hi if maximum is None else max(maximum,hi)
        mask=pc.and_(pc.equal(batch.column('State'),'Maharashtra'),pc.is_in(batch.column('Commodity'),value_set=pa.array(TARGETS)))
        filtered=batch.filter(mask);mh+=filtered.num_rows
        filtered=filtered.filter(pc.equal(filtered.column('District'),'Pune'))
        selected.extend(convert(r) for r in filtered.to_pylist())
    accepted,report=clean_records(selected,'INR_PER_QUINTAL')
    # Conflicting prices for an identical source business key have no revision order.
    groups={}
    for record in accepted:groups.setdefault(record['source_record_key'],[]).append(record)
    conflicts=[r for group in groups.values() if len(group)>1 for r in group]
    if conflicts:
        bad={r['record_hash'] for r in conflicts}
        accepted,new=clean_records([r['raw'] for r in accepted if r['record_hash'] not in bad],'INR_PER_QUINTAL')
        report['quarantine'] += [{'raw':r['raw'],'reason':'conflicting_same_date_prices'} for r in conflicts]
        report.update(accepted_count=len(accepted),rejected_count=report['rejected_count']+len(conflicts),series=new['series'])
    report.update(file_rows=file.metadata.num_rows,file_earliest=str(minimum),file_latest=str(maximum),maharashtra_target_rows=mh,selected_scope='Exact Pune district, five target commodities; market labels retained separately',suspicious_policy='Quarantine zero/negative/invalid-order, >1,000,000 INR/quintal or precision exceeding four decimals; extreme cutoff is an administrative review bound, not a learned outlier rule',conflicting_rows=len(conflicts))
    return selected,accepted,report

def run(download=False,dry_run=False,sample=False):
    config=json.loads((ROOT/'docs/HISTORICAL_SOURCE.json').read_text());reports=[]
    out=ROOT/'data/processed/mandi';out.mkdir(parents=True,exist_ok=True)
    for item in sorted(config['files'],key=lambda x:x['file']):
        path=ROOT/item['file'];path.parent.mkdir(parents=True,exist_ok=True)
        if download and not path.exists():
            with httpx.stream('GET',item['url'],follow_redirects=True,timeout=60) as response:
                response.raise_for_status()
                temp=path.with_suffix('.partial')
                with temp.open('wb') as file:
                    for block in response.iter_bytes():file.write(block)
                if hashlib.sha256(temp.read_bytes()).hexdigest()!=item['sha256']:raise ValueError('Checksum failed')
                temp.replace(path)
                path.with_suffix('.download.json').write_text(json.dumps({'url':item['url'],'revision':config['revision'],'fetched_at':datetime.now(timezone.utc).isoformat(),'sha256':item['sha256'],'bytes':path.stat().st_size,'license':config['license'],'attribution':config['attribution']},indent=2))
        if hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:raise ValueError('Checksum failed: '+str(path))
        selected,accepted,report=inspect_file(path)
        if sample:
            selected=selected[:10];accepted,report=clean_records(selected,config['unit'])
        report['file']=path.name;report['sha256']=item['sha256']
        name=path.stem+('-sample' if sample else '')
        (out/(name+'.quality.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
        if not dry_run:
            dates=sorted(r['observed_on'] for r in accepted)
            save_acquisition('AGMARKNET historical mirror (HF)', 'https://huggingface.co/datasets/'+config['dataset'], config['license']+'; '+config['attribution'], {'records':selected}, {'file_url':item['url'],'revision':config['revision'],'file_sha256':item['sha256'],'raw_file':str(path.relative_to(ROOT)),'unit_evidence':'upstream Kaggle description','transform':'Pune district filter; no interpolation; exact market/variety/grade identities'},'mandi',(dates[0] if dates else None,dates[-1] if dates else None),accepted,report)
        reports.append({k:report.get(k) for k in ['file','file_rows','file_earliest','file_latest','raw_count','accepted_count','rejected_count','duplicates','conflicting_rows']})
        print(json.dumps(reports[-1]),flush=True)
    (out/'import-summary.json').write_text(json.dumps(reports,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--download',action='store_true');parser.add_argument('--dry-run',action='store_true');parser.add_argument('--sample',action='store_true');args=parser.parse_args();run(args.download,args.dry_run,args.sample)
