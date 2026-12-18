import sys,json,hashlib
from pathlib import Path
from datetime import date
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.forecasting.service import registry
from app.forecasting.experiment import metrics
folder,reg=registry();figdir=ROOT/'docs/figures/forecasting';figdir.mkdir(parents=True,exist_ok=True)
summary=[];detail=[];common=[]
for entry in reg['entries']:
    for name,score in entry['test_metrics'].items():
        if score:detail.append({'commodity':entry['identity'][0],'horizon':entry['horizon'],'model':name,**score,'validation_mae':entry['validation_metrics'][name]['mae'] if entry['validation_metrics'][name] else None,'selected':name==entry['selected']})
    records=entry['backtest'];subset=[r for r in records if all(v is not None for v in r['predictions'].values())]
    for name in entry['artifacts']:
        if subset:common.append({'commodity':entry['identity'][0],'horizon':entry['horizon'],'model':name,**metrics([r['actual'] for r in subset],[r['predictions'][name] for r in subset])})
    summary.append({'commodity':entry['identity'][0],'horizon':entry['horizon'],'model':entry['selected'],**entry['test_metrics'][entry['selected']],'coverage':entry['coverage']['fraction'],'eligible_origins':entry['coverage']['eligible_origin_count'],'last_mae':entry['test_metrics']['last']['mae'],'supported':entry['supported']})
frame=pd.DataFrame(detail);selected=pd.DataFrame(summary);frame.to_csv(ROOT/'docs/FORECAST_METRICS.csv',index=False);pd.DataFrame(common).to_csv(ROOT/'docs/FORECAST_COMMON_METRICS.csv',index=False)
text='# Historical forecasting evaluation - 18 November 2026\n\nRun '+folder.name+'. Real held-out source observations only; metrics in INR/quintal except sMAPE (%). Selection uses validation MAE only, not final test ranking. Fixed-origin rolling evaluation: each test date uses only observations through its origin; models are frozen before the test block. No model is retrained on test labels.\n\n'
text+='## Data audit\n\n| Series | N | Dates | Missing calendar days | Max gap | Modal min/max | Changes >50% |\n|---|---|---|---|---|---|---|\n'
for a in reg['series_audits']:text+=f"| {' / '.join(a['identity'])} | {a['n']} | {a['earliest']} to {a['latest']} | {a['missing_calendar_dates']} | {a['max_gap_days']} | {a['modal_min']:.2f}/{a['modal_max']:.2f} | {a['over_50_percent_changes']} |\n"
text+='\nDuplicate dates are rejected by the loader; none occurred. These gaps cannot be certified as non-trading days. Sudden changes are measured, not removed. Units and source: pinned newly acquired GODL-declared AGMARKNET mirror, provenance and checksum manifest from Stage 3.\n\n## Selected models: final test results\n\n| Series | Days | Validation selection | N | Coverage | MAE | RMSE | sMAPE % | Last baseline MAE | Supported |\n|---|---|---|---|---|---|---|---|---|---|\n'
for r in summary:text+=f"| {r['commodity']} | {r['horizon']} | {r['model']} | {r['n']} | {r['coverage']:.1%} | {r['mae']:.2f} | {r['rmse']:.2f} | {r['smape']:.2f} | {r['last_mae']:.2f} | {r['supported']} |\n"
text+='\nSupport requires >=40 labels, >=60% eligible observed-origin coverage and selected-model test MAE no worse than last-price. This is an exploratory post-evaluation withholding gate, not a preregistered accuracy guarantee. It never changes model selection or refits on test labels. All other commodity/market/variety/grade combinations are unsupported. No live forecasts; no intervals. Higher horizon errors and poor brinjal results remain explicit. A validation-selected model can lose to last-price on final test; do not switch winners after seeing that test.\n\n## Every baseline and ML model\n\n| Series | Days | Model | Validation MAE | Test N | Test MAE | Test RMSE | Test sMAPE |\n|---|---|---|---|---|---|---|---|\n'
for r in detail:text+=f"| {r['commodity']} | {r['horizon']} | {r['model']} | {r['validation_mae']:.2f} | {r['n']} | {r['mae']:.2f} | {r['rmse']:.2f} | {r['smape']:.2f} |\n"
text+='\nAnnual seasonal baseline only predicts when exact target-minus-365 date is observed. Its N may differ; use FORECAST_COMMON_METRICS.csv for strictly identical complete-case comparisons across all six methods. Full scores are in FORECAST_METRICS.csv. sMAPE may be unstable near zero and is not a percent accuracy. Horizon target coverage excludes origins whose target lies beyond the acquired series, includes missing target days inside that span, and never substitutes the next trading record. All missing target pairs are retained in the ignored registry.\n\n## Exact boundaries and purging\n\n'
for entry in reg['entries']:text+='- '+entry['identity'][0]+' h='+str(entry['horizon'])+': '+json.dumps(entry['boundaries'])+'\n'
text+='\n70/15/15 cutoffs are set using ordered observed dates, not random splits. Training rows whose targets reach validation are excluded; refit targets must be strictly earlier than first test origin. Selection/tuning has no final test access. Plots: figures/forecasting/. Saved per-origin actual/predictions remain in ignored model registry.\n'
(ROOT/'docs/FORECASTING_EVALUATION.md').write_text(text,encoding='utf-8')
plt.rcParams.update({'figure.dpi':130,'font.size':10})
def save(name):plt.tight_layout();plt.savefig(figdir/name);plt.close()
data=json.loads((folder/'tomato-data.json').read_text());plt.figure(figsize=(10,4));plt.plot(pd.to_datetime([r['observed_on'] for r in data]),[float(r['modal']) for r in data]);plt.ylabel('Modal price (INR/quintal)');plt.title('Tomato / Pune (Pimpri) / Local / FAQ - historical observations');save('history.png')
e=next(e for e in reg['entries'] if e['identity'][0]=='tomato' and e['horizon']==7);records=e['backtest'];x=pd.to_datetime([r['target'] for r in records]);actual=[r['actual'] for r in records];pred=[r['predictions'][e['selected']] for r in records]
plt.figure(figsize=(10,4));plt.plot(x,actual,label='Observed');plt.plot(x,pred,label='7-day '+e['selected']);plt.ylabel('INR/quintal');plt.title('Held-out actual versus prediction - tomato');plt.legend();save('actual-predicted.png')
plt.figure(figsize=(9,4));v=frame[(frame.commodity=='tomato')&(frame.horizon==7)];plt.bar(v.model,v.mae);plt.ylabel('MAE (INR/quintal)');plt.title('Tomato 7-day test comparison (see CSV for sample counts)');save('models.png')
plt.figure(figsize=(9,4))
for crop,g in selected.groupby('commodity'):plt.plot(g.horizon,g.mae,marker='o',label=crop)
plt.xticks([1,3,7,14]);plt.xlabel('Calendar-day horizon');plt.ylabel('MAE (INR/quintal)');plt.title('Validation-selected approaches: final test errors');plt.legend();save('horizon-errors.png')
plt.figure(figsize=(10,4));plt.plot(x,pd.Series(np.abs(np.array(actual)-pred)).rolling(14,min_periods=1).mean());plt.ylabel('14 evaluated-origin mean absolute error');plt.title('Tomato 7-day rolling test error (model frozen before test)');save('rolling-backtest.png')
print(selected.to_string(index=False))
