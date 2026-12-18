# API contracts â€” Stage 2

Canonical executable definitions: backend/app/schemas/contracts.py and backend/app/api/v1/router.py. GET /openapi.json is the authoritative field-type/required/default/constraint listing; docs/openapi.json is a generated snapshot. GET /health retains the exact Stage 1 response. No agricultural operation succeeds yet.

All routes below are under /api/v1. Query models are URL parameters, JSON models are request bodies. Disease uses multipart image upload contract. Every valid skeleton request returns HTTP 501 with NOT_IMPLEMENTED; invalid typed inputs return 422 VALIDATION_ERROR. Disease deliberately does not parse/store uploads yet and returns 501 for every body, including absent image, until Stage 5 installs validated upload handling. Its response contract is Pydantic; its binary multipart input is OpenAPI rather than a Pydantic byte field.

| Method | Path | Input | Intended 200 model |
|---|---|---|---|
| POST | /disease/predict | multipart image | DiseaseResponse |
| GET | /varieties | q, state_id, limit, offset | DiscoveryResponse |
| GET | /markets | q, state_id, limit, offset | DiscoveryResponse |
| GET | /commodities | q, state_id, limit, offset | DiscoveryResponse |
| GET | /markets/prices | commodity_id, market_id, variety_id, start_date, end_date, limit, offset | PriceResponse |
| POST | /markets/forecast | ForecastRequest | ForecastResponse |
| GET | /weather | latitude, longitude, days | WeatherResponse |
| POST | /weather/risks | RiskRequest | RiskResponse |
| POST | /decisions/compare | CompareRequest | CompareResponse |
| GET | /schemes/search | q, state_id, limit | KnowledgeResponse |
| GET | /knowledge/search | q, state_id, limit | KnowledgeResponse |
| POST | /assistant/chat | ChatRequest | ChatResponse |
| GET | /evaluation/summary | none | EvaluationResponse |

## Shared semantics and validation

All domain objects forbid unknown fields; whitespace is stripped, required strings cannot be empty, non-finite numbers are rejected. IDs are canonical opaque strings except record/source/evaluation identifiers which use UUIDs. Discovery pagination uses limit/offset; next_offset=null ends results. Discovery currently supports q and state_id; variety/commodity relationships use Entity.parent_id. Prices require commodity/market and ordered start/end dates, optional variety, bounded limit <=1000. Unknown canonical IDs will return 404 after data ingestion; market aliases must resolve before forecasting.

ForecastRequest provides origin_date and exactly one positive integer horizon_days or later target_date. Origin is the information cutoff; requested target must lie strictly after it. Stage 4 must verify available observations at/before origin, freshness for live mode, and exact membership in artifact-evaluated horizons (not all integers up to a maximum). Backtests use historical origins explicitly; live results must show latest observation date through provenance. No validated horizon exists yet. ForecastResponse uses INR_PER_QUINTAL, model/evaluation IDs and optional interval only when uncertainty_status=calibrated. Decimal amounts serialize as decimal strings. Price minimum <= modal <= maximum; intervals lower <= upper.

CompareRequest uses kg/quintal only, positive quantity, nonnegative explicit costs and loss fractions in [0,1]. Scenario.price is INR/quintal. Stage 7 normalizes kg /100 to quintals; scenario net = quantity_quintals * (1-loss_fraction) * price - transport - storage - other_costs. Difference = later-now; each cost is a total INR amount, not per-day/per-unit. Explicit zero is valid; missing costs require clarification. Service must cross-check supplied price assumptions against referenced observation/forecast, matching commodity/variety/market, and disclose overrides. User estimates are assumptions, not observed provenance. This is a contract, not an implemented calculation.

Weather coordinates validate latitude/longitude and days 1..7; provider coverage is a service check. UTC aware points carry C, mm, percent and km/h. Risk inputs reference a stored weather snapshot and crop/growth stage; every signal includes rule ID, trigger, limitation and citations. No agronomic threshold is hardcoded in Stage 2.

