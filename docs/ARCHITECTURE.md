# Modular architecture — Stage 2

A single FastAPI deployment contains versioned routers, Pydantic schemas, deterministic services, repositories, provider adapters and a bounded agent. React/TypeScript/Vite/Tailwind remains the client; PostgreSQL is the authoritative structured store in development and production. No SQLite substitute is planned. FAISS stores derived vectors; PostgreSQL retains source/chunk metadata so the index is rebuildable. Model artifacts and dataset manifests are versioned separately from Git. No database or provider is connected in Stage 2.

```mermaid
flowchart TD
 UI[React browser] -->|JSON or multipart| API[FastAPI v1 validation and errors]
 API --> Services[Independent disease market forecast selling weather knowledge services]
 API --> Agent[Bounded agent orchestration]
 Agent -->|validated allowlisted tools| Services
 Agent -->|redacted context| LLM[Hosted LLM adapter]
 Services --> Repo[Repositories]
 Repo --> PG[(PostgreSQL)]
 Services --> Models[CPU model artifacts]
 Services --> FAISS[FAISS retrieval]
 Services --> Adapters[Timeout and cache provider adapters]
 Adapters --> Sources[Verified official APIs or permitted fresh downloads]
 API --> Obs[Request and failure observability]
 Agent --> Obs
 Services --> Obs
 Obs --> PG
 PG --> Eval[Evaluation service]
 Eval --> API
```

```mermaid
sequenceDiagram
 participant F as Farmer UI
 participant A as Assistant
 participant M as Market service
 participant P as Forecast service
 participant S as Selling engine
 F->>A: Quantity, location, intended date
 A->>F: Ask missing costs or ambiguous mandi
 A->>M: Validated canonical query
 M-->>A: Observation ID, units, source date
 A->>P: Origin and validated horizon
 P-->>A: Forecast ID, evaluation and uncertainty
 A->>S: Record IDs and explicit assumptions
 S-->>A: Deterministic net proceeds comparison
 A-->>F: Estimates, dates, sources, limitations
```

Trust boundaries: browser input is untrusted; Pydantic validates structure and services validate coverage/freshness and record relationships. Provider responses are validated before persistence. Retrieved text is evidence, never instructions to tools; agent allowlist, maximum four tool calls, per-call timeout and total turn deadline must be enforced in Stage 9. Hosted model receives minimum necessary data, no secrets or raw images by default. Database access stays server-side via parameterized repositories. External adapters enforce destination allowlists, TLS, timeouts, pagination and credential redaction; no arbitrary user URL fetching.

HTTP APIs call service methods directly; agent calls the same methods through typed tool adapters, not duplicate business logic. Training and ingestion are offline scripts with manifests; inference only loads evaluated artifacts. Missing models return 503 after implementation, never synthetic fallback. Evaluation reads saved held-out results and request traces; absent metrics are null/unavailable. Request IDs correlate errors and logs. CORS permits only configured frontend origins and GET/POST for the current surface.

Release security plan: authenticated owner access to histories, admin-only detailed evaluation/logs, upload size/MIME/decode checks, rate limits, retention jobs, secrets from environment and migrations before schema changes. Stage 2 adds contracts only; upload parsing and those release controls remain gated by later stages.


## Stage 6 implemented weather slice

React WeatherPanel -> GET weather/rules and POST weather/risks -> deterministic risk_service -> existing weather adapter -> Open-Meteo plus PostgreSQL weather_snapshots. The alternative stored-snapshot path reads validated JSONB and rechecks freshness. weather_calculations owns temporal coverage, extrema, full-interval precipitation sums and exposure sample counts. The pure evaluate(request,snapshot,now) function is independent of persistence, network, LLM and Stage5 vision. Rule evidence/version is checked before activation; unsupported crops retain forecast-only results. No image labels or model outputs enter risk calculations.

Provider metadata extends existing JSONB; no relational migration or new dataset/model is required. Process cache bounded128entries, configurable lifetime capped900seconds; stale data cannot generate current indicators. Existing bounded HTTP retries/timeouts retained. API failure is structured503, no invented weather fallback. Local research use retains attribution and provider terms. No release authentication, distributed rate limiting or durable risk-event history is claimed; those remain later-stage scope.
