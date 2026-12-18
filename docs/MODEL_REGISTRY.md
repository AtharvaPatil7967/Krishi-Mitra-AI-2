# Model registry - Stage 4

Active run: 20261117T194519Z-9cff0989. Tracked pointer: FORECAST_RUN.json; model data/weights are excluded from Git under models/forecasting/. Run-level registry SHA-256 is checked against active.json; each snapshot/artifact is hash-checked and path-contained before loading. Only project-local trusted artifacts; no pickle or remote uploads. Ridge scaler/coefficient parameters and baselines use JSON; XGBoost uses native JSON, CatBoost CBM. All six methods were saved for audit, and 120 loaded-artifact/test-prediction checks passed.

Files per run: registry.json; five source data snapshots; 120 model artifacts (six methods x four horizons x five series). Registry retains exact IDs, grade, horizons, features, hyperparameters, package versions, code hashes, source references/checksums, split/target boundaries, model selection, evaluation UUIDs, all test metrics, missing targets and per-origin predictions/actuals. Saved test models only use refit targets before test start, not all historical data. Baselines have no fitted parameters; inference uses the same observed past.

| Exact series | Supported historical replay horizons |
|---|---|
| tomato / Pune (Pimpri) / local / FAQ | 1, 3, 7 |
| onion / Pune (Manjri) / local / FAQ | 1, 3 |
| potato / Pune (Manjri) / other / FAQ | 1 |
| cabbage / Pune (Pimpri) / other / FAQ | 1, 14 |
| brinjal / Pune (Manjri) / other / FAQ | 1, 3, 14 |

Unsupported entries retain artifacts/metrics for audit; API rejects them. No claim of universal supported range, live readiness or calibrated intervals. Records/metadata reside in local registry, not the future PostgreSQL forecast/evaluation tables (not migrated in this stage). evaluation_id identifies a registry entry and forecast_id identifies deterministic historical replay, not an inserted SQL row. Source registry/price rows remain PostgreSQL authoritative.
