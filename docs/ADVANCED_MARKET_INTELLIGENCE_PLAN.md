# Advanced market intelligence plan

## Preserved champion

The active forecasting registry is `20261117T194519Z-9cff0989`. It contains 20 historical series/horizon entries across 1, 3, 7 and 14 days, with 11 eligible for historical replay. Selected models across all entries are ridge for nine, last observation for seven and seven-observation mean for four. The archive contains 35,479 rows. The registry already uses observation lags, rolling means, volatility, recent changes, gaps and calendar features. This package does not alter those artifacts.

## Candidate work

Freeze origin, target date, market, commodity, variety, grade, unit and every feature's available-at time. Keep archived FAQ and official Local observations separate. Official intake does not enter modeling until exact units, publication/retention approval, and prospectively available feature lineage are reviewed. Avoid combining series through matching crop and mandi display labels alone.

Expand from existing lags to origin-available rolling medians, momentum and verified seasonality. For arrivals, weather and nearby markets, use reviewed exact identities and documented times available at issuance. Skip absent or late series. Version peer market grouping using only information available during training. For weather, keep observed values and issue-time forecasts as separate inputs. Hold back outcomes and revised source records from feature selection and pipeline fitting.

Compare last observation, moving average, seasonal naive and the archived champion first, then Random Forest, Gradient Boosting and existing XGBoost tooling. Consider LightGBM only after verifying CPU and dependency feasibility. Use pooled candidates only with exact identities and an origin-safe split. Cover 1, 3, 7, 14 and 28 days where exact future targets exist. Record missing pairs and never silently fill forecast availability.

Use rolling origins, fit and tune only inside earlier windows, and lock the final test. Report MAE, RMSE, MASE where the denominator is valid, signed bias, directional accuracy, empirical interval coverage with width, forecast availability, CPU/wall time and memory. Report economic results as scenario outcomes with explicit transport, costs and risk assumptions. Withhold any claim of causal income improvement.

Keep candidates and their training manifests separate from the champion. For farmer-facing forecasts, apply the existing prospective protocol only to approved observations and exact series. Require the paired last/mean baselines, at least 90 calendar days and 30 exact paired targets per series and horizon before promotion review. [Prospective protocol](ENHANCEMENT_C_PROSPECTIVE_PROTOCOL.md)
