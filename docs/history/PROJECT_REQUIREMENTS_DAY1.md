# Krishi Mitra AI — Project Requirements & Scope Specification

**Document Version:** 1.0.0  
**Phase:** Day 1 — Project Audit and Environment Assessment  
**Target Platform:** Mobile-First Web Application (India-focused)  
**Hardware Profile:** ASUS VivoBook 16 (Intel Core i5-12500H, 16 GB RAM, 512 GB SSD, Integrated Iris Xe Graphics)

---

## 1. Executive Summary & Problem Statement

Small- and medium-scale farmers across India routinely face critical decision bottlenecks across multiple distinct dimensions:
1. **Crop Health & Diagnosis:** Rapidly diagnosing leaf diseases, pest infestations, and physiological disorders in the field before yield losses become irreversible.
2. **Market Price Discovery & Selling Horizons:** Determining fair mandi prices, recognizing seasonal trends, and projecting wholesale commodity prices across flexible selling horizons or specific target dates (e.g., harvesting in 3 days vs. next weekend).
3. **Weather Vulnerability & Contextual Risk:** Understanding localized weather conditions and the meteorological risk factors (humidity spikes, unseasonal rainfall, temperature anomalies) that trigger pest and pathogen outbreaks.
4. **Access to Verified Agricultural Knowledge:** Navigating central and state government schemes (e.g., PM-KISAN, PMFBY crop insurance, Soil Health Card) and official Indian Council of Agricultural Research (ICAR) package of practices in regional languages without misleading advice.

Currently, this information is fragmented across disparate government portals, bulletin boards, and unverified social media channels. 

**Krishi Mitra AI** is an India-focused, AI-powered agricultural decision-support platform built from scratch. It unites modern computer vision, commodity price time-series forecasting, meteorological risk intelligence, and retrieval-augmented generation (RAG) into a single agentic assistant accessible via a responsive, mobile-first interface.

> [!IMPORTANT]
> **Core Architectural Principle:**  
> The system operates as a **decision-support tool**, not an infallible diagnostic authority. The Large Language Model (LLM) acts strictly as an **orchestrator and communicator**: it interprets user intent and calls deterministic, typed tools. The LLM must **never fabricate** diagnoses, market prices, weather conditions, or forecasts.

---

## 2. Project Objectives

- **O1 — Modern Crop Disease Detection:** Evaluate and benchmark modern pretrained vision backbones (e.g., ConvNeXt-Tiny, EfficientNetV2-S, DINOv2 feature embeddings + lightweight classifier) against baseline classifiers on labelled crop datasets. Benchmark latency, memory footprint, and macro-F1 on CPU hardware.
- **O2 — User-Controlled Mandi Price Forecasting:** Enable flexible forecasting allowing the user to select either a horizon in days (e.g., 1 to 14 days) or a specific target calendar date. Ensure chronological validation against naive baselines and enforce explicit rejection of unsupported forecast horizons.
- **O3 — Weather-Aware Crop Risk Intelligence:** Correlate local meteorological parameters (temperature, humidity, precipitation) with crop growth stage and known disease epidemiology using transparent, rule-based risk indicators. Avoid claiming statistical disease probabilities unless ground-truth historical disease events exist.
- **O4 — Agentic Agricultural Assistant via Tool Calling:** Implement a hosted instruction LLM agent equipped with strict, allowlisted Pydantic tool schemas for disease inference, market data retrieval, price forecasting, weather lookup, and knowledge retrieval.
- **O5 — Grounded RAG Knowledge Retrieval:** Ingest verified publications from official sources (ICAR, myScheme, Ministry of Agriculture) with exact source citations, publication dates, and explicit abstention when evidence is insufficient.
- **O6 — Farmer-Centric Mobile UX:** Deliver an accessible, responsive web interface built with React, TypeScript, Tailwind CSS, Framer Motion, and Recharts, supporting clear data-freshness states, bilingual support (English/Hindi), and intuitive data visualization.
- **O7 — Rigorous Engineering & Reproducibility:** Ensure modular architecture, Pydantic validation boundaries, comprehensive automated tests (pytest), CPU-compatible containerization/deployment, and transparent evaluation reporting for academic and professional review.

---

## 3. Scope and Exclusions