Disease classified output requires crop/disease/score; abstained output requires reason and no disease claim. Supported labels and abstention policy must come from evaluated model metadata, never an invented score cutoff. Symptoms/guidance require reviewed citations. Search status found/no_context/outdated keeps applicability explicit. Assistant is answered/clarification/abstained; tool results reference persistent records. Available evaluation metrics require value and evaluation_id; unavailable metrics have null value. Segment and horizon fields support stratified scores.

## Errors, authentication and provenance

Common body: {status: "error", request_id: UUID, error: {code: string, message: string, fields: string[]}}. X-Request-ID matches the server-generated ID. Validation responses omit raw user input. HTTP errors also use this shape. Future unexpected internal errors require redacted logging and generic 500 responses during hardening; current contract skeleton has no business execution.

| Status | Meaning / future codes |
|---|---|
| 401/403 | Authentication/ownership/admin access failure |
| 404 | Missing canonical entity or record |
| 409 | Ambiguous market or conflicting source revision |
| 413/415 | Oversized/unsupported upload (Stage 5) |
| 422 | Invalid request, unsupported horizon/class, insufficient history |
| 429 | Rate limit exceeded |
| 501 | NOT_IMPLEMENTED (all current business routes) |
| 503 | Provider/model/data unavailable or stale for requested live use |

Local Stage 2 endpoints require no auth and expose no private data. Planned public: discovery/prices/forecast/weather/knowledge/schemes. Disease/simulator/chat may permit anonymous ephemeral use, but persistence/history requires authenticated consent and owner access. Evaluation detailed logs are admin-only before release. No bearer scheme is advertised as implemented today.

Result.sources contains source UUID/URL/license, collected_at, observed_on (nullable only when no observation date exists), freshness fresh/stale/unknown, freshness_policy. Citations require source/title/URL, nullable publication date, verified timestamp, optional passage ID. Unknown freshness must not be rendered as fresh; observation and retrieval timestamps are distinct. Empty sources cannot substantiate external claims; service acceptance tests must enforce lineage when implemented.

## Shared data standards

Currency is INR; market prices are INR_PER_QUINTAL (one quintal=100 kg). Monetary arithmetic uses Decimal, persisted numeric(18,4), decimal strings on JSON; round only display totals to two decimals, never intermediate calculations. API money rejects more than four fractional digits. Dates are ISO YYYY-MM-DD; aware timestamps are RFC3339 with offset, normalized to UTC on persistence. Business dates are interpreted in Asia/Kolkata, never the execution machine timezone. Canonical commodity/variety/state/district/mandi IDs are immutable registry IDs with separate source mappings and aliases; names are display labels. Unknown variety is null, never silently Other. Forecast target=origin+horizon calendar days; trading gaps remain explicit. Source dates are not collection dates. Confidence scores are model scores; calibrated intervals require recorded evaluation coverage. Null means unknown/unavailable, never numeric zero. Citations retain exact passage/document IDs, title, official URL, publication date if known and last verification timestamp.

## Stage 3 implemented routes

GET /commodities, /markets, /varieties and /markets/prices now read PostgreSQL; without acquired mandi observations they return 503, not empty fabricated success. Price results are descending by observation date; limit=1 requests the latest available matching record, never promises live freshness. GET /weather fetches/validates/persists actual Open-Meteo data with bounded cache and retrieval-time warning. GET /health/database verifies PostgreSQL connectivity (200 or structured 503). Other business endpoints retain explicit 501. Stage 2 tests now check these promoted routes' unavailable behavior while preserving all future-service stub checks. /health response is unchanged. Current OpenAPI snapshot regenerated.


## Stage 4 historical forecasting contract

POST /api/v1/markets/forecast now serves trusted held-out replay. Additive request fields: mode=historical (default) or live; optional grade string (required to match an implemented exact series). Existing commodity_id, market_id, variety_id, origin_date and mutually exclusive horizon_days/target_date retained. Valid requests must match a supported exact ID/grade/horizon and a recorded final-test origin. A target-date request computes the same calendar horizon. Outside those recorded origins or withheld combinations returns 422; mode=live returns 503 regardless of historical artifacts. Missing/corrupt registry or mismatched model output returns 503. Existing request parsing errors still use common 422 envelope.

