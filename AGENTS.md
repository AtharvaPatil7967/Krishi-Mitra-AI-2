# Active project instructions â€” updated 15 November 2026

Application root: `D:\Refine_Krishi_mitra_ai\Project`.

## Authoritative fresh-start policy

The user's fresh-start and Stage 2 requests supersede ALL legacy-reuse instructions below and in historical docs.
- Build from scratch. Never copy/use previous prototype code, models, FinaliseDEMO.csv or other legacy datasets.
- Acquire future data newly from verified sources. Official APIs and fresh downloads are permitted in the appropriate stage only; verify dates, history, provenance and licenses.
- Never present random, synthetic or fabricated agricultural data as real observations.
- Stage 3 historical foundation completed on 18 November 2026. Official current-price updates remain unavailable. Stage 4 requires explicit approval; do not train or implement forecasting until authorized. Preserve new pinned historical acquisitions, provenance and exact market/variety/grade identities.
- Preserve historical documentation; old API/access and data claims are historical and unverified for this implementation.
- Work on one authorized stage. Update docs/STAGE_STATUS.md with executed checks and limitations; stop after reporting. Next stage requires explicit user authorization.
- Keep secrets, datasets, virtual environments and generated outputs out of Git. Do not expose secrets with VITE_ variables.
- Use the verified Python interpreter; do not assume the Windows py launcher works.

The original 14-stage brief follows for context. Its legacy acquisition/reuse directions are superseded by this section. Stage 2 must reconcile old architecture documents with the seven-module plan.

---

# Krishi Mitra AI â€” Codex project instructions

> Persistent engineering brief, stage-by-stage implementation plan, and execution protocol.
> **Read this file before changing any code.** If an existing repository instruction conflicts with this document, identify the conflict and ask before making destructive changes.

## 1. Mission

Build **Krishi Mitra AI â€” an AI-Powered Agricultural Decision Support System for Indian Farmers**: a unified, evidence-driven web platform for crop health, mandi prices and forecasts, selling scenarios, weather-related crop risks, and trustworthy agricultural Q&A. The platform must make limitations, uncertainty, sources, and calculations visible; it must not present model predictions as guaranteed facts or individualized expert diagnosis.

### Seven product modules

1. **Crop Disease Detection:** Upload a leaf image; predict among *supported* crop/disease classes; show confidence, limitations, and evidence-backed general care guidance; abstain on unclear/unsupported images.
2. **Mandi Price Forecasting:** Choose commodity, variety (when available), mandi, and validated forecast horizon/target date; show historical/latest prices, forecast, freshness, and calibrated uncertainty where possible. Initial target crops: tomato, onion, cabbage, brinjal, potato, subject to usable coverage.
3. **Smart Selling Simulator:** Compare estimated net proceeds for sell-now vs sell-later using live/verified price, predicted price, quantity, transport, storage, loss, and other costs. Clearly disclose assumptions; never guarantee profit.
4. **Weather & Crop-Risk Monitoring:** Retrieve weather through an API and produce explainable, rule-based risk indicators and general preventive guidance. A risk indicator is not a disease diagnosis.
5. **Agentic Agricultural Assistant:** Hosted LLM acts as a coordinator that selects/calls structured, validated backend tools; it must not invent prices, diagnoses, forecasts, scheme eligibility, or citations.
6. **Agricultural Knowledge Base (RAG):** Retrieve authorized ICAR/agricultural documents and relevant official government scheme material; ground generated answers in cited passages with URLs, titles, and source dates.
7. **Reliability & Evaluation Dashboard:** Show tested model metrics, time-series backtests, citation quality, tool-call/API failures, latency, and data freshness. Label data that is unavailable rather than fabricating metrics.

### Example end-to-end farmer journey

User: "I have 100 quintals of tomatoes in Pune. Should I sell today or wait 10 days?"

Assistant -> validated market data tool -> evaluated 10-day forecasting tool -> selling engine (ask for missing quantity/cost inputs when needed) -> optional retrieval of relevant guidance -> transparent comparison with sources, uncertainty, and clear assumptions.

## 2. Proposed architecture (adapt to inspected repository)

