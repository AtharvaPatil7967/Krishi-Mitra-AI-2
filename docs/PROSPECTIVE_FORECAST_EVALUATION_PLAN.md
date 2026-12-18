# Prospective forecast evaluation

Preserve the [existing locked prospective protocol](ENHANCEMENT_C_PROSPECTIVE_PROTOCOL.md) and [historical backtests](FORECAST_BACKTEST_EVALUATION.md). The historical champion remains replay-only. No historical challenger cleared promotion. The published-only view has zero records and supports no new paired issues.

1. Confirm approval, observed and received dates, source revision, price unit INR per quintal and exact market, commodity, variety and grade. Preserve original hashes and receipt times. Quarantine missing, delayed or conflicting inputs for review.
2. Require seven distinct eligible available reports before paired baseline issuance. Freeze exact series, origin cutoff, horizon, model and feature versions, paired baseline, predictions, uncertainty, target date and issuance time in an immutable issue ledger. Store corrections as linked revisions. Never reconstruct a missing historical issue after the target arrives.
3. Follow at least 90 calendar days and accumulate at least 30 paired exact targets for each evaluated series and horizon. Score only matching reports available under the locked receipt rules. Count late, missing and corrected observations explicitly. No interpolation or pooling sparse groups to qualify.
4. Compare paired MAE, bias, interval coverage, availability and stability against the preregistered baselines. Preserve failed series and drift evidence. Require independent review of the existing thresholds and separate activation authority. The 28-day horizon requires its own prospective preregistration.



## Phase K Part 2 · 17 December 2026

The immutable baseline ledger retains last and mean-seven issues. scripts/k2_ledger.py adds a research-only same-clock interval companion tested with synthetic SQLite data, rejecting invalid bounds and duplicate issues and matching one exact target. Real baseline intervals remain unavailable. This fixture provides zero prospective evidence. Keep the 90-day and 30-pair gates independently enforced before review.