Response retains request/predicted_modal/unit/model_version/evaluation_id/interval/uncertainty_status/sources/warnings. Adds mode=historical, origin_date, target_date, horizon_days, evaluation_metrics (n/MAE/RMSE/sMAPE) and target_coverage. interval=null and uncertainty_status=unavailable. Source observation date is the historical origin and freshness=stale; all outputs label historical replay. No implicit latest-November forecast. Current examples use real IDs in FORECAST_REQUEST.json. Model/evaluation metadata are trusted local registry records, not implemented SQL forecast history.

PowerShell, with backend running:

```powershell
$body = Get-Content -Raw docs\FORECAST_REQUEST.json
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/v1/markets/forecast' -ContentType 'application/json' -Body $body
```

Available exact series/horizons: MODEL_REGISTRY.md. All unrelated future service routes remain 501. OpenAPI snapshot regenerated.


## Stage 5 disease screening - real inference, research/demo only

GET /api/v1/disease/classes exposes current model version, supported crop IDs/labels, measured external accuracy, classes and limitations; model unavailable/integrity failure503. Crop IDs use the same canonical commodity hash function as market data. POST /api/v1/disease/predict now accepts multipart image and optional crop_id. Body is bounded before parsing, no filename storage; JPEG/PNG/WebP actual content/MIME, dimensions, bomb and corruption checks. Image limit5MiB, envelope64KiB,32–4096 dimensions,12MP, single frame; 15-second response timeout and one inference worker. Timed-out native work continues holding its slot until completion. No user uploads retained.

Response preserves DiseaseResponse status=classified/abstained, crop_id, disease_id, confidence, model_version, inference_id, symptoms/guidance/citations/sources/reason/warnings. Adds outcome=predicted/uncertain/unsupported, supported_classes and score_kind=uncalibrated_softmax. A classified label does not guarantee crop/disease identity; unknown images can still pass. Abstained responses have no disease label. Unsupported caller crop abstains explicitly. Current symptoms/guidance/citations/sources arrays are empty because no reviewed agricultural knowledge retrieval is implemented; model training data provenance is documented in DISEASE_MODEL_REGISTRY.md rather than fabricated observational source records for the uploaded image.

Errors: 413 oversized body/file,415 unsupported MIME/request encoding,422 invalid image/multipart/dimensions/corruption,503 model unavailable/busy/deadline. Errors use the existing envelope and request ID. No treatment/pesticide instructions. Frontend displays preview, supported class list, real result, uncalibrated score, abstention/retry and measured field limitations. All other future disease/RAG/risk work remains stage-gated. OpenAPI snapshot updated.


## Stage 6 weather and crop-risk API

GET /api/v1/weather retains latitude/longitude/days (1..7), units and existing response fields. Additive WeatherResponse fields: data_kind=forecast/historical_reanalysis/unknown, provider_location (nullable grid coordinates), timezone=UTC, display_timezone=Asia/Kolkata, model_issued_at=null. issued_at is explicitly retrieval time. Legacy JSON snapshots default to unknown kind and cannot produce current alerts. Original hourly temperature/humidity/preceding-hour precipitation/wind values are preserved. Invalid units, null required values, duplicate/unordered timestamps and non-hourly UTC values fail with structured503. Gaps remain visible and prevent complete rule evaluation.

GET /api/v1/weather/rules returns version, canonical target crop IDs, explicit supported/reason fields, rule definitions and citations. Tomato alone supports two temperature exposure screens. No threshold for rainfall, humidity, wet duration or wind is activated.

POST /api/v1/weather/risks is implemented. Original snapshot_id/crop_id/growth_stage remain accepted. Additive alternative input location={latitude,longitude}, optional location_name, days=3 default (1..7). Supply exactly one snapshot_id or location; location fetches/persists through the existing weather adapter. growth_stage defaults unknown; tomato heat needs flowering/fruiting. Unknown crop IDs produce status=unsupported_crop and forecast with no signals. No silent location substitution or user-supplied weather measurements.

Example body: {"crop_id":"<ID from weather/rules>","growth_stage":"flowering","location_name":"Pune","location":{"latitude":18.51957,"longitude":73.85535},"days":3}.

