# Forecast backtest evaluation

The archive has 35,479 observations from 2023-01-01 through 2026-04-20, 29 market labels and 179 exact series. Series contain 1 to 710 records. There were 0 excess records on the same exact series/date and 24,751 unexplained missing calendar dates within their recorded spans. The archive contains 25,323 FAQ and 10,156 Local observations. Both cohorts remain independently identifiable.

| Crop | Archive records | Research series |
|---|---:|---:|
| Brinjal | 7,454 | 9 |
| Cabbage | 8,259 | 10 |
| Onion | 7,411 | 7 |
| Potato | 5,700 | 5 |
| Tomato | 6,655 | 7 |

The Phase G study uses 38 FAQ series under the preregistered count and identity rules. The three expanding development folds ran from 1 January through 31 August 2024. Calibration ran from 1 September through 31 October. The final window starts 1 November 2024 and ends 27 January 2025 exclusive. Each training label must precede the next period. Each evaluation origin and target fall within that period. Final-period predictions, including baseline and ablation results, were opened after selection by development MAE. The final window is new to this run but overlaps prior Stage 4 archive evaluation for some series.

| Days | Development origin start | End exclusive | Last training target | Training pairs | Development pairs | Missing targets |
|---:|---|---|---|---:|---:|---:|
| 1 | 2024-01-01 | 2024-04-01 | 2023-12-31 | 7,896 | 2,271 | 486 |
| 1 | 2024-04-01 | 2024-07-01 | 2024-03-31 | 10,196 | 1,941 | 563 |
| 1 | 2024-07-01 | 2024-09-01 | 2024-06-30 | 12,168 | 1,526 | 325 |
| 3 | 2024-01-01 | 2024-04-01 | 2023-12-31 | 7,624 | 2,165 | 535 |
| 3 | 2024-04-01 | 2024-07-01 | 2024-03-31 | 9,872 | 1,802 | 644 |
| 3 | 2024-07-01 | 2024-09-01 | 2024-06-30 | 11,749 | 1,419 | 361 |
| 7 | 2024-01-01 | 2024-04-01 | 2023-12-31 | 8,332 | 2,338 | 245 |
| 7 | 2024-04-01 | 2024-07-01 | 2024-03-31 | 10,879 | 1,946 | 386 |
| 7 | 2024-07-01 | 2024-09-01 | 2024-06-30 | 13,021 | 1,489 | 164 |
| 14 | 2024-01-01 | 2024-04-01 | 2023-12-31 | 8,082 | 2,108 | 261 |
| 14 | 2024-04-01 | 2024-07-01 | 2024-03-31 | 10,611 | 1,782 | 351 |
| 14 | 2024-07-01 | 2024-09-01 | 2024-06-30 | 12,669 | 1,289 | 162 |
| 28 | 2024-01-01 | 2024-04-01 | 2023-12-31 | 7,678 | 1,756 | 189 |
| 28 | 2024-04-01 | 2024-07-01 | 2024-03-31 | 10,212 | 1,484 | 215 |
| 28 | 2024-07-01 | 2024-09-01 | 2024-06-30 | 12,266 | 935 | 121 |

| Days | Final pairs | Missing targets | Target availability | Series with fewer than 30 pairs |
|---:|---:|---:|---:|---:|
| 1 | 2,135 | 445 | 82.8% | 1 |
| 3 | 2,037 | 477 | 81.0% | 1 |
| 7 | 2,156 | 241 | 89.9% | 1 |
| 14 | 1,948 | 237 | 89.2% | 0 |
| 28 | 1,549 | 181 | 89.5% | 5 |

Across horizons, 9,825 targets paired and 1,581 eligible origins lacked their exact target. Availability counts observed origins and exact targets within each recorded series span and the final window. It excludes out-of-span tails and boundary-straddling labels. No next-reported-date substitution was applied.

MAE, RMSE and signed bias use INR per quintal. MASE divides absolute error by the training-only one-report naive absolute change for each series. Zero denominators are omitted. WAPE divides total absolute error by the total absolute target price. Directional match includes unchanged prices as a third outcome and compares each prediction and actual with the known origin price.

| Days | Selected on development | Pairs | MAE | RMSE | MASE | WAPE | Bias | Directional match | Last MAE | Mean 7 MAE |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | pooled_xgb_price | 2,135 | 278.31 | 442.27 | 1.40 | 13.27% | +13.63 | 45.6% | 277.53 | 335.87 |
| 3 | pooled_xgb_calendar | 2,037 | 349.76 | 534.89 | 1.76 | 16.77% | +13.82 | 49.0% | 340.74 | 398.89 |
| 7 | pooled_xgb_calendar | 2,156 | 448.02 | 657.49 | 2.31 | 21.99% | +31.92 | 52.6% | 458.53 | 485.56 |
| 14 | pooled_xgb_calendar | 1,948 | 529.92 | 748.30 | 2.82 | 27.04% | +95.37 | 53.4% | 575.83 | 577.07 |
| 28 | pooled_xgb_calendar | 1,549 | 629.11 | 818.88 | 3.48 | 34.77% | +231.47 | 66.8% | 856.90 | 905.43 |

The pinned champion reproduction executed 10,787 individual saved predictions across 20 series/horizon entries, with maximum point deviation 0.0000 and maximum reported MAE deviation 0.0000. Eleven existing combinations permit historical replay. Its old fitted models and original held-out origins were used for reproduction. New model comparisons pair all full-coverage methods on the Phase G targets. Annual seasonal-naive scores appear on their explicit common subset because earlier exact dates can be unavailable.

The private study retains exact origin, target, series, actual and method predictions, paired seasonal scores, per-series outcomes and input checksums. [Protocol](FORECAST_G_PART1_PROTOCOL.json) · [Model comparison](FORECAST_MODEL_COMPARISON.md)
