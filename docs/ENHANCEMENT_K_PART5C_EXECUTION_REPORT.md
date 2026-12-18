# Krishi Mitra AI · K.5C execution report

18 December 2026 IST · **Local security remediation and integrated checks passed. Remote staging is blocked.** Market performance and independent risk acceptance remain open.

[Private operator dashboard](../.local/evaluations/3c25eb4c-b35f-44bc-be36-e01dc61a7b26/dashboard.html) · [Reproduction](K5C_VERIFICATION.md) · [Checksummed release](../.local/evaluations/phase-k5c/release.json) · [Operator decisions](STAGING_EXTERNAL_AUTHORIZATION_REQUESTS.md)

## Starting point and storage

Three original K.5B containers were healthy on Docker Desktop Linux amd64. The engine reported seven images, three containers, two volumes, 5.749 GB of image data and 7.087 GB of build cache. The earlier 812 checks included the inherited dashboard. The working tree consisted of untracked project files and directories. No files were staged or published.

The workstation stores the project and private evaluation evidence on D. During the run C free space fell to around 8.8 GiB, then recovered. The new restricted work folder is D:\Refine_Krishi_mitra_ai\Krishi_Mitra_Work. Temporary files and caches use [process-local settings](../deploy/use-d-work.ps1). The final package layers were built from its Builds directory. The Windows temp path and eight directory ACLs were checked. Docker Desktop's existing Linux virtual disk remained on C at roughly 19.95 GiB logical size. DockerData on D is reserved only. No host-wide data relocation, prune or unrelated deletion occurred. Final free space was approximately 21.69 GiB on C and 122.02 GiB on D. Docker reported 8.302 GB of images and 12.21 GB of cache. Those figures can share storage.

## Security outcome

The [triage ledger](DEPENDENCY_VULNERABILITY_TRIAGE.md) reconciles all 4,088 previous rows and 3,604 raw IDs. Removing 48 fully overlapping bulletin rows leaves 4,040 rows and 3,559 normalized IDs. Every retained record carries location, version, evidence and status. Two earlier KEV matches occurred on the full Python and superseded gateway references. Neither matched the final runtime inventory.

The new Linux candidate replaces filelock 4.2.4 with 4.3.0. Thirty older advisories no longer match that serving installation. The preserved Windows reference remains on 4.2.4. Signed Debian security indexes justified 26 package/version findings, with nine high, eleven medium, five low and one unscored. We obtained 26 security package files totalling 14,021,868 bytes and applied them to 33 installed binaries across three offline image builds. The [resolution ledger](../.local/evaluations/phase-k5c/patched/resolution.json) verifies that all 26 version findings disappeared from the affected runtime locations. [Exact fixes](SECURITY_FINDINGS_AND_REMEDIATION.md) · [Final priority list](../.local/evaluations/phase-k5c/patched/priority.json)

Final OSV coverage was 410 coordinates, 509 raw rows, 503 normalized rows and 331 normalized IDs. Of those rows, 58 are build or historical references. 445 open runtime rows cover 314 unique IDs. They include **21 critical and 101 high upstream IDs** requiring independent verification. Zero remaining KEV matches does not establish safety. No service exploitability claim or external assessment is made.

## Runtime and performance

| Measure | K.5B | Final K.5C |
|---|---:|---:|
| API image | 4,300,421,251 B | 2,617,562,997 B |
| Gateway image | 251,585,088 B | 284,363,210 B |
| PostgreSQL | 674,051,514 B | 686,386,513 B |
| Database readiness | 21.71 s | 20.89 s |
| Application stack after database | 47.99 s | 36.28 s |
| Sampled peak memory | 536.29 MiB | 575.18 MiB |
| Sampled CPU peak, one core = 100% | 70.69% | 142.65% |
| Home median | 2,170 ms | 2,141 ms |
| Market median | 1,153 ms | 1,080 ms |
| HTTPS retrieval median | 218.22 ms | 27.00 ms |

The 39.1% API size reduction came from the slim base, offline multi-stage installation and a narrower serving lock. No new model was acquired. The initial export disconnected during unpacking. Restarting Docker Desktop recovered K.5B with database health 200 and all historical rows. The cached rebuild succeeded. Epoch-escaped Debian filenames initially failed installation. The offline builder now verifies hashes using normalized local names. [Image report](CONTAINER_IMAGE_OPTIMIZATION.md)

The matched HTTP harness measured five warm samples after a first request. Login medians were 3,113.49 ms native and 432.94 ms Docker. Both used the same scrypt, random salt, rate limits and security procedures. A separate derivation test reproduced a platform cost difference. The full cause remains unresolved. [Authentication, controls and latency distributions](CONTAINER_PERFORMANCE_REPORT.md)