RiskResponse preserves kind=rule_based_indicator, signals, sources, warnings. Adds status=evaluated/insufficient_data/unsupported_crop, crop_id, growth_stage, location_name, weather, evaluated_at, freshness and explanation. Every signal retains level/trigger/limitation/guidance/citations and adds rule_version/title/state, required_variables, evaluation_start/end, measurements and explanation. Existing level=unknown maps to UI Insufficient data. Triggered=moderate, complete non-triggered=low; high is never assigned. No loss/disease probability. Guidance appears only on usable triggered data. See CROP_WEATHER_RULE_SOURCES.md for the exact evidence and engineering classification policy.

Freshness is recalculated from source collection timestamps at every evaluation/cache return, maximum900seconds, rejecting future timestamps and unknown/historical kinds. The browser suppresses alerts as displayed responses age. Snapshot404, corrupt/provider/database503, invalid input422 use the common envelope. No stale fallback creates a current alert. Provider failures return503; insufficient coverage/evidence/stage returns200 with explicit per-rule insufficient state. Provider initialization timestamp is unknown; fresh retrieval does not promise a fresh model initialization.

Period: next UTC whole hour to midnight after the requested provider calendar-day horizon; past hours excluded. This is not a guarantee of days*24 future hours. Display uses Asia/Kolkata. Precipitation aggregation includes only unique full preceding-hour intervals within a window, otherwise null; local half-hour boundaries are not silently prorated. Sample-count exposure is not measured continuous duration. OpenAPI snapshot regenerated.


## Stage 7 selling simulator

`GET /api/v1/decisions/selling/options` lists supported historical commodity, mandi, variety, grade and horizon combinations with their eligible held-out origins. The checksum-verified registry controls the list.

`POST /api/v1/decisions/selling` accepts a discriminated request. Both modes require quantity, quantity_unit (kg or quintal), price_unit (INR_PER_QUINTAL), storage_days, storage_inr, storage_loss_percent, now_costs and later_costs. Each costs object requires transport_inr and other_inr. Costs are totals. Supply explicit zero where appropriate.

- `mode=manual` adds commodity, market, assumed_now_date, price_now and price_later. The target is the assumed date plus storage_days. Price provenance is tagged user_assumptions and sources is empty.
- `mode=historical` adds commodity_id, market_id, variety_id, grade and origin_date. Price inputs are rejected. The existing forecast gate validates storage_days as the horizon. The response includes the archived observation and its provenance, the forecast and its model and evaluation metadata, and both dates.

A 200 response carries currency, inputs, per-scenario quantity, unit price, gross, cost breakdown and net, signed net difference, comparison direction, nullable break-even price, five sensitivity points, assumptions and warnings. Output amounts are decimal strings. Unknown modes, unsupported series or horizons and invalid assumptions return 422. Missing observation returns 404 and a mismatched row returns 409. Unavailable dependencies and unexpected service errors return structured 503 with a request ID. The prior decisions/compare route remains the Stage 2 stub.

See SELLING_SIMULATOR_CALCULATIONS.md and the generated OpenAPI snapshot for exact definitions.


## Stage 8 agricultural knowledge and scheme endpoints

All paths below use the existing `/api/v1` prefix and common error envelope.

| Method and path | Input | Result |
|---|---|---|
| GET or POST `/knowledge/search` | Query parameters or JSON with `q` and optional filters | `EvidenceResult` with found/no_context, warnings, index version and cited passages |
| POST `/knowledge/answer` | Same JSON | Retrieval-only mode, null answer, supporting passages or empty evidence |
| GET `/schemes/search` | Required `q`, optional `state_id`, `limit` | Existing search envelope plus structured scheme references |
| GET `/schemes` | Optional `q`, state and limit | Reviewed scheme list; empty matches are explicit |
| GET `/schemes/{scheme_id}` | Public code, e.g. `pm-kisan` | Department, source/application URLs, reviewed facts, nullable dates and unverified opening status |

The knowledge query accepts 1–1000 characters, limit 1–20, and optional crop, topic, source (publisher), language, state_id (reviewed study geography), published_from and published_to. Dates are inclusive. Case-insensitive filters refer to the reviewed string values. Example POST body is `{"q":"potato tuber yield and irrigation","crop":"potato","state_id":"Rajasthan","limit":3}`. Passage citations contain source, document, version and chunk IDs, heading or page, offsets, official URL, attribution, publication date and verification time. Copying source IDs into a request cannot create a citation. The scheme list uses short original metadata summaries outside FAISS. `outdated` flags review age or a question requiring an unverified dated determination.

