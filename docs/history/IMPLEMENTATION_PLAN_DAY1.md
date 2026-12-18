# Krishi Mitra AI — 30-Day Implementation Plan & Daily Milestones

**Document Version:** 1.0.0  
**Schedule Span:** Day 1 (12/13 October 2026) to Day 30 (10 November 2026)  
**Methodology:** Step-by-step modular development with test-driven validation, reproducible benchmarking, and daily deliverables.  
**Hardware Profile:** CPU-Centric Development (Intel Core i5-12500H, 16 GB RAM, Integrated Graphics).

---

## 1. Master Phase Breakdown

```mermaid
flowchart LR
    P1["Phase 1 (Days 1-3)\nAudit, Environment\n& Architecture"] --> P2["Phase 2 (Days 4-8)\nMandi Price Pipeline\n& Forecasting API"]
    P2 --> P3["Phase 3 (Days 9-11)\nCrop Disease Vision\nMulti-Model Benchmarking"]
    P3 --> P4["Phase 4 (Days 12-14)\nLLM Connection &\nTyped Tool Calling"]
    P4 --> P5["Phase 5 (Days 15-17)\nRAG Knowledge &\nScheme Retrieval"]
    P5 --> P6["Phase 6 (Day 18)\nWeather API &\nAgronomic Risk"]
    P6 --> P7["Phase 7 (Days 19-23)\nReact/TS Frontend\n& Localization"]
    P7 --> P8["Phase 8 (Days 24-27)\nIntegration, Security\n& System Evaluation"]
    P8 --> P9["Phase 9 (Days 28-30)\nDeployment, Demo\n& Resume Evidence"]
```

---

## 2. Daily Schedule, Tasks, and Deliverables

### Phase 1: Audit, Environment & Architecture (Days 1–3)

#### Day 1 (12/13 Oct) — Project Audit & Environment Assessment
- **Tasks:**
  - Audit workspace, Git status, directory structure, and legacy files.
  - Audit laptop hardware (CPU, RAM, SSD partitions, GPU/CUDA absence).
  - Inspect existing Python runtime, Node.js, and installed packages.
  - Profile legacy mandi dataset (`FinaliseDEMO.csv`).
  - Verify live HTTP status and authentication of Indian agricultural sources (AGMARKNET, IMD, AIKosh, myScheme, ICAR).
  - Author complete Day 1 documentation suite in `docs/`.
- **Deliverables:**
  - `docs/PROJECT_REQUIREMENTS.md`
  - `docs/ENVIRONMENT_AUDIT.md`
  - `docs/DATA_INVENTORY.md`
  - `docs/ARCHITECTURE.md`
  - `docs/DATA_SOURCES.md`
  - `docs/IMPLEMENTATION_PLAN.md`
  - `docs/DECISIONS_AND_RISKS.md`
- **Dependencies:** None.

#### Day 2 (13/14 Oct) — Environment Isolation & Data Setup
- **Tasks:**
  - Initialize Git repository with comprehensive `.gitignore` in `Project/`.
  - Create isolated Python 3.11 virtual environment (`.venv`).
  - Install core backend dependencies (`fastapi`, `uvicorn`, `pydantic`, `pytest`, `pandas`, `xgboost`, `scikit-learn`).
  - Establish project directory structure (`backend/app/`, `data/raw/`, `data/processed/`, `tests/`).
  - Securely copy and register `FinaliseDEMO.csv` into `data/raw/mandi/`.
- **Deliverables:** Working virtual environment, initialized Git repo, directory scaffolding, locked `requirements.txt`.
- **Dependencies:** Day 1 Audit.

#### Day 3 (14/15 Oct) — Architecture Contracts & API Skeleton
- **Tasks:**
  - Define Pydantic V2 schemas for all core data contracts (`ForecastRequest`, `ForecastResponse`, `DiagnoseResponse`, `WeatherRiskResponse`, `ChatRequest`).
  - Build minimal FastAPI app skeleton with `/health` and structured error handlers.
  - Write unit tests validating request validation rules (e.g., rejecting conflicting horizon mode fields).
- **Deliverables:** Executable FastAPI skeleton running locally, Pydantic schemas, passing schema unit tests.
- **Dependencies:** Day 2 Environment.

