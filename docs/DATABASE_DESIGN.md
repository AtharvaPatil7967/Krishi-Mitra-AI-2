# PostgreSQL logical schema — Stage 2

Design only. No database installed/populated, no migration executed. Stage 3 must implement versioned migrations and verify constraints on a disposable PostgreSQL instance before loading newly acquired data. All PKs/FKs and constraints below are proposed relational definitions; JSON payloads are validated against versioned Pydantic schemas. PostgreSQL is the chosen store in development and production.

| Table | Columns/types/relationships | Constraints/indexes/update rules |
|---|---|---|
| sources | id uuid PK; name text; url text; license text; access_status text; verified_at timestamptz; freshness_policy jsonb | UNIQUE(url); license/access review required before ingestion |
| acquisitions | id uuid PK; source_id uuid FK sources; collected_at timestamptz; coverage_start/end date; checksum text; schema_version text; manifest_uri text | UNIQUE(source_id,checksum); coverage_start<=coverage_end; immutable raw snapshot |
| locations | id text PK; kind text; name text; parent_id text FK locations | kind in state/district/market; INDEX(parent_id,kind); aliases in separate location_aliases table |
| location_aliases | id uuid PK; location_id text FK locations; source_id uuid FK sources; alias text | UNIQUE(location_id,source_id,alias); index normalized alias; ambiguous aliases never auto-select |
| commodities | id text PK; name text | UNIQUE normalized name; initial target list is not evidence of data coverage |
| varieties | id text PK; commodity_id text FK commodities; name text | UNIQUE(commodity_id,name) |
| price_observations | id uuid PK; acquisition_id uuid FK acquisitions; market_id text FK locations; commodity_id text FK commodities; variety_id text FK varieties nullable; grade text; observed_on date; minimum/modal/maximum numeric(18,4); source_record_key text; revision int | CHECK 0<=minimum AND minimum<=modal AND modal<=maximum; UNIQUE(acquisition_id,source_record_key,revision); INDEX(market_id,commodity_id,variety_id,observed_on DESC). Preserve original unit plus normalized INR_PER_QUINTAL; verify variety belongs to commodity via composite FK |
| model_artifacts | id uuid PK; kind text; version text; checksum text; manifest_uri text; trained_at timestamptz; acquisition_id uuid FK acquisitions | UNIQUE(kind,version); metadata includes supported labels/horizons and split manifest |
| evaluations | id uuid PK; artifact_id uuid FK model_artifacts nullable; kind text; dataset_manifest text; code_version text; executed_at timestamptz; report_uri text | Immutable report identity; artifact nullable for RAG/tool/API evaluation |
| forecast_runs | id uuid PK; artifact_id uuid FK model_artifacts; evaluation_id uuid FK evaluations; market_id text FK locations; commodity_id text FK commodities; variety_id text FK varieties nullable; origin_date date; created_at timestamptz; input_manifest text | INDEX(market_id,commodity_id,origin_date); input manifest references observation IDs; forbid future observations relative to origin |
| forecast_predictions | id uuid PK; run_id uuid FK forecast_runs; target_date date; horizon_days int; modal numeric(18,4); lower/upper numeric(18,4) nullable; coverage numeric nullable | UNIQUE(run_id,horizon_days); CHECK horizon_days>0 AND modal>=0; all interval fields null or all present and ordered; target_date=origin+horizon enforced in service/transaction |
| weather_snapshots | id uuid PK; acquisition_id uuid FK acquisitions; latitude/longitude numeric; issued_at/collected_at timestamptz; payload jsonb | Coordinate checks; UNIQUE(acquisition_id,latitude,longitude,issued_at); INDEX(issued_at); validate point units and validity times before insert |
| disease_inferences | id uuid PK; artifact_id uuid FK model_artifacts; created_at timestamptz; status text; crop_id text FK commodities nullable; disease_label text nullable; confidence numeric nullable; reason text nullable; user_id uuid FK user_profiles nullable | CHECK confidence between 0 and 1 when present; classified requires supported labels, abstained requires reason; no image bytes/path by default |
| documents | id uuid PK; acquisition_id uuid FK acquisitions; title text; url text; published_on date nullable; verified_at timestamptz; checksum text; state_ids text[]; version text | UNIQUE(url,checksum); INDEX(verified_at); preserve revisions and applicability |
| document_chunks | id uuid PK; document_id uuid FK documents; ordinal int; text text; checksum text; index_version text; vector_key text | UNIQUE(document_id,ordinal,index_version); FAISS version+vector key resolves this ID; never silently reuse index after re-chunking |
| scheme_references | id uuid PK; document_id uuid FK documents; scheme_code text; effective_from/to date nullable; status text | INDEX(scheme_code,effective_from); effective dates ordered if known; unknown eligibility remains unknown |
| selling_simulations | id uuid PK; observation_id uuid FK price_observations; prediction_id uuid FK forecast_predictions; user_id uuid FK user_profiles nullable; inputs jsonb; net_now/net_later numeric(18,4); created_at timestamptz | Validate CompareRequest; record units and assumptions; INDEX(created_at); preserve calculation version |
| agent_runs | id uuid PK; user_id uuid FK user_profiles nullable; conversation_id uuid; started_at/ended_at timestamptz; status text; request_id uuid | INDEX(request_id); redact prompts by default; consent for conversation persistence |
| tool_calls | id uuid PK; run_id uuid FK agent_runs; ordinal int; tool text; status text; duration_ms numeric; error_code text nullable; evidence_ids jsonb | UNIQUE(run_id,ordinal); CHECK ordinal between 1 and 4; duration_ms>=0; no secrets in arguments/logs |
| evaluation_metrics | id uuid PK; evaluation_id uuid FK evaluations; name text; segment text; horizon_days int nullable; value double precision nullable; unit text; sample_count int; status text | INDEX(evaluation_id,name,segment,horizon_days); finite values; available requires value, unavailable null; retain numerator/denominator in report |
| request_events | id uuid PK; request_id uuid; route text; status_code int; duration_ms numeric; recorded_at timestamptz | INDEX(recorded_at,route); redact inputs; aggregate latency/failure counts, no fabricated metrics |
| user_profiles | id uuid PK; external_subject text; consent_at timestamptz; deleted_at timestamptz nullable | Optional future table; UNIQUE(external_subject); store minimum identity, no passwords/provider tokens |

