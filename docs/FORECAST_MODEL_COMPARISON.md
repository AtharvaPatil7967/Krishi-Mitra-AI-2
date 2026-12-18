# Forecast model comparison

The preregistered study compared direct horizon-specific XGBoost in pooled and individual configurations, pooled random forest and pooled ridge. It used seed 42 and at most four model threads. XGBoost used 55 histogram trees of depth three with learning rate 0.065. Random forest used 56 trees, depth nine and at least five samples per leaf. Ridge used alpha 25. No model family required a GPU or hyperparameter search. Recursive forecasting was deferred because direct targets avoid compounding errors across irregular reporting calendars. The cohort also supported last, moving-average and, on its paired subset, annual seasonal-naive baselines.

| Days | Last | Mean 7 | Individual XGB calendar | Pooled XGB price | Pooled XGB calendar | Pooled XGB peer | Pooled XGB combined | Pooled forest | Pooled ridge |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 277.53 | 335.87 | 417.23 | 278.31 | 278.15 | 276.89 | 276.10 | 276.30 | 277.91 |
| 3 | 340.74 | 398.89 | 498.81 | 349.61 | 349.76 | 347.99 | 347.62 | 356.06 | 356.41 |
| 7 | 458.53 | 485.56 | 614.82 | 455.28 | 448.02 | 455.38 | 452.03 | 478.20 | 459.87 |
| 14 | 575.83 | 577.07 | 704.36 | 521.44 | 529.92 | 530.25 | 537.63 | 617.37 | 526.22 |
| 28 | 856.90 | 905.43 | 724.11 | 618.94 | 629.11 | 636.62 | 651.18 | 803.99 | 628.34 |

All cells use paired final MAE in INR per quintal. Pooled calendar XGBoost beat its individual calendar counterpart at every horizon. Calendar features reduced MAE at one and seven days and increased it at three, 14 and 28 days. Peer data helped the price-history fit at one and three days and weakened it at longer horizons. Adding both sources did not establish a broad advantage. Arrivals and weather ablations were omitted because eligible inputs were unavailable.

| Days | Selected MAE improvement vs last | Exact series with over 10% regression | Exact series with availability under 60% | Historical gate |
|---:|---:|---:|---:|---|
| 1 | -0.3% | 13 | 1 | Failed |
| 3 | -2.6% | 13 | 1 | Failed |
| 7 | +2.3% | 9 | 0 | Failed |
| 14 | +8.0% | 6 | 0 | Failed |
| 28 | +26.6% | 5 | 0 | Failed |

Even when pooled estimates improved aggregate MAE at 14 and 28 days, the complete preregistered gate failed. No model was promoted. The existing registry and serving path are pinned. Private candidates have a study code and protocol checksum, a frame eligibility profile, hyperparameters, artifact digests and final paired predictions.

| Days | Crop | Pairs | Selected MAE | Interval coverage |
|---:|---|---:|---:|---:|
| 1 | Brinjal | 472 | 442.28 | 78.6% |
| 1 | Cabbage | 546 | 184.79 | 97.6% |
| 1 | Onion | 396 | 320.61 | 89.1% |
| 1 | Potato | 293 | 149.59 | 97.3% |
| 1 | Tomato | 428 | 265.74 | 92.8% |
| 3 | Brinjal | 449 | 566.34 | 71.7% |
| 3 | Cabbage | 518 | 210.23 | 96.5% |
| 3 | Onion | 380 | 438.51 | 82.4% |
| 3 | Potato | 282 | 181.28 | 98.9% |
| 3 | Tomato | 408 | 322.35 | 91.2% |
| 7 | Brinjal | 479 | 736.74 | 76.4% |
| 7 | Cabbage | 557 | 261.15 | 99.1% |
| 7 | Onion | 398 | 578.46 | 85.2% |
| 7 | Potato | 299 | 216.87 | 98.7% |
| 7 | Tomato | 423 | 407.79 | 94.8% |
| 14 | Brinjal | 438 | 836.44 | 79.9% |
| 14 | Cabbage | 506 | 337.15 | 99.6% |
| 14 | Onion | 357 | 696.15 | 84.9% |
| 14 | Potato | 268 | 283.96 | 100.0% |
| 14 | Tomato | 379 | 450.41 | 97.9% |
| 28 | Brinjal | 348 | 833.44 | 93.4% |
| 28 | Cabbage | 400 | 485.21 | 100.0% |
| 28 | Onion | 283 | 773.16 | 90.1% |
| 28 | Potato | 214 | 348.29 | 100.0% |
| 28 | Tomato | 304 | 648.13 | 99.3% |

The operator snapshot shows every eligible exact crop, market, variety and grade with evaluated and missing targets, selected MAE, last-price MAE and interval coverage. The study manifest also reports the market and commodity aggregates, all per-series metrics, and the same-row seasonal-naive comparator. [Backtest](FORECAST_BACKTEST_EVALUATION.md) · [Limitations](FORECAST_MODEL_LIMITATIONS.md)
