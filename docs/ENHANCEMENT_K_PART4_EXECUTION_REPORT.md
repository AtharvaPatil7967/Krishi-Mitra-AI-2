# Phase K Part 4 · Security, privacy and operational reliability

17 December 2026 · Windows local engineering assessment

**Local synthetic scope verified. Controlled staging and public release remain blocked.** The original database stayed at 0004. The encrypted restore was exercised on a disposable 0008 database. No outside service, real participant, deployment, new dependency or model release was used.

[Security findings, API and AI evaluation](API_SECURITY_EVALUATION_REPORT.md) · [Release matrix and independent handoff](PRODUCTION_SECURITY_RELEASE_GATES.md) · [Verification commands](K4_VERIFICATION.md) · [Private operator dashboard](../.local/evaluations/889065c7-dc9a-4ea4-979a-5112f2bb773d/dashboard.html) · [Private verification record](../.local/evaluations/phase-k4/verification.json)

## Starting state and integrity

Git showed untracked project directories and files without a usable commit identity. No cleanup, staging or commit occurred. K3 recorded 695 passing executions, a 298-file package, 90 OpenAPI paths, 295 messages per catalogue and a 3.326-second local database restore. This run used package e7b941e08c494c8f8cbc40ff04b97d38 with 299 release files. All previously published path definitions and component entries compared equal against the preserved K3 package. GET and POST account controls share one additive path, bringing the count to 91. [OpenAPI](openapi.json)

The read-only original identity and inventory checks matched 0004, zero farm accounts, zero published official prices and all 35,479 observations. The ordered record-hash comparison remained 6ef06048a74737cec0942db073f1e28f. The approved 20 × 256 FAISS mapping, 125 forecast checksums, frozen G1 research artifacts and research-only vision weights matched. The build contains no joblib candidates. No future forecast, new agricultural source, hosted model, live climate service, speech or automated disease progression was enabled.

## Changes and limits

1. [Authentication](FARM_AUTHENTICATION_AND_AUTHORIZATION.md) retains scrypt strength and eight-hour sessions. Isolated 0008 adds last activity, password-change and deletion-request timestamps, checked session issuance and owner-only account functions. The empty rollback and re-upgrade succeeded. Populated security, finance, environmental and damage rollback attempts were refused. Session expiry, password replacement and revocation across two sign-ins passed. Verified recovery delivery, recovery-token lifecycle and administrative MFA are unavailable. No recovery or public admin endpoints were introduced.
2. [Application controls](API_SECURITY_EVALUATION_REPORT.md) include per-account and direct-peer abuse budgets, response headers, fixed audit event fields and startup restrictions. The report records seven findings with evidence, severity, retests and residual risks. Cross-account farm, finance, photo, report and export checks passed. Parameterized queries, row policies and transaction-bound ownership remain essential. Private reports require a fresh reviewed digest. The offline proxy template is untested in NGINX.
3. [Privacy](FARMER_DATA_PRIVACY_AND_RIGHTS.md) covers classification, correction, consent, retention and an English notice draft. My Farm offers security status, password change, sign-out everywhere, a bounded private JSON copy and a review-only deletion request. The copy excludes photos and credentials. No deletion, support workflow, approved retention schedule or automatic backup erasure was claimed. The three locale catalogues matched at 306 keys each. The study recorder remains synthetic-only with zero genuine participants. Legal, agricultural, language and physical-device reviews remain pending.
4. [AI controls](API_SECURITY_EVALUATION_REPORT.md) denied all 12 added prohibited requests before dispatch. Each arm in a separate eight-task comparison delivered four structured completions and four appropriate abstentions. Eleven environmental specialist contracts, private context, numerical agreement, cancellation, provider blocks and research release controls were exercised. Genuine LLM security remains unevaluated.
5. [Encrypted recovery](BACKUP_AND_RECOVERY_REPORT.md) verified 303 authenticated payloads and compared 18 restored tables including private photos, damage evidence, financial records and links. A restored farmer could sign in, read the farm and see the pending request. Three negative archive checks rejected wrong-key, tag mutation and truncation. The 47,880,299-byte local archive took 2.460 s to encrypt and write after a 1.456 s dump. Authenticated read and file verification took 1.781 s, database restore 4.546 s and database checks 1.327 s. Each is a single measurement. Recovery relies on the local Windows user and pre-existing cluster roles. Off-host restoration, independent escrow and the proposed 24-hour RPO and 8-hour RTO are unverified.
6. [Operations](OPERATIONS_AND_MONITORING_RUNBOOK.md) cover startup, liveness, readiness, secret rotation, private logs and incident review. Twelve additional simulated configuration, storage and artifact faults were rejected. A restart invalidated temporary assistant state. Missing evidence, interrupted rendering, missing FAISS, timeouts and busy slots were tested. Power loss, disk exhaustion, tamper-resistant logs and production alerts were not tested. The [dependency inventory](DEPENDENCY_REMEDIATION.md) matched 77 Windows candidate wheel versions, 51 installed frontend entries and 11 direct frontend declarations. The historical Soup Sieve pin differs intentionally. No current online advisory lookup was authorized.
7. [Independent security assessment](PRODUCTION_SECURITY_RELEASE_GATES.md) remains a separate decision. Keep staging, production, original migrations, real data, external providers, independent assessments and off-host storage closed. K5 can be considered for separately authorized work. It has not started.

