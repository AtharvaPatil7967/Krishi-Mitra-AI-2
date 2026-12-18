# Stage 9 service inventory

Audit on 19 November 2026 before implementing the registry. All paths are relative to /api/v1. The adapters call the same Python services as the endpoints. Their input types reject unexpected keys.

| Tool | Existing endpoint and response | Required information, evidence and availability |
|---|---|---|
| market | GET /commodities, /markets, /varieties and /markets/prices → DiscoveryResponse, PriceResponse | Crop and mandi name resolve to stored IDs. The newest matching observation has variety, grade, date, INR/quintal and acquisition provenance. A city can have several named mandis. Every result is historical. Unknown series yield empty results or 404, missing database 503. |
| forecast | POST /markets/forecast → ForecastResponse, GET /decisions/selling/options → SellingOptions | Exact crop, mandi, variety, grade, origin and horizon. Only 11 supported replay combinations and their recorded origins are eligible. Source observation and evaluation IDs accompany the estimate. Live forecast unavailable, intervals uncalibrated, unsupported inputs 422, missing artifacts 503. |
| selling | POST /decisions/selling → SellingResponse | Stage 7 discriminated manual or historical inputs including quantity, units, all costs, storage loss and days. User prices or an approved archived series drive the deterministic calculation. Manual results use explicit assumptions. Replay includes observation and forecast lineage. Identity disagreement 409, unavailable data 404/503. |
| weather | GET /weather → WeatherResponse | Coordinates and 1–7 provider calendar days. Timestamped Open-Meteo forecasts, unit-bearing hourly values, retrieval time and freshness. Real provider or fresh cached snapshot required. Provider/database failure 503. |
| risk | POST /weather/risks → RiskResponse | Coordinates or weather snapshot, crop, stage and days. Only tomato temperature rules are activated. Stage and coverage limit individual signals. Returns rule source citations and snapshot provenance. Unsupported crop or insufficient data are explicit. No loss probability. |
| knowledge | GET /knowledge/search → EvidenceResult | English question, optional crop/filters. Ten historical research abstracts. Measured document recall@3 was 0.75. Passage IDs, authors, dates, rights and location travel together. A matching study can still lack the requested detail. Insufficient evidence is a normal result, missing index 503. |
| schemes | GET /schemes, /schemes/search → SchemeResult | Reviewed PM-KISAN and Maharashtra micro-irrigation references. Query and geography constrain discovery. Department links and review dates accompany results. Application windows and personal approval are unverified. Unknown scheme 404, missing directory 503. |
| disease | GET /disease/classes and POST /disease/predict → model metadata and DiseaseResponse | Use the existing image upload panel for inference. Assistant exposes measured model capabilities and the upload entry point. No stored image history. External field accuracy is poor. A score cannot establish diagnosis or treatment. Invalid image 413/415/422, model unavailable 503. |


## Tool argument contracts

| Tool | Bound arguments |
|---|---|
| market | Crop and market names, optional observation date, variety and grade |
| forecast | Crop, market, variety, grade, exact origin date and horizon in days |
| selling | Stage 7 manual or historical `scenario`. Both require quantity, unit, price unit, storage days, storage charge, percentage loss, and transport and other costs for each alternative. Manual adds commodity, market, assumed date and two prices. Historical adds exact series identifiers and origin date. |
| weather | Latitude −90 to 90, longitude −180 to 180 and 1–7 days |
| risk | Weather arguments plus crop and optional growth stage |
| knowledge | Validated Stage 8 `EvidenceQuery`. The chat sends the question, inferred crop and reviewed state when supplied, and a limit of two. |
| schemes | Search text and optional state |
| disease | Optional explicitly shared screening summary. It contains an inference UUID, model version, outcome, crop ID and disease ID. The browser sends only these five fields on the user's request. The adapter checks labels against the local model registry. |

During hosted selection each function accepts only a preassigned `binding` string. The server resolves that binding to the current turn's typed arguments, validates them again, then dispatches the service. This prevents a selected function from introducing another price, location or quantity. [Provider settings](AGENT_PROVIDER_CONFIGURATION.md) · [API contract](API_CONTRACTS.md)

## Phase D Part 3 farm review allowlist

The separate local registry is declared in `backend/app/manager/registry.py`. All entries are read-only. The static capabilities endpoint exposes the tool, mode, permission, prerequisites, timeout and evidence rules without inspecting a farmer's data.

| Tool | Typed input and output | Permission and timeout |
|---|---|---|
| Farm | Owned selection to `FarmFacts` | Owner only, 2 s |
| Finance | Selected farm, plot and cycle to `PlannerFarmContext` | Owner only, 4 s |
| Market | Exact archive inputs to one archived trace or an exact two-mandi comparison | Public archive, 3 s |
| Selling | Existing manual planner or owner-bound sale assumptions to `PlannerResult` | Manual or owned snapshot, 4 s |
| Cultivation | Existing `ComparisonInput` to `ComparisonResult` | Manual or owned plot, 6 s |
| Budget | `BudgetQuestion` to `BudgetAnswer` | Manual or owned; optional owned remaining budget, 6 s |
| Knowledge | Scoped `EvidenceQuery` to `EvidenceResult` | Public approved passages, 4 s |
| Schemes | Scoped `SchemeQuery` to `SchemeResult` | Public reviewed directory, 3 s |
| Health | Selected crop cycle to farmer-reported `HealthFacts` | Owner only, 2 s |

A result is checked against its declared output model and the bound inputs before it can inform planning. Farm and finance use the owner context and the existing service's provenance. Selling and cultivation use the current Decimal engines. Agricultural evidence retains the existing source and date gates.

## Phase H environmental catalogue

The environmental review endpoint exposes eleven registered specialists. The standard manager's nine-tool contract remains available. The environmental entry point schedules relevant farm, finance, approved knowledge, health, weather and irrigation checks. Explicit text and typed focus control those checks.

| Service | Access and inputs | Output |
|---|---|---|
| Weather | Manual or owner-scoped request. A pinned replay or eligible saved public Pune snapshot. Up to 3 seconds. | Dated provenance, availability, data type, source and weather measurements. The adapter performs no acquisition. |
| Irrigation | Manual assumptions or the selected owner crop cycle. Up to 4 seconds. | Decimal water requirement, optional daily storage, supply gap, costs, budget and known data gaps. |
| Environmental health | Owned, matching cycle and schema when available. Up to 3 seconds. | Reported stage and up to five recent condition summaries. No private photo bytes or notes. |

The health and remaining-budget nodes require farm identity before their workers run. The budget-backed irrigation node waits for finance. Incompatible scope and unsupported actions produce typed gaps.


## Phase J review surfaces

The standard registry has nine keys. ENV_SERVICES reuses those keys, specializes health, and adds weather and irrigation. The union contains 11 dispatchable names. Farm Action Center offers an explicit event checklist preview and the unsaved transport simulator through separately typed UI actions. The selected event preview uses authenticated reads and suppresses creation and export in review mode. The health review retains its bounded five-observation summary with dates and follow-up references. Photo comparison runs separately in the private timeline. The streaming dispatcher receives no image bytes or report content. These direct controls add zero autonomous specialists. Existing streaming cancellation and partial-result semantics apply to specialist runs.