A controlled storage comparison on the same patched API reduced direct retrieval median from 300.40 to 14.84 ms. Content and citation digests matched. Two-specialist execution fell from 246.77 to 89.98 ms inside the process. The final manager HTTP median was 142.82 ms versus 165.44 ms native. All eleven specialist identities were preserved. [Retrieval profile](RAG_RUNTIME_PERFORMANCE_REPORT.md) · [Manager profile](AGENTIC_AI_RUNTIME_PERFORMANCE.md)

Market now starts code loading on explicit navigation intent, with catalogue loading on click and stronger static compression. The real historical price request median was 8.85 ms. The five-context rendering benchmark showed zero NGINX layout shift and six initial requests. Home met target. Market missed 1,022 ms by 58 ms. Further device profiling is needed. [Mobile evidence](FRONTEND_PERFORMANCE_REPORT.md)

## Integrated verification and recovery

- Two separate K.5C primary rehearsals restored an empty-owner 0004 fixture and migrated through 0008. Each had a distinct recovery cluster. The patched stack passed the 25-step synthetic lifecycle, private media and exports, two-owner isolation, revoked-password handling, cancellation, partial results, six concurrent manager requests and all 12 mixed requests. Four of eight burst requests were throttled as expected.
- A missing client CA failed staging preflight. The Linux loopback template required mutual TLS, rejected missing or unexpected origins and blocked signup and protected snapshots. The synthetic ingress test deliberately omitted the upstream. Actual integration used local NGINX with restricted TLS. [Ingress limitations](PRODUCTION_INGRESS_READINESS.md)
- The patched API interruption produced 502, database interruption 503, and paused backend 504 in 90.329 s. Health recovered. All six invalid startup candidates were refused. Application recreation and coordinated database restart preserved all 18 original comparisons. The original K.5B rollback image set was retained. No external rollback was attempted.
- The final 47,877,243-byte authenticated archive restored into a distinct volume. Three invalid archive checks failed closed. The expanded comparison matched all 39 non-system tables before login, including password changes, session history, pending deletion and photos. The dashboard initially compared file bytes whose JSON key order differed between databases. We verified complete structured equality, sorted future fingerprint outputs and preserved separate evidence hashes. The recovered owner passed sign-in and privacy checks. [Independent recovery requirements](BACKUP_AND_RECOVERY_REPORT.md)
- The patched primary and the original K.5B stack ended healthy. The intermediate K.5C stack was stopped with its volumes intact. Recovery services were taken down with volumes retained. The default gateway denied registration. No external tunnel, hosted CI or remote resources were activated.

## Regression and integrity

| Test category | Passed executions |
|---|---:|
| Backend | 384 |
| Development and compiled browser | 54 + 54 |
| Earlier protected operator snapshots | 232 |
| Research privacy, operational security and infrastructure | 30 + 7 + 29 |
| K.5B dashboard | 22 |
| Reconciled baseline | **812** |
| K.5C dashboard including inherited checks | **23** |
| Total including repeated inherited checks | **835** |

No final suite failed. The 835 executions are not 835 distinct test cases. The native baseline ran on the preserved Windows environment. The later targeted Debian changes were exercised through fresh Docker migrations, workflow, fault handling, restoration, health checks and the rescan. No claim is made that the native suite ran inside the Linux runtime. The protected dashboard verifies local readiness while retaining the external hold. The [final verifier](../deploy/k5c_verify.py) checks distribution hashes, model/application inventory, credential matches, source and dashboard fingerprints. The release inventory records the exact number of files covered. Exact-value checking has limited coverage.

The original read-only transaction confirmed revision 0004, 35,479 rows, ordered MD5 6ef06048a74737cec0942db073f1e28f and zero official publication. The full 91-path OpenAPI contract, 125 forecast checksums, 20 × 256 FAISS mapping and research-only vision weights passed integrity checks. Live forecasts, official publication, hosted inference, live weather, autonomous actions, voice and progression remain unavailable. No new data or model weights were obtained.

## Stop decision

Prefer a separately approved 4 vCPU, 8 GiB Linux evaluation host with 80 GiB encrypted SSD. [Resource and cost assumptions](CLOUD_INFRASTRUCTURE_PLAN.md) cover both requested sizes. Before any remote activity resolve the advisory queue, account recovery, host security, privacy and artifact permissions. Require independent review, separate key custody and an actual clean-host restore. The operator must choose a provider, region, budget, administrators, network, private hostname and certificate arrangements and separately authorize all transfers and deployment. No K Part 6 work began.

