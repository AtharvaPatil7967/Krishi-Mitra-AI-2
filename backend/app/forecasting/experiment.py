import json,hashlib,platform,importlib.metadata
from pathlib import Path
from datetime import datetime,timezone
from uuid import uuid4
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from xgboost import XGBRegressor
from catboost import CatBoostRegressor
from app.forecasting.features import features,samples,partition,baseline,NAMES
from app.forecasting.data import load,CANDIDATES
ROOT=Path(__file__).resolve().parents[3]

def metrics(actual,predicted):
    a=np.asarray(actual);p=np.asarray(predicted);error=a-p
    return {'n':len(a),'mae':float(np.abs(error).mean()),'rmse':float(np.sqrt((error**2).mean())),'smape':float((200*np.abs(error)/np.maximum(np.abs(a)+np.abs(p),1e-9)).mean())}

def models():
    return {'ridge':make_pipeline(StandardScaler(),Ridge(alpha=10)),'xgboost':XGBRegressor(n_estimators=120,max_depth=3,learning_rate=.04,subsample=1,colsample_bytree=1,random_state=42,n_jobs=2,objective='reg:squarederror'),'catboost':CatBoostRegressor(iterations=120,depth=3,learning_rate=.04,random_seed=42,thread_count=2,verbose=False,allow_writing_files=False)}

def fit_predict(model,train,rows):
    model.fit(np.array([r['x'] for r in train]),np.array([r['y'] for r in train]))
    return np.maximum(0,model.predict(np.array([r['x'] for r in rows])))

def save_model(model,name,path):
    if name=='ridge':
        scaler,ridge=model.steps[0][1],model.steps[1][1]
        data={'kind':'ridge','mean':scaler.mean_.tolist(),'scale':scaler.scale_.tolist(),'coef':ridge.coef_.tolist(),'intercept':float(ridge.intercept_)}
        path=path.with_suffix('.json');path.write_text(json.dumps(data))
    elif name in ['xgboost','catboost']:
        path=path.with_suffix('.json' if name=='xgboost' else '.cbm');model.save_model(str(path))
    else:
        path=path.with_suffix('.json');path.write_text(json.dumps({'kind':name}))
    return path.name

