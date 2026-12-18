# Stage 11 system integration audit

Reviewed 19 November 2026. The local React client talks to one FastAPI process. SQLAlchemy connects to PostgreSQL, and inference and retrieval use local artifacts. The overview, market, screening, selling, weather, assistant and knowledge fragments share the client origin. The browser retains session capabilities in memory. PostgreSQL, the backend environment, model directories and acquisition commands are separate trust boundaries.

## Endpoint inventory

The generated contract contains 21 versioned paths plus the unversioned health check. Relative paths below are under `/api/v1` unless indicated.

| Access class | Routes | Boundary and failure behavior |
|---|---|---|
| Anonymous public information | GET commodities, markets, varieties, markets/prices, weather/rules, decisions/selling/options, disease/classes, schemes, schemes/search, schemes/{scheme_id} | Public catalog, historical records, approved replay inputs, model metadata or editorial scheme references. Price results require a date range and pagination. |
| Anonymous retrieval and calculations | GET weather, GET/POST knowledge/search, POST knowledge/answer, markets/forecast, weather/risks, decisions/selling, disease/predict | Read-only evidence, calculation or bounded image inference. Weather can contact its provider and persist a source snapshot. Knowledge answer returns retrieval evidence. |
| Ephemeral session-owned | POST assistant/chat | Anonymous creation, continuation and reset require the session capability pair after creation. Tool actions use bounded service adapters. |
| Local diagnostics | GET /health and GET health/database | Application identity and boolean database connectivity. Request counters are in process memory with no HTTP route. |
| Reserved operations | POST decisions/compare and GET evaluation/summary | Return the existing structured 501 envelope. No administrative data is served. |
| Administrative | Offline migration, acquisition, review, publication, training and restore scripts | Operator-side filesystem and database privileges. No browser route. OpenAPI and development UIs can be disabled as a group. |

## Persistence and dependencies

The executed migrations are `0001_data.py` and `0002_knowledge.py`. The data schema includes sources, acquisitions, locations, commodities, varieties, price observations, acquisition-observation links, quality reports and weather snapshots. The knowledge schema includes documents, versions, chunks, vector positions, index bytes, scheme references and publication runs. The restored database reported 17 public foreign keys. Source metadata and exact crop, market, variety and grade combinations accompany verified market workflows.

Forecast replay reads an active registry, evaluated series snapshots and saved model files. Leaf screening verifies metadata and weight digests and loads CPU tensor weights. Knowledge verifies the pinned tokenizer and embedding assets and checks the FAISS bytes and ordered passage identifiers together. Raw weather and acquisition manifests reside in ignored local storage. Farmer images remain ephemeral. Credentials belong to the server environment. Local dataset/model artifacts, the database directory and generated frontend outputs are excluded from Git.

## Initial findings and disposition

The initial API lacked one general bounded JSON intake path, host validation, shared backpressure and a generic error envelope. The development database principal had cluster superuser and database-creation privileges. Two frontend components directly rendered dynamic evidence URLs. The test database selection relied on matching text in a URL. Dependency scanning reported findings in Jinja2 and Soup Sieve. Some offline acquisition commands follow redirects from fixed source URLs. Detailed impact, treatments and test evidence are in the [finding tracker](SECURITY_FINDINGS.md). [API review](API_SECURITY_REVIEW.md) · [Database review](DATABASE_SECURITY_REVIEW.md) · [Recovery procedure](BACKUP_RESTORE_PROCEDURE.md)

## External services and source restrictions

| Integration | Data flow, operator control and remaining limitation |
|---|---|
| Open-Meteo | Fixed forecast and archive HTTPS endpoints. Requests send coordinates and forecast variables. Redirects are disabled, response size and retries are bounded, and cache age is checked. Preserve attribution and CC BY 4.0 terms. The free endpoint is restricted to noncommercial use. The local minute cap does not enforce the provider's daily/monthly terms. Verify intended usage before deployment. [Provider terms](https://open-meteo.com/en/terms) |
| Mandi data | Local historical rows carry source and acquisition references. The official data.gov.in acquisition path uses a fixed resource URL and requires a server key plus reviewed license. Authentication failures stop retries. Historical assets may be obtained separately by an operator. The reviewed system has no verified live price feed. |
| Research publishers | Approved catalog ingestion checks licensing and a public destination address before fetching. Only reviewed, eligible text is indexed. Restricted material stays link-only. Publication, withdrawal and checksum verification are operator operations. |
| Government schemes | The application serves editorial scheme references from PostgreSQL and links to the original sources. No live eligibility or opening-window decision was verified. |
| Hosted assistant | Optional server-side provider with a separate positive budget and constrained tools. Stage 11 used disabled or test-double provider settings. Real hosted provenance, latency and spend controls across workers remain unverified. |
| Offline model and archive downloads | Some acquisition scripts follow CDN redirects. Restrict acquisition egress and verify distributor identity and approved hashes independently before staging. Runtime success with local assets supplies no evidence of current remote service availability. |

[Knowledge source review](RAG_SOURCE_VERIFICATION.md) / [API restrictions](API_SECURITY_REVIEW.md)
