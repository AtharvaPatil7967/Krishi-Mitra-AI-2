# Phase K Part 5 · Controlled staging and operations

17 December 2026 · Local Windows evaluation with synthetic users

**Local deployment preparation and native HTTPS rehearsal passed. Container execution is unverified. Remote staging and production remain blocked.** There is no public URL. Phase K Part 6 has not started.

[Verification commands](K5_VERIFICATION.md) · [Deployment configuration](../deploy/compose.local.yaml) · [Readiness matrix](STAGING_READINESS_MATRIX.md) · [Protected dashboard](../.local/evaluations/4dc03e46-9624-41d2-818d-a3aeb3f5204d/dashboard.html) · [Private verification](../.local/evaluations/phase-k5/verification.json)

## 1. Starting point and candidate

K4 recorded 740 test executions, 91 API paths, a 299-file package, original PostgreSQL revision 0004 and disposable revision 0008. The project root contains untracked work with no usable Git commit identity. Nothing was committed, pushed or removed from Git. Local release identification therefore uses the release manifest and a separate source inventory. Treat them as consistency evidence until a reviewer signs the release.

The repeated package is `145b4a5a3e5d4c2591ba7d9553745a7a`. Both K5 builds produced the same release.json SHA-256, `d2823dd678927a232b3f49a39502544bd306ab61b3f13188e54390488a8849c9`. The release comprises 299 files. Its backend application and farmer web files match K4. The packaged entry point changed to support the exact local HTTPS origin. There is no farmer dashboard redesign. The protected operator dashboard gains a Deployment readiness section.

The preserved K4 OpenAPI paths and component entries compared equal with the current API. All **91 paths** remain and the checked-in [OpenAPI document](openapi.json) matches runtime generation. The staging gateway deliberately restricts access to registration, evaluation and documentation. An unchanged backend contract does not imply public gateway access.

## 2. Docker and Compose

[Host probe](../deploy/preflight.ps1) · [Compose validation](../deploy/check_compose.ps1) · [Build and storage instructions](CONTAINER_DEPLOYMENT_ARCHITECTURE.md)

The workstation runs Windows 11 Home Single Language 10.0.26300 with an i5-12500H, 16 logical processors and 16,077 MiB RAM. The sample showed 4,930 MiB free RAM and 124.7 GiB free on D. The protected PostgreSQL listener was 127.0.0.1 port 55432. The selected rehearsal ports were available. WSL 2.6.1.0 with kernel 6.6.87.2-1 was present. A firmware virtualization flag reported false, but direct queries to Docker Desktop's Linux engine succeeded.

The CLI was installed outside PATH. Client and server reported 29.10.2, Compose 5.8.1 and the Linux x86_64 engine reported 16 processors and 8,166,506,496 bytes of memory. A preliminary listing showed only a hello-world image. Subsequent engine inventory reported zero images. Neither provided any required base. The Compose CLI normalized three services using deliberately invalid non-secret inputs. The resulting JSON was tested for restricted bindings, volume separation, non-escalation and provider controls.

- [Backend](../deploy/backend.Dockerfile) uses a separate offline Linux CPU dependency stage, an unprivileged runtime, a read-only release package and one worker. [Startup](../deploy/container_entry.py) checks the manifest pin and calls the restricted [target check](../deploy/staging_target.py). There is no startup migration.
- [Frontend](../deploy/frontend.Dockerfile) uses a locked offline Node build and copies only compiled assets into the gateway. The [context allowlist](../.dockerignore) excludes private artifacts and local environment files.
- [Compose](../deploy/compose.local.yaml) uses a pre-restored disposable external volume, file secrets, service resource limits and an internal network with a shared network namespace. PostgreSQL and FastAPI bind loopback inside it. Only gateway ports 18080 and 18443 are mapped to host loopback. Shared namespace isolation and host reachability still require runtime validation.

