# Historical forecasting evaluation - 18 November 2026

Run 20261117T194519Z-9cff0989. Real held-out source observations only; metrics in INR/quintal except sMAPE (%). Selection uses validation MAE only, not final test ranking. Fixed-origin rolling evaluation: each test date uses only observations through its origin; models are frozen before the test block. No model is retrained on test labels.

## Data audit

| Series | N | Dates | Missing calendar days | Max gap | Modal min/max | Changes >50% |
|---|---|---|---|---|---|---|
| tomato / Pune (Pimpri) / local / FAQ | 710 | 2023-01-01 to 2025-01-26 | 47 | 4 | 650.00/9000.00 | 9 |
| onion / Pune (Manjri) / local / FAQ | 661 | 2023-01-03 to 2025-01-25 | 93 | 5 | 500.00/5700.00 | 16 |
| potato / Pune (Manjri) / other / FAQ | 654 | 2023-01-03 to 2025-01-25 | 100 | 5 | 900.00/3600.00 | 2 |
| cabbage / Pune (Pimpri) / other / FAQ | 684 | 2023-01-01 to 2025-01-26 | 73 | 4 | 350.00/3250.00 | 15 |
| brinjal / Pune (Manjri) / other / FAQ | 669 | 2023-01-03 to 2025-01-25 | 85 | 5 | 700.00/9200.00 | 40 |

Duplicate dates are rejected by the loader; none occurred. These gaps cannot be certified as non-trading days. Sudden changes are measured, not removed. Units and source: pinned newly acquired GODL-declared AGMARKNET mirror, provenance and checksum manifest from Stage 3.

## Selected models: final test results

| Series | Days | Validation selection | N | Coverage | MAE | RMSE | sMAPE % | Last baseline MAE | Supported |
|---|---|---|---|---|---|---|---|---|---|
| tomato | 1 | last | 102 | 96.2% | 270.10 | 405.69 | 12.18 | 270.10 | True |
| tomato | 3 | last | 99 | 95.2% | 327.27 | 469.47 | 14.95 | 327.27 | True |
| tomato | 7 | last | 95 | 95.0% | 478.42 | 671.04 | 21.24 | 478.42 | True |
| tomato | 14 | ridge | 88 | 94.6% | 895.87 | 1049.80 | 50.87 | 589.20 | False |
| onion | 1 | ridge | 97 | 98.0% | 325.65 | 438.20 | 10.10 | 353.61 | True |
| onion | 3 | ridge | 93 | 95.9% | 411.20 | 536.15 | 12.71 | 429.03 | True |
| onion | 7 | ridge | 89 | 95.7% | 551.31 | 688.20 | 17.11 | 543.82 | False |
| onion | 14 | mean7 | 82 | 95.3% | 713.59 | 936.56 | 20.78 | 703.66 | False |
| potato | 1 | last | 95 | 96.9% | 147.37 | 275.30 | 5.64 | 147.37 | True |
| potato | 3 | ridge | 91 | 94.8% | 206.69 | 274.23 | 8.33 | 190.11 | False |
| potato | 7 | ridge | 87 | 94.6% | 274.14 | 333.58 | 11.12 | 245.98 | False |
| potato | 14 | mean7 | 81 | 94.2% | 330.34 | 394.59 | 13.19 | 300.00 | False |
| cabbage | 1 | ridge | 98 | 96.1% | 182.92 | 239.15 | 11.51 | 183.67 | True |
| cabbage | 3 | ridge | 94 | 94.0% | 229.63 | 297.09 | 14.74 | 205.85 | False |
| cabbage | 7 | ridge | 90 | 93.8% | 305.10 | 396.95 | 19.47 | 271.11 | False |
| cabbage | 14 | last | 83 | 93.3% | 409.04 | 532.64 | 25.11 | 409.04 | True |
| brinjal | 1 | last | 96 | 96.0% | 584.38 | 805.39 | 17.52 | 584.38 | True |
| brinjal | 3 | last | 93 | 94.9% | 749.46 | 1029.41 | 22.52 | 749.46 | True |
| brinjal | 7 | mean7 | 89 | 94.7% | 1304.98 | 1555.99 | 41.72 | 1161.80 | False |
| brinjal | 14 | mean7 | 82 | 94.3% | 1166.03 | 1454.08 | 37.93 | 1465.85 | True |

