# Phase A verification and local performance

Rehearsal `3ddf5e5035de46b0856ca2a83579f21b` ran on the patched Windows CPython 3.13.18 candidate on 24 November 2026. The rehearse command used `--regressions --benchmark` and backup `be3055dd11f741e68138f78aa4a6f308`. A new loopback PostgreSQL cluster restored 35,479 prices and 20 knowledge passages. It checked the index release and actual retrieval, restrictive grants, a real weather write and one worker restart. It shut down successfully. The FAISS digest and mapping were checked through startup and retrieval. The new package verified 224 files and had content-map SHA-256 `411edc17f3a0e3cfb52b4ffd9c6c0d5c83365338412a7242de77a75e0a6ececa`. Git HEAD was absent.

| Suite | Passed | Failed | Skipped |
|---|---:|---:|---:|
| Backend | 210 | 0 | 0 |
| Development Edge | 28 | 0 | 0 |
| Compiled Edge | 28 | 0 | 0 |
| Private evaluation Edge | 3 | 0 | 0 |

TypeScript and Vite production build, Node and Python package consistency, exact OpenAPI comparison (22 paths), 120 forecast artifact checks and 20 series/horizon cases passed. The bundle scan found no matches for configured secret values across 12 frontend files. The Git ignore check and sensitive-file scan passed. Malformed manifest format, incomplete inventory and wrong content-map digest were separately rejected in scratch. Existing regressions exercised model warnings and safety gates, unsupported modes, source freshness and citation checks, session isolation/reset/restart and local request caps. The new screening regression distinguished deliberate contention and load failure without logging input or exception details.

The online audit returned no findings for the covered Python distributions and skipped the two exact CPU suffixes. Official wheel hashes matched, and OSV returned no listed advisories for both unsuffixed base versions. npm reported zero advisories for the 110-package graph. Native-library risk remains open. [Dependency review](ENHANCEMENT_A_DEPENDENCIES.md)

## Bounded HTTP measurements

Observed locally with a restored database and one API worker. Times cover loopback request/response. The market concurrency sample used at most four client threads. No provider load test was performed. Each row is too small for a meaningful p95.

| Operation | Successes | Median ms | Maximum ms |
|---|---:|---:|---:|
| Cold screening, including one post-restart | 2/2 | 4,346.0 | 5,119.9 |
| Warm screening | 5/5 | 36.9 | 37.7 |
| Market lookup | 5/5 | 8.6 | 10.1 |
| Market lookup, concurrent | 8/8 | 18.25 | 58.8 |
| Historical replay | 5/5 | 32.4 | 36.7 |
| Knowledge search | 5/5 | 10.7 | 21.0 |
| Selling calculation | 5/5 | 3.9 | 4.4 |
| Local assistant routing and market lookup | 5/5 | 143.1 | 153.9 |

The 40 measured requests recorded zero failures or timeouts. Initial and restarted readiness took 2.14 and 1.58 seconds. The listening API process reached 445,861,888 bytes peak working set, about 425 MiB. This is a point measurement without a paired benchmark against Stage 13. Intentional faults and the prior Stage 14 screening failure are documented separately. [Screening investigation](ENHANCEMENT_A_SCREENING_RELIABILITY.md)
