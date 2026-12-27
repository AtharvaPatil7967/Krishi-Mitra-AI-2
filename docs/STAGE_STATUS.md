# Stage status â€” Krishi Mitra AI

## DEP.2 staging preparation - 27 December 2026

[Local verification](DEP2_IMPLEMENTATION_REPORT.md) passed 540 tests with no skips. Free synthetic staging authorized subject to capacity. Account access, provisioning and live acceptance pending. No transfer or DEP.3.

## DEP.1 managed hosting preparation - 27 December 2026

[Execution report](DEP1_IMPLEMENTATION_REPORT.md) and [cloud plan](CLOUD_DEPLOYMENT_PLAN.md). Local verification completed with documented skips. Docker relocation remains unconfirmed. No deployment or DEP.2 authorization. Earlier entries below record prior checkpoints.

## L.0.3 recovery checkpoint · 18 December 2026, 17:20 IST

All nine volume recovery checks passed. The operator has clearance for the single Desktop location change. Post-move verification and service restoration remain pending. No L.1 work.

[Maintenance dashboard](../.local/evaluations/1c8bdef2-c028-4674-bb8a-b427351b391e/dashboard.html) · Earlier entries below are historical.

## L.0.3 · 18 December 2026 IST

**Approved and paused before relocation.** Docker Desktop UI access was denied. Confirm the installed chooser and full volume recovery coverage before stopping services. 81 regression checks passed. Docker remains on C. No L.1 work. [Runbook](DOCKER_STORAGE_RELOCATION_RUNBOOK.md) · [Protected Resources dashboard](../.local/evaluations/c162a812-a62d-442f-9559-73b7b8c9b049/dashboard.html)

## Previous checkpoint · Phase L.0 · 18 December 2026

[Execution report](ENHANCEMENT_L_PART0_EXECUTION_REPORT.md) · D workspace and preflight verified, 546 distinct checks passed, 39 restored tables, original 0004 and K.6 package preserved. Global Docker relocation remains pending explicit approval and Desktop control verification. No shared cache deletion. [Future parts](PHASE_L_MASTER_ROADMAP.md) require separate authorization.

## Previous authorization · K.6 local handover · 18 December 2026

[Execution record](ENHANCEMENT_K_PART6_EXECUTION_REPORT.md) · 535 distinct passing checks, 91 API paths, 35,479 rows, 39 restored tables. Local release candidate only. Market 1,097 ms exceeds target by 75 ms. Security, independent validation and deployment admission remain open. Docker disk relocation awaits separate approval. No further phase started.

## Historical stage - Stage 14 verified for the authorized local scope

On 24 November 2026 the final documentation, handover and isolated demonstration checks passed. The authorized local roadmap is complete. Local research/demo is conditionally ready. Controlled staging and public deployment remain blocked. [Final acceptance](FINAL_ACCEPTANCE_CHECKLIST.md)

## Historical Stage 1 fresh-data snapshot (superseded by later entries)

No legacy code, models or datasets were copied or used. FinaliseDEMO.csv was not imported. No agricultural datasets were downloaded, external agricultural services connected or models trained. data/ and models/ contain directory markers only. The application health endpoint is the only implemented product API. The seven module cards are planned UI placeholders, not functioning agricultural features.

## Stage overview

| Stage | Status | Evidence / next work |
|---|---|---|
| 1 | Verified complete | Health service, frontend, locks, configuration, tests and documentation below |
| 2 | Verified complete | Typed contracts, 13 explicit 501 routes, PostgreSQL/source design, 33 backend and 5 browser tests |
| 3 | Verified complete | 35,479 newly acquired historical mandi rows; real APIs/idempotence/readiness verified; live official updates unavailable |
| 4 | Verified complete for historical forecasting | Five exact series, six methods, chronological tests, 11 supported historical replay combinations; live unavailable |
| 5 | Verified complete for research/demo | Real CPU model/upload/UI, group-safe subset and measured metrics; field deployment not ready |
| 6 | Verified complete for forecast-based exposure indicators | Reused Open-Meteo/PostgreSQL; two reviewed tomato rules; 96 backend and 15 browser tests pass; station observations unavailable |
| 7 | Verified complete for manual and historical modes | 11 replay combinations verified against PostgreSQL. 127 backend and 18 browser tests passed. |
| 8 | Verified complete for retrieval-only mode and scheme discovery | 10 studies, 20 FAISS passages, 2 schemes, 144 backend and 20 browser tests. See the Stage 8 entry below. |
| 9 | Tool-assisted scope verified. Full hosted capability partially completed. | Eight service adapters, temporary sessions, React chat, 27 evaluated cases and a mock-tested Responses adapter. See the Stage 9 entry. |
| 10 | Verified complete for the authorized farmer dashboard | Six integrated workspaces, historical market and replay screen, five tested viewport widths, 176 backend and 28 browser tests |
| 11 | Verified complete for authorized local engineering scope | 186 backend tests, 28 browser tests on each frontend configuration, verified disposable restore and three open dependency findings. See the Stage 11 entry below. |
| 12 | Verified for the authorized local evaluation scope | Private React dashboard, checked model and retrieval metrics, dated archive and reliability evidence. See the Stage 12 verification entry. |
| 13 | Verified for local deployment preparation | CPython 3.13.18, hash-locked Windows package, restricted runtime LOGIN, separate restored cluster and compiled dashboard. Real staging and public release blocked. |
| 14 | Verified for the authorized local handover scope | Technical and academic documentation, eleven rendered architecture diagrams, verified demonstration inputs and final regressions. |

## Environment verification

- Python 3.11.0: C:/Users/Atharva/AppData/Local/Programs/Python/Python311/python.exe.
- Node v22.19.0; npm 10.9.3; Git 2.50.0.windows.2.
- Before installation: C free 68,719,521,792 bytes; D free 160,004,161,536 bytes.
- Isolated .venv created using the verified Python executable. No global Python packages installed.
- Git initialized on main; ignore policy verified. No commit/remote/deployment created or identity changed.
- Previous Antigravity Day 1: seven historical docs preserved. Day 2 setup was absent before this work; Stage 1 now supplies environment/scaffold setup under the new fresh-data policy.

## Work completed

- Configurable FastAPI app and typed GET /health response: HTTP 200, {"status":"ok","application":"Krishi Mitra AI","version":"0.1.0"}.
- Basic logging and root-relative environment loading; explicit local CORS origins.
- Responsive React/TypeScript/Vite/Tailwind dashboard, seven clearly labeled planned modules, live backend status, five-second request timeout and retry action.
- No fabricated agricultural observations or health success fallback.
- Root/frontend environment examples; dependency manifests and lockfiles; Windows startup/setup/test instructions.
- Reproducible backend tests, browser integration tests and read-only ignore/data policy checker.

## Commands executed and results

Paths are relative to Project/ unless noted.

| Command / check | Result |
|---|---|
| Get-Command python,node,npm,git; version commands; Get-PSDrive C,D | Passed; environment above |
| git init -b main | Passed |
| verified python.exe -m venv .venv | Passed |
| .venv/Scripts/python.exe -m pip install -r backend/requirements.in | Initial sandbox DNS failure; approved elevated retry passed |
| .venv/Scripts/python.exe -m pip freeze | Saved backend/requirements.lock (25 application/test distributions) |
| .venv/Scripts/python.exe -m pip install -r backend/requirements.lock | Passed, all pinned requirements satisfied in existing environment; separate clean Python reinstall not run |
| .venv/Scripts/python.exe -m pip check | Passed: No broken requirements found |
| npm install --save-exact react react-dom (frontend) | Passed after stalled sandbox attempt was stopped and elevated retry used |
| npm install --save-dev --save-exact typescript vite @vitejs/plugin-react @types/react @types/react-dom tailwindcss @tailwindcss/vite @playwright/test (frontend) | Passed |
| npm ci (frontend) | Passed, exact lockfile reinstall; npm reported zero vulnerabilities |
| .venv/Scripts/python.exe -m pytest -c backend/pytest.ini backend/tests -v -o faulthandler_timeout=15 | 6 passed in 0.41s (outside sandbox); 1 dependency deprecation warning |
| npm run typecheck (frontend) | Passed |
| npm run build (frontend) | Passed; Vite production assets generated |
| npm run test:integration (frontend) | 5 passed in 6.1s using installed Edge and real local servers |
| .venv/Scripts/python.exe scripts/verify_git_policy.py | Passed: 11 ignored paths, 8 retained paths, empty data/model directories, main branch |
| git diff --check | No errors; limitation: newly created files are untracked, so this is not a full staged diff check |
| Desktop/mobile screenshot review | Passed visual review; no clipped content observed |

Backend tests: expected health JSON/status, both permitted frontend origins, denied unrelated origin, 404 for unimplemented route, invalid settings rejection.

Browser tests: real cross-origin health request (HTTP 200) and rendered version; all seven cards; no horizontal overflow at 360/768/1280 widths; no page errors in success case; injected connection refusal and successful real retry; HTTP 503; malformed health shape; non-JSON response. Error injections are explicit test fixtures, not production mock data. Desktop/mobile screenshots are ignored artifacts in frontend/test-results/. Playwright stops its owned servers after testing.

## Problems and fixes

- Scaffold helper initially touched an absent directory: corrected mkdir ordering; all requested directories now exist.
- Python registry DNS failed and npm stalled in sandbox: approved unsandboxed installs completed.
- Windows could not execute the initial forward-slash relative Python path in Playwright: changed to a Windows path using String.raw.
- Sandboxed pytest/browser-server startup stalled: stopped those attempts and ran approved tests outside the sandbox; both suites passed.
- Remaining non-blocking warnings: Starlette warns its HTTPX TestClient adapter is deprecated (still passes with required HTTPX); Playwright terminal color environment warning; pip latest-version notification check failed during the local lock validation. No application failures remain.

## Acceptance