- **Frontend:** React + TypeScript + Vite; Tailwind CSS, Recharts; optional Framer Motion.
- **Backend:** Python + FastAPI; Pydantic v2 schemas; modular routers and services.
- **Persistence:** PostgreSQL for normalized prices, forecast records, source metadata, application records, and logs; keep migrations/versioning explicit.
- **Data/ML:** Pandas, NumPy, scikit-learn; XGBoost/CatBoost/statistical baselines for prices; PyTorch pretrained models for plant disease; evaluate before selecting.
- **Knowledge retrieval:** Embeddings + FAISS, source metadata, explicit document ingestion process.
- **Assistant:** Hosted instruction model with controlled function/tool calling, input schemas, bounded tool execution, and source-grounded responses.
- **Testing:** Pytest for backend, appropriate frontend tests, integration and end-to-end checks.
- **Source connectors:** AGMARKNET / data.gov.in for mandi prices; Open-Meteo weather initially, possible IMD adapter later; ICAR publications and official scheme portals/myScheme for curated knowledge.
- **Suggested folders** (do not overwrite existing layout without a reason): `backend/app/{api/v1,services,agents,schemas,models,data,repositories,integrations,core}`, `frontend/src/{components,pages,features,services,hooks,types}`, `data/{raw,processed,knowledge}`, `notebooks/`, `scripts/`, `tests/`, `docs/`.

**Hardware constraints:** Windows 11 laptop, Intel i5-12500H, 16 GB RAM, Intel Iris Xe integrated graphics; no local CUDA/NVIDIA GPU. Run FastAPI, frontend, classical ML and compact FAISS locally where practical. Use Colab for expensive vision fine-tuning and a hosted LLM API for inference. Never plan large-model training from scratch locally.

## 3. Data strategy and reality checks

- **Legacy data:** `FinaliseDEMO.csv` (or similarly named existing legacy CSV) reportedly contained 52,672 rows, 10 crops, seven Maharashtra mandis and dates spanning July 2020â€“July 2025 in the *previous audit*. **These numbers are unverified in the active workspace**. Inspect the actual file, schema, quality, units and temporal coverage before using any claim.
- **Mandi prices:** A live API may eliminate manual CSV downloads but does *not* remove the need for enough clean historical observations to train/test forecasts. Verify credentials, license, pagination, history, rate limits and freshness. Do not use legacy CSVs; acquire sufficient historical data newly after authorization.
- **Crop images:** Labeled healthy/diseased leaf images needed for training/testing; datasets may be obtained from PlantVillage or accessible licensed ICAR/AIKosh sources. APIs for *live classification* are not a substitute for transparent validation of our model. Check field-realism and use rights.
- **Weather:** Open-Meteo API for current/forecast data, with caching/failure handling. IMD integration only if access is available; no fabricated official API connectivity.
- **RAG and schemes:** Selected official documents/pages must be fetched lawfully, processed, indexed and periodically refreshed. Do not assume all myScheme or ICAR content has a public API. Cite source URLs and last-verified dates; avoid asserting eligibility as guaranteed.
- **Dashboard:** Use genuine saved predictions, reference labels, test outcomes, logs and timestamps. Do not generate demonstration numbers in production screens without explicit demo labels.
- Secrets belong in environment variables or a secret store, never the repository, client bundle, logs, or commits. Use `.env.example` with placeholders.

## 4. Verified vs reported starting status

- Previous Antigravity **Day 1 audit was reported complete** in the project summary, but must be checked against actual repository contents.
- A Day 2 setup prompt was prepared previously; **no Day 2 execution report was supplied**. Do not assume setup, APIs, models, frontend, or data integrations are complete.
- The original 30-day calendar began 12 Oct 2026 and ended 10 Nov 2026; those dates are past. Treat the day counts below as **development-day estimates**, not promised calendar dates.
- The active repository may differ from the legacy prototype. **Always inspect first; do not delete, overwrite, rename or migrate a valuable existing implementation without explaining the impact.**

## 5. Stage-gated execution contract â€” critical

**Work on one stage at a time. Do not implement future stages merely because they are listed here.** The user advances the project by issuing `Start Stage N`, `Continue Stage N`, or approving the next stage after review.

