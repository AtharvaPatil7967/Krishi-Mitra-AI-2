# Phase C Part 3 execution report

**25 November 2026. Publication infrastructure exercised locally. Real source approval and publication remain pending.**

## Approval and evidence

The exact OGD resource and catalog were verified in Part 2. DMI's upstream wholesale standard is INR per quintal. The resource payload provides no unit label. Pending operator decisions cover resource-specific price semantics, dataset-specific reuse terms and attribution, ongoing API access and request allowances, raw retention, and selection of the exact source-local series. No new credentialed collection was necessary while those decisions remain open. The 32 candidate identities across eight Pune market labels remain pending, with raw labels and receipt digests preserved. Local and FAQ remain distinct and no historical crosswalk was created. [Approval checklist](ENHANCEMENT_C_OPERATOR_APPROVAL_CHECKLIST.md) · [Exact series inventory](ENHANCEMENT_C_PART3_SERIES_INVENTORY.md)

## Implementation and verified boundaries

| Area | Result |
| --- | --- |
| PostgreSQL | Additive migration 0003 adds reviewed source policy, exact series, complete collection, receipt, append-only revision and publication storage. It reuses the source registry. |
| Connectivity | The configured development listener at 127.0.0.1:55432 refused TCP. The bounded database connection timed out and there was no listener before the rehearsal. The development database and data directory were untouched. |
| Database roles | Separate migration, reviewer, collector, publisher, runtime and backup roles. Runtime reads only the published official view alongside existing approved archive access. |
| Receipt and private ledger | PostgreSQL and SQLite reuse retained-byte hash verification, approved identity and exact observation validation. No original diagnostic response body was recreated. |
| Revision and publication | Separate explicitly authorized publication, append-only corrections, idempotent import and published batch replay, rejection of invalid batches and removal of revoked approvals from the published view. |
| Real data | **0 new approved observations and 0 published observations.** Only synthetic rows were written in the separate integration-test database. |
| Latest-price API and frontend | The API returns published data with exact identity, Decimal prices, unit, observation and receipt dates, age, provenance and publication ID. The farmer view renders this contract only after a successful response. The genuine pending configuration returns typed HTTP 503 and shows the unavailable state. |
| Historical and security boundaries | The trusted restore preserves 35,479 historical observations and the ordered archive record hash. Diagnostic data remains private. The 22 original API paths preserve their contracts. |
| Manual workflow | Documented diagnostic, approved capture, receipt staging, explicit publication, verification, revocation and private monitoring. |
| Forecast and selling | Historical replay and explicit manual selling inputs remain in effect. No forecast was issued, model retrained, missing days interpolated or official selling/assistant integration enabled. The prospective thresholds remain seven distinct reports, 90 calendar days and 30 paired targets per evaluated series/horizon. |

[PostgreSQL design](ENHANCEMENT_C_POSTGRESQL_PUBLICATION.md) · [Permissions](ENHANCEMENT_C_PUBLICATION_PERMISSIONS.md) · [Database diagnostic](ENHANCEMENT_C_DATABASE_CONNECTIVITY.md) · [Operator guide](ENHANCEMENT_C_OPERATOR_COLLECTION_GUIDE.md) · [Verification](ENHANCEMENT_C_PUBLICATION_TEST_REPORT.md)

## Verification

The final run passed 254 backend tests, 32 development and 32 compiled browser tests, and 11 private evaluation tests across the three existing snapshots. It verified the additive migration cycle, restricted roles, isolated backup and populated synthetic restore, actual published-only API reads, the genuine unavailable state and synthetic farmer rendering. All 35,479 archived observations remained intact. [Detailed results](ENHANCEMENT_C_PUBLICATION_TEST_REPORT.md)

## Readiness

Trusted local research/demo remains conditionally ready. Controlled staging and public deployment remain blocked. Real publication requires an authoritative resource-specific unit record, reviewed access and retention terms and explicit operator approval of the chosen exact series. Only then may a newly authorized sample with retained raw bytes proceed through the staging and publication gates. No recurring collector or hosted provider was enabled.
