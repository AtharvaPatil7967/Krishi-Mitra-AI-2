# Evaluation evidence inventory

Snapshot `428148ff-d138-4509-9d0b-88e06e3af591` captured 2026-11-19T12:21:57.746645+00:00. Git revision: unavailable (no committed HEAD).

Digests identify original files or canonical, sanitized database/test outputs. Historical artifacts can be rescored. Current database results and timings depend on the capture environment.

## Forecasting

Frozen models and chronological targets. The replay gate was chosen after exploratory test evaluation. Future reliability and calibrated intervals are unverified.

| Evidence identifier | Evaluation date | Dataset | Version | Category | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| models/forecasting/20261117T194519Z-9cff0989/registry.json | 2026-11-17 | Chronological Pune-area held-out targets | 20261117T194519Z-9cff0989 | predictive accuracy | 42577281d56a2e9429811460495d205a14c9a237bf7c984a3c38e59875c00b1f |

20 series/horizon entries with individual target counts. [Numeric comparison](AI_MODEL_COMPARISON.md)

## Disease screening

RESEARCH/DEMO ONLY — FIELD DIAGNOSTIC PERFORMANCE IS INSUFFICIENT. PlantDoc covers five reference labels across seven outputs. Raw softmax scores are uncalibrated. Selective accuracy uses accepted images only.

| Evidence identifier | Evaluation date | Dataset | Version | Category | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| models/vision/20261118T050148Z-30a6a2cc/metadata.json | 2026-11-18 | PlantVillage and matched PlantDoc held-out images | 20261118T050148Z-30a6a2cc | classification quality | c06fb9ced42b1ab2b8008df51f87b53f8a49c1819a3b8f426ec863422a24227d |
| docs/DISEASE_SERVICE_EVALUATION.json | 2026-11-18 | Final service with supplied supported crop | 20261118T050148Z-30a6a2cc | classification quality | bdd579310685c3ac27c094d680ae66145a0056457709e8e6e52dcbf8d6b0717d |
| docs/DISEASE_CALIBRATION.json | 2026-11-18 | Raw softmax diagnostic | 20261118T050148Z-30a6a2cc | classification quality | d33fbde6cc328d364d473541731f2409a9e1f0e6e791fe8652ce6a3315c88b3f |

Measured results and individual denominators: [module results](SYSTEM_EVALUATION_REPORT.md).

## Weather rules

Tomato exposure implementation checks use deterministic fixtures. Only the cited thresholds have agricultural source support. Other crops receive forecasts only.

| Evidence identifier | Evaluation date | Dataset | Version | Category | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| docs/CROP_WEATHER_RULE_SOURCES.md | 2026-11-18 | NHB tomato exposure guidance | 1.0.0 | rule correctness | f936e8a70fa191f211684114aa854fb9abc8301e2ecab5243a7b3c78596072fd |
| test_weather_risk.py rule fixtures | 2026-11-19 | test_weather_risk.py | Stage 12 regression | rule correctness | d843d5f2e162cf7618826780a25c07221381b99eebfa8d213a969b7690e97966 |

Measured results and individual denominators: [module results](SYSTEM_EVALUATION_REPORT.md).

## Selling simulator

Hypothetical case: 100 quintals at 2,000 or 2,200 INR/quintal, 5% loss, 10,000 INR storage and 4,000/5,000 INR transport. User assumptions; future prices, realized profit and storage loss have no field validation.

| Evidence identifier | Evaluation date | Dataset | Version | Category | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| test_selling.py hypothetical arithmetic | 2026-11-19 | test_selling.py | Stage 12 regression | rule correctness | 173be598b93defe823e5e37194568c12f59d3fa4461b685d4b5d4f25cd5ed887 |
| selling-reference-case | 2026-11-19 | 100 hypothetical quintals | Stage 7 decimal engine | rule correctness | 083cfe0236f393df1e7a984cd4a2a26560f2321a520e9e8c152d542760ab9743 |

Measured results and individual denominators: [module results](SYSTEM_EVALUATION_REPORT.md).

## Retrieval

English, collection-derived labels across ten licensed abstracts. Direct passage support was reviewed separately. No independent farmer-traffic or expert evaluation.