All required checks pass: Git initialized/ignored paths correct; functional isolated environment and pinned dependency trees; backend startup/expected health; frontend startup and real connectivity; production build/typecheck; automated backend tests; env examples/README; no legacy imports; this status report.

No Stage 1 blockers or remaining essential work. Clean-machine Python reinstall and production deployment were not performed. Scope does not include agricultural APIs or datasets; credentials are not needed for Stage 1.

## Next stage recommendation (not authorized)

Stage 2: reconcile requirements/architecture/implementation plan against the seven modules and fresh-data-only policy; define module contracts, errors, freshness/uncertainty, database provenance schema and security/privacy boundaries. Preserve historical audit evidence, label stale claims, and finalize service-owned calculations. No acquisition/training until its own stage authorization.

## Files created

Existing seven historical documentation files were not modified. New Stage 1 files (excluding generated dependencies/build/test artifacts) follow; this file is also new.

- `.env.example`
- `.gitattributes`
- `.gitignore`
- `AGENTS.md`
- `README.md`
- `backend/app/__init__.py`
- `backend/app/api/__init__.py`
- `backend/app/core/__init__.py`
- `backend/app/core/config.py`
- `backend/app/core/logging.py`
- `backend/app/main.py`
- `backend/app/schemas/__init__.py`
- `backend/app/services/__init__.py`
- `backend/pytest.ini`
- `backend/requirements.in`
- `backend/requirements.lock`
- `backend/tests/test_health.py`
- `data/knowledge/.gitkeep`
- `data/processed/.gitkeep`
- `data/raw/.gitkeep`
- `frontend/.env.example`
- `frontend/index.html`
- `frontend/package-lock.json`
- `frontend/package.json`
- `frontend/playwright.config.ts`
- `frontend/src/App.tsx`
- `frontend/src/components/ConnectionStatus.tsx`
- `frontend/src/main.tsx`
- `frontend/src/pages/.gitkeep`
- `frontend/src/services/api.ts`
- `frontend/src/styles.css`
- `frontend/src/types/health.ts`
- `frontend/src/vite-env.d.ts`
- `frontend/tests/health.spec.ts`
- `frontend/tsconfig.json`
- `frontend/vite.config.ts`
- `models/.gitkeep`
- `notebooks/.gitkeep`
- `scripts/.gitkeep`
- `scripts/verify_git_policy.py`

## Installed direct dependency versions

Backend: FastAPI 0.163.1; Uvicorn 0.54.0; Pydantic 2.14.3; pydantic-settings 2.16.3; pytest 9.2.0; HTTPX 0.28.1. Full transitive versions: backend/requirements.lock.

- react 19.3.1
- react-dom 19.3.1
- @playwright/test 1.65.1
- @tailwindcss/vite 4.3.5
- @types/react 19.3.0
- @types/react-dom 19.3.0
- @vitejs/plugin-react 6.3.0
- tailwindcss 4.3.5
- typescript 7.0.2
- vite 8.3.8


## Stage 2 — 2026-11-15

Scope completed: seven module requirements; modular FastAPI architecture and Mermaid flows; Pydantic domain contracts; 13 documented /api/v1 skeleton endpoints; shared error envelopes with request IDs; PostgreSQL logical tables/PK/FK/index/retention/dedup design and ER diagram; fresh-source acquisition plan and common data standards; reconciled 14-stage roadmap. Current stage wording supersedes historical Stage 1 notes above. Only /health succeeds operationally; business routes return 501 for valid typed inputs or 422 for invalid requests. Disease multipart remains documentation-only and always returns 501 until Stage 5.

Files created: backend/app/schemas/contracts.py; backend/app/api/v1/{__init__.py,router.py}; backend/tests/test_contracts.py; docs/{API_CONTRACTS.md,DATABASE_DESIGN.md,DATA_SOURCE_STRATEGY.md,openapi.json}; docs/history/{PROJECT_REQUIREMENTS_DAY1.md,ARCHITECTURE_DAY1.md,IMPLEMENTATION_PLAN_DAY1.md}.
Files modified: backend/app/main.py (router/error/request ID/CORS wiring); backend/tests/test_health.py (404 test now uses a genuinely absent route); docs/{PROJECT_REQUIREMENTS.md,ARCHITECTURE.md,IMPLEMENTATION_PLAN.md,STAGE_STATUS.md}; historical notices added to docs/{DATA_SOURCES.md,DATA_INVENTORY.md,DECISIONS_AND_RISKS.md}; AGENTS.md (fresh-data conflicts/current scope); README.md (contract navigation). Frontend source and dependency locks unchanged.

Commands executed and verified:
- .venv/Scripts/python.exe -m pytest -c backend/pytest.ini backend/tests -q: **33 passed**, 0.72 seconds; includes six Stage 1 regressions, all skeleton endpoints, invalid requests, query cross-field dates, provenance timezone compatibility and OpenAPI generation. Earlier intermediate run: 32 passed before adding query cross-field regression.
- .venv/Scripts/python.exe -m pip check: **No broken requirements found**.
- npm run typecheck (frontend): passed.
- npm run build (frontend): passed, 18 modules, Vite 8.3.8.
- npm run test:integration (frontend): **5 passed**, 5.7 seconds; real health, responsive widths, failure/retry and malformed responses. This ran before the final Query-vs-Depends refinement; final backend suite covers that refinement, which does not affect /health or frontend.
- .venv/Scripts/python.exe scripts/verify_git_policy.py: passed, data/models remain empty.
- Generated docs/openapi.json directly from final app.openapi(); no agricultural records/examples populated.

Problems/fixes: used FastAPI Query models so cross-field query validation follows the consistent 422 error path rather than an uncaught dependency-model ValueError; updated the old 404 regression after adding the price route. No failed final checks. Existing Starlette HTTPX deprecation and Playwright color environment warnings remain non-blocking.

Acceptance: all ten Stage 2 criteria met. No new dependencies, database installations, migrations executed, external API access checks, acquisitions or training. Database is a reviewed logical design, not an executed schema; live migrations/constraints must be verified in a disposable PostgreSQL instance in Stage 3. Authentication, upload enforcement, operational retention and service-level freshness/horizon/lineage checks are explicit future release requirements, not claimed implemented.

Stage 3 prerequisites: explicit user authorization; source/access and license review, credentials where needed, selected resource IDs, verified observation/history coverage, migration tooling and disposable PostgreSQL for schema verification. Candidate services are not verified working integrations. No confirmed Stage 2 blockers. Next authorized stage: WAIT FOR USER APPROVAL. Do not automatically proceed to Stage 3.


## Stage 3 - 15 November 2026 (Asia/Kolkata)

Status: PARTIALLY COMPLETED. Stage 3 authorization supersedes older stage-only notes above. Fresh-data-only policy maintained. PostgreSQL/weather are operational; mandi access and historical price coverage remain blocked. Do not start Stage 4.

Completed: SQLAlchemy Core persistence, psycopg driver, Alembic 0001/frozen schema, local PostgreSQL 16.16, generated password in ignored .env, SCRAM loopback 55432; source registry/acquisitions/market metadata/prices/weather/quality tables; required constraints/indexes; bounded source HTTP adapter, preprocessing/quarantine/gap summaries, mandi credential/license/unit gates and paging; real Open-Meteo forecast/archive client and provenance/cache; stored market API implementation with explicit 503 for no data; actual database health route; CLI and measured report generator. No forecast/classifier/risk/RAG/agent implementation.

Live evidence: official mandi API timed out twice (no successful JSON, authentication response not observed); portal pages returned HTML only; key absent. Open-Meteo geocoding confirmed Pune (18.51957,73.85535). Forecast 24 hours on 2026-11-15 UTC and historical reanalysis 48 hours on 2026-10-01 through 2026-10-02 UTC acquired. PostgreSQL contains 2 sources, 3 acquisitions, 3 weather snapshots (96 point instances, 72 unique location/time/provider-kind points), 0 price observations. Repeat forecast snapshots overlap by design. 0 test-only sources in development database. Raw responses/manifests are ignored. Forecast/reanalysis values are model data, not station measurements.

Verification commands:
- .venv/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head: passed on development DB (revision 0001).
- .venv/Scripts/python.exe scripts/test_postgres.py: final results below; migration upgrade/downgrade/upgrade on isolated krishi_stage3_test only; fixture ingestion/read-back, duplicate prevention, weather/market API and source mocks. Fixtures written to temporary folders, not development records.
- npm run typecheck; npm run build; npm run test:integration (frontend): all passed; 5 browser tests, 6.0 seconds.
- .venv/Scripts/python.exe -m pip check: no broken requirements.
- .venv/Scripts/python.exe scripts/verify_git_policy.py: passed; raw data/local DB/secrets remain ignored, models empty. Updated earlier Stage 1 data-empty assertion because fresh data is now authorized.
- scripts/ingest.py weather --days 1 and --start 2026-10-01 --end 2026-10-02: real HTTP 200 and persisted validated responses.
- Real API read-back: database health 200; weather 200 with 24 points; market discovery 503 (no acquired prices).
- scripts/data_quality.py: measured report generated successfully from development PostgreSQL.

Tests originally exposed missing source_id projection in discovery, Windows degree-symbol/script encoding issues, and inconsistent int/float coordinate IDs; all corrected and retested. Initial failed runs (2 tests then 1) retained as execution history, not counted as passes. Starlette HTTPX deprecation warning remains non-blocking. No new frontend source features were needed. HTTPX request logging suppressed to avoid exposing future key-bearing URLs.