Support requires >=40 labels, >=60% eligible observed-origin coverage and selected-model test MAE no worse than last-price. This is an exploratory post-evaluation withholding gate, not a preregistered accuracy guarantee. It never changes model selection or refits on test labels. All other commodity/market/variety/grade combinations are unsupported. No live forecasts; no intervals. Higher horizon errors and poor brinjal results remain explicit. A validation-selected model can lose to last-price on final test; do not switch winners after seeing that test.

## Every baseline and ML model

| Series | Days | Model | Validation MAE | Test N | Test MAE | Test RMSE | Test sMAPE |
|---|---|---|---|---|---|---|---|
| tomato | 1 | last | 301.49 | 102 | 270.10 | 405.69 | 12.18 |
| tomato | 1 | mean7 | 393.14 | 102 | 325.63 | 436.86 | 14.70 |
| tomato | 1 | seasonal365 | 1769.35 | 96 | 937.50 | 1303.24 | 48.73 |
| tomato | 1 | ridge | 317.35 | 102 | 252.67 | 361.17 | 11.56 |
| tomato | 1 | xgboost | 449.31 | 102 | 310.11 | 442.63 | 13.42 |
| tomato | 1 | catboost | 429.43 | 102 | 295.58 | 379.68 | 13.67 |
| tomato | 3 | last | 386.73 | 99 | 327.27 | 469.47 | 14.95 |
| tomato | 3 | mean7 | 448.18 | 99 | 390.91 | 534.32 | 17.51 |
| tomato | 3 | seasonal365 | 1815.38 | 93 | 929.03 | 1285.80 | 48.38 |
| tomato | 3 | ridge | 394.97 | 99 | 327.36 | 454.60 | 15.11 |
| tomato | 3 | xgboost | 645.39 | 99 | 337.61 | 458.64 | 15.74 |
| tomato | 3 | catboost | 685.17 | 99 | 367.30 | 475.11 | 17.05 |
| tomato | 7 | last | 540.00 | 95 | 478.42 | 671.04 | 21.24 |
| tomato | 7 | mean7 | 667.29 | 95 | 480.00 | 675.89 | 21.66 |
| tomato | 7 | seasonal365 | 1827.84 | 89 | 844.94 | 1136.70 | 45.66 |
| tomato | 7 | ridge | 551.96 | 95 | 532.15 | 688.49 | 25.99 |
| tomato | 7 | xgboost | 1180.41 | 95 | 472.30 | 620.44 | 22.77 |
| tomato | 7 | catboost | 1204.90 | 95 | 471.25 | 595.49 | 23.04 |
| tomato | 14 | last | 855.68 | 88 | 589.20 | 838.14 | 26.43 |
| tomato | 14 | mean7 | 956.66 | 88 | 637.26 | 873.08 | 28.78 |
| tomato | 14 | seasonal365 | 1945.68 | 85 | 765.29 | 1007.02 | 42.25 |
| tomato | 14 | ridge | 710.39 | 88 | 895.87 | 1049.80 | 50.87 |
| tomato | 14 | xgboost | 1489.71 | 88 | 506.68 | 596.29 | 27.08 |
| tomato | 14 | catboost | 1554.23 | 88 | 477.73 | 560.06 | 25.64 |
| onion | 1 | last | 354.26 | 97 | 353.61 | 485.56 | 11.06 |
| onion | 1 | mean7 | 361.40 | 97 | 354.64 | 469.43 | 10.91 |
| onion | 1 | seasonal365 | 1470.73 | 87 | 850.57 | 1093.55 | 31.27 |
| onion | 1 | ridge | 333.58 | 97 | 325.65 | 438.20 | 10.10 |
| onion | 1 | xgboost | 413.53 | 97 | 535.65 | 638.71 | 17.56 |
| onion | 1 | catboost | 353.91 | 97 | 406.99 | 547.77 | 12.33 |
| onion | 3 | last | 450.55 | 93 | 429.03 | 548.41 | 13.32 |
| onion | 3 | mean7 | 397.33 | 93 | 432.10 | 554.51 | 13.23 |
| onion | 3 | seasonal365 | 1492.41 | 84 | 823.81 | 1045.06 | 30.42 |
| onion | 3 | ridge | 374.25 | 93 | 411.20 | 536.15 | 12.71 |
| onion | 3 | xgboost | 687.92 | 93 | 630.79 | 783.89 | 20.44 |
| onion | 3 | catboost | 502.79 | 93 | 483.58 | 623.84 | 14.78 |
| onion | 7 | last | 500.00 | 89 | 543.82 | 693.47 | 16.73 |
| onion | 7 | mean7 | 399.04 | 89 | 547.19 | 687.17 | 16.58 |
| onion | 7 | seasonal365 | 1483.33 | 79 | 839.24 | 1033.06 | 30.47 |
| onion | 7 | ridge | 390.25 | 89 | 551.31 | 688.20 | 17.11 |
| onion | 7 | xgboost | 771.06 | 89 | 694.98 | 843.36 | 23.15 |
| onion | 7 | catboost | 497.55 | 89 | 598.28 | 773.22 | 18.27 |
| onion | 14 | last | 506.10 | 82 | 703.66 | 914.72 | 20.85 |
| onion | 14 | mean7 | 466.03 | 82 | 713.59 | 936.56 | 20.78 |
| onion | 14 | seasonal365 | 1516.44 | 74 | 916.22 | 1154.78 | 33.73 |
| onion | 14 | ridge | 479.15 | 82 | 701.17 | 856.92 | 21.46 |
| onion | 14 | xgboost | 878.02 | 82 | 688.31 | 958.65 | 21.94 |
| onion | 14 | catboost | 685.61 | 82 | 644.82 | 830.75 | 20.09 |
| potato | 1 | last | 118.28 | 95 | 147.37 | 275.30 | 5.64 |
| potato | 1 | mean7 | 130.41 | 95 | 164.66 | 247.34 | 6.58 |
| potato | 1 | seasonal365 | 1137.97 | 88 | 848.86 | 964.42 | 40.94 |
| potato | 1 | ridge | 121.40 | 95 | 157.42 | 227.50 | 6.29 |
| potato | 1 | xgboost | 234.80 | 95 | 430.45 | 503.33 | 17.26 |
| potato | 1 | catboost | 258.78 | 95 | 192.54 | 251.82 | 7.65 |
| potato | 3 | last | 148.89 | 91 | 190.11 | 321.23 | 7.31 |
| potato | 3 | mean7 | 141.11 | 91 | 197.80 | 285.07 | 7.87 |
| potato | 3 | seasonal365 | 1141.33 | 84 | 855.95 | 981.43 | 41.11 |
| potato | 3 | ridge | 141.02 | 91 | 206.69 | 274.23 | 8.33 |
| potato | 3 | xgboost | 341.39 | 91 | 254.59 | 339.68 | 10.14 |
| potato | 3 | catboost | 267.48 | 91 | 232.42 | 298.98 | 9.23 |
| potato | 7 | last | 179.55 | 87 | 245.98 | 374.78 | 9.59 |
| potato | 7 | mean7 | 162.01 | 87 | 246.96 | 327.33 | 9.82 |
| potato | 7 | seasonal365 | 1122.97 | 79 | 855.70 | 983.41 | 41.24 |
| potato | 7 | ridge | 152.60 | 87 | 274.14 | 333.58 | 11.12 |
| potato | 7 | xgboost | 294.12 | 87 | 278.81 | 355.80 | 11.28 |
| potato | 7 | catboost | 338.54 | 87 | 270.99 | 331.41 | 11.00 |
| potato | 14 | last | 202.47 | 81 | 300.00 | 414.10 | 11.68 |
| potato | 14 | mean7 | 185.71 | 81 | 330.34 | 394.59 | 13.19 |
| potato | 14 | seasonal365 | 1138.24 | 73 | 843.84 | 985.93 | 40.53 |
| potato | 14 | ridge | 196.88 | 81 | 389.36 | 437.32 | 15.85 |
| potato | 14 | xgboost | 327.86 | 81 | 300.29 | 363.00 | 12.22 |
| potato | 14 | catboost | 331.48 | 81 | 333.72 | 385.33 | 13.64 |
| cabbage | 1 | last | 223.46 | 98 | 183.67 | 255.95 | 11.81 |
| cabbage | 1 | mean7 | 228.92 | 98 | 214.43 | 275.86 | 13.52 |
| cabbage | 1 | seasonal365 | 766.46 | 86 | 805.81 | 1001.16 | 58.00 |
| cabbage | 1 | ridge | 220.16 | 98 | 182.92 | 239.15 | 11.51 |
| cabbage | 1 | xgboost | 392.35 | 98 | 330.07 | 465.86 | 19.56 |
| cabbage | 1 | catboost | 396.24 | 98 | 263.19 | 324.33 | 16.31 |
| cabbage | 3 | last | 266.67 | 94 | 205.85 | 285.23 | 13.22 |
| cabbage | 3 | mean7 | 272.13 | 94 | 262.08 | 328.83 | 16.65 |
| cabbage | 3 | seasonal365 | 720.62 | 82 | 815.85 | 1004.78 | 58.76 |
| cabbage | 3 | ridge | 233.99 | 94 | 229.63 | 297.09 | 14.74 |
| cabbage | 3 | xgboost | 351.20 | 94 | 416.37 | 520.22 | 25.42 |
| cabbage | 3 | catboost | 418.10 | 94 | 365.27 | 449.18 | 22.36 |
| cabbage | 7 | last | 357.89 | 90 | 271.11 | 372.83 | 17.08 |
| cabbage | 7 | mean7 | 367.86 | 90 | 321.51 | 410.87 | 20.46 |
| cabbage | 7 | seasonal365 | 754.79 | 80 | 823.12 | 1022.36 | 58.54 |
| cabbage | 7 | ridge | 330.09 | 90 | 305.10 | 396.95 | 19.47 |
| cabbage | 7 | xgboost | 541.32 | 90 | 380.14 | 472.41 | 24.61 |
| cabbage | 7 | catboost | 505.69 | 90 | 411.55 | 504.22 | 25.87 |
| cabbage | 14 | last | 394.85 | 83 | 409.04 | 532.64 | 25.11 |
| cabbage | 14 | mean7 | 475.11 | 83 | 464.63 | 567.26 | 29.08 |
| cabbage | 14 | seasonal365 | 746.92 | 76 | 857.24 | 1062.94 | 61.16 |
| cabbage | 14 | ridge | 443.33 | 83 | 494.43 | 587.70 | 31.65 |
| cabbage | 14 | xgboost | 512.29 | 83 | 408.03 | 475.86 | 27.31 |
| cabbage | 14 | catboost | 583.95 | 83 | 549.61 | 654.83 | 35.21 |
| brinjal | 1 | last | 609.47 | 96 | 584.38 | 805.39 | 17.52 |
| brinjal | 1 | mean7 | 760.70 | 96 | 787.95 | 992.64 | 25.09 |
| brinjal | 1 | seasonal365 | 1665.06 | 90 | 2234.44 | 2768.09 | 61.83 |
| brinjal | 1 | ridge | 652.17 | 96 | 606.16 | 795.92 | 19.70 |
| brinjal | 1 | xgboost | 963.39 | 96 | 674.45 | 866.40 | 21.54 |
| brinjal | 1 | catboost | 779.77 | 96 | 645.27 | 845.85 | 21.21 |
| brinjal | 3 | last | 850.37 | 93 | 749.46 | 1029.41 | 22.52 |
| brinjal | 3 | mean7 | 901.33 | 93 | 1021.81 | 1240.41 | 32.58 |
| brinjal | 3 | seasonal365 | 1614.81 | 87 | 2273.56 | 2803.98 | 62.80 |
| brinjal | 3 | ridge | 939.60 | 93 | 798.37 | 1019.72 | 25.71 |
| brinjal | 3 | xgboost | 1236.31 | 93 | 921.27 | 1141.42 | 28.62 |
| brinjal | 3 | catboost | 1055.09 | 93 | 864.19 | 1115.20 | 27.10 |
| brinjal | 7 | last | 1124.44 | 89 | 1161.80 | 1449.22 | 37.13 |
| brinjal | 7 | mean7 | 1105.24 | 89 | 1304.98 | 1555.99 | 41.72 |
| brinjal | 7 | seasonal365 | 1590.00 | 81 | 2355.56 | 2872.60 | 65.08 |
| brinjal | 7 | ridge | 1185.87 | 89 | 1140.24 | 1396.15 | 36.06 |
| brinjal | 7 | xgboost | 1503.39 | 89 | 1615.85 | 1855.64 | 46.32 |
| brinjal | 7 | catboost | 1332.88 | 89 | 1316.56 | 1612.35 | 38.78 |
| brinjal | 14 | last | 1439.86 | 82 | 1465.85 | 1762.83 | 47.17 |
| brinjal | 14 | mean7 | 1394.36 | 82 | 1166.03 | 1454.08 | 37.93 |
| brinjal | 14 | seasonal365 | 1474.67 | 74 | 2390.54 | 2933.15 | 66.66 |
| brinjal | 14 | ridge | 1486.59 | 82 | 1253.26 | 1568.12 | 42.10 |
| brinjal | 14 | xgboost | 1747.25 | 82 | 2090.94 | 2548.76 | 55.08 |
| brinjal | 14 | catboost | 1558.90 | 82 | 1665.38 | 2061.34 | 47.28 |

