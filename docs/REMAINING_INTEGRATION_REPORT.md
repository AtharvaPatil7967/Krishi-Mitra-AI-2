# Remaining integration execution report

15 December 2026, India Standard Time.

## Development database and archive

PostgreSQL 16 is running on the original `.local/pgdata` cluster at `127.0.0.1:55432`. The listener had stopped and left a stale postmaster PID. The PID file was preserved after checking the recorded path and port and confirming no process or listener remained. The restart used the existing data directory. The recovered `krishi_mitra` database matched cluster system identifier `7708424738918446024` and Alembic revision `0002`.

Verified the private backup `d7d7b8dea92c4b7fa9122a3484c46793`, all 155 manifest file hashes, a restore with matching counts, and acquisition lineage. Restricted the new backup to the operator, SYSTEM and local administrators. Applied migration `0003` as the dedicated migration owner after verifying the backup. The historical archive retained all **35,479** rows. The MD5 of the ordered record-hash sequence remained `6ef06048a74737cec0942db073f1e28f` across the development migration.

Verified the six official storage tables and the published-only view. The restricted runtime role can read the view and is denied receipt reads, direct publication inserts and execution of the publish function. Dedicated operator roles have separate privileges. The existing development login is still an administrative account for local development. The isolated rehearsal uses a separate restricted application login.

## Authenticated official collection

