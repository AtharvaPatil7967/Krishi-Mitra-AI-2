> Historical Day 1 record. Legacy reuse instructions and external-access claims are superseded by AGENTS.md and DATA_SOURCE_STRATEGY.md; not evidence of current integrations.

# Krishi Mitra AI â€” Architectural Decisions, Risks & Mitigations

**Document Version:** 1.0.0  
**Phase:** Day 1 â€” Technical Strategy & Risk Governance  
**Author:** Antigravity Engineering Assistant  
**Hardware Target:** Intel Core i5-12500H, 16 GB RAM, Integrated Iris Xe Graphics

---

## 1. Architectural Decision Records (ADRs)

### ADR-01: Python FastAPI Backend over Legacy Node.js/Express
- **Status:** **Accepted**
- **Context:** The legacy prototype used Node.js/Express. However, Krishi Mitra AI relies heavily on Python-native machine learning libraries (PyTorch, scikit-learn, XGBoost, pandas, FAISS).
- **Decision:** Build the entire backend API from scratch using Python 3.11 and FastAPI.
- **Alternatives Considered:**
  - *Keep Node.js and spawn Python child processes:* Fragile, high IPC overhead, poor error handling across process boundaries.
  - *Microservices (Node.js gateway + Python ML microservice):* Unnecessary architectural complexity for a single-laptop development environment with 16 GB RAM.
- **Consequences:** Unifies the data science, machine learning, agent, and API layers into a single high-performance async Python ecosystem with automatic OpenAPI documentation and strict Pydantic V2 validation.

---

### ADR-02: React 18 + TypeScript + Vite over Vanilla HTML/JS
- **Status:** **Accepted**
- **Context:** The legacy prototype used unmodularized vanilla HTML/CSS/JavaScript with inline event handlers. The new platform requires interactive charts, photo uploads, language toggling, animated transitions, and dynamic conversational message bubbles.
- **Decision:** Build a modern, mobile-first frontend using React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, and Recharts.
- **Alternatives Considered:**
  - *Server-Side Rendered Templates (Jinja2 / HTMX):* Harder to build complex interactive client-side charts with drag-and-drop horizon controls and local image cropping.
  - *Next.js:* Heavier build pipeline, unnecessary server-side rendering complexity given FastAPI handles the API and data layer.
- **Consequences:** Fast local development with Vite HMR, end-to-end type safety with TypeScript, and rich, responsive charting via Recharts.

---

### ADR-03: Flexible Horizon & Target Date Forecasting over Fixed 28-Day Predictions
- **Status:** **Accepted**
- **Context:** The legacy notebook (`RUN.ipynb`) used a hardcoded, unvalidated 28-day forward iteration. In practical farming, a farmer wants to know either the price in a few days (e.g., harvesting in 3 days) or on a specific market day next week (e.g., target date 2026-10-20).
- **Decision:** The forecasting API must accept either `forecast_mode="days"` with `horizon_days` OR `forecast_mode="date"` with `target_date`. The backend validates the effective horizon against the model's evaluated horizon envelope (e.g., 1â€“14 days) and returns HTTP 422 for unsupported horizons.
- **Alternatives Considered:**
  - *Fixed 1-step only:* Inadequate for agricultural planning.
  - *Unbounded horizon extrapolation (e.g., 60â€“90 days):* Machine learning regression on daily prices rapidly degrades beyond short horizons due to weather shocks and government policy interventions.
- **Consequences:** Aligns user experience with empirical model limits, explicitly communicating model boundaries.

---

### ADR-04: Multi-Candidate Vision Benchmarking over Default MobileNetV2
- **Status:** **Accepted**
- **Context:** Prior agricultural projects frequently default to MobileNetV2 without empirical justification. Modern architectures offer superior feature representation, robustness against background clutter, and improved calibration.
- **Decision:** Do not assume MobileNetV2 is the winner. Benchmark three modern candidates on identical splits:
  1. **ConvNeXt-Tiny**
  2. **EfficientNetV2-S**
  3. **DINOv2 (ViT-S/14)** feature extraction with a lightweight linear/MLP classification head.
- **Alternatives Considered:**
  - *Large Vision Transformers (ViT-L, Swin-Large):* Rejected due to excessive CPU latency and memory usage on laptop hardware.
  - *Training a CNN from scratch:* Rejected due to lack of large-scale pretraining and high CPU compute cost.
- **Consequences:** Model selection will be strictly evidence-based, balancing Macro-F1 against CPU inference latency ($\le 1.5\text{ s}$) and RAM usage.

---

### ADR-05: Hosted Pretrained Instruction LLM with Typed Tool Calling
- **Status:** **Accepted**
- **Context:** Running a local 7B+ parameter LLM (e.g., Llama 3 8B, Mistral 7B) on an Intel Core i5 with 16 GB RAM and integrated graphics is slow ($2\text{--}4\text{ tokens/sec}$), consumes 6â€“8 GB RAM, and induces severe system lag.
- **Decision:** Use a hosted instruction model (e.g., Google GenAI Gemini Flash or OpenAI GPT-4o-mini) via API calls. Enforce strict JSON schema tool calling where all factual information is derived exclusively from local tools.
- **Alternatives Considered:**
  - *Fine-tuning an LLM locally:* Impossible without dedicated CUDA GPUs and prohibitive in time.
  - *Local quantized 3B LLM (e.g., Llama-3.2-3B via llama.cpp):* Feasible, but tool-calling reliability and multilingual Hindi capability remain significantly inferior to hosted frontier models.