---

### Phase 2: Mandi Price Pipeline, Baselines & Forecasting Engine (Days 4–8)

#### Day 4 (15/16 Oct) — Mandi Price Data Ingestion & Profiling
- **Tasks:**
  - Implement raw CSV ingestion module for `FinaliseDEMO.csv`.
  - Profile calendar gaps, trading holiday distributions, and volume variations across the 10 crops and 7 mandis.
  - Test live `data.gov.in` AGMARKNET API using developer key and build rate-limited ingestion adapter.
- **Deliverables:** `ingest_mandi.py`, raw data quality report, unit tests for ingestion parsing.
- **Dependencies:** Day 3 Schemas.

#### Day 5 (16/17 Oct) — Data Cleaning, Normalization & Market Resolver
- **Tasks:**
  - Normalize market names, district names, and commodity varieties into canonical entities.
  - Implement fuzzy canonical `MarketResolver` mapping colloquial farmer queries (e.g., "Pune", "Haveli") to standardized IDs.
  - Formulate structured handling of non-trading days without forward-filling misleading artificial prices.
  - Export cleaned parquet/CSV datasets to `data/processed/mandi/`.
- **Deliverables:** `market_resolver.py`, `clean_mandi_data.py`, cleaned dataset, test suite.
- **Dependencies:** Day 4 Ingestion.

#### Day 6 (17/18 Oct) — Chronological Validation & Baseline Models
- **Tasks:**
  - Establish strict rolling-origin chronological train/test splitting (no future data leakage).
  - Implement naive benchmark models:
    - **Last-Observation Baseline** ($\hat{y}_{t+h} = y_t$)
    - **Seasonal-Naive Baseline** ($\hat{y}_{t+h} = y_{t+h-365}$)
  - Evaluate baseline MAE, RMSE, and MAPE across horizons (1, 3, 7, 14 days) for Tomato in Pune.
- **Deliverables:** `baselines.py`, evaluation script, baseline performance benchmark table.
- **Dependencies:** Day 5 Clean Data.

#### Day 7 (18/19 Oct) — Machine Learning Forecasting Model & Flexible API
- **Tasks:**
  - Engineer time-series features (lags 1–14, rolling 7/14-day mean/std, day-of-week, calendar month).
  - Train multi-horizon XGBoost / CatBoost regression models.
  - Implement `POST /api/v1/markets/forecast` endpoint supporting both `forecast_mode="days"` and `forecast_mode="date"`.
  - Enforce backend validation rejecting unsupported horizons ($> \text{max\_validated}$).
- **Deliverables:** `forecast_service.py`, FastAPI route, automated endpoint integration tests.
- **Dependencies:** Day 6 Baselines.

#### Day 8 (19/20 Oct) — Forecast Quality & Uncertainty Calibration
- **Tasks:**
  - Calculate prediction intervals (e.g., 80% coverage) using empirical quantile residuals.
  - Generate comprehensive model comparison report (XGBoost vs. Baselines) across commodities and horizons.
  - Document supported vs. unsupported horizon policies and missing-data behavior.
- **Deliverables:** `docs/PRICE_FORECAST_EVALUATION.md`, calibrated intervals in API response.
- **Dependencies:** Day 7 Forecast API.

---

### Phase 3: Crop Disease Vision — Multi-Model Benchmarking (Days 9–11)

#### Day 9 (20/21 Oct) — Vision Dataset Curation & Leakage-Safe Splitting
- **Tasks:**
  - Download verified leaf disease dataset (tomato disease subset, ~250 MB).
  - Inspect class balance (Healthy, Early Blight, Late Blight, Leaf Mold, Bacterial Spot, Yellow Leaf Curl).
  - Group near-duplicate photos by session/background to prevent data leakage between train/test splits.
  - Document image resolutions, lighting conditions, and licensing.
- **Deliverables:** Curated image folder with train/val/test splits, `docs/VISION_DATASET_AUDIT.md`.
- **Dependencies:** Phase 1 Scaffolding.

