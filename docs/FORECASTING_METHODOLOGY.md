# Historical price forecasting methodology - Stage 4

Scope: five exact commodity/market/variety/grade series from existing PostgreSQL only. No new dataset, legacy material, weather predictor or cross-market pooling. Initial tomato/Pune (Pimpri)/Local/FAQ is verified at 710 unique dates, 2023-01-01 through 2025-01-26, 47 missing calendar dates and maximum gap 4 days. These are not certified holidays. Full min/max/modal and >50% change audit is in FORECASTING_EVALUATION.md; no outlier deletion or target interpolation.

Target: modal INR per quintal on origin+h actual calendar days for h in {1,3,7,14}. Origins must themselves be observed. Missing exact target date is logged, never changed to next trading day. Eligible test coverage excludes target dates beyond dataset cutoff but includes interior missing dates. Source acquisition dates are not historic observation availability timestamps; publication/revision-vintage leakage cannot be ruled out with this retrospective mirror, and that limitation remains visible.

Feature schema: 18 values. Last observed price and reporting-observation offsets 1/6/13/27; means and population standard deviations over last 7/14/28 genuine reporting observations including the known origin closing price; price changes from 1 and 7 reporting observations ago; elapsed calendar days since previous observation; known target weekday/month and annual sine/cosine. Offsets are reporting observations, not invented calendar lags. Minimum history 28 observations. Pure features() filters all dates >origin, and the same function is used in training/inference. No future fill, rolling target inclusion, market merging or full-dataset imputation. Predictions are clipped at zero uniformly for ML; this transformation uses no fitted test statistics.

Ordered observed-date cutoffs: first 70% history is initial training, next 15% validation and final 15% test. Models train only on labels strictly before validation start. Validation origins and targets both precede test start; rows with labels crossing boundaries are purged. Select minimum validation MAE among methods with complete validation prediction coverage. Annual seasonal-naive with incomplete coverage is reported diagnostically, not awarded an unfair winner. Hyperparameters are fixed below; no random splits, test-driven parameter search or early stopping.

Baselines: last known price; mean of last seven observations; annual seasonal-naive on exact target-minus-365 date if observed and not later than origin. The latter is a 365-day convention, not a leap-year-adjusted same-date promise. Ridge uses train-fitted StandardScaler and alpha=10. XGBoost uses 120 estimators, depth 3, rate .04, subsample/column sample 1, squared-error loss, seed42, two CPU threads. CatBoost uses 120 iterations, depth3, rate .04, seed42, two CPU threads, no training-file writes. Six methods per horizon, no uncontrolled search.

After selection is frozen, all ML candidates refit using labels strictly before test start (including eligible validation labels) for an honest comparison. Each final test origin produces a prediction with newly observed past features but a model frozen before the test block. This is rolling-origin evaluation with fixed model, not daily retraining. No final-test labels are used in model fitting or selection. Selected model may lose to a baseline on final test; retain the loss, never silently choose the test winner.

Replay withholding gate: >=40 evaluated targets, >=60% eligible-origin target coverage, and selected approach test MAE <=last-price MAE. The last rule is an exploratory post-evaluation service acceptance gate, not preregistered tuning or a guarantee of independent reliability. Failed entries are withheld (422), not retrained/reselected on test. High absolute error can remain even when baseline is beaten; particularly brinjal should not inform actual selling decisions. Test metrics after the gate should be read as exploratory, not a new untouched confirmation sample. No uncertainty intervals/calibration is claimed.

Metrics: MAE and RMSE in INR/quintal; sMAPE=mean(200*abs(y-p)/(abs(y)+abs(p))), numerical zero guard only. sMAPE is not accuracy and can be misleading near zero. Metrics include N and coverage. Partial seasonal results need the complete-case comparison CSV to compare identical rows. Test predictions/actuals per origin, source snapshots, data hashes, boundaries and missing-target records remain in local ignored registry. All method scores, including losses, are published in FORECASTING_EVALUATION.md and CSVs. Five standalone figures cover history, actual/predicted, models, horizons and rolling errors.

Reproduce from Project/ after starting the existing database:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock
.\.venv\Scripts\python.exe scripts\train_forecasting.py
.\.venv\Scripts\python.exe scripts\report_forecasting.py
.\.venv\Scripts\python.exe scripts\verify_forecasting.py
.\.venv\Scripts\python.exe scripts\test_postgres.py
```

Training creates a new unique run directory and retains older runs. Numeric experiments are deterministic under fixed package versions/CPU seed; IDs and run timestamps intentionally differ. Reports follow the active pointer. Feature tests mutate future observations and ensure invariance; purge tests enforce target-date boundaries. Artifact round-trip verification compares native/JSON loaded-model output against saved test predictions. Training and serving are separate modules; serving never trains.
