# AI model comparison

Snapshot `428148ff-d138-4509-9d0b-88e06e3af591` captured 2026-11-19T12:21:57.746645+00:00. Git revision: unavailable (no committed HEAD).

## Chronological market backtests

Frozen models and chronological targets. The replay gate was chosen after exploratory test evaluation. Future reliability and calibrated intervals are unverified.

MAE and RMSE use INR per quintal; sMAPE is a percentage. Target coverage is evaluated targets over eligible origins. Method-specific counts may differ where a seasonal observation is missing. The private report exposes the dated predictions and all model-specific denominators.

| Exact series | Days | Selected | Replay | Coverage | Method n | MAE | Last-price MAE | RMSE | sMAPE % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tomato / Pune (Pimpri) / local / FAQ | 1 | last | Supported | 102/106 | 102 | 270.10 | 270.10 | 405.69 | 12.18 |
| tomato / Pune (Pimpri) / local / FAQ | 3 | last | Supported | 99/104 | 99 | 327.27 | 327.27 | 469.47 | 14.95 |
| tomato / Pune (Pimpri) / local / FAQ | 7 | last | Supported | 95/100 | 95 | 478.42 | 478.42 | 671.04 | 21.24 |
| tomato / Pune (Pimpri) / local / FAQ | 14 | ridge | Withheld | 88/93 | 88 | 895.87 | 589.20 | 1049.80 | 50.87 |
| onion / Pune (Manjri) / local / FAQ | 1 | ridge | Supported | 97/99 | 97 | 325.65 | 353.61 | 438.20 | 10.10 |
| onion / Pune (Manjri) / local / FAQ | 3 | ridge | Supported | 93/97 | 93 | 411.20 | 429.03 | 536.15 | 12.71 |
| onion / Pune (Manjri) / local / FAQ | 7 | ridge | Withheld | 89/93 | 89 | 551.31 | 543.82 | 688.20 | 17.11 |
| onion / Pune (Manjri) / local / FAQ | 14 | mean7 | Withheld | 82/86 | 82 | 713.59 | 703.66 | 936.56 | 20.78 |
| potato / Pune (Manjri) / other / FAQ | 1 | last | Supported | 95/98 | 95 | 147.37 | 147.37 | 275.30 | 5.64 |
| potato / Pune (Manjri) / other / FAQ | 3 | ridge | Withheld | 91/96 | 91 | 206.69 | 190.11 | 274.23 | 8.33 |
| potato / Pune (Manjri) / other / FAQ | 7 | ridge | Withheld | 87/92 | 87 | 274.14 | 245.98 | 333.58 | 11.12 |
| potato / Pune (Manjri) / other / FAQ | 14 | mean7 | Withheld | 81/86 | 81 | 330.34 | 300.00 | 394.59 | 13.19 |
| cabbage / Pune (Pimpri) / other / FAQ | 1 | ridge | Supported | 98/102 | 98 | 182.92 | 183.67 | 239.15 | 11.51 |
| cabbage / Pune (Pimpri) / other / FAQ | 3 | ridge | Withheld | 94/100 | 94 | 229.63 | 205.85 | 297.09 | 14.74 |
| cabbage / Pune (Pimpri) / other / FAQ | 7 | ridge | Withheld | 90/96 | 90 | 305.10 | 271.11 | 396.95 | 19.47 |
| cabbage / Pune (Pimpri) / other / FAQ | 14 | last | Supported | 83/89 | 83 | 409.04 | 409.04 | 532.64 | 25.11 |
| brinjal / Pune (Manjri) / other / FAQ | 1 | last | Supported | 96/100 | 96 | 584.38 | 584.38 | 805.39 | 17.52 |
| brinjal / Pune (Manjri) / other / FAQ | 3 | last | Supported | 93/98 | 93 | 749.46 | 749.46 | 1029.41 | 22.52 |
| brinjal / Pune (Manjri) / other / FAQ | 7 | mean7 | Withheld | 89/94 | 89 | 1304.98 | 1161.80 | 1555.99 | 41.72 |
| brinjal / Pune (Manjri) / other / FAQ | 14 | mean7 | Supported | 82/87 | 82 | 1166.03 | 1465.85 | 1454.08 | 37.93 |

## Leaf screening

RESEARCH/DEMO ONLY — FIELD DIAGNOSTIC PERFORMANCE IS INSUFFICIENT. PlantDoc covers five reference labels across seven outputs. Raw softmax scores are uncalibrated. Selective accuracy uses accepted images only.

| Metric | Evaluation split | Condition | Result | n |
| --- | --- | --- | --- | --- |
| accuracy | internal PlantVillage | — | 91.86% (316/344) | 344 |
| macro precision | internal PlantVillage | 7 reference labels | 92.17% | 344 |
| macro recall | internal PlantVillage | 7 reference labels | 92.31% | 344 |
| macro F1 | internal PlantVillage | 7 reference labels | 91.89% | 344 |
| coverage | internal PlantVillage | — | 80.81% (278/344) | 344 |
| selective accuracy | internal PlantVillage | — | 98.92% (275/278) | 278 |
| accuracy | external PlantDoc | — | 40.91% (18/44) | 44 |
| macro precision | external PlantDoc | 5 reference labels | 41.24% | 44 |
| macro recall | external PlantDoc | 5 reference labels | 40.22% | 44 |
| macro F1 | external PlantDoc | 5 reference labels | 36.53% | 44 |
| coverage | external PlantDoc | — | 50.00% (22/44) | 44 |
| selective accuracy | external PlantDoc | — | 59.09% (13/22) | 22 |
| ECE | internal PlantVillage | 10-bin diagnostic | 2.95% | 344 |
| Brier | internal PlantVillage | multiclass diagnostic | 0.1366 score | 344 |
| ECE | external PlantDoc | 10-bin diagnostic | 45.60% | 44 |
| Brier | external PlantDoc | multiclass diagnostic | 0.9867 score | 44 |
| ECE | validation diagnostic | 10-bin diagnostic | 5.83% | 216 |
| Brier | validation diagnostic | multiclass diagnostic | 0.2 score | 216 |
| false acceptance | unsupported crops | — | 25.00% (12/48) | 48 |
| median latency | internal PlantVillage | Warm CPU decode and inference | 23.2252 ms | 20 |
| p95 latency | internal PlantVillage | Warm CPU decode and inference | 29.4205 ms | 20 |
| field diagnostic accuracy | external PlantDoc | — | NOT EVALUATED | — |