Invalid requests return 422, unknown scheme codes 404, and a missing or inconsistent index, missing model, or unavailable database 503. The agricultural search has no external tool or model invocation. Stage 9 extends the assistant contract below. [Schema snapshot](openapi.json)


## Stage 9 assistant chat

`POST /api/v1/assistant/chat` accepts JSON. Start with `{"message":"What is the tomato price?"}`. Keep the response's `conversation_id` and `session_token` in memory. Send both with the next turn, for example `{"message":"Pune","conversation_id":"<returned UUID>","session_token":"<returned token>"}`. An immediate response can ask for details while preserving the crop the farmer supplied.

| Request field | Behavior |
|---|---|
| `message`, `language` | A message has 1–4,000 characters. English is evaluated. The existing Hindi language value is accepted with an explicit unsupported-language response. |
| `conversation_id`, `session_token` | Omit both to start a session. The UUID plus bearer secret authorize follow-up requests. Keep both private. |
| `reset` | Send true with the existing pair and a message to discard context. Use the new pair from the response. |
| `scenario` | Optional Stage 7 manual or historical selling request with explicit quantity, units, time, costs and storage loss. |
| `screening` | Optional user-supplied screening summary with `inference_id`, `model_version`, `outcome`, `crop_id` and `disease_id`. At most one of screening and scenario may be supplied. |

A successful response includes an answer, overall status (`answered`, `clarification`, or `abstained`), tool traces, citations, sources, warnings, a request correlation ID and the session pair. Each trace names the tool and reports its status, detail, any record ID and cards. Cards return units, dates, model or source limitations and references as appropriate. The `mode` is `tool_assisted` or `hosted_extractive`. `provider_status` reports disabled, configured, unavailable or invalid configuration. Token usage is nullable. See the complete Pydantic request and response schemas in the [OpenAPI snapshot](openapi.json).

Responses containing the session pair carry `Cache-Control: no-store`. For a missing, expired or mismatched pair (404), begin a new session. For a busy session (409), wait for the previous turn. Capacity exhaustion (429) can be retried later. Invalid UUIDs, malformed inputs and schema violations return 422. A service outage can still return a successful chat envelope with an unavailable tool trace. Display its status alongside any available cards. [Session boundaries](AGENT_SECURITY.md)

## Enhancement Phase C market boundaries

The published 22-path API contract is the existing historical interface. The OGD operator connector is diagnostic-only. A private prospective ledger has no public API representation. Market prices remain the historical archive, forecast live mode still returns 503, and historical replay has an unavailable interval. Selling retains manual hypothetical and historical replay modes. [Phase C protocol](ENHANCEMENT_C_PROSPECTIVE_PROTOCOL.md)

### Phase C Part 2 latest reported boundary

The current OpenAPI snapshot has 23 paths. The historical and previously recorded routes are preserved. `GET /api/v1/markets/latest-reported` returns HTTP 503 with `OFFICIAL_PRICES_UNAVAILABLE` in the standard error envelope while source approval and publication are pending. It reads neither diagnostic receipts nor the archive. The approved success contract is a proposed design. [Latest-price API](ENHANCEMENT_C_FRESH_PRICE_API.md)

### Phase C Part 3 published-only route

`GET /api/v1/markets/latest-reported` accepts optional `limit` (1–100, default 50) and `offset`. HTTP 200 returns `items` and `next_offset`. Each item contains the exact state, district, raw market, commodity, variety and grade, the approved unit and ordered Decimal price strings, observation date, offset-aware retrieval and publication timestamps, publication UUID, source and license links, and attribution. It also reports age in India calendar days, a reporting status, and whether an operator-reviewed age threshold applies. Unknown cadence remains explicit. The route serves only the restricted PostgreSQL published view and sends `Cache-Control: no-store`. HTTP 503 retains `OFFICIAL_PRICES_UNAVAILABLE` when approved prices are unavailable. The other 22 path contracts are unchanged. [Publication design](ENHANCEMENT_C_POSTGRESQL_PUBLICATION.md)
