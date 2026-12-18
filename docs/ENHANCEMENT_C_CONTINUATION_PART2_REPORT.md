# Phase C Part 2 execution report

**25 November 2026. Integration preparation verified. Source approval, production ingestion and publication are pending.**

## Official API and access

Authenticated requests succeeded for the exact OGD resource. The new connector uses the standard Python HTTPS transport. One matched query returned HTTP 200 in 0.54 seconds and the HTTPX comparison timed out in 8.42 seconds. A five-crop sweep and a subsequent normal-command tomato smoke both succeeded. The connector sends the documented state keyword filter, checks strict resource identity and count metadata, protects the query credential, and preserves a hash and timestamps per response. [Connector](ENHANCEMENT_C_CONNECTOR_IMPLEMENTATION.md)

DMI documents INR per quintal for AGMARKNET wholesale prices. The resource payload supplies no unit. The catalog and authenticated envelope match, and the catalog is under NDSAP with a GODL–India license notice. Resource-specific units, ongoing automated access allowance, accepted retention conditions and exact identities still need approval. Provider quotas were not inferred from the local pacing rule. [Source review](ENHANCEMENT_C_SOURCE_APPROVAL.md)

## Pune district diagnostics

The five requests ran between 01:00:56 and 01:01:22 IST on 25 November. All verified records were dated 24 November, one India calendar day old at capture. Each requested page was below its cap and matched the provider's per-query total. No Maharashtra-wide re-collection was performed in Part 2. The preceding statewide sample is documented separately. [Previous continuation](ENHANCEMENT_C_API_CONTINUATION_REPORT.md)

| Crop | Returned | Exact diagnostic rows | Quarantined | Response SHA-256 |
| --- | ---: | ---: | ---: | --- |
| Tomato | 6 | 6 | 0 | `955a49eca042302aca2e93a138e1548f6e4e99c254d4ce9220745971139afb81` |
| Potato | 6 | 5 | 1 | `775a3d1c48031e4161ed8c0a104557724e0d824461617aa38f1cd8e67c57ffa0` |
| Onion | 9 | 7 | 2 | `3614c06b5dfb96b3a84b2a26b7ecf68399e05c23a436ffefbaaff384b14e3953` |
| Cabbage | 7 | 7 | 0 | `10175a177650d424e2a7b8904c072261e12d5299d59cd2023284c08ceb517008` |
| Brinjal | 7 | 7 | 0 | `58e7a7661ff6c8fd0fe4374a168efc8a6aa43032633b9a8f4e6ae9a5e380ffba` |
| **Total** | **35** | **32** | **3** | |

The single Sweet Potato row and two Onion Green rows were excluded. No duplicates were found. The 32 candidate identities span eight source-local Pune market labels. One newly observed label in the reviewed sample is `Junnar(Otur)`. The registry retains source spelling and raw trailing spaces. Candidate rows carry no archive mapping, and Local and FAQ remain distinct. [Registry](ENHANCEMENT_C_OFFICIAL_SERIES_REGISTRY.md)

The protected diagnostic and private operator snapshot retain the capture metadata and series inventory. Raw diagnostic bodies were not retained under the pending policy. Synthetic approved-path tests independently verified hashing retained bytes, idempotent repeat imports, append-only revisions, corrupted-byte detection and rollback. The real ledger received zero new approved observations and zero revisions.

## Integration and product boundaries

| Area | Result |
| --- | --- |
| Collection | Manual Pune collector, bounded retries, exact labels, private monitoring, and fixture-tested approved retention and re-import. No scheduled task. |
| Database | Additive official receipt, series, revision and publication design. The active archive uses its existing schema. Development PostgreSQL failed a read-only connection check. The disposable restore verified the historical inventory of 35,479 rows. |
| Freshness | Monitoring separates retrieval time, observed date, India calendar age, cadence, and per-crop availability. A snapshot cannot establish a market's trading calendar or row publication time. |
| FastAPI and farmer UI | Added a separate latest reported endpoint with typed 503 and a visible pending section. The historical archive and replay preserve their existing contracts and lookups. |
| Selling and assistant | Selling still requires explicit manual assumptions and retains Decimal arithmetic. The local assistant continues to label archived evidence and reports unavailable current prices. Neither surface uses diagnostic data. |
| Prospective evaluation | No forecast issued or model retrained. No observations inferred between the historical archive and official capture. The protocol requires seven distinct reporting days for the paired baselines, then its 90-day and 30 paired target thresholds. |

[Collection](ENHANCEMENT_C_COLLECTION_POLICY.md) · [Database](ENHANCEMENT_C_INCREMENTAL_INGESTION.md) · [API](ENHANCEMENT_C_FRESH_PRICE_API.md) · [Dashboard](ENHANCEMENT_C_DASHBOARD_INTEGRATION.md) · [Verification](ENHANCEMENT_C_CONTINUATION_TEST_REPORT.md)

## Verification

The final isolated rehearsal passed 253 backend tests, 31 development and 31 compiled farmer browser tests, and 3 historical private report tests. Separate checks passed 4 derived private report tests and 4 new mandi monitoring report tests. OpenAPI, dependency checks, production builds, forecast artifacts, vision checkpoints, FAISS, archive preservation and credential scans passed. The corrected contract and operator-table assertions are documented in the verification report.

## Readiness and remaining dependencies

Trusted local research/demo remains conditionally ready. Controlled staging and public deployment remain blocked. Before promoting real observations, obtain evidence for the exact resource's units and ongoing authorized access, including approved receipt retention, then approve the specific raw series and freeze the policy. PostgreSQL publication still requires the reviewed migration, grants and published-only read path. Prospective evaluation remains a separate phase gate under the existing protocol.
