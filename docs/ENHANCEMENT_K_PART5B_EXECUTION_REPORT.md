# Phase K.5B · Docker runtime execution report

17 December 2026 · Windows 11 · **Local container exercise passed with a loopback transport requirement. Remote staging and production are blocked.**

[Protected dashboard](../.local/evaluations/f6209ce4-83af-42c9-b4b5-a1c96d259043/dashboard.html) · [Exact commands](CONTAINER_RUNTIME_VERIFICATION.md) · [Deployment configuration](../deploy/compose.local.yaml) · [Private release record](../.local/evaluations/phase-k5b/release.json) · [Readiness](STAGING_READINESS_MATRIX.md)

## Decision and running state

The backend, PostgreSQL and NGINX containers were healthy after the final checks. The installed Docker Desktop engine did not publish Windows listeners on the internal network. A temporary local byte tunnel carried unmodified browser and client traffic to the container's TLS endpoint. Direct Docker host-port access remains unavailable here. The tunnel is closed and can be opened for local testing with the [operator command](CONTAINER_RUNTIME_VERIFICATION.md). There is no public or LAN address. The recovery containers were removed. Both disposable database volumes remain. The default gateway denies registration.

Docker Desktop reported client and engine 29.10.2, Compose 5.8.1, Linux x86_64, 16 logical processors and 8,166,506,496 engine memory bytes. Windows reported 16,077 MiB RAM, 4,904 MiB free and 124.15 GiB free on D before the run. Only the original PostgreSQL loopback port 55432 was occupied among the selected ports. Docker started with no images, containers, volumes or cached build layers, and only bridge, host and null networks. The repository remained untracked. No unrelated container, volume, Git file or system installation was removed or published.

## Acquisition and build

Five official images were obtained, including a superseded base. The first pulls could not locate Docker's credential helper. An empty temporary Docker configuration and the installed CLI plugin directory resolved the issue without using registry credentials. The older gateway supplied NGINX 1.28.0. Its replacement uses the official stable trixie digest with 1.30.9. No new agricultural dataset, model or CUDA dependency was acquired.

The 77 CPU-compatible wheel payloads and 54 integrity-matched npm cache objects totalled 581,284,145 bytes. Linux npm installed 48 packages. Full wire bytes are unknown. Dependency acquisition, advisory queries, source and execution contexts were separated. Network-disabled build steps used only local inputs. The initial web context included the local node_modules directory, so the allowlist and Dockerfile were narrowed and the build repeated. Blank default image arguments produced BuildKit warnings. All four required base references were supplied explicitly by digest.

| Deliverable | Result |
|---|---|
| FastAPI CPU image | 4,300,421,251 bytes, 348.06 s, UID 10001 |
| React and NGINX | 251,585,088 bytes, 2.58 s final cached build, UID 101 |
| PostgreSQL 16.16 | Non-root postgres user, new 0004 restore upgraded through 0008 |
| Primary startup | 21.71 s database health and identity, 47.99 s application stack after database |
| Runtime mounts | Read-only verified package, separate secret files and persistent private PostgreSQL volume |
| Protection | Capabilities dropped, no privileged application containers or Docker socket, no default route, no public database bind |

[Acquisition manifest](DOCKER_RESOURCE_ACQUISITION_MANIFEST.md) · [Component and layer inventories](DEPENDENCY_SECURITY_INVENTORY.md) · [Performance, image sizes and resource readings](CONTAINER_PERFORMANCE_REPORT.md)

## Deployment errors and resolutions

