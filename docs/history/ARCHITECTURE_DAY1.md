# Krishi Mitra AI — System Architecture & Technical Design

**Document Version:** 1.0.0  
**Phase:** Day 1 — System Blueprint & Modular Design  
**Author:** Antigravity Engineering Assistant  
**Hardware Profile:** CPU-Centric (Intel Core i5-12500H, 16 GB RAM, Intel Iris Xe Graphics)

---

## 1. Architectural Overview & Design Philosophy

Krishi Mitra AI is designed around three foundational engineering principles:

1. **Decoupled Specialty Services:** Complex tasks (computer vision, time-series forecasting, vector retrieval, meteorological analysis) are encapsulated as independent, deterministic Python services. They expose typed Pydantic contracts and can be tested, benchmarked, and upgraded in isolation.
2. **Deterministic Agent Boundaries:** The Large Language Model (LLM) is strictly an **orchestrator and communicator**. It receives user queries, determines appropriate tool invocations, receives strictly-typed JSON payloads from backend services, and generates natural-language explanations. The LLM is **never permitted to invent diagnoses, mandi prices, or weather forecasts**.
3. **Hardware-Aware Design:** Because development and deployment target CPU-only environments (no CUDA GPU), all pipelines are designed for low memory footprints ($\le 4\text{ GB}$ peak runtime), small batch inference ($N=1$), quantized or compact model backbones, and pre-computed embeddings.

---

## 2. End-to-End System Architecture

```mermaid
flowchart TD
    subgraph Client ["Client Tier (Mobile-First Web)"]
        UI["React + TypeScript UI (Tailwind CSS, Framer Motion, Recharts)"]
        UIPred["Interactive Price Charts & Horizon Controls"]
        UICam["Camera Capture & Leaf Upload"]
        UIChat["Multilingual Assistant Chat (EN / HI)"]
    end

    subgraph Gateway ["API Gateway & Core Orchestrator (FastAPI)"]
        Router["FastAPI Application Router & CORS"]
        Val["Pydantic V2 Request & Schema Validation"]
        Agent["Agent Orchestrator (Instruction LLM + Typed Tool Calling)"]
    end

    subgraph ML_Services ["Specialist ML & Algorithmic Services"]
        VisionSvc["Vision Diagnostic Service\n- ConvNeXt-Tiny / EfficientNetV2-S\n- Preprocessing & Class Mapping"]
        PriceSvc["Price Forecasting Service\n- Baselines (Last-Obs, Seasonal-Naive)\n- XGBoost / CatBoost\n- Flexible Horizon & Target Date Engine"]
        WeatherSvc["Weather & Crop-Risk Service\n- IMD / Open-Meteo Adapter\n- Agronomic Rule Indicator"]
        RAGSvc["RAG Knowledge Retrieval Service\n- FAISS Vector Store\n- Compact Dense Embeddings\n- Citation & Abstention Engine"]
    end

    subgraph Data_Storage ["Persistence & External Sources"]
        DB[("PostgreSQL / SQLite Storage\n- Cleaned Mandi Prices\n- Market Canonical Mappings")]
        Docs[("Curated Agricultural Corpus\n- ICAR Guidelines\n- myScheme Policies")]
        ExtMandi["AGMARKNET / data.gov.in API"]
        ExtWeather["IMD Weather / Open-Meteo API"]
    end

    %% Interactions
    UI -->|HTTPS / JSON / Multipart| Router
    Router --> Val
    Val --> Agent
    Val -->|Direct API Bypass| ML_Services

    Agent -->|Tool: diagnose_crop_image| VisionSvc
    Agent -->|Tool: forecast_commodity_price| PriceSvc
    Agent -->|Tool: get_weather_risk| WeatherSvc
    Agent -->|Tool: search_agricultural_knowledge| RAGSvc

    PriceSvc --> DB
    RAGSvc --> Docs
    WeatherSvc --> ExtWeather
    DB -.->|Scheduled Sync| ExtMandi
```

---

## 3. Module Responsibilities & Component Architecture

### 3.1 Frontend Application Tier
- **Technology:** React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, Recharts, Lucide Icons.
- **Responsibilities:**
  - Provide a mobile-first, responsive interface optimized for 360px+ smartphone viewports.
  - Implement direct camera access and leaf photo upload with client-side canvas preview.
  - Deliver dynamic commodity price charting with dual forecast controls:
    - Relative slider / preset buttons (e.g., 1 day, 3 days, 7 days, 14 days).
    - Calendar target-date picker with immediate client-side validation against allowed horizons.
  - Present bilingual localization (English / Hindi) toggle for all navigation, tool outputs, and assistant dialogues.
  - Visually differentiate between **observed factual data**, **model predictions**, **rule-based indicators**, and **general guidance**.