#### Day 10 (21/22 Oct) — Multi-Candidate Vision Model Benchmarking
- **Tasks:**
  - Install PyTorch (CPU-only wheel) and `timm`.
  - Set up unified benchmarking pipeline using identical preprocessing (resize 224x224, ImageNet normalization).
  - Benchmark candidate models on CPU:
    1. **ConvNeXt-Tiny** (frozen backbone + classification head)
    2. **EfficientNetV2-S** (frozen backbone + classification head)
    3. **DINOv2 (ViT-S/14)** (frozen embedding extractor + linear probe)
  - Measure Macro-F1, per-class recall, CPU inference latency (ms), and peak memory (RAM).
- **Deliverables:** `benchmark_vision.py`, benchmark comparison log.
- **Dependencies:** Day 9 Dataset.

#### Day 11 (22/23 Oct) — Vision Model Selection & Inference Service
- **Tasks:**
  - Select winning model based on trade-off between Macro-F1, CPU inference latency ($< 1.5\text{ s}$), and RAM footprint.
  - Export model weights (`best_vision_model.pt`) and class mapping JSON.
  - Implement `POST /api/v1/vision/diagnose` endpoint with input validation, confidence thresholding, and low-confidence warning.
- **Deliverables:** `vision_service.py`, FastAPI endpoint, unit tests with synthetic and real images.
- **Dependencies:** Day 10 Benchmarks.

---

### Phase 4: Hosted LLM Connection & Agent Orchestration (Days 12–14)

#### Day 12 (23/24 Oct) — Hosted LLM Client & Secure Chat Endpoint
- **Tasks:**
  - Configure hosted instruction LLM SDK (e.g., Google GenAI Gemini Flash / OpenAI).
  - Store API keys strictly in `.env` (never committed).
  - Implement basic async chat route (`POST /api/v1/assistant/chat`) with fallback error handling.
- **Deliverables:** Working LLM connection, chat endpoint, secret handling validation.
- **Dependencies:** Day 3 FastAPI Skeleton.

#### Day 13 (24/25 Oct) — Typed Tool Schemas & Function Calling
- **Tasks:**
  - Define allowlisted typed tool interfaces using Pydantic:
    - `diagnose_crop_image`
    - `get_mandi_price`
    - `forecast_commodity_price`
    - `get_weather_risk`
    - `search_agricultural_knowledge`
  - Wire LLM function-calling engine to invoke real local Python services.
- **Deliverables:** `agent_tools.py`, executable tool-calling pipeline, integration test suite.
- **Dependencies:** Day 7 (Price), Day 11 (Vision), Day 12 (LLM).

#### Day 14 (25/26 Oct) — Agent Reliability, Guardrails & Bounded Reasoning
- **Tasks:**
  - Enforce bounded agent loops (max 4 steps) with timeout protection.
  - Implement hallucination guardrails: assert all factual prices, diagnoses, and weather values originate directly from tool outputs.
  - Add ambiguous intent handling (agent prompts user for missing mandi or crop parameters).
  - Build comprehensive test suite of 20 realistic farmer query scenarios.
- **Deliverables:** `agent_orchestrator.py`, test suite (`test_agent.py`), execution trace logging.
- **Dependencies:** Day 13 Tools.

---

### Phase 5: RAG Knowledge Retrieval & Grounded Q&A (Days 15–17)

#### Day 15 (26/27 Oct) — Agricultural Knowledge Corpus Curation
- **Tasks:**
  - Curate official agricultural documents:
    - Central schemes from `myscheme.gov.in` (PM-KISAN, PMFBY, KCC, Soil Health Card).
    - ICAR tomato and cereal Package of Practices (POP).
  - Structure documents into clean Markdown with mandatory metadata (Title, Publisher, URL, Date, Topic).
- **Deliverables:** `data/knowledge/` corpus, source manifest (`manifest.json`).
- **Dependencies:** Phase 1 Requirements.

#### Day 16 (27/28 Oct) — Chunking, Dense Embeddings & Vector Indexing
- **Tasks:**
  - Implement recursive character chunking (500 tokens, 50 token overlap).
  - Generate dense embeddings using compact model (`all-MiniLM-L6-v2`, 384 dimensions).
  - Build local FAISS flat index (`faiss.IndexFlatIP`) with cosine similarity.
  - Write retrieval query pipeline returning top-k chunks with metadata.
