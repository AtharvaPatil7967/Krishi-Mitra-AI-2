# Functional requirements — Stage 2

Approved 15 November 2026. Fresh implementation only; no legacy code, CSV, weights or notebooks. Archived Day 1 plans live in docs/history/ and are not active requirements.

## Module 1: Crop Disease Detection

- Inputs: JPEG/PNG/WebP leaf image.
- Outputs: Supported crop/disease, confidence, abstention reason, symptoms and cited general guidance.
- Dependencies: Licensed labeled images, CPU model, reviewed guidance; Stage 5.
- Verification: validate inputs, supported/unsupported cases, unavailable provider/artifact, source dates, empty data and reproducible module-specific evaluation before release.

## Module 2: Commodity Price Forecasting

- Inputs: Commodity/variety/mandi IDs, observation range or origin and horizon/target date.
- Outputs: Dated observed prices; predicted modal INR/quintal, evaluation reference and optional calibrated interval.
- Dependencies: Verified historical acquisition, chronological backtests and artifact; Stages 3–4.
- Verification: validate inputs, supported/unsupported cases, unavailable provider/artifact, source dates, empty data and reproducible module-specific evaluation before release.

## Module 3: Smart Selling Decision Simulator

- Inputs: Quantity kg/quintal, observation and forecast IDs, explicit per-scenario costs and loss fractions.
- Outputs: Estimated net proceeds, difference, assumptions, uncertainty.
- Dependencies: Market and forecast records; deterministic service-owned arithmetic; Stage 7.
- Verification: validate inputs, supported/unsupported cases, unavailable provider/artifact, source dates, empty data and reproducible module-specific evaluation before release.

## Module 4: Weather and Crop-Risk Monitoring

- Inputs: Coordinates, days; snapshot ID, crop and growth stage for risks.
- Outputs: Temperature, rainfall, humidity, wind; explainable rule signals with sources and limitations.
- Dependencies: Verified provider, reviewed thresholds; Stage 6.
- Verification: validate inputs, supported/unsupported cases, unavailable provider/artifact, source dates, empty data and reproducible module-specific evaluation before release.

## Module 5: Agentic Agricultural Assistant

- Inputs: English/Hindi message and optional conversation ID.
- Outputs: Clarification, grounded answer or abstention; tool records, citations and warnings.
- Dependencies: Hosted LLM and allowlisted services; Stage 9.
- Verification: validate inputs, supported/unsupported cases, unavailable provider/artifact, source dates, empty data and reproducible module-specific evaluation before release.

## Module 6: Agricultural Knowledge Base and Government Schemes

- Inputs: Question, optional state ID and result limit.
- Outputs: Passages, official URLs, dates, applicability; no-context/outdated state.
- Dependencies: Permitted official corpus, embeddings and FAISS; Stage 8.
- Verification: validate inputs, supported/unsupported cases, unavailable provider/artifact, source dates, empty data and reproducible module-specific evaluation before release.

## Module 7: Reliability and Evaluation Dashboard

- Inputs: Summary request; later segment/horizon filters.
- Outputs: Traceable forecast MAE/RMSE, class metrics, citation correctness, tool success, latency/failures and freshness.
- Dependencies: Saved evaluations, labels and redacted execution logs; Stage 12.
- Verification: validate inputs, supported/unsupported cases, unavailable provider/artifact, source dates, empty data and reproducible module-specific evaluation before release.

## Shared acceptance and boundaries

Initial price targets: Tomato, Onion, Cabbage, Brinjal and Potato, subject to measured coverage. No default supported forecast horizon or disease confidence threshold is asserted before evaluation. Unknown/unsupported images abstain; softmax confidence is not automatically calibrated probability. Weather rules are indicators, not diagnoses. Scheme search never guarantees eligibility. Selling comparisons are estimates and never guarantee profit.

Each response includes provenance and warnings; absent observations are unavailable, not zero. Empty search results are permitted only after a successful real query. A failed provider is 503; unsupported inputs are 422; ambiguous identifiers require clarification/409. Current Stage 2 routes return 501. Exact API fields and constraints are in API_CONTRACTS.md and OpenAPI.

The LLM coordinates tools, never owns arithmetic, fetches arbitrary URLs, executes code or invents citations. Selling depends on market and forecast; risk depends on weather and cited knowledge; assistant composes modules 1–4 and 6; evaluation observes all modules. Frontend presents distinct observed/estimated/rule-based/guidance states with dates, loading/errors and accessible mobile layouts. Initial UI language is English; Hindi delivery belongs to subsequent UI/assistant work.

Non-goals: autonomous trading/spraying, individualized expert diagnosis, nationwide coverage without evidence, local large-model training. CPU-only inference, on-demand model loading and conservative memory budgeting (target <=4 GB backend peak, measured before release); expensive vision tuning in Colab. Privacy: image bytes ephemeral by default, no persisted chat/user history without consent. No authentication is needed for the local Stage 2 skeleton. Release must protect personal history and operational evaluation logs with authenticated ownership/admin checks; public read APIs need bounded request rates.