### In-Scope
1. **Crop Image Classification:** Multi-class disease classification for specific crops supported by verified labelled datasets (starting with tomato leaf diseases, expanding to rice/maize upon dataset validation).
2. **Mandi Price Analysis & Forecasting:** Ingestion, cleaning, and forecasting of historical wholesale mandi prices for prioritized commodities (e.g., Tomato, Onion, Potato) across representative agricultural markets (e.g., Maharashtra mandis such as Pune, Nashik, Nagpur).
3. **Dual-Mode Horizon Forecasting:** Support for querying predictions by:
   - Specific future date (`forecast_mode = "date"`, e.g., `target_date = "2026-10-20"`).
   - Relative day horizon (`forecast_mode = "days"`, e.g., `horizon_days = 3`).
4. **Rule-Based Weather Crop Risk:** Mapping live/forecast weather observations to agronomic risk thresholds (e.g., late blight risk at RH > 85% and Temp 15–22°C).
5. **Tool-Calling Agent Orchestrator:** Bounded multi-step reasoning ensuring all factual data is obtained through typed backend services.
6. **RAG Knowledge Base:** Vector retrieval over official government scheme guidelines and ICAR crop management practices.
7. **Responsive Frontend Application:** Mobile-optimized UI with photo capture/upload, interactive price trend charts, confidence gauges, and conversation history.

### Exclusions & Out of Scope (Explicitly Not Promised)
1. **No LLM Training from Scratch:** The project will not train, fine-tune, or pretrain LLMs locally. It relies on hosted instruction models (e.g., Gemini / OpenAI APIs).
2. **No Unbounded Nationwide Promises:** The application will not claim nationwide coverage for all 3,000+ mandis or 500+ crops without verified data coverage and backtesting.
3. **No Commercial Disease Diagnoses Warranties:** The platform provides advisory guidance; it does not issue legal or commercial warranties on crop loss or chemical efficacy.
4. **No Autonomous Actuation:** No direct control over automated pesticide spraying systems, automated trading, or financial transactions.
5. **No Pseudo-Probabilistic Risk Models:** The platform will not claim to output "94% probability of disease outbreak next week" unless trained on longitudinal disease incidence outbreak data. Transparent agronomic risk rules will be clearly labelled as rules.

---

## 4. Functional Requirements (FR)

### FR-1: Crop Health Diagnosis Service
- **FR-1.1:** Accept user-uploaded leaf images in standard formats (JPEG, PNG, WebP) with a maximum file size limit (e.g., 5 MB).
- **FR-1.2:** Validate image integrity, resize/normalize using pipeline-specific transforms, and run inference using the selected vision model.
- **FR-1.3:** Return top predicted class, confidence score, full probability distribution, model version metadata, and inference latency.
- **FR-1.4:** Flag out-of-distribution or ambiguous inputs (low top-1 confidence < threshold) with explicit uncertainty warnings.

### FR-2: Flexible Commodity Price Forecasting
- **FR-2.1:** Accept queries with commodity, target market/mandi, and forecasting parameter:
  - Relative horizon: `horizon_days` (e.g., 1, 3, 7, 14 days).
  - Target date: `target_date` (ISO 8601 `YYYY-MM-DD`).
- **FR-2.2:** Validate that the target date translates to an integer horizon within the model's evaluated and supported horizon range.
- **FR-2.3:** Reject unsupported horizons with standard HTTP 422 error codes and descriptive error payloads.
- **FR-2.4:** Return predicted modal price, upper/lower prediction bounds (if calibrated), unit (`INR_PER_QUINTAL`), latest observation date, and data freshness metrics.
- **FR-2.5:** Benchmark all predictions against baseline models (Last-Observation and Seasonal-Naive).

### FR-3: Mandi Data Pipeline & Market Resolution
- **FR-3.1:** Ingest daily wholesale price records (Min, Max, Modal prices, arrivals) from official AGMARKNET / data.gov.in sources.
- **FR-3.2:** Provide a fuzzy/canonical Market Resolver to map informal queries (e.g., "Pune", "Pune Mandi", "Haveli") to standardized market IDs.
- **FR-3.3:** Handle calendar gaps and non-trading days transparently without forward-filling prices into false continuity.

### FR-4: Weather & Agronomic Risk Service
- **FR-4.1:** Retrieve current observations and 5–7 day forecasts (temperature, relative humidity, precipitation, wind speed) for the user's district or coordinates.
- **FR-4.2:** Integrate primary weather provider (IMD API) with an automatic fallback (e.g., Open-Meteo) when institutional credentials are unavailable.
- **FR-4.3:** Compute transparent agronomic risk indicators by combining crop growth stage, recent rainfall, and humidity thresholds.