### 3.2 FastAPI Backend & API Gateway
- **Technology:** Python 3.11, FastAPI, Pydantic V2, Starlette, Uvicorn.
- **Responsibilities:**
  - Route client requests, handle CORS, enforce rate limiting, and validate payloads at API boundaries.
  - Expose dedicated REST endpoints for standalone operations (`/api/v1/vision/diagnose`, `/api/v1/markets/forecast`, `/api/v1/weather/risk`, `/api/v1/rag/search`) as well as the unified conversational assistant (`/api/v1/assistant/chat`).
  - Standardize error handling and HTTP status codes (400, 404, 409, 422, 503).

### 3.3 Crop Disease Inference Service
- **Technology:** PyTorch (CPU-only), torchvision, timm, Pillow.
- **Responsibilities:**
  - Inspect and sanitize image uploads (file format, dimension bounds, MIME type).
  - Apply standard input transformations (resize, center crop, ImageNet normalization).
  - Execute forward pass on the selected model candidate (ConvNeXt-Tiny, EfficientNetV2-S, or DINOv2 embeddings + MLP).
  - Map output logits to disease classes, compute softmax probabilities, and compute top-k predictions.
  - Flag low-confidence outputs ($P < 0.60$) with an explicit out-of-distribution advisory warning.

### 3.4 Commodity Price Data Pipeline & Market Resolver
- **Technology:** Pandas, NumPy, SQLAlchemy, SQLite/PostgreSQL.
- **Responsibilities:**
  - Ingest raw AGMARKNET records from `FinaliseDEMO.csv` and live data.gov.in API feeds.
  - Normalize market, district, commodity, and variety names.
  - Maintain a **Market Resolver** that maps colloquial farmer queries (e.g., "Pune", "Pune Market", "Haveli") to canonical market IDs (`MH_PUN_01`).
  - Compute time-series features (lags, rolling 7-day/14-day means, price volatility, calendar seasonality).

### 3.5 Commodity Price Forecasting Service
- **Technology:** Statsmodels, scikit-learn, XGBoost, CatBoost.
- **Responsibilities:**
  - Implement dual-mode horizon forecasting:
    - `forecast_mode = "days"` with integer `horizon_days`.
    - `forecast_mode = "date"` with future ISO string `target_date`.
  - Validate requested horizons against the model's **validated horizon range** (e.g., 1 to 14 days). Horizons beyond the validated envelope must be rejected with HTTP 422.
  - Maintain baseline benchmarks (Last-Observation and Seasonal-Naive) alongside machine learning models (XGBoost/CatBoost).
  - Return predicted modal price, upper/lower prediction bounds (when calibrated), unit (`INR_PER_QUINTAL`), latest observation date, and historical record counts.

### 3.6 Weather & Crop-Risk Service
- **Technology:** HTTPX, Open-Meteo API / IMD API Adapter.
- **Responsibilities:**
  - Abstract meteorological queries behind a unified `WeatherProvider` interface.
  - Query current conditions and 7-day forecasts by latitude/longitude or Indian district name.
  - Implement transparent, deterministic **agronomic risk rules** linking temperature, humidity, rainfall, and crop growth stage to disease vulnerability (e.g., Late Blight in tomato: RH > 85%, Temp 15–22°C for 48 hours).
  - Label all risk outputs explicitly as **rule-based agronomic risk indicators**, strictly avoiding uncalibrated claims of future disease probability.

### 3.7 LLM Agent & Tool Orchestration Service
- **Technology:** Python orchestration, Pydantic V2 tool schemas, hosted instruction model (e.g., Gemini 1.5/2.0 Flash or OpenAI GPT-4o-mini).
- **Responsibilities:**
  - Translate unstructured natural-language farmer queries into structured tool invocations.
  - Enforce strict JSON schema validation for all tool inputs.
  - Bound the agent loop to a maximum of 4 iterations per turn with complete execution trace logging.
  - Re-prompt the user for clarification if market names or crop varieties are ambiguous.
  - Compose farmer-friendly responses synthesizing tool results, citations, and risk notices.

### 3.8 RAG Knowledge Retrieval Service
- **Technology:** FAISS (CPU), sentence-transformers / compact embeddings, PyPDF, Markdown.
- **Responsibilities:**
  - Ingest, chunk, and index verified agricultural documents (myScheme guidelines, ICAR crop advisories).
  - Perform semantic similarity retrieval over document chunks with top-k ranking.
  - Append exact document source metadata: title, publisher, section, publication date, and official URL.
  - Enforce explicit abstention if retrieved context does not contain verifiable answers.

### 3.9 Persistence & File Storage
- **Technology:** SQLite (development) / PostgreSQL (production), local file system.
- **Responsibilities:**
  - Store cleaned historical price records, market metadata, and conversation traces.
  - Provide ephemeral disk storage for user-uploaded images during inference, with automated garbage collection.

---

## 4. API Specification: Flexible-Horizon Commodity Price Forecasting

### 4.1 Endpoint Definition
- **Route:** `POST /api/v1/markets/forecast`
- **Content-Type:** `application/json`