- **Deliverables:** `rag_indexer.py`, `rag_retriever.py`, vector index artifact.
- **Dependencies:** Day 15 Corpus.

#### Day 17 (28/29 Oct) — Grounded RAG Generation & Abstention Logic
- **Tasks:**
  - Integrate retrieval context into LLM prompt with strict citation constraints.
  - Implement explicit abstention rule: if semantic similarity is below threshold, return "No official guidance found" rather than speculating.
  - Evaluate RAG pipeline against 25 curated farmer Q&A test cases.
- **Deliverables:** `rag_service.py`, evaluation report (`docs/RAG_EVALUATION.md`), integration tests.
- **Dependencies:** Day 14 Agent, Day 16 Index.

---

### Phase 6: Weather & Crop-Risk Prototype (Day 18)

#### Day 18 (29/30 Oct) — Weather Adapter & Agronomic Risk Rules
- **Tasks:**
  - Implement unified `WeatherService` with Open-Meteo as default active provider and IMD adapter.
  - Fetch 7-day temperature, humidity, rainfall, and wind forecast by district or lat/long.
  - Implement transparent agronomic disease risk rules:
    - *Late Blight:* High risk if RH > 85% and Temp 15–22°C for $\ge 48\text{ hrs}$.
    - *Powdery Mildew:* Moderate risk if Temp 20–28°C and dry leaf conditions.
  - Expose `POST /api/v1/weather/risk`.
- **Deliverables:** `weather_service.py`, `crop_risk_rules.py`, endpoint and unit tests.
- **Dependencies:** Phase 1 Requirements.

---

### Phase 7: Mobile-First Frontend & Multilingual UX (Days 19–23)

#### Day 19 (30/31 Oct) — Frontend Scaffolding & Responsive Shell
- **Tasks:**
  - Scaffold React 18 + TypeScript application with Vite and Tailwind CSS.
  - Implement mobile-friendly bottom navigation bar, header with language toggle (EN/HI), and network status pill.
  - Create centralized API client with Axios/Fetch, error handling, and TypeScript interfaces.
- **Deliverables:** Running frontend shell on `localhost:5173`, responsive layout components.
- **Dependencies:** Phase 1 Node.js audit.

#### Day 20 (31 Oct/01 Nov) — Crop Disease Diagnosis Screens
- **Tasks:**
  - Build leaf image capture / upload UI with file drag-and-drop and camera toggle.
  - Implement image preview, client-side dimension validation, and upload progress spinner.
  - Build disease diagnosis result card: confidence bar, disease description, ICAR treatment recommendations, and uncertainty disclaimer.
- **Deliverables:** Complete Disease Detection UI connected to `/api/v1/vision/diagnose`.
- **Dependencies:** Day 11 Vision API, Day 19 Frontend.

#### Day 21 (01/02 Nov) — Flexible Mandi Forecasting Screens
- **Tasks:**
  - Build market and commodity selectors with search/filter capabilities.
  - Implement dual forecast controls:
    - Horizon slider / chips (1, 3, 7, 14 days).
    - Target calendar date picker with client-side horizon validation.
  - Render interactive Recharts time-series graph: historical prices, predicted point, and uncertainty intervals.
  - Display data freshness badges and baseline comparison metrics.
- **Deliverables:** Complete Market Forecasting UI connected to `/api/v1/markets/forecast`.
- **Dependencies:** Day 7 Price API, Day 19 Frontend.

#### Day 22 (02/03 Nov) — Assistant Chat & Tool Result Cards
- **Tasks:**
  - Build conversational chat UI with message bubbles, typing indicators, and quick-prompt suggestions.
  - Render rich tool-result cards directly inline within the conversation (mini price chart, disease snippet, weather pill, scheme summary).
  - Add clickable source citation badges linking directly to official government URLs.
- **Deliverables:** Interactive AI Assistant UI connected to `/api/v1/assistant/chat`.
- **Dependencies:** Day 14 Agent, Day 17 RAG, Day 19 Frontend.