New/modified files: backend/app/{integrations/http.py,integrations/mandi.py,repositories/database.py,repositories/tables.py,repositories/ingestion.py,services/preprocessing.py,services/markets.py,services/weather.py,api/v1/router.py,core/config.py,core/logging.py}; package initializers; backend/{alembic.ini,migrations/env.py,migrations/initial_schema.py,migrations/versions/0001_data.py,requirements.in,requirements.lock}; backend/tests/{test_contracts.py,test_data_pipeline.py}; scripts/{ingest.py,test_postgres.py,data_quality.py,verify_git_policy.py}; .gitignore, .env.example, AGENTS.md, README.md; docs/{SOURCE_VERIFICATION_REPORT.md,DATA_QUALITY_REPORT.md,DATA_PIPELINE.md,DATA_INVENTORY.md,DATABASE_DESIGN.md,DATA_SOURCE_STRATEGY.md,API_CONTRACTS.md,openapi.json,STAGE_STATUS.md}. Ignored artifacts: .local PostgreSQL binaries/cluster, raw acquisition responses/manifests, .env generated credential. No credentials printed or embedded in tracked source.

Acceptance: source investigation, no legacy reuse, real weather integration, database migration/persistence, repeated-import tests, measured reporting and API unavailable behavior pass. Real mandi acquisition/metadata/history cannot pass yet: 0 price rows; provider limits, resource identity, license, source units and date coverage unconfirmed. Mandi connector is implemented and mock-tested but not live-verified. Historical date-range requests intentionally fail rather than pretend the current API supports history. No production database, full release security or future-stage services claimed.

Remaining Stage 3 work: obtain user-owned API credentials or a permitted newly downloaded official/credible historical export; verify exact resource, units, rights, filters/pagination/rate limits and most recent actual observation; acquire controlled Maharashtra/Pune target-crop samples then sufficient daily history per exact commodity/market/variety; review revisions/outliers/trading calendars; persist and regenerate measured quality/readiness results. CEDA is a documented potential non-commercial historical source requiring access/schema/license/attribution review; no CEDA dataset acquired. Next authorization: CONTINUE STAGE 3 after source access is available; Stage 4 NOT READY, NOT AUTHORIZED.

Final backend verification: **46 passed in 1.51s**, one non-blocking Starlette HTTPX deprecation warning. Includes deterministic successful mandi response/filter-mismatch tests in addition to the unavailable credential gate. Frontend final recorded result: **5 passed**, typecheck/build passed. Added locked distributions: SQLAlchemy 2.1.8, psycopg/psycopg-binary 3.3.9, Alembic 1.20.1, tzdata 2026.6, Mako 1.4.3, MarkupSafe 3.0.4. Ignore check explicitly confirmed .env, .local/pgdata and raw weather artifacts are excluded.


## Stage 3 continuation - 18 November 2026

Final status: COMPLETED for the authorized historical data foundation. Separate current-price official refresh remains unavailable (documented limitation), not simulated. Stage 4 requires explicit approval; only offline historical experiments are ready. Prior partial reports above are historical execution records superseded by this entry.

Selected source: newly downloaded AGMARKNET-derived Hugging Face annual Parquet mirror, revision 62ad5b49bc00c60b6303ddf3d74ea0718addb59b; 2023 added to the requested 2024–2026 years for unmerged two-year histories. All four files hash-match published LFS metadata. Explicit GODL-India declarations in mirror README and upstream Kaggle description plus original-provider/compiler/mirror attribution retained. HF license metadata other and empty LICENSE remain disclosed caveats; no direct official-download claim. Exact files/bytes/checksums/URLs/fetch times are in HISTORICAL_SOURCE.json. No prior prototype/CSV/model/notebook reused.

Measured acquisition: 196,726,598 bytes; 16,352,147 nationwide rows scanned; exact Pune-district target selection 35,479 raw, 35,479 accepted, 0 quarantine, 0 duplicate/conflicting rows under implemented checks. Imported dates 2023-01-01 to 2026-04-20. Nationwide 2026 file ends 2026-04-21; download date is not observation date. Five commodities, 29 exact market labels, nine variety IDs, 179 commodity/market/variety/grade series. APMC suffix and grade changes were not collapsed to inflate history. No interpolation or data alteration. Mirror already processed/aggregated upstream; cannot reconstruct original transactions/prior cleaning.

Real import verification: sample dry-runs validated 10 rows per requested year before full import. PostgreSQL read-back 35,479 observations, 7 acquisitions total (including existing weather), 35,479 acquisition-observation links. Full repeated import left all three counts unchanged. Commodity/market/variety APIs return HTTP 200 with 5/29/9 entries; price API HTTP 200 returns actual stored observations, source URL, observed dates and stale status. Optional grade query/output added without breaking existing requests. Forecast endpoint remains 501; /health unchanged. Existing weather/database components were reused, not rebuilt.

Official access results: official resource pages load as HTML shells; data.gov JSON times out and user-owned API key is absent. CEDA documented v1 commodity/geography/market/price routes return 401/no key. AGMARKNET 2.0 daily-price filters and price-trend filters return nginx 403, so no further report access attempted. No borrowed credentials, CAPTCHA solving, token/header imitation or bypass. Separate existing official updater is credential/license/unit gated and mock-tested, not live verified. These blockers affect current observations, not acquired historical baseline experiments.

Readiness: 38/179 exact series pass documented historical screening; 141 do not. Recommend tomato/Pune (Pimpri)/local/FAQ first: 710 dates, 757-day span, max gap 4 days, chronological 496/107/107 train/validation/test observations. Other candidates: cabbage same market/other/FAQ 684; onion Pune (Manjri)/local/FAQ 661; potato Pune (Manjri)/other/FAQ 654; brinjal Pune (Manjri)/other/FAQ 669. Detailed all-series counts, grades, gaps, reporting fractions, usable 30-day windows, target pairs and chronological windows: FORECASTING_READINESS.md and ignored series-readiness.json. Stage 4 may evaluate 1/3/7-day baselines, 14 only if coverage supports; no horizon or performance validated yet. Better fresh coverage, alias registry evidence and longer seasonal holdouts remain future data improvements. No live forecasting readiness claimed.

Code/config changes: scripts/{import_historical.py,mandi_readiness.py,verify_historical_live.py,historical_report.py,data_quality.py}; backend/app/repositories/ingestion.py bulk transactional/advisory-locked imports; backend/app/services/preprocessing.py explicit zero/extreme review quarantine; backend/app/services/markets.py archive stale and grade handling; backend/app/schemas/contracts.py optional grade fields; backend/tests/test_historical.py; backend/requirements.in and requirements.lock (PyArrow 26.0.1 added). No migration/schema recreation. Updated requested reports/README; added HISTORICAL_SOURCE.json, FORECASTING_READINESS.md; preserved weather quality evidence under DATA_QUALITY_WEATHER_STAGE3.md; API OpenAPI snapshot regenerated.

Verification:
- scripts/test_postgres.py: 51 passed, one existing Starlette HTTPX deprecation warning; isolated migration/database synthetic fixtures remain separate from dev records.
- scripts/verify_historical_live.py: real full import unchanged counts and real market API read-back pass; stub forecast still 501.
- Publisher SHA-256 integrity checks: four files passed; schema/date/type/filter/order/duplicate checks executed on acquired files.
- npm run typecheck and npm run build: passed; npm run test:integration: 5 passed in 6.7 seconds.
- Final dependency/ignore/report checks recorded below. Live provider/source access outcomes are recorded separately from deterministic mocked tests.

All nine continuation completion conditions met for historical acquisition. No model development, no Stage 4 start. Next authorized stage: WAIT FOR USER APPROVAL.

Final continuation verification: backend 51 passed in 2.48s; one existing non-blocking deprecation warning. Dependency consistency and all ignore checks passed. Reports regenerated from current PostgreSQL records. No remaining failed checks.


## Stage 4 - 18 November 2026

Status: COMPLETED FOR HISTORICAL FORECASTING, not live-ready. User authorized training/backtesting/service in this stage. PostgreSQL exact series audit confirmed tomato/Pune (Pimpri)/local/FAQ 710 unique dates, 2023-01-01 through 2025-01-26; 47 missing calendar days, max gap4. Four additional exact series (onion661, potato654, cabbage684, brinjal669) remain separate by commodity/market/variety/grade. No new or legacy datasets, aliases or interpolation.

Implemented pure 18-feature past-only pipeline; calendar h1/3/7/14 exact observed target alignment, missing target tracking; chronological 70/15/15 date cutoffs, target-date boundary purging; last, mean7 and exact annual365 baselines; scaled Ridge(alpha10), CPU XGBoost and CatBoost (120 trees/iterations, depth3, rate.04, seed42, two threads). No grid search/test tuning. Validation-only MAE selection, all models refit only on target labels before test-start, frozen-model rolling-origin final-test evaluation. Persisted snapshots, features/config, native models, source/code hashes, package versions, all per-origin predictions and error metrics. No interval/calibration claims.

Results: six methods x four horizons x five series. Eleven historical replay combinations supported; nine withheld when validation-selected model test MAE exceeded last-price. This withholding rule was applied after exploratory evaluation; not preregistered, and not an independent reliability guarantee. No test-driven reselection/refit occurred. Tomato selected last at h1/3/7: MAE/RMSE 270.10/405.69, 327.27/469.47, 478.42/671.04 INR/quintal; coverage96.2/95.2/95.0%, n102/99/95. Tomato h14 ridge failed against last (MAE895.87 vs589.20), retained in report but API422. XGBoost/CatBoost did not win validation on any series/horizon. Brinjal long-horizon errors remain large even where replay gate passes; no selling/deployment readiness claimed. Every score and exact split is in FORECASTING_EVALUATION.md, FORECAST_METRICS.csv, FORECAST_COMMON_METRICS.csv. Five plots generated; actual-predicted and horizon plots visually inspected.

API POST /api/v1/markets/forecast now uses exact IDs/grade, horizon or target date, historical held-out origin only. Defaults to explicit historical response; live mode503; unknown/withheld/out-of-window422; missing/corrupt artifact503. Historical replay recomputes features and reloads hash-checked locally trusted artifacts then compares saved result; it does not merely return a hardcoded prediction. Request/response extensions are optional additive mode/grade and result metadata; no existing fields removed. No SQL forecast tables claimed: artifacts/evaluation/backtest records are in ignored local registry. Source observation IDs remain in source snapshot/PG. Forecast/evaluation IDs identify registry records. Future other services retain501.