def run():
    run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid4().hex[:8]
    folder=ROOT/'models/forecasting'/run_id;folder.mkdir(parents=True)
    registry={'version':run_id,'created_at':datetime.now(timezone.utc).isoformat(),'historical_only':True,'features':NAMES,'entries':[],'series_audits':[],'feature_schema':NAMES,'hyperparameters':{'ridge':{'alpha':10,'scaler':'train-fitted StandardScaler'},'xgboost':{'n_estimators':120,'max_depth':3,'learning_rate':.04,'seed':42,'n_jobs':2},'catboost':{'iterations':120,'depth':3,'learning_rate':.04,'seed':42,'thread_count':2}},'packages':{n:importlib.metadata.version(n) for n in ['numpy','pandas','scikit-learn','xgboost','catboost']}}
    for candidate in CANDIDATES:
        raw=load(candidate);series={r['observed_on']:float(r['modal']) for r in raw};dates=sorted(series);validation_start=dates[int(len(dates)*.7)];test_start=dates[int(len(dates)*.85)]
        audit={'identity':candidate,'n':len(raw),'earliest':str(dates[0]),'latest':str(dates[-1]),'missing_calendar_dates':(dates[-1]-dates[0]).days+1-len(raw),'max_gap_days':max((b-a).days for a,b in zip(dates,dates[1:])),'price_min':min(float(r['minimum']) for r in raw),'price_max':max(float(r['maximum']) for r in raw),'modal_min':min(series.values()),'modal_max':max(series.values()),'over_50_percent_changes':sum(abs(series[b]/series[a]-1)>.5 for a,b in zip(dates,dates[1:])),'validation_start':str(validation_start),'test_start':str(test_start),'non_trading_days':'unverified; missing dates not filled'}
        registry['series_audits'].append(audit)
        snapshot=[{**{k:str(r[k]) for k in ['id','commodity_id','market_id','variety_id','grade','observed_on','modal','source_id','collected_at','url','license']},'minimum':str(r['minimum']),'maximum':str(r['maximum'])} for r in raw]
        datafile=candidate[0]+'-data.json';(folder/datafile).write_text(json.dumps(snapshot,indent=2));datahash=hashlib.sha256((folder/datafile).read_bytes()).hexdigest()
        for horizon in [1,3,7,14]:
            rows,missing=samples(series,horizon);train,valid,test=partition(rows,validation_start,test_start)
            if min(len(train),len(valid),len(test))<40:raise ValueError('Insufficient chronological samples')
            basenames=['last','mean7','seasonal365'];validation={};test_scores={};predictions={};saved={}
            # Every model is selected only on validation; test used once after selection.
            for name in basenames:
                predictions[name]=[baseline(series,r['origin'],horizon,name) for r in test]
                pairs=[(r['y'],baseline(series,r['origin'],horizon,name)) for r in valid];pairs=[(a,p) for a,p in pairs if p is not None]
                validation[name]=metrics(*zip(*pairs)) if pairs else None
            for name,model in models().items():
                predicted=fit_predict(model,train,valid);validation[name]=metrics([r['y'] for r in valid],predicted)
            # Prefer comparable full-coverage models for selection; seasonal is diagnostic if partial.
            eligible=[name for name in validation if validation[name] and validation[name]['n']==len(valid)]
            selected=min(eligible,key=lambda name:validation[name]['mae'])
            refit=[r for r in rows if r['target']<test_start]
            for name,model in models().items():
                predictions[name]=fit_predict(model,refit,test).tolist()
                saved[name]=save_model(model,name,folder/(candidate[0]+'-'+str(horizon)+'-'+name))
            for name in basenames:saved[name]=save_model(None,name,folder/(candidate[0]+'-'+str(horizon)+'-'+name))
            for name,pred in predictions.items():
                pairs=[(r['y'],p) for r,p in zip(test,pred) if p is not None];test_scores[name]=metrics(*zip(*pairs)) if pairs else None
            records=[{'origin':str(r['origin']),'target':str(r['target']),'actual':r['y'],'predictions':{name:predictions[name][i] for name in predictions}} for i,r in enumerate(test)]
            possible=sum(d>=test_start and d+__import__('datetime').timedelta(days=horizon)<=dates[-1] for d in dates)
            coverage=len(test)/possible if possible else 0
            entry={'commodity_id':str(raw[0]['commodity_id']),'market_id':str(raw[0]['market_id']),'variety_id':str(raw[0]['variety_id']),'grade':candidate[3],'identity':candidate,'horizon':horizon,'evaluation_id':str(uuid4()),'selected':selected,'artifacts':saved,'validation_metrics':validation,'test_metrics':test_scores,'supported':len(test)>=40 and coverage>=.6 and test_scores[selected]['mae']<=test_scores['last']['mae'],'coverage':{'evaluated':len(test),'eligible_origin_count':possible,'fraction':coverage,'missing_targets':missing},'boundaries':{'validation_start':str(validation_start),'test_start':str(test_start),'train_target_max':str(max(r['target'] for r in train)),'refit_target_max':str(max(r['target'] for r in refit)),'train_n':len(train),'validation_n':len(valid),'test_n':len(test),'train_origin_min':str(train[0]['origin']),'train_origin_max':str(train[-1]['origin']),'validation_origin_min':str(valid[0]['origin']),'validation_origin_max':str(valid[-1]['origin']),'test_origin_min':str(test[0]['origin']),'test_origin_max':str(test[-1]['origin'])},'snapshot':datafile,'data_sha256':datahash,'backtest':records,'source':snapshot[-1]}
            registry['entries'].append(entry)
            print(candidate[0],horizon,'selected',selected,'test MAE',round(test_scores[selected]['mae'],2),flush=True)
    registry['checksums']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.is_file()}
    (folder/'registry.json').write_text(json.dumps(registry,indent=2,allow_nan=False))
    pointer={'run':run_id,'registry_sha256':hashlib.sha256((folder/'registry.json').read_bytes()).hexdigest()}
    (ROOT/'models/forecasting/active.json').write_text(json.dumps(pointer))
    (ROOT/'docs/FORECAST_RUN.json').write_text(json.dumps(pointer,indent=2))
    return folder