At the start of any session:
1. Inspect repository structure, version control status, README, project docs, tests, dependencies, and any existing `AGENTS.md`/stage-status file. Establish what actually exists (read-only first).
2. Reconcile what exists against this plan. Report **Verified complete / Partial / Not started / Blocked** for relevant stages, with short evidence (paths, commands, output).
3. If no explicit stage was authorized, provide a compact repository audit and recommend the next incomplete stage. **Do not make code changes in audit-only mode.**
4. If a stage *was* authorized, state the goal, exact files/modules likely to change, any blocker, and acceptance checks; then implement **only that stage**, minimizing unrelated edits.
5. Prefer small vertical slices: real schema -> service -> API -> tests -> minimal client hookup when it belongs to the current stage. Do not create nonfunctional placeholder integrations that look production-ready.
6. Execute available tests/linters/type-checks; inspect errors and resolve them when feasible. Distinguish actual passing checks from checks not run.
7. Update `docs/STAGE_STATUS.md` (create if missing), plus relevant architecture/README notes. Include files changed, commands/tests/results, source/API caveats, unresolved issues, and next exact stage.
8. Finish with **Stage N report**: Completed work, Files changed, Verification evidence, Blockers/risks, Is acceptance met?, Next stage recommendation. **Stop and await user instruction before starting another stage.**

**Never:** fabricate model results or API responses; silently hard-code credentials; assert that a third-party service works without checking; claim confidence is calibrated unless measured; use random train/test splits for time-series backtests; expose private information; overwrite preexisting code just to match a suggested folder tree.

**Quality baseline:** clear types/schemas, meaningful errors, source provenance, deterministic seed where applicable, reproducible model evaluation, separation of training from inference, tests for calculations and edge cases, and graceful failure paths when a third-party API is missing or unavailable.

## 6. The fourteen implementation stages

Each stage describes what to do and what must be verified before it can be marked **Complete**. The timeline totals about **30 development days** if no major blockers occur.

### Stage 1 â€” Audit, environment and scaffold (development days 1â€“2)

**Do:** Verify previous Day 1 work, current repository and workspace, Git status, Python/Node toolchain, Windows constraints and dependencies. Set up a Python virtual environment, backend FastAPI app/`GET /health`, React + TypeScript + Vite frontend, `.gitignore`, `.env.example`, logging/config basics, docs, and safe location of existing CSV. Respect existing files.

**Acceptance:** Backend health endpoint responds; frontend boots; environment and install commands are documented; repository changes are deliberate; actual Day 2 status is logged. If most of this is already complete, verify rather than redo.

### Stage 2 â€” Requirements, architecture and API contracts (day 3)

**Do:** Finalize requirements and non-goals, seven module boundaries, flow diagrams, trust boundaries, database schema, data provenance fields, and Pydantic request/response contracts. Write/update `docs/PROJECT_REQUIREMENTS.md`, `docs/ARCHITECTURE.md`, `docs/IMPLEMENTATION_PLAN.md`. Plan authentication and minimum privacy/security safeguards.

**Acceptance:** Each module has defined inputs, outputs, dependencies, errors, freshness/uncertainty and initial tests. No ambiguity about which layer owns calculations (services, not the LLM).

### Stage 3 â€” Data audit, acquisition and preprocessing (days 4â€“5)

**Do:** Acquire and inspect newly sourced historical data only; never use the legacy CSV. Verify row count, column names, dates, markets, units, missing/duplicate/outlier records and variety names. Create repeatable clean/load scripts with source metadata. Test AGMARKNET/data.gov.in historical/live access (keys, rate limit, pagination and licensing). Test Open-Meteo. Identify legally usable leaf-image and official knowledge sources. Persist cleaned historical data safely.

**Acceptance:** Reproducible pipeline + data quality report; trustworthy sample query; confirmed connector capability/limitation table. Distinguish historical vs latest and unavailable vs zero records.

### Stage 4 â€” Price forecasting and API (days 6â€“8)

**Do:** Build per-commodity/mandi (and variety where feasible) chronological features and baselines; evaluate XGBoost, CatBoost or suitable statistics; use walk-forward/chronological validation and avoid leakage. Report MAE/RMSE by horizon and segment; calibrate intervals only if data supports it. Persist reproducible model artifacts and metadata; provide forecasts only for validated horizons via a FastAPI API.

**Acceptance:** Reproducible backtest notebook/script, baseline comparison, recorded limitations, tested prediction service with real model artifact and validated horizon behavior. If no model beats a baseline, report this rather than exaggerating.

### Stage 5 â€” Crop disease image model (days 9â€“11)

**Do:** Select crop/disease classes supported by an actual licensed labeled dataset. Audit labels, duplicates, field-vs-lab generalization and splits. Evaluate pretrained CPU-deployable model(s) using PyTorch; fine-tune with Colab if needed; report confusion matrix and class-wise precision/recall/F1. Build image validation and unsupported/low-confidence abstention; serve saved model behind image-upload endpoint. Retrieve/attach carefully reviewed general guidance.

