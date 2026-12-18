# System evaluation report

Snapshot `428148ff-d138-4509-9d0b-88e06e3af591` captured 2026-11-19T12:21:57.746645+00:00. Git revision: unavailable (no committed HEAD).

Measured results retain their original evaluation split and date. The snapshot capture date records when the evidence was assembled.

## Forecasting

Frozen models and chronological targets. The replay gate was chosen after exploratory test evaluation. Future reliability and calibrated intervals are unverified.

20 evaluated combinations; 11 eligible for historical replay. Six frozen methods were rescored against saved targets. See [model comparison](AI_MODEL_COMPARISON.md).

## Disease screening

RESEARCH/DEMO ONLY — FIELD DIAGNOSTIC PERFORMANCE IS INSUFFICIENT. PlantDoc covers five reference labels across seven outputs. Raw softmax scores are uncalibrated. Selective accuracy uses accepted images only.

| Metric | Scope | Condition | Result | Sample size |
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

## Weather rules

Tomato exposure implementation checks use deterministic fixtures. Only the cited thresholds have agricultural source support. Other crops receive forecasts only.

| Metric | Scope | Condition | Result | Sample size |
| --- | --- | --- | --- | --- |
| checks passed | rule fixtures | — | 20 count | 20 |
| crop-loss accuracy | rule fixtures | — | NOT EVALUATED | — |

## Selling simulator

Hypothetical case: 100 quintals at 2,000 or 2,200 INR/quintal, 5% loss, 10,000 INR storage and 4,000/5,000 INR transport. User assumptions; future prices, realized profit and storage loss have no field validation.

| Metric | Scope | Condition | Result | Sample size |
| --- | --- | --- | --- | --- |
| checks passed | hypothetical arithmetic | — | 31 count | 31 |
| remaining quantity | hypothetical arithmetic | — | 95 quintals | 1 |
| sell now | hypothetical arithmetic | — | 196,000 INR | 1 |
| sell later | hypothetical arithmetic | — | 194,000 INR | 1 |
| difference | hypothetical arithmetic | — | -2,000 INR | 1 |
| break-even | hypothetical arithmetic | — | 2,221.05 INR/quintal | 1 |
| realized profit | hypothetical arithmetic | — | NOT EVALUATED | — |

## Retrieval

English, collection-derived labels across ten licensed abstracts. Direct passage support was reviewed separately. No independent farmer-traffic or expert evaluation.

| Metric | Scope | Condition | Result | Sample size |
| --- | --- | --- | --- | --- |
| Recall@3 | held-out retrieval | — | 75.00% | 8 |
| Precision@3 | held-out retrieval | — | 25.00% | 8 |
| MRR | held-out retrieval | — | 75.00% | 8 |
| abstention | held-out retrieval | — | 100.00% (7/7) | 7 |
| citation resolution | held-out retrieval | — | 100.00% (6/6) | 6 |
| direct excerpt support | held-out retrieval | — | 83.33% (5/6) | 6 |
| median latency | held-out retrieval | Stage 8 recorded | 2.3231 ms | 15 |
| p95 latency | held-out retrieval | Stage 8 recorded | 240.9996 ms | 15 |
| hosted faithfulness | actual hosted | — | NOT EVALUATED | — |

## Assistant

Historical local tool-assisted run on curated English cases. Synthetic provider transport tests cover protocol behavior. Actual hosted and multilingual performance remain unmeasured. Available adapters: market, forecast, selling, weather, risk, knowledge, schemes, disease.

| Metric | Scope | Condition | Result | Sample size |
| --- | --- | --- | --- | --- |
| routing | local deterministic | — | 100.00% (27/27) | 27 |
| status correctness | local deterministic | — | 100.00% (27/27) | 27 |
| valid arguments | local deterministic | — | 100.00% (21/21) | 21 |
| evidence returned | local deterministic | — | 76.19% (16/21) | 21 |
| clarification | local deterministic | — | 100.00% (5/5) | 5 |
| provenance | local deterministic | — | 100.00% (24/24) | 24 |
| fact checks | local deterministic | — | 100.00% (10/10) | 10 |
| no evidence | local deterministic | — | 23.81% (5/21) | 21 |
| median latency | local deterministic | — | 8.84 ms | 27 |
| p95 latency | local deterministic | — | 249.19 ms | 27 |
| hosted routing | actual hosted | — | NOT EVALUATED | — |
| checks passed | synthetic transport | — | 13 count | 13 |
| checks passed | local deterministic | — | 2 count | 2 |

