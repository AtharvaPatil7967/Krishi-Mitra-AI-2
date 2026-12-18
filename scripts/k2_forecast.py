"""Rebuild paired historical samples and compare prequential prediction intervals."""
from datetime import date,timedelta
import math
import re
from time import perf_counter
from k2_common import ROOT,OUT,STUDY,read,digest,experiment
import run_market_research as g
import numpy as np
import pandas as pd

data=g.data


def radius(errors):
    rank=min(len(errors),math.ceil(.9*(len(errors)+1)))
    return float(np.partition(errors,rank-1)[rank-1])


def intervals(rows,predicted,radii):
    low=np.maximum(0,predicted-radii)
    high=predicted+radii
    miss=np.maximum(0,np.maximum(low-rows.actual.to_numpy(),rows.actual.to_numpy()-high))
    return dict(coverage=float(np.mean(miss==0)),width=float(np.mean(high-low)),
                score=float(np.mean(high-low+20*miss)))


def run():
    log=(ROOT/'.local/k2-full.log').read_text(encoding='utf-8-sig')
    path=ROOT/'.local/staging'/re.search('Research archive ([a-f0-9]{32})',log)[1]/'research-archive.json'
    rows=read(path)
    for row in rows:
        row['observed_on']=date.fromisoformat(row['observed_on'])
    profile,series=data.profile(rows)
    assert len(series)==38 and profile['rows']==35479
    archive=read(STUDY/'study.json')
    assert digest(STUDY/'final_predictions.csv')==archive['predictions_sha256']
    saved=pd.read_csv(STUDY/'final_predictions.csv')
    legacy=g.compare_legacy(OUT)
    results={}
    records,gaps=data.make_rows(series)
    frame=pd.DataFrame(records)
    scales=data.scale_by_series(series,data.CALIBRATION_START)
    for h in data.HORIZONS:
        prev=archive['horizons'][str(h)]
        method=prev['selected']
        cohort=frame[frame.horizon==h]
        train,cal=data.partition(cohort,data.CALIBRATION_START,data.FINAL_START)
        _,test=data.partition(cohort,data.FINAL_START,data.FINAL_END)
        test=test.reset_index(drop=True)
        assert train.target.max()<cal.origin.min() and cal.target.max()<test.origin.min()
        reference=saved[saved.horizon==h].reset_index(drop=True)
        for key in ('series','origin','target','actual','last'):
            assert list(test[key].astype(str))==list(reference[key].astype(str)),key
        assert all(t-o==timedelta(days=h) for t,o in zip(test.target,test.origin))
        perf={}
        preds={}
        for name in (*g.BASELINES,*g.CONFIGS):
            start=perf_counter()
            model=g.train(name,train)
            fitted=perf_counter()
            preds[name]=g.predict(name,model,test)
            perf[name]=dict(fit_ms=(fitted-start)*1000,batch_ms=(perf_counter()-fitted)*1000)
            np.testing.assert_allclose(preds[name],reference[name],rtol=1e-6,atol=1e-5,equal_nan=True)
            if name==method:
                errors=np.abs(cal.actual.to_numpy()-g.predict(name,model,cal))
        fixed=radius(errors)
        assert abs(fixed-prev['radius'])<.001
        change=float(cal.change_1.abs().quantile(.75))
        history=pd.concat([cal,test],ignore_index=True)
        pool=np.concatenate([errors,abs(test.actual.to_numpy()-preds[method])])
        recent=np.empty(len(test))
        conditional=np.empty(len(test))
        for day,group in test.groupby('origin'):
            prior=(history.target<day)&(history.target>=day-timedelta(days=45))
            assert history.target[prior].max()<day and prior.sum()>=75
            recent[group.index]=radius(pool[prior])
            for high,part in group.groupby(group.change_1.abs()>=change):
                subset=prior&((history.change_1.abs()>=change)==high)
                conditional[part.index]=radius(pool[subset]) if subset.sum()>=75 else recent[part.index]
        bands=dict(fixed=np.full(len(test),fixed),rolling=recent,conditional=conditional)
        def summarize(group):
            ix=group.index
            return dict(n=len(ix),metrics={n:g.metrics(group,p[ix],scales) for n,p in preds.items()},
                intervals={n:intervals(group,preds[method][ix],w[ix]) for n,w in bands.items()})
        groups={}
        for key,col in dict(series=test.series,market=test.market,crop=test.crop,
                volatile=(test.actual-test['last']).abs()>=prev['volatility_threshold'],
                gap=test.previous_reporting_gap>1,month=test.target_month,
                sparse=test.series.map(train.series.value_counts())<365,
                seasonal=np.isfinite(preds['seasonal365'])).items():
            groups[key]={str(v):summarize(part) for v,part in test.groupby(col)}
        overall=summarize(test)
        beats=sum(s['metrics']['last']['mae']<s['metrics'][method]['mae'] for s in groups['series'].values())
        results[str(h)]=dict(selected=method,development=prev['development'],training=len(train),calibration=len(cal),
            fixed=fixed,missing=prev['missing'],last_wins=beats,performance=perf,groups=groups,**overall)
        print(h,method,len(test),beats,flush=True)
    assert sum(r['n'] for r in results.values())==len(saved)==9825
    return dict(archive_sha256=digest(path),study_sha256=digest(STUDY/'study.json'),legacy=legacy['compared_predictions'],
        max_delta=legacy['maximum_absolute_delta'],horizons=results,features=archive['features'])


if __name__=='__main__':
    experiment('forecast',run)