### FR-5: LLM Agent & Tool Orchestration
- **FR-5.1:** Parse natural-language queries from farmers (in English and Hindi).
- **FR-5.2:** Dispatch execution to allowlisted, typed tools:
  - `diagnose_crop_image(image_bytes)`
  - `get_current_mandi_price(commodity, market)`
  - `forecast_commodity_price(commodity, market, mode, value)`
  - `get_weather_risk(location, crop)`
  - `search_agricultural_knowledge(query)`
- **FR-5.3:** Enforce bounded execution loops (maximum 4 tool calls per turn) with structured error recovery.
- **FR-5.4:** Compose grounded responses incorporating tool outputs, uncertainty disclosures, and actionable guidance.

### FR-6: RAG Knowledge Retrieval Service
- **FR-6.1:** Maintain a curated vector store of verified government schemes and ICAR publications.
- **FR-6.2:** Generate dense embeddings using compact, CPU-efficient embedding models (e.g., `all-MiniLM-L6-v2` or hosted embeddings).
- **FR-6.3:** Return top-k passages with explicit metadata: document title, publisher, section, source URL, and publication date.
- **FR-6.4:** Instruct the response generator to explicitly abstain ("I do not have verified official information regarding this...") when retrieval confidence falls below threshold.

### FR-7: Farmer-Centric Frontend User Interface
- **FR-7.1:** Mobile-first responsive layout suitable for smartphones and low-end tablets.
- **FR-7.2:** Camera capture and file upload components with live client-side preview.
- **FR-7.3:** Interactive price charts displaying historical trend lines, forecast points, and uncertainty intervals.
- **FR-7.4:** Bilingual UI toggle (English / Hindi) for all static labels, tool outputs, and assistant prompts.
- **FR-7.5:** Visual status cards for data freshness, model versions, and API connectivity.

---

## 5. Non-Functional Requirements (NFR)

### NFR-1: Hardware & Performance Constraints
- **Host System:** Development and execution must run smoothly on Intel Core i5-12500H (12 cores), 16 GB RAM, without requiring CUDA or an external GPU.
- **CPU Inference Latency:** Image classification inference on CPU must complete in $\le 1.5$ seconds per image.
- **Price Forecasting Latency:** Tabular model inference for a single horizon must execute in $\le 200$ ms.
- **Peak Memory Usage:** The entire backend process (FastAPI + in-memory models + vector store) must not exceed 6 GB RAM, leaving ample headroom for the OS and UI dev server.
- **Storage Economy:** Model artifacts, datasets, and caches stored on disk must not exceed 25 GB total.

### NFR-2: Reliability & Validation
- **Input Sanitization:** All incoming requests validated using Pydantic V2 schemas with strict typing.
- **Graceful Degradation:** If an external weather API or LLM provider experiences downtime, the system must return meaningful cached/baseline responses rather than crashing.
- **Zero Fabrication Guarantee:** Model outputs and external observations must be strictly isolated from generated LLM text.

### NFR-3: Security & Privacy
- **Credential Protection:** Zero API keys, database passwords, or secret tokens committed to source control. All secrets managed via environment variables and `.env`.
- **Ephemeral Image Storage:** Uploaded user images retained only in temporary cache during inference session, unless explicit retention consent is granted.
- **CORS & Rate Limiting:** Enforce strict CORS policies and client rate limits on FastAPI routes.

### NFR-4: Usability & Accessibility
- **Screen Reader Compatibility:** Semantic HTML5 elements and ARIA attributes for all interactive cards and controls.
- **Responsive Breakpoints:** Fully functional across 360px (compact mobile), 768px (tablet), and 1280px+ (desktop) viewports.

---

## 6. Success Criteria & Definition of Done

1. **Working End-to-End Workflow:** A farmer can upload a leaf photo, request a 7-day price forecast for their local mandi, query the weather risk, and ask about PMFBY insurance through the conversational assistant.
2. **Evaluated Model Baselines:** Vision candidates benchmarked against baselines with macro-F1, per-class recall, and CPU latency recorded. Price models evaluated against naive baselines with MAE/RMSE across multiple horizons.
3. **Rigorous Test Suite:** Automated unit and integration tests covering API endpoints, data validation, market resolution, and tool execution with $> 80\%$ test coverage on core services.
4. **Reproducible Environment:** Project setup documented with exact requirements, virtual environment instructions, and single-command local run instructions.
5. **Grounded Resume & Academic Documentation:** All claims in documentation and project presentation backed by measured experimental metrics rather than speculative assertions.