**Acceptance:** Saved reproducible inference model, held-out evaluation, real endpoint test with supported and unsupported images; no false claim of comprehensive diagnosis.

### Stage 6 â€” Weather and transparent crop-risk indicators (day 12)

**Do:** Implement Open-Meteo adapter, parameters, response validation, cache, freshness and timeout behavior. Derive **rule-based** crop-risk signals from reviewed agronomic thresholds, with explainable triggers; expose results via FastAPI. Document environmental limits and API fallbacks.

**Acceptance:** Endpoint works with verified API data, offline/error cases are tested, and every risk signal shows its trigger and limitation.

### Stage 7 â€” Sell-now vs sell-later simulator (day 13)

**Do:** Implement a pure Python calculation engine: inputs include quantity, unit, current market price, forecast, transport/storage and other costs, optional expected spoilage. Correctly compare estimated net proceeds in consistent units and show assumptions and uncertainty. Add endpoint and edge-case unit tests.

**Acceptance:** Transparent tested scenario calculations with error handling for missing/invalid quantity, negative costs and incompatible units. No guaranteed outcome claims.

### Stage 8 â€” Agricultural and scheme RAG (days 14â€“16)

**Do:** Ingest permitted ICAR publications and curated official scheme pages/documents, maintaining titles, URLs, dates, state applicability and licensing. Parse -> chunk -> embed -> FAISS index -> retrieve -> cite. Test grounded questions, missing context and outdated eligibility. Implement a retrieval service/API, update routine and review list.

**Acceptance:** Relevant passages retrieved with traceable citations; test set and review results; unsupported and outdated queries respond conservatively.

### Stage 9 â€” Agentic assistant and tool orchestration (days 17â€“19)

**Do:** Connect hosted LLM; implement typed tools for market, forecast, selling, disease results, weather and RAG/schemes; validate params, enforce tool budgets/timeouts and log calls. Compose evidence-grounded answers with sources, dates and forecast uncertainty; fail safely when tools or evidence unavailable. Test single-tool, multi-tool, prompt-injection and tool-error cases.

**Acceptance:** Real working example across multiple services with test logs; no invented tool values or citations; assistant clearly distinguishes model estimates from official data.

### Stage 10 â€” Farmer-facing React UI (days 20â€“23)

**Do:** Build accessible responsive navigation/dashboard and pages for image diagnosis, mandi history/forecasts and charts, selling comparison, weather risks, assistant chat with citations, official schemes, and a developer evaluation view. Show source date, load/error/empty states, unsupported input and uncertainty. Wire to real current endpoints as available.

**Acceptance:** All supported farmer workflows demonstrated on desktop/mobile layouts, with visible loading, validation and failures; avoid pretending mocked data is live.

### Stage 11 â€” Integration and security hardening (days 24â€“25)

**Do:** Connect React, FastAPI, models, database, RAG and external adapters end to end. Protect secrets, validate uploads and form values, restrict CORS, limit API exposure/rate where appropriate, add authentication if in release scope, handle retries/timeouts, request IDs and source audit logs. Review data privacy and resilient fallback behavior.

**Acceptance:** End-to-end farmer journeys pass; no secrets in source/client; missing credentials/failed providers produce safe user-visible errors.

### Stage 12 â€” Evaluation dashboard and QA (days 26â€“27)

**Do:** Publish honest metrics from real tests/logs: forecast horizon MAE/RMSE, disease class metrics, RAG grounded citation results, agent tool success, latency/failures, and data freshness. Run integration/regression tests, review usability, fix critical failures, document limitations and reproducibility.

**Acceptance:** Dashboard values are traceable to real records; test report lists passed, failed and unexecuted tests; core user paths are stable.

### Stage 13 â€” Production deployment (day 28)

**Do:** Prepare production builds, deployment configuration, database migrations, serving model artifacts/RAG index, secrets management, CORS/domain settings and basic monitoring. Choose infrastructure that can support CPU inference and projected usage; test startup, SSL and critical workflows in production.

**Acceptance:** Working public URL if infrastructure/keys are available; deploy steps and recovery instructions; no fabricated deployment success if blocked.

### Stage 14 â€” Documentation, final demo and handover (days 29â€“30)