The [build preflight](../deploy/container_gate.py) refused unapproved input. There was no authorized set of image digests, Linux CPU wheelhouse or sanitized npm cache. No image pull, dependency download, Docker build, container startup, restart, volume recreation or container benchmark occurred. No standalone NGINX binary was available. Container build time, image size, resources, health, inter-service connectivity, disk use, performance and shutdown behavior are **unknown**.

## 3. Gateway, HTTPS and security

[NGINX configuration](../deploy/nginx.conf) · [Native TLS adapter](../deploy/local_tls.mjs) · [Browser smoke](../deploy/browser.mjs)

The configuration separates React fallback, immutable compressed assets, API and health. It sets body limits, timeouts, security headers and no-store policy for private responses. It clears untrusted forwarding information and supplies the fixed protocol and upstream host. Buffering is off for streaming and client aborts propagate. Existing backend account and peer limits remain. Real NGINX syntax, routing, backpressure, cancellation, timeout, rate fairness and reload are still untested.

A temporary Node adapter on loopback terminated TLS with an ephemeral locally generated certificate. HTTPX trusted the test certificate and the temporary Edge process used the public-key pin. System trust and DNS were unchanged. A fixed 308 redirect, 421 for wrong Host, 403 for wrong Origin and 502 before API startup were observed. The browser rendered historical Tomato prices for Pune over HTTPS without observed mixed content. Secure cookies, two-owner isolation, password change and revocation worked. The backend rejects arbitrary proxy interpretation and requires the configured origin. Synthetic registration was available exclusively for the test setup, while the proposed gateway denies it.

Agent workflows returned partial results and streamed progress. Explicit cancellation reached a cancelled terminal state. Six concurrent manager requests completed with three workers. The process restart invalidated transient conversation state. Browser and backend tests covered aborts, input retention and retries. No NGINX-specific behavior can be inferred from this substitute. Native loopback controls, browser proxy settings and disabled providers limit application traffic. No whole-host packet capture, firewall audit or external security test was performed.

## 4. Database, private storage and release gates

[Rehearsal](../deploy/rehearse.py) · [Private recovery](BACKUP_AND_RECOVERY_REPORT.md) · [Failure matrix](STAGING_READINESS_MATRIX.md)

The original cluster identity matched the baseline in a read-only transaction. It remained at **0004**, with zero farm accounts, zero published official prices and **35,479 historical observations**. The ordered record-hash MD5 remained `6ef06048a74737cec0942db073f1e28f`. This fingerprint detects changes relative to the preserved baseline. Archive authentication uses separate cryptographic checks.

A separate synthetic restore on port 55439 exercised upgrades through 0008, empty rollback and re-upgrade, runtime permission denial and refusal to downgrade populated financial, environmental, evidence and account-security records. Identity checks reject the protected cluster. The restricted role cannot perform arbitrary owner reads or schema administration. Migration and backup authority remain separate from the serving identity.

The existing 25-step lifecycle and additional probes covered farms, plots, crops, budgets, expenses, harvest, inventory, sales, payments, archive queries, selling, shared transport, irrigation, observations, synthetic private photographs, damage reports, the Farm Action Center and account controls. Tests exercised sign-in, session expiry, logout, privacy status, export, password replacement, revocation and a pending deletion request. Planning and review remained non-mutating. Private bytes remain in PostgreSQL. Downloads are temporary responses. The restored service could authenticate and read the owner's records and pending review.

The approved FAISS index matched its checksum and ordered 20 × 256 mapping. All 125 forecast checksums, frozen G1 research outputs and the research-only vision checkpoint matched. No research joblib candidates entered the serving package. Official publication, future forecasts, live weather, external speech or translation, hosted AI, new knowledge, automated disease progression and autonomous financial or farming actions remain closed. No real participant study occurred.

## 5. Delivery, supply chain and infrastructure

[Manual workflow](../deploy/ci.ps1) · [Release guard](../deploy/release_guard.py) · [Dependency inventory](DEPENDENCY_REMEDIATION.md) · [Cloud, DNS, HTTPS and rollback runbook](STAGING_DEPLOYMENT_RUNBOOK.md)

