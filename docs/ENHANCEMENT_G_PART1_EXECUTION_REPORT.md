# Enhancement Phase G Part 1 execution report

16 December 2026 · Historical research

## Starting state and preserved data

The original loopback development cluster reported revision `0004`. Revision `0005` had not been applied at the start and finance verification used an isolated restored database. Git showed the existing project as an uncommitted baseline. The checked-in API schema contained 53 paths. The actual archive has **35,479 observations**, 29 market labels and 179 exact series. Ordered archive checksum `6ef06048a74737cec0942db073f1e28f` matched Phase F Part 2. The 20-passage FAISS artifact and mapping, research-only vision checkpoint, and all active forecast artifact digests passed verification. The official publication view held zero rows. [Source inventory](MARKET_DATA_SOURCE_INVENTORY.md)

## Historical evaluation

The pinned champion reproduced **10,787 saved predictions** without numerical differences, across 20 registered series and horizons. Its 11 existing farmer-facing historical replay combinations remain available. The separate Phase G study evaluated 38 exact FAQ series across tomato, potato, onion, cabbage and brinjal. It kept Local grade records outside that cohort. No additional external datasets were acquired. Eligible same-archive market peers and deterministic calendar features were tested. Arrivals and as-issued weather remain acquisition and validation dependencies. [Backtest and archive profile](FORECAST_BACKTEST_EVALUATION.md)

The evaluation used three expanding development folds, a distinct residual calibration window and a frozen final period. The training limit used labels before each boundary. No missing target was replaced with another date. The historical closing-day availability proxy and prior Stage 4 overlap limit interpretation. The final evaluation contained 9,825 pairs and 1,581 missing exact targets.

| Calendar days | Paired targets | Validation-selected MAE (₹/q) | Last observed MAE (₹/q) | Historical interval coverage | Full research gate |
|---:|---:|---:|---:|---:|---|
| 1 | 2,135 | 278.31 | 277.53 | 90.8% | Failed |
| 3 | 2,037 | 349.76 | 340.74 | 87.7% | Failed |
| 7 | 2,156 | 448.02 | 458.53 | 90.6% | Failed |
| 14 | 1,948 | 529.92 | 575.83 | 92.2% | Failed |
| 28 | 1,549 | 629.11 | 856.90 | 96.6% | Failed |

The study used direct-horizon pooled and individual XGBoost, pooled random forest, pooled ridge, and the last, moving-average and eligible seasonal-naive references. Pooled XGBoost with calendar features beat individual XGBoost with the same features across all horizons. Calendar and peer variants gave mixed gains. Longer-horizon aggregate improvements did not meet the full exact-series gate. The historical interval covered 30.7% of volatile one-day targets and 28.2% of volatile three-day targets. The first run measured development MASE with a later training-period denominator. The rerun uses each fold's own training scale, with unchanged predictions and MAE-based selections. The existing champion remains active. [Model comparison and crop results](FORECAST_MODEL_COMPARISON.md) · [Uncertainty](FORECAST_UNCERTAINTY_REPORT.md)

The bounded study took 108.84 seconds with 342.31 CPU seconds, averaging 3.15 of 16 logical cores. Peak working set was 634.6 MiB. The 35 private candidate artifact groups used 6,104,877 bytes. Across the selected models, the largest measured batch prediction average per row was 0.009 ms. These are offline results on one host. [Hardware measurements](HARDWARE_RESOURCE_BUDGET.md)

## Market workspace and prospective readiness

The API expanded from 53 to 57 paths with the previous 53 path definitions and 101 schema definitions preserved. Market users can inspect exact archive ranges, compare two mandis on the same reporting date and check outlook availability by days or a target date. A verified archived tomato comparison on 2025-01-25 matched the exact records at Pune (Pimpri) and Junnar (Narayangaon), with modal values of ₹1,000.00 and ₹1,000.00 per quintal. Outlook uses India calendar dates and returns an explicit unavailable result. Charts distinguish recorded and replay values by labels and solid or outlined marks. Reduced motion suppresses result animation. The owner-protected context reuses recorded finance totals and supports manual scenarios through My Farm without supplying a market or research price. [Architecture](MARKET_INTELLIGENCE_ARCHITECTURE.md) · [Financial integration](MARKET_FINANCIAL_INTEGRATION.md)

The private dashboard shows exact research eligibility, candidate and ablation metrics, intervals and an actual-history range chart. No prospective forecasts were issued. Source approval, retained exact-series issue vintages and qualifying outcomes remain prerequisites. The existing requirements are seven distinct available reports before paired issuance, at least 90 calendar days, and at least 30 paired exact targets per evaluated series and horizon. Phase G Part 2 requires separate authorization. [Limitations and prospective protocol](FORECAST_MODEL_LIMITATIONS.md)

## Verification

| Suite | Passed |
|---|---:|
| Backend | 285 |
| Development browser | 39 |
| Compiled browser | 39 |
| Private operator runs | 56 |
| **Total** | **419** |

The 242-file rehearsal passed package smoke, restricted role checks, historical availability and the live forecast HTTP 503 check. The production build, TypeScript, source contracts, mobile chart accessibility, reduced motion, owner isolation, credential scan and archive/model integrity checks passed. The standalone packaged browser workflow also passed and is excluded from the regression count. An initial market spot check selected two markets without matching exact tomato records. The same-date check succeeded after selecting a pair with overlapping archive coverage. Setup and browser diagnostics appear in private logs. The final suites completed successfully. 