The backend loaded `KM_DATA_GOV_API_KEY`. Five bounded Pune requests returned HTTP 200 and version 2.2.0 envelopes with status `ok` and expected resource, catalog, count and pagination fields. The resource is **Current Daily Price of Various Commodities from Various Markets (Mandi)**, UUID `9ef84268-d588-465a-a308-a864a43d0070`, supplied by the Directorate of Marketing and Inspection. The API listing identifies the Government Open Data License–India. The key authenticated these requests. The quota, unattended cadence and raw-body retention require separate review. [Official resource](https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi) · [API resource and license](https://data.gov.in/apis/9ef84268-d588-465a-a308-a864a43d0070)

| Crop | Returned | Valid exact rows | Quarantined | Latest observed date | Retrieval time IST |
|---|---:|---:|---:|---|---|
| Tomato | 5 | 5 | 0 | 15 Dec 2026 | 18:44:52 |
| Potato | 6 | 4 | 2 Sweet Potato | 15 Dec 2026 | 18:44:59 |
| Onion | 7 | 5 | 2 Onion Green | 15 Dec 2026 | 18:45:05 |
| Cabbage | 4 | 4 | 0 | 15 Dec 2026 | 18:45:12 |
| Brinjal | 4 | 4 | 0 | 15 Dec 2026 | 18:45:19 |
| **Total** | **26** | **22** | **4** | **15 Dec 2026** | |

The response contained `state`, `district`, `market`, `commodity`, `variety`, `grade`, `arrival_date`, `min_price`, `modal_price` and `max_price`. All 22 valid observations were same-day records for Maharashtra, Pune district. They covered `APMC Khed`, `APMC Pune`, `Pune(Khadiki)`, `Pune(Moshi)` and `Pune(Pimpri)`. Private receipts preserve the labels including trailing spaces. Reported varieties were Local, Other and Fursungi. The returned exact records were all Local grade. FAQ remains a separate grade and was absent from this diagnostic. The validator found zero duplicate rows, zero missing required fields in the accepted records, and zero price-order or date validation failures. No conflicting values for the same key were detected within this collection. A single collection verifies same-day availability for this sample. Market-level reporting delays and cross-day revisions remain unmeasured.

The private manifest records the request scope, receipt time, SHA-256, source attribution, exact identities, observation dates and original numeric prices for each accepted row. The diagnostic retained no response bodies, so those hashes cannot be independently rechecked from stored bytes for this run. The synthetic publication test verifies detection of modified retained bytes and correct revision lineage.

## Units, consumption and release gates

The observed policy state is `upstream_documented_resource_pending`. DMI documents rupees per quintal as its wholesale-price entry standard. This resource's returned schema has no field declaring the currency/quantity unit. The checked-in pending policy records the evidence reference and review date. Operator sign-off and the exact resource declaration remain pending. [DMI standard operating procedure, page 6](https://www.agmarknet.gov.in/DailyDataEntry/Docs/SOP_DEO.pdf#page=6)

| Workflow | Verified behavior | Real current state |
|---|---|---|
| Confirmed latest prices | The published-only API and market dashboard expose exact identity, prices, observation and retrieval dates, source, freshness and confirmed units. | 0 approved/staged, 0 published. The endpoint returns the intended HTTP 503 unavailable response. |
| Provisional research | A separately approved private collection can retain verified receipts and original numeric values without a confirmed unit. Its records cannot pass publication or prospective gates. | 0 provisional research observations. Access and retention approval are pending. The farmer dashboard and local assistant report unavailability. |
| Historical archive and replay | Keep dated archive observations and replay available through their existing workflows. | 35,479 archive rows. Future forecasting returns HTTP 503. |
| Local assistant | Uses only published exact-series prices for undated lookups, asks for an exact mandi when Pune district is ambiguous, and labels dated archived observations. Includes published observation date, grade, variety and source. | The confirmed-source path is exercised with synthetic fixtures. Hosted AI remains disabled. |
| Selling simulator | The user inspects and explicitly selects a confirmed INR/quintal modal price for a manual current assumption. The future price and sale date require separate input. Existing scenario arithmetic and sensitivity remain in place. | Manual scenarios and historical replay are usable. Published references are unavailable pending approval. |
| Scheduled collection | A disabled, triggerless Windows Task Scheduler XML definition and a manual runbook are prepared. Diagnostic, receipt verification, incremental imports, corrections, monitoring and failure handling have defined steps. | Task definition inspected locally. Registration and activation require separate review. |
| Prospective evaluation | Existing private ledger retains the seven-observation issuance gate, paired last-price and seven-observation moving-average baselines, 90-calendar-day window and 30 paired exact targets per series/horizon. | 0 approved prospective observations or forecasts, and 0 paired targets. |
| Private operator evidence | Verified snapshot `97c3400e-0677-4cd4-91d8-af0e6b45a223` extends the original evaluation with the December 15 diagnostic, migration, unit gate and readiness. | ACL-protected folder. Snapshot renders offline. |

## Regression verification

| Check | Result |
|---|---|
| Backend, disposable PostgreSQL rehearsal | 257 passed, including synthetic receipt integrity, exact-series revisions, source separation, publication visibility, restricted roles and three provisional unit-state cases. |
| Farmer browser, development and compiled | 33 passed in each build, including keyboard, responsive and axe checks and the new explicit price-reference flow. |
| Offline operator browser | 16 passed across four snapshots. Three original, four Phase D, four previous official monitoring and five December 15 monitoring cases. |
| Contracts, packaging and dependencies | All 23 OpenAPI paths and their operations match the previous contract. The assistant card adds the `official` enum value. TypeScript, production build, Python package consistency and installed frontend dependency checks passed. |
| Database and artifact integrity | Original backup restored and verified. Discardable restore exercised upgrade, downgrade and re-upgrade of 0003. Checks passed for 120 forecast artifact round trips, 20 historical series/horizon API cases, the vision metadata/checkpoint hashes and the 20-vector, 256-dimensional FAISS index. |
| Credential scan | Backend credential present. Repository candidate scan and exact-key comparison against the generated web assets and run logs returned zero findings. |

An initial rehearsal's vision cold start hit the existing 15-second response timeout. Later probes succeeded, including the final cold request in 6.7 seconds. Regression runs also exposed excess default routing arguments, a fixture missing the runtime's source-table read grant, whitespace lost in assistant card data, and a changed market fallback message. The final run passed after preserving the existing route shape, aligning the fixture grant, retaining the raw label, and restoring the existing message while adding the research-approval explanation. The disposable rehearsal exited cleanly. The original development PostgreSQL remains running on loopback.

## Implementation references

- Collection, source gates and baseline preparation live in `scripts/mandi_collect.py`, `scripts/mandi_publish.py`, `scripts/mandi_prospective.py` and the pending source policy.
- The published-only SQL adapter and market tool live in `backend/app/services/official_mandi.py` and `backend/app/agents` with the existing FastAPI endpoint. The farmer controls live in `frontend/src/components/MarketPanel.tsx` and `frontend/src/components/SellingPanel.tsx`.
- The scheduler draft lives in `deploy/mandi-collection-task.ps1`. The protected snapshot generator lives in `scripts/mandi_monitor_snapshot.py`. The recovery verifier applies a private ACL to each new backup before writing the database dump.

## Remaining decisions

1. Obtain resource-specific unit evidence, review the terms for recurring access and storage, and approve exact series and retention before retaining raw responses or publishing.
2. Start approved prospective accumulation only after source approval. Evaluate paired outcomes before considering any farmer-facing forecast.
3. Execute the separate Phase B, Phase D, local assistant and multilingual work packages. [AI work queue](REMAINING_AI_WORK_QUEUE.md)
4. Keep the build available for trusted local research and demonstration. Controlled staging and public deployment still need a release decision, deployment environment and credentials, and validation for farmer accessibility, physical devices and field use.

[Operator runbook](MANDI_COLLECTION_RUNBOOK.md) · [Publication permissions](ENHANCEMENT_C_PUBLICATION_PERMISSIONS.md)