```mermaid
erDiagram
 sources ||--o{ acquisitions : supplies
 acquisitions ||--o{ price_observations : contains
 locations ||--o{ price_observations : market
 commodities ||--o{ varieties : has
 varieties o|--o{ price_observations : identifies
 acquisitions ||--o{ model_artifacts : training_manifest
 model_artifacts ||--o{ evaluations : evaluated
 model_artifacts ||--o{ forecast_runs : predicts
 evaluations ||--o{ forecast_runs : validates
 forecast_runs ||--o{ forecast_predictions : contains
 acquisitions ||--o{ weather_snapshots : contains
 model_artifacts ||--o{ disease_inferences : classifies
 acquisitions ||--o{ documents : contains
 documents ||--o{ document_chunks : chunks
 documents ||--o{ scheme_references : describes
 price_observations ||--o{ selling_simulations : current
 forecast_predictions ||--o{ selling_simulations : future
 user_profiles o|--o{ agent_runs : owns
 agent_runs ||--o{ tool_calls : executes
 evaluations ||--o{ evaluation_metrics : records
```

All storage timestamps use timestamptz in UTC, business dates use date in Asia/Kolkata. UUIDs generated by application or approved PostgreSQL function in migrations. Required fields NOT NULL except explicit nullable columns; all created timestamps default to transaction UTC time. Use restrictive FK deletion for immutable source/evaluation lineage; user deletion anonymizes optional user_id references without deleting nonpersonal lineage. Additional table details and composite constraints must be migration-tested before ingestion.

Deduplication: acquisition checksum prevents duplicate downloads. Normalize and compare source record keys plus market/commodity/variety/grade/date before inserting observations. Across acquisition snapshots, unchanged normalized records link to existing canonical observation via ingestion manifest rather than count twice; changed records become explicit revisions, never silent overwrites. Preserve source correction history and original record/checksum. Null variety means unknown, not a fabricated variety; dedup normalization must treat null consistently. No blanket interpolation or automatic outlier deletion. Transactions atomically store runs/results with source IDs; indexes rebuilt from chunk IDs and version manifests.

Retention: proposed operational request/tool logs 30 days, opt-in chat and simulations 30 days, disease metadata 30 days; users may delete personal history earlier. Uploaded image bytes are deleted after request completion (including failures), no retention without explicit consent. Historical nonpersonal observations/manifests and evaluation reports retained for reproducibility subject to license; document refresh preserves prior versions, revocations trigger index removal. These are release requirements, not scheduled jobs already implemented. Stage 11 must implement/verify cleanup, access control and backup/recovery. No sensitive raw payloads in operational logs.

## Stage 3 implemented subset

PostgreSQL 16.16 is operational locally. Alembic revision 0001 creates sources, acquisitions, locations, commodities, varieties, price_observations, acquisition_observations, weather_snapshots and data_quality_results. Later-stage tables remain design only. Upgrade ran on the development database; upgrade/downgrade/upgrade ran on isolated krishi_stage3_test. SQLAlchemy Core, psycopg and Alembic versions are locked. Added acquisition request_metadata, price record_hash/original_unit and acquisition-observation link table for repeat-import lineage. Frozen initial metadata: backend/migrations/initial_schema.py; runtime definitions: backend/app/repositories/tables.py. Tables enforce foreign keys, price order, unique hashes/source checksums, variety-commodity compatibility, coordinates and series indexes. No migration was run against a production database.


## Stage 6 weather JSON payload extension

No SQL schema change/migration required. Existing weather_snapshots stores validated additive WeatherResponse metadata: forecast versus historical kind, requested versus provider grid coordinates, UTC storage/Asia-Kolkata display and nullable model-issued timestamp. Sources/acquisitions/raw manifests preserve lineage. Old JSON payloads still validate with conservative defaults and yield unknown current-alert freshness. Risks are deterministically derived at request time, not persisted as a new risk table. Weather snapshots and underlying measurements remain immutable; missing/corrupt IDs produce404/503. Isolated database migration and regression checks rerun; no development table rollback.


## Stage 8 physical schema

Alembic revision 0002 retains the existing sources and acquisitions registries. knowledge_documents identifies one reviewed article, knowledge_versions links a source version to acquisition metadata, and knowledge_chunks records section/page, text and offsets. A partial unique index enforces a single current version per document. knowledge_vectors maps unique FAISS positions to unique chunk foreign keys. knowledge_index stores a single active, checksummed artifact, model revision and publication time. One transaction publishes these related rows. knowledge_runs records acquisition and publication status, knowledge_evaluations records measured results, and scheme_references stores source-linked curated scheme metadata. [Publication and revocation behavior](RAG_INGESTION_PIPELINE.md)
