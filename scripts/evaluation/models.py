from datetime import date, timedelta
from math import isclose
from statistics import mean

from .evidence import ROOT, digest, source

def forecasts(s):
    from app.forecasting.experiment import metrics
    from app.forecasting.service import checked, registry
    folder,reg=registry()
    version=reg['version']
    path=(folder/'registry.json').relative_to(ROOT).as_posix()
    source(s,path,reg['created_at'][:10],version,'Chronological Pune-area held-out targets','predictive accuracy')
    for name in reg['checksums']:
        checked(folder,name,reg['checksums'])
    comparisons=[]; traces=[]; choices=[]
    for entry in reg['entries']:
        label=' / '.join(entry['identity'])
        h=entry['horizon']; selected=entry['selected']; rows=entry['backtest']
        context=f'{label} · {h}d'
        cutoff=entry['boundaries']['test_start']
        if entry['boundaries']['refit_target_max']>=cutoff:
            raise ValueError('Chronological boundary mismatch')
        for row in rows:
            if row['origin']<cutoff or date.fromisoformat(row['origin'])+timedelta(days=h)!=date.fromisoformat(row['target']):
                raise ValueError('Incorrect test date')
            traces.append([label,h,row['origin'],row['target'],row['actual'],row['predictions'][selected],selected])
        cov=entry['coverage']
        s.ratio('coverage',cov['evaluated'],cov['eligible_origin_count'],'historical replay',path,context)
        choices.append([label,h,selected,'Supported' if entry['supported'] else 'Withheld',cov['evaluated'],cov['eligible_origin_count']])
        for method,saved in entry['test_metrics'].items():
            pairs=[(row['actual'],row['predictions'][method]) for row in rows if row['predictions'][method] is not None]
            result=metrics(*zip(*pairs))
            if any(not isclose(result[k],v,rel_tol=1e-6,abs_tol=1e-5) for k,v in saved.items()):
                raise ValueError('Saved backtest scores disagree')
            comparisons.append([label,h,method,result['n'],result['mae'],result['rmse'],result['smape']])
            for k in ('mae','rmse','smape'):
                s.metric('sMAPE' if k=='smape' else k.upper(),result[k],'historical replay',path,result['n'],f'{context} · {method}')
    s.table('Replay eligibility',['Exact series','Days','Selected','Gate','Evaluated','Eligible origins'],choices,path)
    s.table('Method comparison',['Exact series','Days','Method','Targets','MAE','RMSE','sMAPE (%)'],comparisons,path)
    s.table('Dated predictions',['Exact series','Days','Origin','Target','Actual','Predicted','Selected'],traces,path)
    s.metric('live forecast accuracy',None,'historical replay',path,status='not evaluated')

def disease(s):
    from app.vision.service import artifact_files
    folder,m=artifact_files()
    run=m['version']; day='2026-11-18'
    path=(folder/'metadata.json').relative_to(ROOT).as_posix()
    source(s,path,day,run,'PlantVillage and matched PlantDoc held-out images','classification quality')
    if digest((ROOT/'data/processed/images/splits.json').read_bytes())!=m['dataset_manifest_sha256']:
        raise ValueError('Split manifest changed')
    svc='docs/DISEASE_SERVICE_EVALUATION.json'
    service=source(s,svc,day,run,'Final service with supplied supported crop','classification quality')['results']
    cal='docs/DISEASE_CALIBRATION.json'
    calibration=source(s,cal,day,run,'Raw softmax diagnostic','classification quality')
    for split,scope in [('test','internal PlantVillage'),('external','external PlantDoc')]:
        raw=m[split]['raw']; matrix=raw['confusion_matrix']; classes=raw['classes']
        n=sum(map(sum,matrix)); hits=sum(row[i] for i,row in enumerate(matrix))
        if n!=service[split]['n'] or not isclose(hits/n,raw['accuracy']): raise ValueError('Split size mismatch')
        s.ratio('accuracy',hits,n,scope,path)
        supported=[classes[k] for k in m['classes'] if classes[k]['support']]
        for metric,key in [('macro precision','precision'),('macro recall','recall'),('macro F1','f1-score')]:
            s.metric(metric,mean(row[key] for row in supported),scope,path,n,f'{len(supported)} reference labels')
        s.table(scope+' confusion matrix',['Reference / prediction',*m['classes']],[[label,*row] for label,row in zip(m['classes'],matrix)],path)
        s.table(scope+' class scores',['Class','Precision','Recall','F1','Support'],
                [[k,*[classes[k][x] for x in ('precision','recall','f1-score','support')]] for k in m['classes']],path)
        accepted=service[split]['accepted']
        s.ratio('coverage',accepted,n,scope,svc)
        s.ratio('selective accuracy',service[split]['correct'],accepted,scope,svc)
    for split,scope in [('test','internal PlantVillage'),('external','external PlantDoc'),('validation','validation diagnostic')]:
        item=calibration[split]
        s.metric('ECE',item['ECE_10_bins'],scope,cal,item['n'],'10-bin diagnostic')
        s.metric('Brier',item['multiclass_brier'],scope,cal,item['n'],'multiclass diagnostic')
    neg=service['unsupported_test']
    s.ratio('false acceptance',neg['accepted'],neg['n'],'unsupported crops',svc)
    for stat in ('median','p95'):
        s.metric(stat+' latency',m['latency_ms'][stat],'internal PlantVillage',path,m['latency_ms']['n'],'Warm CPU decode and inference')
    s.metric('field diagnostic accuracy',None,'external PlantDoc',path,status='not evaluated')
