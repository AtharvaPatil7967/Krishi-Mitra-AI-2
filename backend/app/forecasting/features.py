"""Reporting-observation features with exact calendar-day target alignment."""
from datetime import timedelta
import numpy as np
NAMES=['last','lag_obs_1','lag_obs_6','lag_obs_13','lag_obs_27','mean7','std7','mean14','std14','mean28','std28','change1','change7','last_gap_days','target_weekday','target_month','year_sin','year_cos']

def features(series,origin,horizon):
    past=sorted((d,float(v)) for d,v in series.items() if d<=origin)
    if len(past)<28 or past[-1][0]!=origin:raise ValueError('Need observed origin and 28 past observations')
    values=np.array([v for d,v in past]);target=origin+timedelta(days=horizon)
    result=[values[-1],values[-2],values[-7],values[-14],values[-28]]
    for n in [7,14,28]:result.extend([values[-n:].mean(),values[-n:].std()])
    result.extend([values[-1]-values[-2],values[-1]-values[-8],(past[-1][0]-past[-2][0]).days,target.weekday(),target.month,np.sin(2*np.pi*target.timetuple().tm_yday/365.25),np.cos(2*np.pi*target.timetuple().tm_yday/365.25)])
    return np.asarray(result,dtype=float)

def samples(series,horizon):
    rows=[];missing=[]
    for origin in sorted(series)[27:]:
        target=origin+timedelta(days=horizon)
        if target not in series:missing.append({'origin':str(origin),'target':str(target)});continue
        rows.append(dict(origin=origin,target=target,x=features(series,origin,horizon),y=float(series[target])))
    return rows,missing

def partition(rows,validation_start,test_start):
    # Purge targets crossing boundaries, not merely origin rows.
    train=[r for r in rows if r['target']<validation_start]
    valid=[r for r in rows if validation_start<=r['origin']<test_start and r['target']<test_start]
    test=[r for r in rows if r['origin']>=test_start]
    return train,valid,test

def baseline(series,origin,horizon,name):
    past=sorted((d,float(v)) for d,v in series.items() if d<=origin)
    if name=='last':return past[-1][1]
    if name=='mean7':return float(np.mean([v for d,v in past[-7:]]))
    if name=='seasonal365':
        d=origin+timedelta(days=horizon-365)
        return float(series[d]) if d<=origin and d in series else None
    raise ValueError('Unknown baseline')