1. The first Linux API refused Windows separators in the knowledge review manifest. The [portable derivation](../deploy/k5b_package.py) changes only the reviewed relative paths, validates every reference and recomputes the manifest. The K5 source package remains intact. The portable release.json SHA-256 is `0b0f26a6f65afa6e861b5249937a86de019fe6a7ac5f484aa2179611b6f38745`.
2. The first direct HTTPS connection was refused despite all three services being healthy. The [local byte tunnel](../deploy/k5b_tunnel.py) preserved the internal network. NGINX served the SPA, health, backend API, synthetic private media and streaming results. HTTP 308, 403, 404, 413 and 421 checks passed. No host trust modification or public certificate was used. [NGINX tests](NGINX_RUNTIME_EVALUATION.md) · [HTTPS](CONTAINER_HTTPS_VERIFICATION.md)
3. Combined account fixtures reached the per-peer rate limit and received 429. The owner-isolation repeat passed after expiry. The harness now separates those suites by 61 seconds. No production authentication settings changed. A planner burst returned four successes and four throttles.
4. A PostgreSQL restart left API and gateway processes in the old namespace. Their shared namespace ID differed from the restarted database and database health remained 503. Recreating both dependents restored 200. The corrected restart test and a separate application recreation both retained all 18 fingerprints. Gateway and backend restarts also passed. Actual backend interruption produced 502. Pausing the API produced 504 in 90.489 s and resumption returned 200.
5. Negative startup controls refused an invalid release pin, network-enabled model settings, live weather, invalid DSN, missing and corrupted model pointers, absent runtime secret and absent serving mount. Migration preflight refused the protected identity. No destructive schema rollback occurred.

## Workflows, persistence and recovery

The 25-step exercise ran on synthetic records through NGINX. It covered registration, login, language, farm, plot, crop cycle, profitability, budget and expenses, irrigation calculation and logging, observations, private photos and plant history, harvest and inventory, archive comparison, selling and collective transport, sales, buyer payments, reconciliation, damage evidence, reviewed export, Farm Action Center, account controls and reauthentication. Scenario checks left the expected ledger and irrigation state intact. Partial results, cancellation and concurrent reviews passed. Two-owner isolation, revoked password and session behavior, exports and a pending deletion review passed. The standard gateway was restored and retested without the private signup override.

The 47,876,540-byte AES-256-GCM archive authenticated 303 payloads. A different PostgreSQL cluster with different credentials restored all 18 fingerprints. Wrong key, tampering and truncation were rejected. A fresh owner sign-in retrieved the farm and pending review. K4 started in the restricted recovery namespace using the same Linux image dependencies on compatible 0008, then K5 returned and rechecked sign-in. This exercised application version rollback on an unchanged database. Independent image rollback, host loss and off-host key custody remain untested. [Recovery](BACKUP_AND_RECOVERY_REPORT.md)

## Regression and integrity

| Suite | Passed |
|---|---:|
| Backend | 384 |
| Development / compiled Edge | 54 / 54 |
| Previously established operator checks | 232 |
| Research and privacy / operational / infrastructure | 30 / 7 / 29 |
| New protected dashboard snapshot | 22 |
| **Total executions** | **812** |

The repeated 790-check baseline is included. The 22 snapshot executions include inherited behavior. Container drills are reported separately. Production TypeScript/Vite, dependency consistency, accessibility and locale checks ran locally. The [private verifier](../deploy/k5b_verify.py) independently checks the source inventory, pins, frontend release, archive and dashboard hashes and selected credentials. No configured credential matches were found. Eighteen sensitive paths passed ACL and Git-ignore checks. Exact matching cannot establish complete secrecy.

The original was verified in a read-only transaction at 0004. All 35,479 observations retained ordered fingerprint `6ef06048a74737cec0942db073f1e28f`. All 91 paths, approved FAISS 20 × 256 mapping, research-only vision checkpoint and 125 forecast hashes were preserved. The archived forecast and synthetic CPU image request succeeded. Live forecasting and unpublished latest prices returned 503. No official publication, real farmer onboarding, live weather, hosted AI, speech, translation, autonomous actions or model promotion occurred.

## Performance and release decision

The five-context mobile run recorded 2,170 ms median Home versus 2,449 ms native gzip. Market was 1,153 ms versus 1,335 ms, still 131 ms over target. Initial layout shift stayed zero. Combined sampled container memory peaked at 536.29 MiB and CPU at 70.69% of one core. Quiet login and retrieval medians were 429.02 and 218.22 ms. Multi-tool tails under competing load require profiling. These results do not establish cloud or physical-device performance.

The [current advisory audit](SUPPLY_CHAIN_SECURITY_EVALUATION.md) found 30 filelock matches, three on the older development Soup Sieve pin and unresolved Debian source-package matches. Independent vulnerability triage, provenance and redistribution review are required. Before cloud staging, qualify the intended host and ingress, monitor coordinated recovery, validate independent key custody and off-host restoration, address privacy and access requirements, and approve the budget, target, domain and trusted TLS. No hosted CI, remote deployment, cloud resource, external upload or Phase K Part 6 was started.