The local job prepares a versioned candidate from source checks, dependency consistency, Compose validation, synthetic tests, TypeScript, Vite, disposable integration, browser suites and release hashes. The component commands ran individually. The wrapper was not separately certified as a clean hosted pipeline. The workstation evidence verifier makes a separate read-only original check. The CI workflow does not need original database access. The optional container gate blocks promotion. No trigger, registry push, hosted job, deployment or approval was created.

Python 3.13.18, PostgreSQL 16.16, Node 22.19.0, npm 10.9.3, PowerShell 7.7.0 and Git OpenSSL 3.2.4 were available. The local inventory covered 78 Python distributions, all 77 candidate wheel versions with hash pins, 11 direct frontend dependencies and 112 lock entries with 51 installed entries checked. pip check and offline npm listing succeeded. The older Soup Sieve development pin and six bundled optional frontend entries without individual integrity fields require review. Linux package and image SBOMs, live advisories, independent license review and signed provenance remain outstanding.

The proposed restricted Linux server starts at four vCPU, 8 GiB RAM and 50–80 GB encrypted storage pending measurements. Require a separate management path, controlled ingress, private database and storage, reviewed domain ownership, restricted staging hostname, verified DNS and certificate chain, renewal and rollback rehearsal. No cloud resource, remote database, external identity, public certificate, domain or off-host store was created.

## 6. Operations, recovery and rollback

[Monitoring](OPERATIONS_AND_MONITORING_RUNBOOK.md) · [Measurements and failure analysis](STAGING_LOAD_TEST_REPORT.md) · [Private, aggregated metrics](../.local/evaluations/phase-k5/metrics.json)

The local collector separates status counts, request timings, failed logins, security events, throttles, CPU, working set and database sessions. Health checks and preflight verified database access, schema, local models, index, private records and provider mode. Optional providers stayed disabled. There is no external alerting or immutable log store.

The 4,501,561-byte database dump and application files yielded 303 authenticated payloads in a 47,880,853-byte AES-256-GCM archive. All 18 compared tables matched, including security, privacy, farm finance, photo and damage evidence. A wrong key, changed authentication tag and truncated input were rejected. Dump, encryption, decryption and verification, database restore and comparison took 1.269, 1.414, 1.625, 2.275 and 0.849 seconds respectively in one run. The wrapped key remains in a separate Windows DPAPI location under the existing protected recovery directory. Only same-host recovery into a separate disposable database was demonstrated. Neither a 24-hour RPO nor a two-hour RTO has been established.

Twelve fault probes rejected unsafe settings, simulated database failure, missing assets or checksum changes. Incompatible release metadata and unsafe deployment inputs were refused. The pinned K4 application actually restarted on the populated 0008 database, signed in and retrieved the farm and pending review using its isolated loopback HTTP settings. K5 then returned to HTTPS and rechecked those records. No data downgrade occurred. Never roll back a populated ledger merely to match a binary. Use a forward fix or separately validated restore when compatibility fails. Device loss, network interruption at a real gateway and independent off-host recovery remain open.

## 7. Measured performance

The native HTTPS run logged 558 responses including deliberate denials. There were 30 non-2xx results, including four planner throttles, one reserved endpoint returning 501 and two 503 responses attributable to the disabled latest market view and live forecast. The proxy's pre-start 502 was separate. Twelve mixed operations with three workers had zero failures, 34.64 ms median and 110.61 ms P95 and maximum. Eight parallel historical market queries succeeded. Four of eight heavy planner requests returned 429 and a retry succeeded. Median sign-in was 3,385.18 ms. Password hashing remained unchanged.

The API peaked at 529,084,416 bytes working set. One farm workload consumed 91.69% of one logical core on average. Seven pooled runtime connections were observed at peak. Six starts took 8.23–10.04 seconds. A preliminary CPU reading from a launcher was discarded. The revised measurement identifies the actual listener. These small mixed samples cannot establish scaling capacity. See the [per-operation table](STAGING_LOAD_TEST_REPORT.md) for sample sizes and percentiles.