- **Consequences:** Laptop hardware is conserved for data processing, vision benchmarking, and backend testing; agent responses remain fast, multilingual, and highly capable.

---

### ADR-06: Transparent Agronomic Rules over Pseudo-Probabilistic Risk Models
- **Status:** **Accepted**
- **Context:** Predicting future disease outbreaks requires longitudinal, geo-tagged historical disease occurrence datasets paired with historical weather. Such historical disease event labels are not readily available in open Indian agricultural data.
- **Decision:** Implement transparent, rule-based agronomic risk indicators derived from published ICAR disease epidemiology (e.g., Late Blight risk flagged when RH > 85% and Temp 15â€“22Â°C for $\ge 48\text{ hrs}$). Clearly label all outputs as *rule-based indicators* rather than false "validated disease probabilities".
- **Alternatives Considered:**
  - *Training a synthetic classifier on weather data:* Deceptive and unscientific without real disease occurrence ground truth.
- **Consequences:** Transparent, scientifically defensible risk indicators with zero fabricated accuracy claims.

---

### ADR-07: Dual-Source Weather Architecture (IMD Adapter + Open-Meteo Fallback)
- **Status:** **Accepted**
- **Context:** Live testing verified that official IMD API endpoints (`api.imd.gov.in/api/v1/`) return `401 Unauthorized` without registered credentials.
- **Decision:** Build an abstract `WeatherProvider` interface. Implement `OpenMeteoWeatherProvider` as the immediate, reliable development provider, and build `IMDWeatherProvider` to plug in once institutional credentials are obtained.
- **Alternatives Considered:**
  - *Block development waiting for IMD credentials:* Would stall Day 18 implementation indefinitely.
  - *Scraping IMD HTML bulletins:* Fragile, prone to layout shifts, and breaks easily.
- **Consequences:** Zero blocking dependency on third-party government API approvals while preserving full compatibility with official IMD standards.

---

## 2. Technical Risk Matrix & Practical Mitigations

| Risk ID | Risk Description | Likelihood | Impact | Severity | Concrete Mitigation Strategy |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **R-01** | **Third-Party API Gating (IMD 401, data.gov.in auth)** | **High** | High | **High** | Offline development is insulated by the discovered 5-year `FinaliseDEMO.csv` dataset. For weather, the abstract `WeatherProvider` pattern uses Open-Meteo immediately while IMD credentials are requested in parallel. |
| **R-02** | **CPU & RAM Exhaustion on VivoBook 16** | Medium | High | **High** | 1. Use CPU-only PyTorch wheels.<br>2. Restrict batch size to $N=1$ for inference and $\le 16$ for feature probe training.<br>3. Offload LLM generation to hosted APIs.<br>4. Cap maximum in-memory models; use compact 384-d embeddings. |
| **R-03** | **Sparse Mandi Price History & Trading Gaps** | Medium | Medium | **Medium** | Mandi markets close on Sundays, festivals, and during strikes. Implement calendar-aware date indexing. Do **not** forward-fill prices over long gaps; instead, flag data freshness explicitly and return `INSUFFICIENT_HISTORY` when observations are sparse. |
| **R-04** | **Forecasting Error Accumulation on Long Horizons** | High | Medium | **Medium** | Tabular models suffer from mean reversion over long horizons. Enforce a strict maximum validated horizon (e.g., 14 days). Display calibrated prediction intervals (80% bounds) and compare against naive baselines to communicate uncertainty honestly. |
| **R-05** | **LLM Hallucinations in Agricultural Guidance** | High | High | **High** | 1. Strict tool calling: the LLM is prohibited from stating prices or diagnoses not present in tool outputs.<br>2. Grounded RAG with source citations (URL, document name, publication date).<br>3. Explicit abstention prompts ("I do not have verified official ICAR information on this crop"). |
| **R-06** | **Lack of Indian Disease Ground-Truth Images** | Medium | Medium | **Medium** | Start with tomato leaf disease benchmarking (well-documented, high cross-applicability to Indian tomato farming). Evaluate AIKosh ICAR Rice/Maize dataset on Day 9/10 if licensing and platform access permit. |
| **R-07** | **Timeline Compression across 30-Day Plan** | Medium | Medium | **Medium** | Follow the daily incremental deliverable structure. Maintain a strict "Definition of Done" for each phase. Prioritize the core vertical slice (disease detection + mandi forecasting + RAG assistant) before non-essential UI animations. |

---

## 3. Unresolved Questions & Action Items for Days 2â€“4

1. **data.gov.in API Key Provisioning:**  
   *Question:* How quickly can a personal developer API key be registered on `data.gov.in` for refreshing mandi prices?  
   *Action:* User can sign up on `data.gov.in` to obtain a free personal key. In the interim, `FinaliseDEMO.csv` covers 2020â€“2025 data.
2. **AIKosh Dataset Direct Download Capability:**  
   *Question:* Can the 970 MB ICAR Rice/Maize dataset be downloaded directly via script or does it require manual web portal authentication?  
   *Action:* Investigate authentication mechanisms on Day 9. If manual login is mandatory, user can download the archive to `data/raw/` once.
3. **Hosted LLM Provider Selection:**  
   *Question:* Which hosted API provider best balances Hindi comprehension, structured tool-calling fidelity, and developer free-tier rate limits?  
   *Action:* Benchmark Gemini 1.5/2.0 Flash vs. OpenAI GPT-4o-mini on Day 12.