Files added: backend/app/forecasting/{__init__.py,data.py,features.py,experiment.py,service.py}; backend/tests/test_forecasting.py; scripts/{train_forecasting.py,report_forecasting.py,verify_forecasting.py}; docs/{FORECASTING_METHODOLOGY.md,FORECASTING_EVALUATION.md,MODEL_REGISTRY.md,FORECAST_RUN.json,FORECAST_REQUEST.json,FORECAST_METRICS.csv,FORECAST_COMMON_METRICS.csv,figures/forecasting/*.png}. Files changed: contracts.py, v1/router.py, test_contracts.py, scripts/{verify_historical_live.py,verify_git_policy.py}, requirements.in/lock, AGENTS.md, README.md, docs/API_CONTRACTS.md, docs/openapi.json, this status. Ignore-policy check now allows authorized models while confirming every generated artifact stays ignored. Model artifacts/snapshots under models/forecasting/ are not tracked. Existing data/weather/scaffold were preserved.

Commands/results: scripts/train_forecasting.py completed all20 horizon experiments on real PostgreSQL observations; scripts/report_forecasting.py generated real metrics/plots; scripts/verify_forecasting.py passed120 saved-artifact round trips, all20 series/horizon request/date-mode checks and live503 checks. scripts/test_postgres.py passed61 tests including prior regressions, future-data feature invariance, missing exact-day labels, purged target cutoffs, historical API validation/rejections, artifact corruption and registry absence. Frontend typecheck/build passed; five browser tests passed in7.7s. pip check passed. Final checks below.

Issues: initial training attempts occurred before dependency installation finished (missing sklearn/CatBoost); rerun after installation succeeded. Attempt to start already-running PG hit existing log lock; reused running database successfully. Matplotlib initially tried outside-workspace font cache; changed MPLCONFIGDIR to ignored .local/matplotlib. Existing Starlette HTTPX and terminal-color warnings are non-blocking. No remaining failed checks.

Limitations: retrospective aggregated source revision/publication vintages not reconstructible; origin's closing price assumed known, not an intraday forecast. Missing trading calendar; fixed model per validation/test block; small single-market samples and only one temporal holdout; no calibrated uncertainty. Historical accuracy does not imply future performance. Official current updates still blocked. Reproduce via locked versions and commands in FORECASTING_METHODOLOGY.md. Artifacts versioned and older runs preserved; no pickle loading. Stage5 not authorized. Next authorized stage: WAIT FOR USER APPROVAL.

Final acceptance: backend61 passed in2.43s; frontend5 passed; typecheck/build/pip check passed;120 artifact round trips passed and20 API combinations checked (11 accepted,9 withheld). Artifact ignore verification passed for all127 generated files. The initial ignore-check failure was a Windows text-stdin CRLF artifact, fixed with NUL-delimited Git input/output. No model file was exposed to Git. Source metadata and reports retained; no Stage5 work.


## Stage 5 - 18 November 2026

Status: COMPLETED FOR RESEARCH/DEMO SCREENING ONLY. All essential engineering acceptance checks pass; field performance is insufficient for farmer deployment and the UI explicitly restricts claims. No Stage6 work. Prior stage-only authorization statements above are historical and superseded by the user's Stage5 request.

Sources/licenses: newly acquired PlantVillage color images, pinned GitHub7f7ecc7e1eaca78107e3affe7cb5abd9427e139a / HF9e97599868962bd0079b8db4b7f1efa9185fa1e7; official leaf-map and group-safe train/test lists. HF card CC BY-SA3.0; original GitHub root license absent and loader assumption explicitly investigated; author primary paper arxiv1511.08060 page7 confirms CC BY-SA3.0 including trained algorithms. Attribution/license notice applied to new vision algorithms/weights. Independent PlantDoc publisher CC BY4.0, revision5467f6012d78d1c446145d5f582da6096f852ae8; matched original test images only. AIKosh public HTML inspected; no restricted downloads. No legacy material or generated training images.

Acquisition:1393 images /34,811,828 bytes (bounded individual downloads, not2.18GB archive);1389 retained after4 duplicate/overlap exclusions. Official split/group membership respected, no retained duplicate component crosses partitions.2776 unresolvable candidate leaf mappings excluded before bounded sampling; selected data only, not full official benchmark. Final supported-class train692/validation216/internal-test344; external44 across five matching labels; unknown validation45/test48 (Apple/bell pepper). Capture dates unknown. Image URLs, timestamps, SHA/leaf IDs/splits in ignored manifests; pinned source metadata tracked in DISEASE_SOURCES.json. Group/dHash safeguards imperfect for all semantic duplicates and lab-background bias persists.

Classes: Potato healthy/early blight/late blight; Tomato healthy/bacterial spot/early blight/late blight. Unknown crops/unlisted diseases unsupported. No forced healthy label for ambiguous PlantDoc classes. IDs use shared canonical commodity hashing.

Training: baseline54 color histogram/moment features and frozen ImageNet MobileNetV3-small576-feature head. Train-only feature mean/std; seven-class Linear head, CrossEntropy/AdamW, lr.003,weight_decay.01,batch32,max150epochs,patience15; seed42,torch deterministic,two CPU threads. No augmentation/fine-tuning/Colab/CUDA; cached deterministic features. Select architecture by validation macroF1: color .69784 vs MobileNet .87282. Test only after selection. Saved weights-only CPU checkpoint with hashes/config/classes/transforms/provenance/metrics/packages. Actual frozen inference matches training transform.

Selected internal held-out accuracy .91860, macro precision .92167, recall .92308, F1 .91888. Tomato early-blight recall weakest (34/52); complete confusion/per-class support in DISEASE_MODEL_EVALUATION.md. External raw accuracy18/44=.40909; matched-five-label macroF1 .36530 (all-seven-output macroF1 .26093, two absent healthy classes explicitly noted). External results not used to retune. Warm CPU median23.23ms,p9529.42ms on20 real test images, excluding cold load/upload.

Uncertainty: uncalibrated softmax. Validation-selected threshold .8526319 maximizes retained coverage under empirical >=90% selective accuracy/<=10% negative false acceptance (min10 accepts). Validation216 coverage80.09%, selective accuracy93.64%, negative false acceptance8.89%. Softmax-only internal test282/344 accepted,97.52% accuracy among accepted; external28/44 accepted,46.43% among accepted. Actual final service adds caller-crop consistency and training-derived pixel-variability screen: internal278/344 accepted,275 correct(98.92%); external22/44 accepted,13 correct(59.09%); unsupported test12/48 falsely accepted(25%). Raw-score ECE/Brier: validation .05833/.19995; internal .02946/.13661; external .45601/.98670. No calibrated probability/unknown-disease guarantee. Model/threshold selection never used external test. Quality cutoff is measured minimum training pixel std, not general blur detection.

API: real POST /api/v1/disease/predict and GET /api/v1/disease/classes. Multipart image,optional crop_id; bounded5MiB image/envelope; decoded JPEG/PNG/WebP/MIME matching,EXIF/RGB,32–4096 dimensions,12MP,single frame,bomb/corrupt rejection; no image persistence. One worker slot,15-second response deadline; timed-out native work retains slot until completion. Classified/abstained contract preserved with outcome/score-kind/supported-class additions. No symptoms, pesticide guidance or invented citations. Frontend supports crop selection,file preview,real submit/loading/result,uncalibrated score/abstention/errors/retry,canonical supported classes and prominent measured field warning. Existing dashboard/article structure and health/forecast/weather behaviors preserved.

Verification: final76 backend tests passed in12.27s (existing61 plus vision15); includes real CPU held-out inference, mock-only upload cases, group/component contamination assertions, deterministic preprocessing, corrupt/MIME/oversize/bomb safety, metadata/model absence/integrity path rejection,busy/timeout and unsupported/blank abstention. Final8 browser tests passed in17.7s: five existing plus actual trained-model upload/mobile, mocked uncertainty/loading and mocked error followed by real retry. Typecheck/build passed (19 modules). pip check passed, all datasets/models/.env remain ignored. Actual final-service held-out evaluation and calibration measurements are separate from fixture tests. Desktop/mobile screenshots reviewed; confusion plot generated.

Files added: backend/app/vision/{__init__.py,dataset.py,preprocessing.py,model.py,service.py,api.py,LICENSE.md}; backend/tests/test_vision.py; frontend/src/components/DiseasePanel.tsx; frontend/tests/disease.spec.ts; scripts/{acquire_vision.py,audit_vision.py,train_vision.py,verify_vision.py,calibration_vision.py,report_vision.py}; docs/{DISEASE_DATASET_AUDIT.md,DISEASE_MODEL_METHODOLOGY.md,DISEASE_MODEL_EVALUATION.md,DISEASE_MODEL_REGISTRY.md,DISEASE_SOURCES.json,DISEASE_RUN.json,DISEASE_SERVICE_EVALUATION.json,DISEASE_CALIBRATION.json,figures/vision/confusion.png}. Modified root instructions/README, API main/router/contracts/OpenAPI, test_contracts, test_postgres (bounded DB connection diagnostic), frontend App/styles, requirements.in/lock and status. Ignored artifacts under data/raw/images,data/processed/images,models/vision,.local/torch.

Issues resolved: stopped PG caused an initially stalled regression run; restarted existing cluster without rebuilding and bounded test-admin connection timeout. First browser test file used wrong cwd path and then had an extra parenthesis; fixed before successful runs. CPU packages install completed; no GPU dependency. Existing Starlette HTTPX/color warnings non-blocking. No unexecuted essential acceptance check; no independent fresh-machine reinstall or farmer deployment claimed.

Remaining limitations: small curated lab subset, external field failure/overconfidence, imperfect unknown detection, incomplete leaf-map coverage and semantic duplicate guarantees, no reviewed care guidance. Further data/field validation is needed before deployment; do not use high model score as diagnosis. Stage6 may be authorized separately; no automatic advancement. Next authorized stage: WAIT FOR USER APPROVAL.

Final documentation checks: OpenAPI regenerated successfully (initial report-helper import-path error corrected); vision/training/calibration scripts compile; dependency consistency and artifact ignore checks pass. The final backend/browser results above remain76/8 passing.


## Stage 6 - 18 November 2026

- Authorized scope completed: existing Stage3 adapter audited/reused; timestamp/duplicate validation, bounded cache/freshness, grid metadata; independent weather calculations and two reviewed NHB tomato temperature exposure rules; stored-snapshot or explicit-coordinate API; crop catalogue; responsive React weather charts/table/explanations/citations/loading/error/retry.
- Support: Tomato heat (>32 C, flowering/fruiting) and cold (<10 C) exposure. Moderate=threshold crossing, low=no crossing with complete inputs, unknown=insufficient. No high category or validated loss probability. Onion/potato/cabbage/brinjal forecast-only. No vision predictions, treatment generation or LLM used.
- Existing data audit: temperature C, relative humidity %, preceding-hour total precipitation mm and wind10m km/h already stored. No new weather variable, dependency or SQL migration required; additive metadata in validated JSONB. Requested coordinates and provider grid retained separately. Archived/legacy data cannot create current alerts.
- Live verification: scripts/verify_weather.py returned200; 72real Pune hourly points, 18Nov00:00Z to20Nov23:00Z, snapshot cccf5fb8-8e75-5fb2-a2ef-3b27f787c70d. Verified persisted row and snapshot replay200. 66 future samples evaluated, temperature16.3..30.4C; both rules not triggered. This is a recorded smoke result, not current advice. Full evidence docs/WEATHER_LIVE_SMOKE.json.
- Backend: `.venv/Scripts/python.exe scripts/test_postgres.py` final **96 passed**,10.13s; includes **20 Stage6 tests**, all Stage1-5 regressions, disposable PostgreSQL migration upgrade/downgrade/upgrade. No development rollback. Provider connection/timeout/retry tests retained.
- Browser: `npm run test:integration` final **15 passed**,27.1s (7weather,8existing). Real Pune request plus charts/table/citations/forecast-only crops; custom coordinates/loading/503/retry; stale and aging synthetic test fixtures; catalogue recovery, malformed response and deadline. 360/768/1280px screenshots inspected; no horizontal page overflow. Screenshots ignored under frontend/test-results.
- Build: `npm run build` passed (includes TypeScript). Git policy passed 11 ignored/8 retained probes and model artifact protection. Native forecasting verifier passed 120 artifact roundtrips/20 series-horizon API checks; live503 preserved. No disease retraining or artifact changes.
- Files: backend/app/services/{weather.py,weather_calculations.py,risk_service.py}; backend/app/schemas/contracts.py; backend/app/api/v1/router.py; backend/tests/{test_weather_risk.py,test_contracts.py}; frontend/src/{App.tsx,styles.css,components/WeatherPanel.tsx}; frontend/tests/weather.spec.ts; scripts/verify_weather.py; docs/{CROP_WEATHER_RULE_SOURCES.md,WEATHER_LIVE_SMOKE.json,STAGE6_REPORT.md,API_CONTRACTS.md,ARCHITECTURE.md,DATABASE_DESIGN.md,openapi.json,STAGE_STATUS.md}; README.md; AGENTS.md.
- Errors resolved: initial exact-label Playwright locator timed out (role-based locator fixed); Windows default decoding caused a temporary text encoding/typecheck failure (UTF-8 repaired); sandbox TestClient checks stalled (interrupted and rerun with approved local access). Existing PostgreSQL already running; attempted redundant start failed harmlessly, status checked and cluster reused. Final required checks pass. Existing Starlette/httpx deprecation and Node NO_COLOR/FORCE_COLOR warnings remain nonfailing; no dependency churn.
- Acceptance: pass for reviewed forecast-based indicators, API/live persistence, independent deterministic engine, source explanations, freshness/failure handling and responsive UI. Station observations unavailable and explicitly labeled; no IMD API or disease-infection capability claimed. Candidate ICAR portal timed out; NHB rule sources verified independently. Other rules deliberately inactive rather than guessed.
- Remaining limits: source publication dates unknown; model initialization time unknown; 2m grid forecast differs from field/canopy conditions; no continuous exposure duration, high category, field-loss validation, durable risk-event history or release rate limiting. Precipitation aggregates are null unless full unique intervals exist. Free weather API is noncommercial with attribution/rate restrictions.
- Stage7 readiness: contracts are present, but live official mandi updates and live price forecasts remain unavailable. A future authorized simulator must handle that explicitly and cannot claim a current sell-now recommendation from historical replay.
- Next authorized stage: **WAIT FOR USER APPROVAL**. Stage7 not started.


## Stage 7 - 18 November 2026

The Smart Selling Simulator supports user-entered prices and exact archived forecast replay. Decimal arithmetic computes gross and net proceeds, loss, break-even and five future price sensitivity cases. Historical replay matches the starting PostgreSQL observation UUID, series, date, value and provenance to the saved forecast origin. The dashboard shows expected proceeds and assumptions as well as explicit historical dates and data provenance.

Verification passed with 127 backend cases (31 selling cases), 18 Edge browser cases (three selling workflows), TypeScript and the production build. The read-only smoke test returned HTTP 200 for one eligible origin in each of all 11 supported replay combinations. The hypothetical example returned INR 196,000 now and INR 194,000 later, with INR 2,221.05 per quintal break-even. An initial browser assertion exposed trailing zeros in the displayed quantity. The formatting was corrected and all browser tests passed on rerun.

The engine and contracts are in backend/app/services/selling_service.py and backend/app/schemas/selling.py. The UI is in frontend/src/components/SellingPanel.tsx. See SELLING_SIMULATOR_EVALUATION.md for the file inventory, evidence and limitations, and ENHANCEMENT_BACKLOG.md for future work.

Live official price acquisition and calibrated forecast intervals remain unavailable. Stage 8 is ready for separate authorization. No Stage 8 implementation has begun.


## Stage 8 — 18 November 2026

**Complete for the authorized retrieval-only fallback and scheme discovery.** Ten verified Indian Journal of Horticulture research abstracts cover tomato, potato, onion, cabbage and brinjal. PostgreSQL migration 0002 adds versioned passages, the active 20-vector FAISS index and its checked ID mapping, run/evaluation logs and official scheme references. The district or state is displayed when established. The scope is historical English research.

The dashboard exposes filtered evidence search, source attribution and a separate directory for PM-KISAN and Maharashtra micro-irrigation. Held-out retrieval recovered six of eight labelled studies, abstained on all seven unsupported questions and resolved all six returned citations. Five excerpts directly supported the requested detail. Hosted generation and personal scheme eligibility are unavailable.

**Checks executed.** Full isolated PostgreSQL backend suite 144/144, full Edge suite 20/20, TypeScript, production build, dependency check and Git artifact policy passed. Reimport and rebuild returned identical index identity. The suites cover retained Stage 1–7 features, failure rollback, permission checks, prompt injection and revocation. Acquisition initially encountered publisher markup differences and repeated timeouts. The extractor was corrected and a separately licensed brinjal article replaced the unavailable selection. Two free-text scope errors were fixed and regression tested.

**Files.** New backend code lives in `backend/app/knowledge/`, `backend/app/schemas/knowledge.py`, `backend/app/services/rag_service.py` and `backend/migrations/versions/0002_knowledge.py`. Changed files include the v1 router, backend requirements and contract tests. Acquisition, publication and evaluation commands are in `scripts/acquire_embedding.py`, `scripts/acquire_knowledge.py`, `scripts/knowledge.py` and `scripts/evaluate_knowledge.py`. The frontend changes are in `KnowledgePanel.tsx`, `App.tsx` and the existing stylesheet. New tests are `test_knowledge.py` and `knowledge.spec.ts`. The README, database/API contracts, OpenAPI snapshot, backlog, source reviews, evaluation fixtures and measured reports document the release.

[Source decisions](RAG_SOURCE_VERIFICATION.md) · [Architecture](RAG_ARCHITECTURE.md) · [Ingestion](RAG_INGESTION_PIPELINE.md) · [Citation policy](RAG_CITATION_POLICY.md) · [Evaluation](RAG_RETRIEVAL_EVALUATION.md) · [Schemes](SCHEME_KNOWLEDGE_SOURCES.md)

Stage 9 requires a new authorization. The read-only knowledge service is available as an integration input. Any generated response still needs provider setup and passage-level support checks.


## Stage 9 execution report — 19 November 2026

**Status.** Completed and verified for the credential-less tool-assisted scope. Partially completed for full hosted conversational capability. A backend-only OpenAI Responses adapter is implemented with configurable model, bounded attempts, structured function calls, validated evidence selection and reported token usage. The project has no configured, authorized hosted credential and positive request budget. No live provider requests were made.

**Delivered.** Eight typed adapters wrap mandi prices, historical forecast replay, selling comparisons, weather, tomato exposure, agricultural knowledge, schemes and research leaf-screening information. A bounded orchestrator handles multi-tool queries and missing information. Short-lived sessions hold only extracted inputs and prior intents. The chat endpoint returns the mode, status, evidence, sources and request ID. React shows the conversation, tool cards, citations, retry and reset. The screening panel can share its result metadata with the assistant through an explicit action.

**Verified.** Full backend suite 176 passed. Full browser suite 23 passed, including mobile. TypeScript, production build and Python dependency check passed. The real-service local evaluation matched the expected tool set and outcome for 27/27 cases, validated 21/21 executed argument sets and passed 24/24 citation or provenance checks and 10/10 selected factual or label checks. Five calls correctly reported no evidence. The median local turn took 8.84 ms and p95 took 249.19 ms. The provider transport, grounding rejection, session isolation, stale-data handling, timeouts and fallback have separate controlled tests. An intermediate provider-test assertion was corrected before the passing full regression run.

**Files.** Backend implementation in `backend/app/agents/` and `backend/app/api/v1/router.py`, with contract and agent tests in `backend/tests/`. Frontend changes in `frontend/src/components/AssistantPanel.tsx`, `DiseasePanel.tsx`, `App.tsx`, `styles.css` and browser tests. Configuration in `.env.example`. Evaluation command in `scripts/evaluate_agent.py`. API schema, evaluation data and the documents linked below record this stage.

**Outstanding.** Verify actual hosted tool calls, multi-turn composition, grounding, citations, latency and usage under authorized model access and spending limits. English fallback, the local single-process session store, historical-only market data, tomato-only exposure and the Stage 8 source coverage limit apply. Stage 10 awaits separate authorization.

[Architecture](AGENT_ARCHITECTURE.md) · [Tool registry](AGENT_TOOL_REGISTRY.md) · [Provider configuration](AGENT_PROVIDER_CONFIGURATION.md) · [Evaluation and reproduction](AGENT_EVALUATION.md) · [Security](AGENT_SECURITY.md) · [Chat contract](API_CONTRACTS.md) · [Backlog](ENHANCEMENT_BACKLOG.md)

## Stage 10 execution report — 19 November 2026

**Scope completed.** Replaced the stacked foundation UI with a responsive shell, desktop sidebar, compact mobile navigation and Overview. Lazy-loaded workspaces preserve existing farmer flows. Added a market view with archive filters, latest record, historical chart and records, approved replay options, actual-versus-predicted target values, and held-out metrics. Weather, research, selling, screening and assistant continue to use the existing services. Assistant state stays in memory, and shared leaf results carry only the existing summary fields. No paid provider calls were used.

**Files.** Updated the React shell, HTML metadata, feature styles, existing panels, Playwright runner and browser tests. Added MarketPanel, shared SourceLink, a typed JSON and multipart request helper, shared market types and dashboard tests. Backend APIs and data artifacts required no changes. Updated the README and enhancement backlog and added the linked audit, architecture, design and verification documents.

**Checks.** Backend suite 176 passed. Edge browser suite 28 passed. TypeScript, production build, package consistency and Git artifact checks passed. Tested layouts at 360, 390, 768, 1280 and 1440 px and reviewed screenshots across mobile, tablet and desktop. Tested keyboard skip navigation, labeled controls, table scrolling and chart descriptions. Main JavaScript entry decreased from 262.94 kB to 228.69 kB. The Overview startup requested health and made zero agricultural API requests in the browser test.

**Limits and handoff.** The dashboard serves historical mandi data and approved replay. Weather exposure rules cover tomato, leaf screening remains research-only with 40.91% external PlantDoc accuracy, and the local assistant and interface are verified in English. A full assistive-technology and cross-browser audit is still pending. Stage 11 can use the verified local workflows as its integration baseline once authorized.

[Frontend audit](FRONTEND_AUDIT.md) · [Architecture](FRONTEND_ARCHITECTURE.md) · [Design system](UI_DESIGN_SYSTEM.md) · [Farmer workflows](FRONTEND_USER_JOURNEYS.md) · [Test evidence](FRONTEND_TEST_RESULTS.md)

## Stage 11 - Integration, security and release readiness (19 November 2026)

Completed for the authorized local engineering scope. Added bounded API intake, host and origin checks, private diagnostics, capped upstream access, database timeouts, frontend source-link enforcement and a compiled document CSP. Strengthened isolated test database identification. Added recovery, performance and candidate-file verification scripts. Updated the Python lock for Jinja2 3.1.6.

The final backend run passed 186 tests including CPU inference. All 28 Edge tests passed separately against the development server and the compiled bundle. TypeScript, build, OpenAPI snapshot, dependency consistency and release-file checks passed. A new private backup and repeat restore recovered 35,479 prices and 20 evidence passages, with real read-back under a temporary restricted role. The benchmark completed 77 local requests without errors or timeout.

Local demo is conditionally ready. The development database superuser, three Soup Sieve advisories on Python 3.11.0, two CPU packages outside scanner coverage, single-process limits, off-host recovery and deployment security remain release work. A setup syntax error found during the initial restore was corrected and the drill repeated. Stage 12 awaits authorization. [Integration report](INTEGRATION_TEST_REPORT.md) / [Finding tracker](SECURITY_FINDINGS.md) / [Release checklist](RELEASE_READINESS_CHECKLIST.md)

## Stage 12 - Private evaluation and reliability dashboard (19 November 2026)

The operator runner verified nine evidence sections and produced an offline React HTML report, typed JSON and checksum in a new ignored, access-controlled run directory. The source inventory, model comparison, system report and reliability summary can be regenerated from that snapshot. The farmer dashboard and reserved evaluation API retain their prior access boundary.

| Final check | Passed | Failed | Skipped |
|---|---:|---:|---:|
| Full backend, disposable regression database | 209 | 0 | 0 |
| Evaluation-specific backend subset (included above) | 23 | 0 | 0 |
| Development Edge farmer suite | 28 | 0 | 0 |
| Compiled Edge farmer suite | 28 | 0 | 0 |
| File-based operator dashboard, real snapshot and chart checks | 3 | 0 | 0 |

Python 3.11.0, project CPU builds, local PostgreSQL, Edge and one backend worker. The isolated regression runner disabled hosted AI. TypeScript, both frontend build targets, package consistency, Git ignore checks, sensitive-file checks and OpenAPI comparison passed. The anonymous evaluation route remained 501. The operator suite observed zero HTTP requests while exercising its sections. Windows directory access was verified for the operator, Administrators and SYSTEM only.

Forecast verification passed 120 model round trips and 20 series/horizon API cases. The complete final-service disease replay reproduced all three acceptance/correctness populations across 436 images. A separate CPU pass reproduced the internal and external confusion matrices and the saved ECE/Brier diagnostics on 216 validation, 344 internal and 44 external images. FAISS index identity, per-query outcomes and resolved citations matched the saved held-out run. The independent repeat of the curated local assistant run matched 27/27 routing and statuses, 21/21 valid arguments, 16/21 evidence returns, 24/24 provenance checks and 10/10 selected fact checks. Its median and p95 were 11.78 and 263.40 ms; the snapshot also preserves the earlier Stage 9 timings. The runner's three-request process sample included the expected reserved-route 501.

The initial Windows access-control command could not load its PowerShell module. The runner now uses the Windows access-control API directly and verifies the resulting restricted ACL. Two standalone checks stalled in the restricted sandbox at local service tests; both passed when rerun with loopback access. No held-out set was used to train or select a model. Local research/demo remains conditionally ready; staging and public release remain blocked. Stage 13 awaits separate authorization.

[Operator guide](EVALUATION_DASHBOARD_GUIDE.md) / [Source inventory](EVALUATION_EVIDENCE_INVENTORY.md) / [Measured results](SYSTEM_EVALUATION_REPORT.md) / [Model comparison](AI_MODEL_COMPARISON.md) / [Reliability summary](RELIABILITY_SUMMARY.md)

## Stage 13 - Deployment preparation (20 November 2026)

Created native packaging, private startup verification, runtime grants, failure and restart checks, CPU wheel verification and isolated browser regression configuration. Updated the deployment runbook, recovery and release decisions. Preserved the pinned historical Stage 11 evidence for Stage 12. The final rehearsal passed 209 backend, 28 development browser, 28 compiled browser and 3 offline operator tests. A real weather acquisition succeeded under the restricted login. No public endpoint or hosted LLM was enabled. Stage 14 awaits authorization. [Verification and corrections](STAGING_VERIFICATION.md) / [Release manifest](DEPLOYMENT_ARTIFACT_MANIFEST.md) / [Operator runbook](DEPLOYMENT_RUNBOOK.md)

## Stage 14 - Final documentation and handover (24 November 2026)

The CPython 3.13.18 isolated rehearsal passed 209 backend, 28 development browser, 28 compiled browser and three offline evaluation tests, with no failures or skips in the final run. The first rehearsal returned HTTP 503 on the screening smoke request. The repeat passed screening and the remaining suites and shut down successfully. Stage 9 hosted capability remains unevaluated. Future enhancements require separate authorization. [Verification](FINAL_DOCUMENTATION_AUDIT.md) · [Handover](DEVELOPER_HANDOVER.md) · [Enhancements](POST_COMPLETION_ENHANCEMENT_ROADMAP.md)

## Post-completion Enhancement Phase A (24 November 2026)

Verified within the authorized local scope. The original Stage 14 decision is preserved. The patched isolated rehearsal passed 210 backend, 28 development browser, 28 compiled browser and three private evaluation browser tests with zero failures or skips. The historical screening 503 was not reproduced and its root cause is not established. Local research/demo remains conditionally ready. Controlled staging and public deployment remain blocked. [Phase A report](ENHANCEMENT_A_FINAL_REPORT.md) · [Rehearsal and benchmarks](ENHANCEMENT_A_TEST_REPORT.md)

## Post-completion Enhancement Phase B (24 November 2026)

Partially completed. The active disease checkpoint and frozen data remain preserved. Audited original class errors, reviewed four source leads, wrote a pretraining protocol and implemented private data and paired-evaluation checks. No eligible new bundle or candidate exists. The isolated rehearsal passed 219 backend, 28 development browser, 28 compiled browser and three private evaluator tests. The offline nine-case subset passed again after historical Windows path normalization. Local research/demo remains conditionally ready. Staging and public release remain blocked. [Phase B report](ENHANCEMENT_B_FINAL_REPORT.md)

## Post-completion Enhancement Phase C

Partially completed. Official fresh-data integration is blocked pending an approved source, credentials or export, and verified units and rights. No new observations or prospective targets were added. The protected diagnostic connector and private prospective staging ledger passed the isolated rehearsal with 236 backend, 28 development browser, 28 compiled browser and 3 evaluation browser tests. Historical replay and release gates retain their verified scope. [Phase C report](ENHANCEMENT_C_FINAL_REPORT.md)

## Post-completion Enhancement Phase D

Partially completed. Phase D verified trusted-source citation checks, exact-market clarification and a private development rank comparison. No new corpus version or reranker was promoted. Independent English, Hindi, Marathi, code-mixed and live hosted evaluation remain unavailable. The final isolated rehearsal passed 237 backend, 28 development browser, 28 compiled browser and three private evaluation browser tests. Trusted local research/demo remains conditionally ready. Staging and public release remain blocked. [Phase D report](ENHANCEMENT_D_FINAL_REPORT.md)

## Enhancement Phase E — 24 November 2026

Verified for authorized local engineering scope. Improved farmer copy, contrasting controls, route and chat focus, rapid-filter cancellation, request recovery and exact archive labels. A date-free price search now makes one archive request. The private Phase D report shows 0 typed metrics, 2 tables and 7 rows and identifies inherited evidence and snapshot generation environments. Original snapshots were preserved.

CPython 3.13.18 passed the 224-file isolated rehearsal, 237 backend tests, 31 development Edge tests, 31 compiled Edge tests and 3 historical private report tests. The new derived report passed 4 private Edge tests. Both farmer builds passed 14 axe checkpoints per mode and emulated layouts at eight widths from 320 to 1440 CSS px. TypeScript, builds, dependency consistency, the 22-path API contract, 120 forecast artifact checks and repository hygiene checks passed. Real farmer, manual screen-reader, physical-device and field connectivity validation remain open. Trusted local research/demo remains conditionally ready. Controlled staging and public deployment remain blocked. [Execution report](ENHANCEMENT_E_FINAL_REPORT.md) · [Verification](ENHANCEMENT_E_TEST_REPORT.md)

## Enhancement Phase C continuation — 24 November 2026

Authenticated data.gov.in access verified against the official resource. The bounded unsorted crop sweep returned 93 statewide rows, 88 exact and valid, and 33 Pune district rows, 30 exact and valid. The latest exact observations for all five requested crops were dated 24 November 2026. The provider's Potato and Onion filters also matched Sweet Potato and Onion Green. Those rows were excluded. The original 35,479 historical observations were verified in a separate restored cluster. The private approved ledger remains empty pending endpoint-specific unit and ongoing access review and approval of the exact source-local series. Forecasting remains historical replay.

The isolated run passed 237 backend, 31 development browser, 31 compiled browser and 3 private report tests. The authenticated samples, source links, timestamps, body hashes and exclusions are recorded in the continuation report. [Execution report](ENHANCEMENT_C_API_CONTINUATION_REPORT.md)

## Enhancement Phase C Part 2 — 25 November 2026

Integration preparation verified. Real Pune collection returned 35 rows and 32 exact candidates across all five crops and eight market labels. Latest observation date was 24 November. Three related-crop rows were quarantined. Hash-checked receipt staging, revision handling and manual collection were verified with fixtures. The resource policy remains pending. The public latest-price API returns 503, the farmer workspace shows an unavailable state, and official ledger writes and publication did not occur. The restored archive retains 35,479 rows. Historical replay remains the only forecasting mode.

The isolated run passed 253 backend, 31 development browser, 31 compiled browser and 3 original private dashboard tests. Separate runs passed 4 existing derived report and 4 new monitoring report tests. Trusted local research/demo remains conditionally ready. Controlled staging and public deployment remain blocked. [Execution report](ENHANCEMENT_C_CONTINUATION_PART2_REPORT.md) · [Verification](ENHANCEMENT_C_CONTINUATION_TEST_REPORT.md)

## Enhancement Phase C Part 3 — 25 November 2026

Publication infrastructure verified in a disposable restore. Migration 0003, distinct operator and runtime roles, receipt-verified staging, append-only revision and publication, backup and restoration, and the published-only API and farmer view passed synthetic end-to-end checks. Real source approval remains pending. The 32 Pune candidates remain unapproved. There are zero real approved or published observations, and the genuine latest-price endpoint returns HTTP 503. The development listener at 127.0.0.1:55432 was unavailable and left untouched. The validated historical archive retains 35,479 observations. Forecasting remains historical replay.

Passed 254 backend, 32 development browser, 32 compiled browser, and 11 private evaluation tests. Trusted local research/demo remains conditionally ready. Controlled staging and public deployment remain blocked. [Part 3 report](ENHANCEMENT_C_CONTINUATION_PART3_REPORT.md)


## Remaining integration — 15 December 2026

Recovered the original development PostgreSQL cluster, verified a private backup and restore, and applied migration 0003. All 35,479 archive rows and their ordered record-hash checksum match the pre-migration database. The dedicated migration and publication roles and restricted runtime view permissions were verified.

Five authenticated Pune API requests returned 26 rows. The collector accepted 22 observations dated 15 December across five market labels and quarantined four related-crop rows. Source-unit state is `upstream_documented_resource_pending`. Real approved, provisional and published observations remain at zero pending exact resource-unit and independent access, retention and series decisions. The local assistant, confirmed-only manual selling selection, protected operator report and disabled scheduling definition are ready for the verified scope. Farmer-facing future forecasting and hosted AI remain inactive. Trusted local research and demonstration are conditionally ready. Controlled staging and public deployment remain blocked.

The final isolated rehearsal passed 257 backend, 33 development browser, 33 compiled browser and 3 original private evaluation tests. The additional snapshots passed 13 private tests. TypeScript, production build, accessibility, OpenAPI comparison, migration/role checks, archive integrity, backup/restore, model artifacts, FAISS and credential checks passed. Vision cold-start timing varied across runs.

[Execution report](REMAINING_INTEGRATION_REPORT.md) · [Operator runbook](MANDI_COLLECTION_RUNBOOK.md) · [AI work queue](REMAINING_AI_WORK_QUEUE.md)


## Enhancement Phase B continuation — 15 December 2026

Implemented bounded photo-quality rejection, additive disease API result states, accessible retake handling, verified startup preparation, private intake/calibration diagnostics, and audited train/development challenger preparation. Median first upload after readiness fell from 7,340 ms to 121 ms over five fresh processes per configuration. Total startup plus first-request time remained similar.

Reproduced the active champion's 316/344 internal and 18/44 historical PlantDoc top-1 scores. Acquired the licensed Banu and Deb archive and evaluated a 71-image single-station pilot. Without a crop hint, 11/24 supported images and 25/47 unsupported-disease images received tomato labels, all incorrect for the publisher's potato population. With Potato selected, the service abstained on all 71. The pilot lacks independent label and capture-group review. The checkpoint remains research-only. No challenger, calibrator or new unknown-input threshold was promoted.

Verified 261 backend, 34 development browser, 34 compiled browser and 22 private operator tests. The 351-test total preserves the earlier 339-test coverage. Verified OpenAPI, type checking, production build, accessibility, dataset hashes and overlap checks, artifact integrity, PostgreSQL permissions, all 35,479 historical rows, FAISS and credential scanning. Controlled staging and public release remain blocked pending independent field data.

[Execution report](ENHANCEMENT_B_REMAINING_IMPLEMENTATION_REPORT.md) · [External evaluation](VISION_EXTERNAL_EVALUATION_REPORT.md) · [Remaining work](REMAINING_AI_WORK_QUEUE.md)


## Enhancement Phase D Part 1 — 15 December 2026

Implemented the reviewed private document candidate path, geographic and named-topic restrictions, scheme reference integrity checks, expandable citation details, retrieval and chunking comparisons, and a private RAG operator view. The 10 approved horticulture abstracts, 20 passages, two factual scheme references and pinned 256-dimensional FAISS artifact were preserved. No permission-pending source was acquired or published.

On 24 curated development questions, the active scope rules retained 8/8 document recall and 6/8 directly supporting passages while improving unsupported abstention from 15/16 to 16/16. A BM25 reranker found 7/8 directly supporting passages and remains a candidate. Eight local API citations and two assistant citations matched approved text. Independent answer adjudication, additional corpus approval and hosted evaluation remain open.

Verified 263 backend, 34 development browser, 34 compiled browser and 29 private operator tests, totaling 360. The original archive, vision checkpoint, official publication boundary, FAISS checksum and OpenAPI contract passed. Trusted local demonstration is conditionally ready. Controlled staging and public deployment remain blocked.

[Execution report](ENHANCEMENT_D_PART1_EXECUTION_REPORT.md) · [Retrieval comparison](RAG_RETRIEVAL_COMPARISON.md) · [Evaluation](RAG_EVALUATION_REPORT.md)


## Krishi Mitra AI 2.0 — Phase D Part 2 local engineering

Added a narrow, turn-scoped crop and study-state context, explicit disabled-by-default provider networking, canonical evidence selection and bindings, scoped tool input validation, versioned prompts and cancellation. The original provider, deterministic tool fallback, RAG, market and vision integrations are reused. No persistent farm tables, new database migration, model download, hosted inference, autonomous action or public deployment was introduced.

Verified 269 backend, 36 development browser, 36 compiled browser and 29 private operator tests, totaling 370. The 23 OpenAPI paths, 35,479 archive observations, FAISS index fingerprint, 0003 migration head and research-only vision checkpoint were verified. The next bounded package is the authenticated farm-state foundation with owner isolation, profile, farm, plot and crop cycle. [Execution report](KRISHI_MITRA_AI_2_EXECUTION_REPORT.md) · [Master roadmap](KRISHI_MITRA_AI_2_MASTER_ROADMAP.md)

## Enhancement Phase F Part 1 — 16 December 2026

Implemented local authenticated My Farm onboarding, profile editing, owned farms and plots, and five supported crop cycles with history, provenance and archival. The original development database is on revision 0004 after protected backup, isolated restore, rollback rehearsal and runtime-role verification. Populated rollback was blocked as designed. All 35,479 historical observations, model and index fingerprints, 23 original API paths and zero official publications were verified. The original database has no farmer records.

Verified 274 backend, 37 development browser, 37 compiled browser and 37 private operator executions, totaling 385. TypeScript, production build, packaging, mobile keyboard focus, accessibility, reduced motion, concurrent capacity, credential checks and owner isolation passed. Phase F Part 2 requires separate authorization. Independent usability and production authentication/privacy work remain open. Public deployment remains blocked. [Execution report](ENHANCEMENT_F_PART1_EXECUTION_REPORT.md)

## Enhancement Phase F Part 2 — 16 December 2026

Implemented owner-isolated budgets, expenses and corrections, harvest and stock, manual sales and payments, interim financial summaries and a manual profitability scenario. Verified migration `0005` on a protected disposable restore, including empty and populated downgrade behavior. The original database remains at revision `0004`. Separate operator authorization for applying `0005` is pending. The financial workspace was verified on the isolated package and requires `0005` on the original cluster. Verified all 35,479 historical records, an empty official publication view, unchanged FAISS and research-only vision artifacts, and 38 preserved OpenAPI paths out of 53.

The final regression passed 281 backend, 38 development browser, 38 compiled browser and 46 private operator executions, totaling 403. Verified the compiled package, security boundaries, accessibility, exact arithmetic and concurrent inventory operations. Independent farmer use and production privacy controls remain open. Phase G Part 1 awaits a separate instruction. [Execution report](ENHANCEMENT_F_PART2_EXECUTION_REPORT.md)

## Enhancement Phase G Part 1 — 16 December 2026

Reproduced 10,787 saved champion predictions. Compared direct pooled and individual models on 38 exact FAQ series, five horizons and 9,825 final pairs. No challenger met the full research gate. Commodity/market archive availability, same-date comparison and explicit outlook unavailability are implemented. Financial context uses the existing owner boundary. Latest official publication remains gated and the original database stays on `0004` pending separate migration authorization.

Verified 285 backend, 39 development browser, 39 compiled browser and 56 private operator tests, totaling 419. Preserved 35,479 archive rows, the active FAISS and forecast artifacts, research vision and all 53 previous API paths. Phase G Part 2 awaits its own authorization. [Execution report](ENHANCEMENT_G_PART1_EXECUTION_REPORT.md)

## Enhancement Phase G Part 2 — 16 December 2026

Implemented the stateless multi-mandi selling planner with manual and exact archived references, confirmed published-only lookup, owned crop-cycle finances, immediate and delayed lots, storage limits, buyer cash deadlines and deterministic sensitivity. Independent exhaustive and MILP references agreed on all 60 synthetic cases. Browser checks verified accessibility at 360 CSS pixels and the farm-linked planner. The original database remains at `0004`. Farm-linked verification used the isolated `0005` restore.

Passed 296 backend, 41 development browser, 41 compiled browser and 67 private operator executions, totaling 445. The package preserved 35,479 historical observations, zero official publications and all 57 previous API paths. The active forecasting, FAISS and research-only vision artifacts passed the integrity checks. Next is Phase G Part 3 after separate authorization. [Execution report](ENHANCEMENT_G_PART2_EXECUTION_REPORT.md)

## Enhancement Phase G Part 3 — 16 December 2026

Implemented stateless cultivation profitability and budget-aware research in My Farm and Finance. The calculator compares five crops, exact price references and nine deterministic sensitivity cases under budget, land, water, labour and storage limits. The budget workflow verified two study-region comparisons and abstention on unsupported evidence and treatment requests. Multi-crop allocation awaits reviewed compatibility and resource coefficients.

Passed 311 backend, 44 development browser, 44 compiled browser and 79 private operator tests, totaling 478. The original database stayed on `0004`; owner-linked finance passed on the isolated `0005` restore. Preserved all 35,479 historical observations, 60 previous paths and the forecast, FAISS and research-only vision artifacts. Official publications remain at zero. Phase D Part 3 awaits separate authorization. [Execution report](ENHANCEMENT_G_PART3_EXECUTION_REPORT.md)

## Enhancement Phase D Part 3 — 16 December 2026

Implemented the read-only Farm Action Center with nine scoped local specialists, deterministic multi-intent routing, bounded dependency scheduling, ownership checks, validated financial and evidence results, partial previews and request cancellation. Added the assistant and My Farm entry points and explicit scenario handoffs. Benchmarked the existing scoped assistant and the manager on the same eight development-authored cases.

Passed 336 backend, 46 development browser, 46 compiled browser and 92 protected operator checks, totaling 520. Verified 68 API paths with 64 previous contracts preserved. The original database remains on `0004`. Farm-linked finance was verified on a disposable `0005` restore. Preserved all 35,479 historical observations, zero official publications, active FAISS and forecast artifacts, and research-only vision. Phase H awaits separate authorization. [Execution report](ENHANCEMENT_D_PART3_EXECUTION_REPORT.md)


## Enhancement Phase H — 17 December 2026

Complete for the authorized local engineering scope. Offline weather, water calculations, owner-only records, photo comparison and read-only environmental reviews passed on an isolated `0006` restore. Passed 358 backend, 48 development Edge, 48 compiled Edge and 106 protected operator executions, totaling 560. Preserved the original `0004` database, 35,479 historical mandi observations, all 68 previous API paths, the approved FAISS index and the existing forecast and research-only vision artifacts. Live provider activation, original database migration, field validation and Phase I require separate decisions. [Phase H execution report](ENHANCEMENT_H_EXECUTION_REPORT.md)

## Enhancement Phase I — 17 December 2026

Verified the redesigned local farmer shell, owner-scoped home, localized core workflows and voice-unavailable boundary. Passed 358 backend, 51 development Edge, 51 compiled Edge and 121 protected operator checks, totaling 581. Preserved all 82 API paths, the original `0004` database and its 35,479 archived mandi observations, along with the FAISS, forecast and research-only vision artifacts. Independent usability, broader translation, original database migration and Phase J remain pending. [Phase I execution report](ENHANCEMENT_I_EXECUTION_REPORT.md)

## Enhancement Phase J — 17 December 2026

Verified local damage evidence, collective transport simulations and private plant series. The combined suites passed 609 executions across 368 backend, 52 development Edge, 52 compiled Edge and 137 protected operator checks. All 82 prior routes and their schemas are preserved within 90 routes. The original database remains on 0004. Migration 0007 was exercised only on disposable restores. Final mobile Home readiness was 4,139 ms against a 3,630 ms target. Performance recovery remains partial and independent field validation is pending. [Phase J execution report](ENHANCEMENT_J_EXECUTION_REPORT.md)


## Phase K Part 1 · 17 December 2026

Bounded local readiness verification passed 626 executions including 17 new private dashboard checks. All 90 API paths and schemas matched. The original database stayed at 0004 and the disposable chain reached 0007. Populated recovery matched 18 table fingerprints. Both mobile latency targets remain open. Production release is blocked. [Execution report](ENHANCEMENT_K_PART1_EXECUTION_REPORT.md)

## Phase K Part 2 · 17 December 2026

Bounded local research and verification complete. 644 passing executions, 90 preserved paths and original revision 0004. No promotion. Independent field, prospective price, regional language and genuine inference evaluation remain blocked. [Execution report](ENHANCEMENT_K_PART2_EXECUTION_REPORT.md). Part 3 has not started.


## Phase K Part 3 · 17 December 2026

[Evaluation preparation](ENHANCEMENT_K_PART3_EXECUTION_REPORT.md) passed 665 regressions and 30 study-tool tests. The original database remains at 0004. No genuine participants or expert assessments. Recruitment, collection and Part 4 remain separately gated.


## Phase K Part 4 · 17 December 2026

[Local security and operational verification](ENHANCEMENT_K_PART4_EXECUTION_REPORT.md) completed for the bounded synthetic scope. The original remains 0004. Disposable 0008 passed isolated migration and encrypted-restore checks. Ninety existing paths remain intact and one new account path was added. All 740 test executions passed across backend, browsers, protected snapshots, study and fault tests. [Production gates](PRODUCTION_SECURITY_RELEASE_GATES.md) remain closed. K5 has not started.


## Phase K Part 5 · 17 December 2026

[Local preparation and native HTTPS rehearsal](ENHANCEMENT_K_PART5_EXECUTION_REPORT.md) verified. 790 successful executions include all 740 prior checks. Original 0004, 35,479 historical observations and 91 API paths preserved. Disposable 0008 passed encrypted restore and compatible application rollback. Docker engine and Compose structure confirmed. [Container execution, NGINX, external staging and production](STAGING_READINESS_MATRIX.md) are unverified or blocked. Phase K Part 6 has not started.


## Phase K.5B · 17 December 2026

[Container runtime report](ENHANCEMENT_K_PART5B_EXECUTION_REPORT.md) verifies the Linux API, compiled frontend, NGINX HTTPS, independent 0008 migration and restore, 25 synthetic steps, ownership, restart and rollback. The current default gateway refuses signup. All 790 baseline executions and 22 new snapshot checks passed. The protected original remains at 0004. Docker Desktop required a temporary local transport for the internal network. [Supply-chain findings](SUPPLY_CHAIN_SECURITY_EVALUATION.md), slow Market readiness and external gates remain open. No remote deployment or K6 work.

## K.5C · 18 December 2026

[Execution report](ENHANCEMENT_K_PART5C_EXECUTION_REPORT.md) · Local patching and integrated checks passed. 812 baseline and 23 dashboard executions. The final isolated Linux stack passed security gates, 39-table recovery and the 25-step synthetic workflow. Original 0004 unchanged. Market is 58 ms above target. No remote deployment. [Operator decision gate](STAGING_EXTERNAL_AUTHORIZATION_REQUESTS.md).
