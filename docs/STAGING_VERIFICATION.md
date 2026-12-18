# Stage 13 private rehearsal verification

Completed 20 November 2026, India time. Run f832bc2a5d524592b765a68eb21b671c used CPython 3.13.18, a 77-wheel hash lock, Node 22.19.0, Microsoft Edge, one loopback API worker and a separately initialized PostgreSQL cluster. Its 224-file package and release manifest are identified in the [artifact manifest](DEPLOYMENT_ARTIFACT_MANIFEST.md). The full command exited successfully and shut down the rehearsal services.

| Final candidate check | Passed | Failed | Skipped | Elapsed |
|---|---:|---:|---:|---|
| Backend on reserved database inside the disposable cluster | 209 | 0 | 0 | 14.71 s |
| Development farmer browser suite with packaged backend | 28 | 0 | 0 | 47.0 s |
| Compiled farmer browser suite with packaged backend | 28 | 0 | 0 | 44.5 s |
| Private file-based evaluation dashboard | 3 | 0 | 0 | 2.6 s |

## What ran

- Restored the saved backup into an empty independent cluster on the same laptop. Checked its manifest, revision 0002, index version, 35,479 historical prices and 20 knowledge chunks. The protected source copy and backup share a physical host.
- Logged in as km_runtime, read market records, scheme metadata and knowledge passages, replayed a historical forecast, screened a held-out leaf image, computed manual and historical selling scenarios and used local assistant sessions. The real Open-Meteo call and tomato rule request succeeded. The weather table gained a row using the runtime login. The restricted login was denied historical DELETE and schema CREATE.
- Opened the actual same-origin release bundle in Edge, selected a commodity and mandi, and displayed dated price rows. Verified disabled API docs and the reserved evaluation endpoint. The offline dashboard remained separately accessible to its operator.
- The preflight rejected an unreachable database, two-worker setting, missing vision pointer, changed frontend file, incompatible migration revision and corrupt FAISS checksum. The harness restored each disposable resource and subsequently started the same release. This checked an inconsistent frontend file; a rolling deployment across independently versioned hosts remains unverified.
- Forced an API restart. The new process served the restored data and returned 404 for the preceding session capability. Local occupancy and spending controls reset with the process. Existing regressions covered expiry, capacity rejection, oversized inputs, upstream failures and timeout handling. Zero-downtime cutover and global limits remain unverified.
- The TCP listener's process reached a peak Windows working set of 440,975,360 bytes (about 421 MiB) during the smoke run. This excludes PostgreSQL, Edge, installation, filesystem cache and concurrent-user capacity. Liveness is a lightweight HTTP check; the private preflight verifies dependencies before listening.
- Native imports, pip check, npm dependency consistency, TypeScript, Vite build and the 22-path OpenAPI comparison passed. Forecast verification passed 120 model round trips and 20 series/horizon checks. Installed CPU wheel digests matched the distributor index. [Dependency results](DEPENDENCY_REMEDIATION.md)
- The original 3.11 environment also passed a separate baseline rerun of 209 backend, 28 development browser, 28 compiled browser and 3 offline dashboard tests. Its ordinary browser journeys used the development services, which may refresh weather cache data. The final candidate suites used the disposable cluster.

## Corrections and limits

The first private browser smoke expected the overview connection label while already on the market page. The corrected smoke opens the overview, verifies connectivity, then navigates to market prices. Python 3.13 changed two default HTTP reason phrases. The application now explicitly preserves the published 413 and 422 descriptions. The full contract is checked in the regression suite. Initial memory sampling identified a Windows launcher process; the recorded value above is from the actual listening process.

**Deployment preparation is verified locally. Trusted local research/demo remains conditionally ready. Controlled staging and public release remain blocked.** The remaining gates include approved protected ingress and TLS, an independent encrypted restore, target-host service identities and secret recovery, artifact signing and rights review. Development Python 3.11.0 and its superuser connection retain their existing findings. Regional agricultural validity and hosted AI evaluation remain outstanding. [Runbook](DEPLOYMENT_RUNBOOK.md) · [Release decisions](RELEASE_READINESS_CHECKLIST.md)
