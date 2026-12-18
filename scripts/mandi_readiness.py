"""Measured series report only; does not train or assert supported horizons."""
import sys,json
from pathlib import Path
from datetime import date,datetime,timedelta,timezone
from collections import defaultdict,Counter
from sqlalchemy import select
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.repositories.database import engine
from app.repositories import tables as t

def summarize(rows):
    groups=defaultdict(list)
    for row in rows:groups[(row['commodity'],row['market'],row['variety'] or 'UNKNOWN',row['grade'] or 'UNKNOWN')].append(row['observed_on'])
    parent_varieties=defaultdict(set);parent_grades=defaultdict(set)
    for row in rows:
        key=(row['commodity'],row['market']);parent_varieties[key].add(row['variety']);parent_grades[key].add(row['grade'])
    results=[]
    for (crop,market,variety,grade),values in groups.items():
        dates=sorted(set(values));span=(dates[-1]-dates[0]).days+1;date_set=set(dates)
        n=len(dates);train=dates[:int(n*.7)];valid=dates[int(n*.7):int(n*.85)];test=dates[int(n*.85):]
        gaps=[(b-a).days for a,b in zip(dates,dates[1:])]
        target_pairs={str(h):sum(d+timedelta(days=h) in date_set for d in dates) for h in [1,3,7,14]}
        candidate=n>=400 and span>=540 and len(valid)>=60 and len(test)>=60
        results.append(dict(commodity=crop,market=market,variety=variety,grade=grade,observations=len(values),unique_dates=n,earliest=str(dates[0]),latest=str(dates[-1]),span_days=span,missing_calendar_dates=span-n,reporting_fraction=round(n/span,4),max_gap_days=max(gaps,default=0),distinct_varieties=1,distinct_grades=1,market_commodity_variety_count=len(parent_varieties[(crop,market)]),market_commodity_grade_count=len(parent_grades[(crop,market)]),nonoverlapping_30day_periods=span//30,usable_30day_periods=sum(sum(1 for d in dates if start<=d<start+timedelta(days=30))>=20 for start in [dates[0]+timedelta(days=30*k) for k in range(span//30)]),train_observations=len(train),validation_observations=len(valid),test_observations=len(test),train_window=[str(train[0]),str(train[-1])] if train else None,validation_window=[str(valid[0]),str(valid[-1])] if valid else None,test_window=[str(test[0]),str(test[-1])] if test else None,available_calendar_target_pairs=target_pairs,baseline_experiment_candidate=candidate,limitations='No verified trading calendar; suffix aliases not merged; historical evaluation only; horizons not validated'))
    return sorted(results,key=lambda x:(not x['baseline_experiment_candidate'],-x['unique_dates']))

def run():
    with engine().connect() as c:
        rows=[dict(r) for r in c.execute(select(t.prices.c.observed_on,t.prices.c.grade,t.commodities.c.name.label('commodity'),t.locations.c.name.label('market'),t.varieties.c.name.label('variety')).join(t.commodities,t.prices.c.commodity_id==t.commodities.c.id).join(t.locations,t.prices.c.market_id==t.locations.c.id).outerjoin(t.varieties,t.prices.c.variety_id==t.varieties.c.id)).mappings()]
    series=summarize(rows);out=ROOT/'data/processed/mandi';out.mkdir(parents=True,exist_ok=True)
    (out/'series-readiness.json').write_text(json.dumps(series,indent=2))
    summary={'stored_observations':len(rows),'series':len(series),'candidate_series':sum(s['baseline_experiment_candidate'] for s in series),'commodities':sorted(set(r['commodity'] for r in rows)),'markets':sorted(set(r['market'] for r in rows)),'earliest':str(min(r['observed_on'] for r in rows)),'latest':str(max(r['observed_on'] for r in rows))}
    (out/'readiness-summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary));print(json.dumps(series[:8],indent=2))
    text='# Mandi forecasting readiness â€” measured, no models trained\n\n'+json.dumps(summary,indent=2)+'\n\nEach row keeps exact market, variety and grade. Alias suffixes are not merged. Candidate gates (400 unique dates, 540-day span, 60 validation and 60 test observations) are screening criteria, not performance claims. Splits shown are chronological 70/15/15 observation counts; Stage 4 must choose frozen date windows and handle market gaps without interpolation. No horizon is validated; evaluate last-observation/seasonal baselines at 1, 3 and 7 calendar days first, and 14 only if target-pair coverage supports it. No live selling recommendation is justified by stale archival data.\n\n'
    text+='| Commodity | Exact market | Variety | Grade | Dates | Span days | Missing days | Max gap | Validation/test | Candidate |\n|---|---|---|---|---|---|---|---|---|---|\n'
    for r in series:text+=f"| {r['commodity']} | {r['market']} | {r['variety']} | {r['grade']} | {r['earliest']}â€“{r['latest']} ({r['unique_dates']}) | {r['span_days']} | {r['missing_calendar_dates']} | {r['max_gap_days']} | {r['validation_observations']}/{r['test_observations']} | {r['baseline_experiment_candidate']} |\n"
    text+='\nDetailed gap/target-pair/split records: ignored data/processed/mandi/series-readiness.json. Calendar absences are unexplained, not automatically holidays. This mirror is already aggregated/processed; original individual transactions and prior cleaning cannot be reconstructed. No price/series interpolation or mixed-market inflation was applied. Latest archive data is not current. Fresh official updates remain blocked by credentials/connectivity/access restrictions.\n'
    (ROOT/'docs/FORECASTING_READINESS.md').write_text(text,encoding='utf-8')
if __name__=='__main__':run()
