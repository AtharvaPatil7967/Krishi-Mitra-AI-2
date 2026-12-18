# Stage 3 pipeline and Windows operations

Python code: integrations/http.py (20-second timeout, at most three attempts, 429/5xx/connection backoff capped at 10 seconds, immediate auth failure); integrations/mandi.py (bounded authenticated filtered paging and license/unit gates); services/preprocessing.py (required fields, date/Decimal/unit/order/duplicate checks and quarantine); repositories/ingestion.py (checksums, manifests and transactional PostgreSQL upserts); services/markets.py (stored records); services/weather.py (validated provider data, UTC and 900-second fetch cache).

## PostgreSQL

Official PostgreSQL Windows page https://www.postgresql.org/download/windows/ links EDB binary archives. PostgreSQL 16.16 archive was downloaded from https://get.enterprisedb.com/postgresql/postgresql-16.16-1-windows-x64-binaries.zip into ignored .local/postgres.zip. Only bin/lib/share were extracted. Local cluster .local/pgdata listens on 127.0.0.1:55432, uses SCRAM and a generated password in ignored .env. No Windows service/system-wide installation. Keep .local and .env private. Database user is local development owner, not a production release role. Database remains running for development; app test servers stop automatically.

From Project/:

```powershell
.\.local\pgsql\bin\pg_ctl.exe -D .local\pgdata -l .local\postgres.log start
.\.venv\Scripts\python.exe -m alembic -c backend\alembic.ini upgrade head
.\.venv\Scripts\python.exe scripts\ingest.py weather --days 1
.\.venv\Scripts\python.exe scripts\ingest.py weather --start 2026-10-01 --end 2026-10-02
.\.venv\Scripts\python.exe scripts\ingest.py weather --days 1 --dry-run
.\.venv\Scripts\python.exe scripts\test_postgres.py
.\.local\pgsql\bin\pg_ctl.exe -D .local\pgdata stop -m fast
```

Do not start twice. Existing backend/frontend startup commands are unchanged. GET /api/v1/health/database checks actual SELECT 1. Required packages and all transitive versions are in backend/requirements.lock. For a different workstation, install PostgreSQL via official sources, initialize a private loopback database and set KM_DATABASE_URL in .env; the local cluster is not portable source code.

## Mandi command (blocked until access/unit/license reviewed)

Set KM_DATA_GOV_API_KEY and KM_MANDI_LICENSE in ignored .env, never command arguments or logs. Then, only after source units are verified:

```powershell
.\.venv\Scripts\python.exe scripts\ingest.py mandi --commodity Tomato --market Pune --pages 1 --page-size 100 --unit INR_PER_QUINTAL --dry-run
.\.venv\Scripts\python.exe scripts\ingest.py mandi --commodity Tomato --market Pune --pages 1 --page-size 100 --unit INR_PER_QUINTAL
```

These are intended commands, not evidence that a live mandi import succeeded. Historical date flags explicitly fail until a real historical source/filter is verified. No legacy CSV input exists. For new official export support, review file provenance/rights/schema before adding an importer.

Raw responses live in ignored data/raw/{weather,mandi}; sidecar manifests contain source URL/resource, sanitized request parameters, fetch time, date range, response status and SHA-256. Raw body files preserve acquired data; processing creates canonical records with lineage. Failed live access evidence is under data/raw/verification. Dry-run validates without storing data. Quarantine reports retain raw row/reason; no invented filling. Gap summaries are unexplained calendar gaps unless a source trading calendar is verified. Known labels are normalized with hierarchical hash IDs; unrelated markets are never aliased together.

Acquisition source+checksum dedup prevents repeated identical payloads. Canonical price hashes prevent unchanged rows across acquisitions; acquisition_observations links every successful import to retained observations. Corrections retain revisions; request prices currently return revisions, ordered newest dates first, so clients must not train on this API response without a reviewed revision-selection policy. Weather records are snapshots: changed source responses create separate acquisitions/snapshots even if validity hours overlap. Exactly repeated payload/location imports reuse the snapshot. Do not count snapshot overlap as independent training observations. No weather-as-price training exists.

The initial migration freezes schema metadata under migrations/initial_schema.py. Future schema changes require a new revision, not editing this migration. Destructive rollback was tested only in krishi_stage3_test. scripts/test_postgres.py isolates synthetic fixtures and uses temporary raw-artifact folders; development DB contains no synthetic source records.


## Historical import continuation - operational 18 November 2026

Supersedes previous mandi-blocked notes for historical data. The official update mechanism remains blocked separately. Install locked dependencies including PyArrow, then from Project/:

```powershell
.\.venv\Scripts\python.exe scripts\import_historical.py --download --dry-run --sample
.\.venv\Scripts\python.exe scripts\import_historical.py --download
.\.venv\Scripts\python.exe scripts\verify_historical_live.py
.\.venv\Scripts\python.exe scripts\data_quality.py
```

HISTORICAL_SOURCE.json pins the revision, license evidence, file hashes and source URLs. Downloader only retrieves these four files and verifies SHA-256 before import; partial downloads are not imported. PyArrow scans bounded batches; only exact Maharashtra/Pune/five-crop rows are materialized. Annual nationwide files are necessary because source row groups are not usefully state-partitioned. No entire multi-decade archive downloaded. Normalization preserves raw rows, exact source market/variety/grade and actual date; provenance refers to the acquired mirror, not falsely to a direct official API. Quarantine reasons are retained. Source units are documented upstream INR/quintal, not guessed. Conflicting same-date same-series prices are quarantined, not treated as an ordered revision.

Bulk persistence reuses source/acquisition/checksum identity, inserts metadata in FK order and uses batched conflict-safe statements within one transaction. Imports take an advisory lock to allocate revisions consistently. Global canonical record hashes reuse existing rows; acquisition_observations preserves linkage. Failed transaction rolls back DB writes while raw artifacts remain for retry. Re-import verification uses real before/after counts. No schema recreation or migration was needed. Market contracts gained optional grade filtering/output to avoid inadvertently mixing quality grades. Archive records return freshness=stale, even when just downloaded. Existing source credential-gated updater remains separate and is not advertised as live-tested.

No alias collapsing is performed: Pune/Pune APMC, submarkets, varieties and grades remain distinct. Readiness is per exact identity. A market registry crosswalk and future-only fitting rules must precede any Stage 4 modeling. No interpolation or precomputed rolling target features exist here. Legacy data is prohibited. Raw files remain ignored; track only source manifest, code, reports and dependency locks.