Annual seasonal baseline only predicts when exact target-minus-365 date is observed. Its N may differ; use FORECAST_COMMON_METRICS.csv for strictly identical complete-case comparisons across all six methods. Full scores are in FORECAST_METRICS.csv. sMAPE may be unstable near zero and is not a percent accuracy. Horizon target coverage excludes origins whose target lies beyond the acquired series, includes missing target days inside that span, and never substitutes the next trading record. All missing target pairs are retained in the ignored registry.

## Exact boundaries and purging

- tomato h=1: {"validation_start": "2024-06-15", "test_start": "2024-10-06", "train_target_max": "2024-06-12", "refit_target_max": "2024-10-05", "train_n": 446, "validation_n": 101, "test_n": 102, "train_origin_min": "2023-02-02", "train_origin_max": "2024-06-11", "validation_origin_min": "2024-06-15", "validation_origin_max": "2024-10-04", "test_origin_min": "2024-10-06", "test_origin_max": "2025-01-25"}
- tomato h=3: {"validation_start": "2024-06-15", "test_start": "2024-10-06", "train_target_max": "2024-06-14", "refit_target_max": "2024-10-05", "train_n": 442, "validation_n": 98, "test_n": 99, "train_origin_min": "2023-02-02", "train_origin_max": "2024-06-11", "validation_origin_min": "2024-06-15", "validation_origin_max": "2024-10-02", "test_origin_min": "2024-10-06", "test_origin_max": "2025-01-23"}
- tomato h=7: {"validation_start": "2024-06-15", "test_start": "2024-10-06", "train_target_max": "2024-06-14", "refit_target_max": "2024-10-05", "train_n": 437, "validation_n": 95, "test_n": 95, "train_origin_min": "2023-02-02", "train_origin_max": "2024-06-07", "validation_origin_min": "2024-06-15", "validation_origin_max": "2024-09-28", "test_origin_min": "2024-10-06", "test_origin_max": "2025-01-19"}
- tomato h=14: {"validation_start": "2024-06-15", "test_start": "2024-10-06", "train_target_max": "2024-06-14", "refit_target_max": "2024-10-05", "train_n": 430, "validation_n": 88, "test_n": 88, "train_origin_min": "2023-02-02", "train_origin_max": "2024-05-31", "validation_origin_min": "2024-06-15", "validation_origin_max": "2024-09-21", "test_origin_min": "2024-10-06", "test_origin_max": "2025-01-12"}
- onion h=1: {"validation_start": "2024-07-02", "test_start": "2024-10-14", "train_target_max": "2024-07-01", "refit_target_max": "2024-10-13", "train_n": 381, "validation_n": 94, "test_n": 97, "train_origin_min": "2023-02-15", "train_origin_max": "2024-06-30", "validation_origin_min": "2024-07-02", "validation_origin_max": "2024-10-12", "test_origin_min": "2024-10-14", "test_origin_max": "2025-01-24"}
- onion h=3: {"validation_start": "2024-07-02", "test_start": "2024-10-14", "train_target_max": "2024-07-01", "refit_target_max": "2024-10-13", "train_n": 375, "validation_n": 91, "test_n": 93, "train_origin_min": "2023-02-15", "train_origin_max": "2024-06-28", "validation_origin_min": "2024-07-02", "validation_origin_max": "2024-10-10", "test_origin_min": "2024-10-14", "test_origin_max": "2025-01-22"}
- onion h=7: {"validation_start": "2024-07-02", "test_start": "2024-10-14", "train_target_max": "2024-07-01", "refit_target_max": "2024-10-13", "train_n": 375, "validation_n": 89, "test_n": 89, "train_origin_min": "2023-02-15", "train_origin_max": "2024-06-24", "validation_origin_min": "2024-07-02", "validation_origin_max": "2024-10-06", "test_origin_min": "2024-10-14", "test_origin_max": "2025-01-18"}
- onion h=14: {"validation_start": "2024-07-02", "test_start": "2024-10-14", "train_target_max": "2024-07-01", "refit_target_max": "2024-10-13", "train_n": 365, "validation_n": 82, "test_n": 82, "train_origin_min": "2023-02-15", "train_origin_max": "2024-06-17", "validation_origin_min": "2024-07-02", "validation_origin_max": "2024-09-29", "test_origin_min": "2024-10-14", "test_origin_max": "2025-01-11"}
- potato h=1: {"validation_start": "2024-07-03", "test_start": "2024-10-14", "train_target_max": "2024-07-02", "refit_target_max": "2024-10-13", "train_n": 373, "validation_n": 93, "test_n": 95, "train_origin_min": "2023-02-14", "train_origin_max": "2024-07-01", "validation_origin_min": "2024-07-03", "validation_origin_max": "2024-10-12", "test_origin_min": "2024-10-14", "test_origin_max": "2025-01-24"}
- potato h=3: {"validation_start": "2024-07-03", "test_start": "2024-10-14", "train_target_max": "2024-07-02", "refit_target_max": "2024-10-13", "train_n": 365, "validation_n": 90, "test_n": 91, "train_origin_min": "2023-02-14", "train_origin_max": "2024-06-29", "validation_origin_min": "2024-07-03", "validation_origin_max": "2024-10-10", "test_origin_min": "2024-10-14", "test_origin_max": "2025-01-22"}
- potato h=7: {"validation_start": "2024-07-03", "test_start": "2024-10-14", "train_target_max": "2024-07-02", "refit_target_max": "2024-10-13", "train_n": 361, "validation_n": 88, "test_n": 87, "train_origin_min": "2023-02-15", "train_origin_max": "2024-06-25", "validation_origin_min": "2024-07-03", "validation_origin_max": "2024-10-06", "test_origin_min": "2024-10-14", "test_origin_max": "2025-01-18"}
- potato h=14: {"validation_start": "2024-07-03", "test_start": "2024-10-14", "train_target_max": "2024-07-02", "refit_target_max": "2024-10-13", "train_n": 357, "validation_n": 81, "test_n": 81, "train_origin_min": "2023-02-14", "train_origin_max": "2024-06-18", "validation_origin_min": "2024-07-03", "validation_origin_max": "2024-09-29", "test_origin_min": "2024-10-14", "test_origin_max": "2025-01-11"}
- cabbage h=1: {"validation_start": "2024-06-02", "test_start": "2024-10-10", "train_target_max": "2024-06-01", "refit_target_max": "2024-10-07", "train_n": 427, "validation_n": 81, "test_n": 98, "train_origin_min": "2023-02-02", "train_origin_max": "2024-05-31", "validation_origin_min": "2024-06-04", "validation_origin_max": "2024-10-06", "test_origin_min": "2024-10-10", "test_origin_max": "2025-01-25"}
- cabbage h=3: {"validation_start": "2024-06-02", "test_start": "2024-10-10", "train_target_max": "2024-06-01", "refit_target_max": "2024-10-09", "train_n": 414, "validation_n": 81, "test_n": 94, "train_origin_min": "2023-02-02", "train_origin_max": "2024-05-29", "validation_origin_min": "2024-06-02", "validation_origin_max": "2024-10-06", "test_origin_min": "2024-10-10", "test_origin_max": "2025-01-23"}
- cabbage h=7: {"validation_start": "2024-06-02", "test_start": "2024-10-10", "train_target_max": "2024-06-01", "refit_target_max": "2024-10-09", "train_n": 413, "validation_n": 76, "test_n": 90, "train_origin_min": "2023-02-02", "train_origin_max": "2024-05-25", "validation_origin_min": "2024-06-02", "validation_origin_max": "2024-10-02", "test_origin_min": "2024-10-10", "test_origin_max": "2025-01-19"}
- cabbage h=14: {"validation_start": "2024-06-02", "test_start": "2024-10-10", "train_target_max": "2024-05-31", "refit_target_max": "2024-10-09", "train_n": 404, "validation_n": 68, "test_n": 83, "train_origin_min": "2023-02-02", "train_origin_max": "2024-05-17", "validation_origin_min": "2024-06-02", "validation_origin_max": "2024-09-25", "test_origin_min": "2024-10-10", "test_origin_max": "2025-01-12"}
- brinjal h=1: {"validation_start": "2024-06-28", "test_start": "2024-10-11", "train_target_max": "2024-06-27", "refit_target_max": "2024-10-10", "train_n": 395, "validation_n": 95, "test_n": 96, "train_origin_min": "2023-02-14", "train_origin_max": "2024-06-26", "validation_origin_min": "2024-06-28", "validation_origin_max": "2024-10-09", "test_origin_min": "2024-10-11", "test_origin_max": "2025-01-24"}
- brinjal h=3: {"validation_start": "2024-06-28", "test_start": "2024-10-11", "train_target_max": "2024-06-27", "refit_target_max": "2024-10-09", "train_n": 388, "validation_n": 93, "test_n": 93, "train_origin_min": "2023-02-14", "train_origin_max": "2024-06-24", "validation_origin_min": "2024-06-28", "validation_origin_max": "2024-10-06", "test_origin_min": "2024-10-11", "test_origin_max": "2025-01-22"}
- brinjal h=7: {"validation_start": "2024-06-28", "test_start": "2024-10-11", "train_target_max": "2024-06-27", "refit_target_max": "2024-10-10", "train_n": 385, "validation_n": 90, "test_n": 89, "train_origin_min": "2023-02-14", "train_origin_max": "2024-06-20", "validation_origin_min": "2024-06-28", "validation_origin_max": "2024-10-03", "test_origin_min": "2024-10-11", "test_origin_max": "2025-01-18"}
- brinjal h=14: {"validation_start": "2024-06-28", "test_start": "2024-10-11", "train_target_max": "2024-06-27", "refit_target_max": "2024-10-10", "train_n": 376, "validation_n": 83, "test_n": 82, "train_origin_min": "2023-02-14", "train_origin_max": "2024-06-13", "validation_origin_min": "2024-06-28", "validation_origin_max": "2024-09-26", "test_origin_min": "2024-10-11", "test_origin_max": "2025-01-11"}

70/15/15 cutoffs are set using ordered observed dates, not random splits. Training rows whose targets reach validation are excluded; refit targets must be strictly earlier than first test origin. Selection/tuning has no final test access. Plots: figures/forecasting/. Saved per-origin actual/predictions remain in ignored model registry.