[Matched mobile lab](FRONTEND_PERFORMANCE_REPORT.md) used five fresh Edge contexts per encoding with no competing regression suites. Plain / gzip median Home was 4,434 / 2,449 ms and Market was 1,266 / 1,335 ms. Gzip met the 3,630 ms Home goal. Market missed its 1,022 ms goal by 313 ms under gzip. Median initial layout shift stayed zero. The 591,061-byte bundle was unchanged. Compression reduced the initial JS transfer from 229,225 to 71,486 bytes over local TLS. These are separate native measurements. Real NGINX and phone performance remain open.

## 8. Regression and security evidence

| Suite | Successful executions |
|---|---:|
| Backend | 384 |
| Development Edge | 54 |
| Compiled Edge | 54 |
| Protected operator | 232 |
| Synthetic study and privacy tools | 30 |
| Operations and security failures | 7 |
| Deployment infrastructure | 29 |
| **Total** | **790** |

The K4 baseline of 740 is included. The additions are 29 infrastructure cases and 21 checks on the new protected snapshot. Repeated attempts, manual probes, builds and individual lifecycle steps are excluded from the total. The original 18 protected snapshots were rechecked along with the base and new snapshot. TypeScript, the Vite production build, accessibility and browser localization checks passed. Three catalogues matched at 306 entries each. The offline operator test checked the deployment section and observed no HTTP requests.

The first backend run had 383 passes and one setup error after a 401 during the photo and cultivation fixture. A long jump in workstation time was consistent with session expiry. The precise cause was not established. Development Edge initially passed 53 of 54. The registration response took 5,074 ms against a five-second assertion. The browser test now waits up to 12 seconds on registration and sign-in and generates a fresh synthetic password. A fixture literal in a private failure excerpt was redacted. The initial compiled suite passed 54 of 54. A fresh disposable repeat with the same release manifest passed the complete matrix. No application session policy or password hashing cost changed.

The first protected dashboard render passed 20 of 21 checks. Pagination hid the public release decision on a later page. Splitting runtime details into a second table put the decision first. All 21 checks passed on the revised snapshot.

The final scan found no configured credential values across 1,647 checked files. It includes Git-visible files, compiled output, the two release trees, selected evaluation outputs, the protected dashboard and test logs. It cannot rule out unknown or encoded secrets. 179 audit lines matched the constrained event format. Windows permission checks covered the evaluation directory, keys directory, package run, archive, wrapped key and private dashboard. The wrapped key is Git-ignored. Temporary test certificate and key files were absent from the finished package run. The review did not establish independent penetration testing or production security.

## 9. Operator decision and handoff

1. Keep the private report local. Review the [verification sequence](K5_VERIFICATION.md), [candidate](../.local/evaluations/phase-k5/candidate.json) and [readiness matrix](STAGING_READINESS_MATRIX.md). Preserve the previous working package, private archive and independent source hashes.
2. To unblock the next container check, separately authorize acquisition of the four reviewed Linux image digests, locked CPU wheels and sanitized npm cache described in the [container runbook](CONTAINER_DEPLOYMENT_ARCHITECTURE.md). Obtain provenance, rights and current advisory review. No installation of Docker is presently indicated.
3. Rehearse only on a distinct synthetic Linux volume. Verify real builds, users, image inventory, nginx -t, TLS, network isolation, secret access, service failure and restart, volume persistence, backup, rollback and load before considering remote use.
4. Make separate decisions on infrastructure, administrative access, budget, DNS, trusted TLS, hosted CI, independent backup custody and restricted staging. [Operator requests A–F](STAGING_DEPLOYMENT_RUNBOOK.md) enumerate exit evidence. Maintain the original database, privacy and model gates independently.
5. Resolve outstanding independent security, recovery, access, agricultural, language, usability and device assessments before any production decision. K5 provides evidence for a **Part 6 planning review only**. A later authorization must define its scope. No subsequent phase or public service has started.

