# Operating the local candidate

1. Verify the inventory and backup hashes and identify the isolated database. Confirm sufficient storage for a dump, a second database and test outputs. Use [the documented bootstrap](COMPLETE_SYSTEM_ARCHITECTURE.md).
2. Watch preflight before Uvicorn binds. A failed startup category warrants checking the release digest, local environment, worker count, role, migration, index, approved text and model checks. Stop on any mismatch. Keep the last trusted package available.
3. Probe GET /health for process availability and GET /api/v1/health/database for database status. Verify an approved retrieval and research-only model identity after restart. Disabled providers are the expected state. A 401 after logout is normal. Review sustained 429, 5xx and rising latency by correlation ID. API logs contain status, elapsed milliseconds and request IDs. Process counters reset on restart.
4. For unavailable storage, suspend writes, preserve the last good dump and compare its checksum before restoring to a new volume. For interrupted mutations compare request IDs and current revisions before retry. For inconsistent finance or evidence records freeze writes and retain audit history. Never replay a sale using a fresh identifier without reconciliation.
5. Check process peak working set, database connection pressure, backup age, free space and latency distributions locally. Proposed investigation thresholds are three consecutive readiness failures, repeated timeouts or a missed daily backup. External alerting and automated failover require a separate design.

Negative startup checks cover an unreachable database, wrong worker count, disallowed providers and role target, missing pointer, changed static file, unlisted asset, incompatible revision and bad FAISS checksum. Rehearsal temporarily invalidates disposable artifacts only. Disk exhaustion and host power failure require isolated fault facilities.



## K4 operating boundaries, logging and secrets

| Mode | Allowed behavior |
|---|---|
| Existing development | Local only. Leave 0004 unchanged. New account operations are unavailable without 0008 |
| Disposable evaluation | Single worker, loopback, 0008, restricted runtime, exact Origin and host, local replay only. Rehearse with [these commands](K4_VERIFICATION.md) |
| Controlled staging | Blocked. Requires approval, hardened service account, signed assets, reviewed secret injection, private storage, proxy validation, egress controls and independent recovery |
| Production | Explicitly rejected by this startup path. No live provider, external admin, public metrics, TLS termination or automatic migration |

Use the existing environment example as a field list. Never populate it with real secrets. [The serving gate](../deploy/serve.py) checks inventory paths, model versions, database host, name, role and permissions, schema revision, index, retrieval, disabled providers, worker count, trusted host, allowed origin, debug intent and public file inventory before binding. Photos live in PostgreSQL. Backup directory checks are separate. Liveness remains available when optional providers are deliberately disabled. A health response alone cannot establish current model or database readiness.

The application emits timestamped diagnostic request IDs, HTTP status and duration. The security.audit logger uses fixed event names, the server-generated ID and a result or HTTP status. Join both streams by ID. Registration acceptance is intentionally generic. A 404 can protect ownership and must not be interpreted as proof of a missing record. Preflight reports exception categories. Provider-block events use offline guard categories. Backup and recovery outcomes are private drill records. No query bodies, full URLs, credentials or attachments belong in operational alerts. Treat test stack traces as restricted. There is no immutable log store or external alerting.

Proposed operating configuration separates security and general logs by logger, rotates daily or at 10 MiB, restricts read access to named operators and retains according to the [draft policy](FARMER_DATA_PRIVACY_AND_RIGHTS.md). A reviewer should investigate repeated 401/403 or 429 spikes, sustained 5xx, missing backups, pending deletion reviews, elevated password latency or loss of disk capacity. On integrity failure stop startup, preserve the last known good inventory, isolate affected assets and verify replacements offline. On privacy incidents restrict access, preserve minimal evidence, identify affected owners and involve qualified responders. Do not publish logs.

Keep distinct database, migration, backup and provider credentials in an approved private store. Use no fixed session signing key for the opaque server-side sessions. Do not provision recovery or administrator defaults. For a separately approved rotation, inventory consumers, create a replacement under least privilege, test in isolation, switch atomically, revoke and check the previous credential, invalidate affected sessions, rescan outputs and retain a dated audit outcome. For backup keys encrypt new archives under fresh keys and verify recoverability before retiring old material. Do not destroy the only key for retained data. No operator or provider secret was rotated.


## Phase K5 local monitoring

[Aggregate collector](../scripts/k5_metrics.py) reads only the packaged service portion of the local repeat log and benchmark JSON. It computes HTTP timing, status counts, negative-test denials, failed sign-ins, planner saturation, runtime sessions, CPU, memory, local startup and authenticated archive identity. It emits no request IDs, paths, free-text questions, photographs, account identifiers or tokens. Use the displayed rates for this rehearsal window only. Include deliberate denial tests when interpreting non-2xx counts.

Inspect the private listener sample and API working set separately. Worker saturation includes solver 429 responses. The database sample counts km_runtime sessions, including idle pooled connections, at approximately 250 ms intervals. Monitor available disk, backup age and last successful decryption, host and container CPU, resident memory, restart counters, PostgreSQL connection limits, API and proxy readiness, authentication failures, status-code ratios and release verification events before each change. No container samples are available until a stack is running. A disabled optional provider is expected. Missing required artifacts or a failed private read must prevent admission.

On preflight failure keep traffic closed. On repeated 5xx, missed backups or owner inconsistencies freeze writes and investigate. On overload reduce concurrency, maintain rate protection and check retry receipts. Route investigations by request ID without attaching raw records. Test notification, incident response, log access and rotation separately. No external monitoring or scheduled alert was activated. [Approval and recovery](STAGING_DEPLOYMENT_RUNBOOK.md).