## Executed tests

| Suite | K3 | K4 |
|---|---:|---:|
| Backend | 368 | 384 |
| Development Edge | 53 | 54 |
| Compiled Edge | 53 | 54 |
| Protected operator views | 191 | 211 |
| Study privacy and analysis | 30 | 30 |
| Additional service-failure checks | — | 7 |
| **Total executions** | **695** | **740** |

The prior five categories total 733 on this build. The 211 operator checks comprise three base tests, 188 across 17 retained snapshots and 20 on the new one. The new dashboard uses only aggregate measurements and inherits historical sections. It rendered offline under a restrictive content policy. The 360-pixel account test included reduced motion, accessibility scanning, confirmation and field clearing. TypeScript and Vite passed. No additional count was assigned to repeated unit subsets, artifact checks, rehearsal assertions, benchmarks or readiness probes.

The four integrated suite exits were zero. Five 20-second backend diagnostics printed thread stacks during slow tests. All finished. One browser web-server connection reset appeared in the log. Neither interrupted a suite. Four concurrent planner workers issued eight calls, five succeeded and three received HTTP 429. Retry returned an optimal result. Six concurrent manager reviews and six parallel financial summaries completed. Retry checks preserved the ledger. The Python socket guard and non-loopback browser proxy were exercised. Tests used pinned weather and offline responses. This does not establish host-wide network isolation.

## Measured performance

Milliseconds, nearest-rank P95 for the listed small sets. A single observation gives no tail estimate. The full web bundle increased from 583,903 to 591,061 bytes.

| Workload | n | Median | P95 | Maximum |
|---|---:|---:|---:|---:|
| Login HTTP, farm benchmark | 5 | 3,580.34 | 3,682.46 | 3,682.46 |
| Password verification only | 3 | 3,400.46 | 3,564.81 | 3,564.81 |
| Session and account status | 5 | 9.13 | 10.99 | 10.99 |
| Protected photo retrieval | 5 | 11.94 | 12.33 | 12.33 |
| Evidence report | 5 | 20.74 | 21.24 | 21.24 |
| Reauthenticated data export | 3 | 3,870.79 | 4,027.55 | 4,027.55 |
| Deletion review | 1 | 3,933.28 | — | 3,933.28 |
| Local rate rejection, function only | 20 | 0.0083 | 0.0128 | 0.0242 |
| Concurrent overview, four workers | 8 | 17.31 | 225.39 | 225.39 |

Startup to readiness spanned 11.10–15.11 seconds in four starts. Peak working set was 527,527,936 bytes for the API and 25,079,808 bytes for the PostgreSQL postmaster alone. Password checks dominate reauthenticated actions. No work factor was lowered. Measurements are workstation observations, without production capacity guarantees.


## Browser performance and retained risks

Five fresh simulated mobile contexts per run, Edge 159, 390 × 844, 4× CPU slowdown, 150 ms network delay and synthetic API responses. Each timing cell is median / maximum in milliseconds. Nearest-rank P95 equals the maximum at n = 5. Readiness measures the Home connection indicator and the Market selectors. These figures do not measure phone hardware or agricultural service accuracy.

| Build | Home | Market | Median initial layout shift |
|---|---:|---:|---:|
| [K3 same-origin package](../.local/evaluations/phase-k4/prior-build.json) | 3,922 / 4,021 | 1,063 / 1,147 | 0 |
| [K4 same-origin package](../.local/evaluations/phase-k4/package-build.json) | 4,051 / 5,175 | 1,508 / 1,998 | 0 |
| [K4 standalone, quiet](../.local/evaluations/phase-k4/quiet.json) | 3,891 / 4,340 | 1,084 / 1,120 | 0.03975 |
| [K4 standalone, parallel tests](../.local/evaluations/phase-k4/mobile.json) | 5,386 / 5,495 | 1,406 / 2,127 | 0.03975 |

The 3,630 ms Home and 1,022 ms Market objectives remain unmet. K4 measured slower on this matched package sample, especially Market. Both packages initially loaded 263,526 asset bytes. This small run cannot establish the cause. Profile the standalone layout shift and repeat on representative devices before release.

## Audit scope

The verifier matched 158 security event lines to the fixed event, UUID and status or result format. The three 429 events correspond to the bounded planner workload. Selected synthetic secrets and metadata were absent from the integrated log. Windows ACL checks covered the evaluation and key directories, rehearsal directory, encrypted file, wrapped key and private dashboard. The wrapped key path was ignored by Git. Runtime credentials were not printed or rotated. The configured-value check found zero matching credentials across 1,605 scanned files. It covers Git-visible workspace files, the compiled frontend, both release trees, selected private evaluation outputs and local test logs. It excludes arbitrary machine files and cannot detect every unknown secret, encoded derivative or screenshot. No production security certification, legal determination or genuine user study is implied.