| Evidence identifier | Evaluation date | Dataset | Version | Category | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| docs/RAG_HELD_OUT.json | 2026-11-18 | Curated English abstract questions | minishlab/potion-base-8M@bf8b056651a2c21b8d2565580b8569da283cab23:mean-l2-v1 | retrieval quality | 1431a35c859cec2834af780c6607fbd9010174ac31435ef3cbc03118b2b3ed86 |
| docs/RAG_RETRIEVAL_EVALUATION.md | 2026-11-18 | Curated English abstract questions | minishlab/potion-base-8M@bf8b056651a2c21b8d2565580b8569da283cab23:mean-l2-v1 | retrieval quality | 118eeec7dc0dfae52dd0d5dfb6fb265241f6d580996f7b571a4c841005dc67f2 |

Measured results and individual denominators: [module results](SYSTEM_EVALUATION_REPORT.md).

## Assistant

Historical local tool-assisted run on curated English cases. Synthetic provider transport tests cover protocol behavior. Actual hosted and multilingual performance remain unmeasured. Available adapters: market, forecast, selling, weather, risk, knowledge, schemes, disease.

| Evidence identifier | Evaluation date | Dataset | Version | Category | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| docs/AGENT_EVAL_RESULTS.json | 2026-11-19 | 27 curated English cases | Stage 9 local router | tool orchestration | cd41a8958be77ed2338de9852ac0dd65ff999a9fc06314fca75b10a7f6be4388 |
| test_agent.py synthetic transport | 2026-11-19 | test_agent.py | Stage 12 regression | tool orchestration | 5ddaa059f44d3293462d584702616654b964aad89cde2fa31253c1eec0011def |
| test_agent.py local deterministic | 2026-11-19 | test_agent.py | Stage 12 regression | tool orchestration | 4685bd24d54ee92ecdd6cac3df7ee4a58472377c522610c7565aec7dfb01d16b |

Measured results and individual denominators: [module results](SYSTEM_EVALUATION_REPORT.md).

## Data quality

As of snapshot capture. Acquisition time and observation time have distinct meanings. Calendar gaps include possible non-trading days. The weather inventory reads stored forecasts without contacting the provider.

| Evidence identifier | Evaluation date | Dataset | Version | Category | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| postgres-inventory | 2026-11-19 | Read-only archive snapshot | Alembic 0002 | data coverage | 8382f11c7849856b6c81c19d13ca6677392343c023483f069e04ace301dd9dc8 |
| data/processed/mandi/import-summary.json | 2026-11-18 | Final historical partitions | Stage 3 importer | data coverage | 68adac7f7c650300f7f4da29ac8bfea0336d001720ee461fe9cc2cb87f178b2b |
| postgres-weather-snapshot | 2026-11-19 | Most recent stored forecast | Open-Meteo forecast | data coverage | 449816e7c454b9863888faaa1078678ed49551c8d69bb18556f35fc028b39c8a |

Measured results and individual denominators: [module results](SYSTEM_EVALUATION_REPORT.md).

## Reliability

Recorded Stage 11 benchmark: one first use and twelve warm calls per operation; twelve additional calls across four concurrent readers. Process-local diagnostic counters expire with their process. The process sample includes the reserved evaluation route returning HTTP 501.

| Evidence identifier | Evaluation date | Dataset | Version | Category | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| docs/RELIABILITY_TEST_REPORT.md | 2026-11-19 | Windows i5-12500H, single TestClient process | Stage 11 local benchmark | performance | 15d2f0c117b71b917079462ca19dc2c3891709385395c879935c607be16672ed |
| runner-process-counters | 2026-11-19 | Three local diagnostic requests | Stage 11 boundary | service reliability | 3100af29c0de8032071012359fc42562fd7be76c5b096a0a6fec9b8a619f28a7 |

Measured results and individual denominators: [module results](SYSTEM_EVALUATION_REPORT.md).

## Release readiness

Reviewer decisions apply to the trusted single-worker configuration. Test success cannot promote a deployment.

| Evidence identifier | Evaluation date | Dataset | Version | Category | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| docs/SECURITY_FINDINGS.md | 2026-11-19 | Release gates | Stage 11 reviewer decision | security/readiness | 698f13f37e6a7c1e89e34636794554178116d7381f7bf58ca178954c28bfa838 |
| docs/RELEASE_READINESS_CHECKLIST.md | 2026-11-19 | Release gates | Stage 11 reviewer decision | security/readiness | 82ca0306121c0981879e492019399aed2eb97ef5b644a98cf2753ad80a419352 |

Full per-class counts, model-method comparisons, distinct source identities and query-level details are available in the private dashboard. The direct support review is a historical human judgment and cannot be regenerated by citation resolution.