### 4.2 Request Schema & Validation Rules
```json
{
  "commodity": "Tomato",
  "variety": null,
  "market_query": "Pune",
  "state": "Maharashtra",
  "forecast_mode": "days",
  "horizon_days": 3,
  "target_date": null,
  "price_type": "modal",
  "unit": "INR_PER_QUINTAL"
}
```

#### Validation Rules
1. **Mode Exclusivity:** The payload must provide exactly one mode:
   - If `forecast_mode == "days"`: `horizon_days` must be a positive integer $\ge 1$, and `target_date` must be `null`.
   - If `forecast_mode == "date"`: `target_date` must be a valid ISO 8601 future date (`YYYY-MM-DD`), and `horizon_days` must be `null`.
2. **Horizon Bounds:** The backend must compute the effective day horizon ($\Delta = \text{target\_date} - \text{origin\_date}$). If $\Delta \notin [1, \text{max\_validated\_horizon}]$ (e.g., $> 14\text{ days}$), the request must be rejected with HTTP 422.
3. **Market Resolution:** `market_query` is resolved against the canonical market database. If ambiguous (multiple matches), return HTTP 409 with candidate markets. If not found, return HTTP 404.
4. **Data Sufficiency:** If the resolved market lacks sufficient recent trading history (e.g., $< 30$ historical observations), return HTTP 422 `INSUFFICIENT_HISTORY`.

### 4.3 Success Response Schema
```json
{
  "status": "success",
  "commodity": "Tomato",
  "market": {
    "market_id": "MH_PUN_01",
    "name": "Pune APMC",
    "district": "Pune",
    "state": "Maharashtra"
  },
  "forecast": {
    "origin_date": "2026-10-13",
    "target_date": "2026-10-16",
    "horizon_days": 3,
    "price_type": "modal",
    "unit": "INR_PER_QUINTAL",
    "predicted_price": 2450.0,
    "lower_bound": 2210.0,
    "upper_bound": 2690.0,
    "uncertainty_status": "calibrated_80_percentile"
  },
  "baseline_comparison": {
    "last_observed_price": 2400.0,
    "seasonal_naive_price": 2350.0
  },
  "data_quality": {
    "latest_observation_date": "2026-10-13",
    "historical_records": 1825,
    "sufficient_data": true
  },
  "model": {
    "name": "xgboost_lagged_ts",
    "version": "1.0.0",
    "validated_horizon_days": [1, 3, 7, 14]
  },
  "warnings": []
}
```

### 4.4 Error Handling & HTTP Status Matrix

| HTTP Status | Error Code | Description / Trigger Condition |
| :--- | :--- | :--- |
| **400** | `INVALID_FORECAST_REQUEST` | Conflicting mode fields (both or neither horizon/date provided) or invalid format. |
| **404** | `MARKET_NOT_FOUND` | No matching APMC mandi found for the provided query. |
| **409** | `MARKET_SELECTION_REQUIRED` | Multiple mandis match the query (e.g., "Mumbai" matches "Mumbai" and "Mumbai - Fruit Market"). Returns candidate list. |
| **422** | `HORIZON_UNSUPPORTED` | Requested horizon exceeds the maximum evaluated/supported model horizon (e.g., requesting 45 days when model is validated up to 14 days). |
| **422** | `INSUFFICIENT_HISTORY` | The selected market has too few historical transactions to generate a credible forecast. |
| **503** | `MARKET_DATA_UNAVAILABLE` | Upstream data store is inaccessible or records are older than acceptable freshness threshold. |

---

## 5. Hardware-Aware Model Execution Strategy

To ensure seamless operation on the Intel Core i5-12500H laptop without dedicated GPU:
1. **Computer Vision Backbones:**
   - Candidate models (ConvNeXt-Tiny: ~28M params, EfficientNetV2-S: ~21M params) will be evaluated using PyTorch with Intel oneDNN CPU optimizations.
   - Batch size for training/fine-tuning will be fixed to $B \in [8, 16]$; batch size for inference will strictly be $B = 1$.
   - Backbone feature extraction with frozen weights will be prioritized over full fine-tuning to prevent CPU exhaustion.
2. **Forecasting Models:**
   - Tabular gradient boosting (XGBoost/CatBoost) runs efficiently across 12 CPU cores using OpenMP multi-threading.
   - Inference requires $< 50\text{ ms}$, perfectly suited for real-time API responses.
3. **Vector Indexing & Embeddings:**
   - FAISS will use the CPU flat/IVF index (`faiss.IndexFlatIP`) with cosine similarity.
   - Compact embedding models ($384\text{-dimensional}$, e.g., `all-MiniLM-L6-v2`) will be utilized, consuming $< 150\text{ MB}$ RAM.
4. **Agent Orchestration:**
   - Agent reasoning will be executed via hosted LLM APIs (e.g., Gemini API), offloading all heavy text generation from laptop hardware.