**Do:** Complete README/setup, architecture and API docs, models/datasets/source licenses, evaluation/limitations, screenshots, reproducible demo script, final-year report and presentation. Verify the submitted artifact and release notes; prepare succinct project/resume description grounded in measured results.

**Acceptance:** Fresh-environment setup instructions are usable; demo covers at least disease, market forecast, selling comparison, weather, and evidence-grounded assistant; deliverables are auditable.

## 7. Suggested initial API surface (proposals; reconcile with existing code)

- `GET /health` â€” backend readiness.
- `GET /api/v1/markets/prices` â€” filtered, dated verified market records.
- `POST /api/v1/markets/forecast` â€” validated time-series forecast.
- `POST /api/v1/disease/predict` â€” multipart image upload, supported-class output or abstention.
- `GET /api/v1/weather` â€” forecast and rule-based crop risks.
- `POST /api/v1/decisions/compare` â€” explicit financial scenario inputs/results.
- `POST /api/v1/assistant/chat` â€” typed agent requests and structured evidence-backed responses.
- `GET /api/v1/schemes/search` â€” sources and freshness for scheme lookup.
- `GET /api/v1/evaluation/summary` â€” genuine performance/health metrics.

These are examples, not permission to invent endpoints that cannot function yet. Stage 2 must finalize naming, auth, types and error contracts.

## 8. Mandatory status and handoff files

Maintain `docs/STAGE_STATUS.md` with a concise status table and entries like:

```markdown
| Stage | Status | Evidence | Blockers |
|---|---|---|---|
| 1 | Partial | GET /health passes; frontend not verified | Node install pending |

## Stage N â€” YYYY-MM-DD
- Scope completed:
- Files changed:
- Commands/tests run and results:
- Acceptance checks (pass/fail/not run):
- Data/API/model limitations:
- Follow-up tasks:
- Next authorized stage: WAIT FOR USER APPROVAL
```

Use factual output, not example metrics, in the actual report. If relevant, add `docs/DATA_SOURCES.md`, `docs/MODEL_EVALUATION.md`, and `docs/API_CONTRACTS.md` as stages require. Never commit dataset downloads or trained weights accidentally if huge or license-prohibited; document how to reproduce their acquisition.

## 9. Initial Codex action when first receiving this brief

**Audit-only:** inspect the active repository, verify the reported Day 1 state and the unknown Day 2 status, find existing requirements/architecture and `FinaliseDEMO.csv` if present, then respond with:

1. Short verified current state, with evidence.
2. 14-stage status overview (Verified complete / Partial / Not started / Blocked).
3. Recommended first incomplete stage and its exact deliverables/tests.
4. Any genuine missing access/credentials/data blockers.

**Do not modify code or proceed through stages until the user says `Start Stage 1` (or authorizes another specific stage).** Once authorized, do the named stage only, verify, document, report, and stop.

## Current authorization: Stage 4
User authorized historical training/backtesting and forecasting API on 18 November 2026. Preserve exact series identity, prevent future-feature/label leakage, report measured results and stop after Stage 4. No Stage 5 or live forecasting claims.

Stage 4 completed for historical forecasting on 18 November 2026; serving is restricted to measured held-out replay. Eleven combinations supported under the documented exploratory gate; live503. No Stage 5 authorization. See docs/STAGE_STATUS.md before further work.

## Current authorization: Stage 5
User authorized newly acquired disease images, CPU transfer learning, validation/test evaluation, uncertainty/abstention, image upload API and frontend integration. No Stage 6. Use original PlantVillage CC BY-SA 3.0 author terms including trained algorithm; PlantDoc CC BY 4.0. Restrict field claims to measured evidence.

Stage 5 completed for research/demo screening only on 18 November 2026. Field validation is inadequate; preserve explicit restrictions. Stage 6 requires user approval. See docs/STAGE_STATUS.md for measured results and limitations.


## Stage 6 authorization and result

User authorized Stage6 weather monitoring, deterministic evidence-backed crop indicators, React UI, live verification and regressions on 18 November 2026. Preserve Stage5 research/demo restrictions; never use disease predictions as weather evidence. Stage6 now implements two reviewed NHB tomato temperature exposure screens; other target crops forecast-only. No station-observation API, infection probability or new disease model. Stage7 remains unauthorized. See docs/STAGE_STATUS.md and docs/CROP_WEATHER_RULE_SOURCES.md.