## Data quality

As of snapshot capture. Acquisition time and observation time have distinct meanings. Calendar gaps include possible non-trading days. The weather inventory reads stored forecasts without contacting the provider.

| Metric | Scope | Condition | Result | Sample size |
| --- | --- | --- | --- | --- |
| observations | archive inventory | — | 35,479 count | — |
| markets | archive inventory | — | 29 count | — |
| commodities | archive inventory | — | 5 count | — |
| series | archive inventory | — | 179 count | — |
| observation age | archive inventory | 2023-01-01 through 2026-04-20 | 213 days | — |
| trading-day gaps | archive inventory | No verified trading calendar | UNAVAILABLE | — |
| approved documents | archive inventory | — | 10 count | — |
| indexed passages | archive inventory | — | 20 count | — |

### Acquisition quality

| Partition | Raw slice | Accepted | Rejected | Duplicate | Conflicts |
| --- | --- | --- | --- | --- | --- |
| mandi_daily_2023.parquet | 12214 | 12214 | 0 | 0 | 0 |
| mandi_daily_2024.parquet | 12222 | 12222 | 0 | 0 | 0 |
| mandi_daily_2025.parquet | 10007 | 10007 | 0 | 0 | 0 |
| mandi_daily_2026.parquet | 1036 | 1036 | 0 | 0 | 0 |

### Last stored weather forecast

| Retrieved UTC | Freshness at capture | Hourly points | Fields | Source |
| --- | --- | --- | --- | --- |
| 2026-11-19 12:12:59.430087+00:00 | fresh | 72 | valid_at, temperature_c, rainfall_mm, humidity_percent, wind_kmh | https://api.open-meteo.com/v1/forecast |

## Reliability

Recorded Stage 11 benchmark: one first use and twelve warm calls per operation; twelve additional calls across four concurrent readers. Process-local diagnostic counters expire with their process. The process sample includes the reserved evaluation route returning HTTP 501.

| Metric | Scope | Condition | Result | Sample size |
| --- | --- | --- | --- | --- |
| median latency | historical benchmark | Health | 1.53 ms | 12 |
| p95 latency | historical benchmark | Health | 1.9 ms | 12 |
| median latency | historical benchmark | Historical price query | 4.03 ms | 12 |
| p95 latency | historical benchmark | Historical price query | 4.53 ms | 12 |
| median latency | historical benchmark | Historical forecast replay | 15.75 ms | 12 |
| p95 latency | historical benchmark | Historical forecast replay | 48.65 ms | 12 |
| median latency | historical benchmark | FAISS retrieval | 4 ms | 12 |
| p95 latency | historical benchmark | FAISS retrieval | 4.37 ms | 12 |
| median latency | historical benchmark | Local assistant market turn | 71.3 ms | 12 |
| p95 latency | historical benchmark | Local assistant market turn | 74.75 ms | 12 |
| requests | historical benchmark | — | 77 count | 77 |
| errors | historical benchmark | — | 0 count | 77 |
| timeouts | historical benchmark | — | 0 count | 77 |
| requests | runner process | — | 3 count | — |
| errors | runner process | — | 1 count | — |
| capacity rejections | runner process | — | 0 count | — |
| database available | runner process | — | 1 count | 1 |
| provider errors | runner process | — | UNAVAILABLE | — |
| timeouts | runner process | — | UNAVAILABLE | — |
| deployment-wide requests | runner process | — | UNAVAILABLE | — |

## Release readiness

Reviewer decisions apply to the trusted single-worker configuration. Test success cannot promote a deployment.

| Environment | Review decision |
| --- | --- |
| Local research/demo | Conditionally ready |
| Controlled staging | Blocked |
| Public deployment | Blocked |