#### Day 23 (03/04 Nov) — Animations, Accessibility & Localization Polish
- **Tasks:**
  - Implement smooth page transitions and card entrances using Framer Motion.
  - Verify WCAG 2.1 AA accessibility: ARIA labels, keyboard navigability, high color contrast.
  - Populate comprehensive Hindi translation dictionaries (`i18n`) for all UI labels and static warnings.
- **Deliverables:** Fully polished, accessible, bilingual frontend application.
- **Dependencies:** Days 20–22 Screens.

---

### Phase 8: End-to-End Integration, Security & Comprehensive Evaluation (Days 24–27)

#### Day 24 (04/05 Nov) — Full-Stack End-to-End Integration
- **Tasks:**
  - Wire all frontend modules to live FastAPI backend services.
  - Test cross-service data propagation: leaf image uploaded in chat triggers vision service, returns diagnosis, and feeds crop context into weather risk and price forecast tools.
  - Implement unified error boundary handling backend 500/503 errors gracefully.
- **Deliverables:** Seamlessly integrated full-stack application.
- **Dependencies:** All backend & frontend services.

#### Day 25 (05/06 Nov) — Security, Validation & Input Hardening
- **Tasks:**
  - Conduct security audit: verify zero exposed API keys or tokens in git history or client bundles.
  - Test file upload vulnerability defenses (MIME sniffing, size exhaustion, SVG payload rejection).
  - Audit CORS headers, input sanitization, and SQL injection protections in market queries.
- **Deliverables:** `docs/SECURITY_AUDIT.md`, hardened application configuration.
- **Dependencies:** Day 24 Build.

#### Day 26 (06/07 Nov) — Comprehensive System Evaluation
- **Tasks:**
  - Execute full automated test suite (pytest for backend, vitest for frontend).
  - Record measured performance benchmarks:
    - Vision model Macro-F1, per-class recall, CPU latency (ms), peak RAM.
    - Price forecast MAE, RMSE, and MAPE across horizons vs. naive baselines.
    - RAG retrieval Precision@3, answer faithfulness, and abstention accuracy.
    - End-to-end API latency under concurrent load.
- **Deliverables:** `docs/SYSTEM_EVALUATION_REPORT.md` with measured empirical tables.
- **Dependencies:** Day 24 Build.

#### Day 27 (07/08 Nov) — Bug Fixes & Release Candidate Polish
- **Tasks:**
  - Resolve edge-case defects identified during system evaluation.
  - Ensure clear UI feedback for empty search results, market data gaps, and unsupported horizons.
  - Freeze Release Candidate tag (`v1.0.0-rc1`).
- **Deliverables:** Stable, release-ready software build.
- **Dependencies:** Day 26 Evaluation.

---

### Phase 9: Deployment, Documentation, Final Demo & Resume Summary (Days 28–30)

#### Day 28 (08/09 Nov) — Containerization & Deployment Setup
- **Tasks:**
  - Write multi-stage `Dockerfile` and `docker-compose.yml` optimized for CPU inference (Intel oneDNN flags).
  - Configure production environment variables and health check probes.
  - Verify container startup, memory ceiling ($\le 4\text{ GB}$), and local host smoke tests.
- **Deliverables:** `Dockerfile`, `docker-compose.yml`, local deployment run instructions.
- **Dependencies:** Day 27 RC Build.

#### Day 29 (09/10 Nov) — Comprehensive Documentation & Demo Script
- **Tasks:**
  - Complete project `README.md` with architectural diagrams, setup walkthrough, API reference, and screenshots.
  - Document all dataset licenses, model limitations, and ethical considerations.
  - Prepare a 5-minute structured demonstration script highlighting core capabilities.
- **Deliverables:** Comprehensive `README.md`, `docs/DEMO_SCRIPT.md`, architecture presentation artifacts.
- **Dependencies:** Day 28 Deployment.

#### Day 30 (10 Nov) — Final Review, Acceptance & Resume Evidence
- **Tasks:**
  - Conduct final acceptance checklist review against all Day 1 functional requirements.
  - Capture real performance metrics, benchmark charts, and application screenshots.
  - Compile resume-oriented project summary with verified technical bullet points grounded strictly in measured results.
- **Deliverables:** `docs/PROJECT_ACCEPTANCE_REPORT.md`, resume-ready technical impact summary.
- **Dependencies:** Days 1–29.
