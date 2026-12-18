# Historical forecast uncertainty

For each horizon the validation-selected model was frozen before calibration. Split residual quantiles used the absolute prediction error at rank ceil(0.90 × (n + 1)), capped at n, with a 75-pair minimum. The historical range is symmetric before clipping its lower edge at zero. Volatile targets are those whose absolute move from the origin exceeds the calibration period's 90th percentile for that horizon.

| Days | Calibration pairs | Final pairs | Empirical coverage | Mean width INR/q | Volatile pairs | Volatile coverage | Volatility threshold INR/q |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1,538 | 2,135 | 90.8% | 1,325.32 | 218 | 30.7% | 750.00 |
| 3 | 1,450 | 2,037 | 87.7% | 1,505.35 | 220 | 28.2% | 900.00 |
| 7 | 1,516 | 2,156 | 90.6% | 2,157.35 | 341 | 54.5% | 1,000.00 |
| 14 | 1,300 | 1,948 | 92.2% | 2,647.07 | 279 | 75.6% | 1,200.00 |
| 28 | 930 | 1,549 | 96.6% | 3,611.80 | 213 | 92.5% | 1,600.00 |

The nominal target was 90%. One- and three-day coverage on volatile cases was materially lower, and the longer ranges were wide. Models and residuals share a historical source. Serial dependence, unknown original source vintages and cohort differences prevent a prospective calibration claim. The private report displays a shaded history-only example with exact numeric rows and shows coverage for each exact series. Future serving and the existing historical replay endpoint carry no new interval. [Private assessment method](FORECAST_FEATURE_ENGINEERING.md) · [Backtest](FORECAST_BACKTEST_EVALUATION.md)


## Phase K Part 2 · 17 December 2026

[K2 chronological comparison](FORECAST_REPRODUCTION_REPORT.md) adds rolling and prior-change-conditioned widths and interval loss. Volatile short-horizon coverage remains below 44%. No release.
