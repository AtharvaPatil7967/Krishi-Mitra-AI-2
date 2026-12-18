# K.5B measured local performance

The test used Docker Desktop on Windows 11, 16 logical processors and a Linux engine with 8,166,506,496 bytes of memory. One worker served the API with two CPU math threads. A fixed byte tunnel carried browser and HTTPX traffic to NGINX over Docker exec. The TLS endpoint was the container. Tunnel overhead was not independently isolated.

## Build, start and resources

| Measurement | Actual result |
|---|---:|
| API build, first successful build | 348.06 s |
| API image size / unique layers reported by Docker | 4,300,421,251 B / 2.823 GB |
| Initial gateway build, superseded | 43.69 s |
| Narrowed context build on old base | 4.00 s |
| Final gateway build on updated base, cached compilation | 2.58 s |
| Final gateway image / unique layers | 251,585,088 B / 907.1 kB |
| Docker build cache at inventory | 7.087 GB |
| Primary volume before farmer transactions | 111.5 MB |
| Primary initdb / Compose database health and identity | 8.21 / 21.71 s |
| Recovery initdb / Compose database health and identity | 2.52 / 20.86 s |
| Primary application health / full stack after database | 32.61 / 47.99 s |
| Recovery application health / full stack after database | 21.04 / 36.13 s |

These are individual observations. The Compose call waits for dependencies, so application health time includes orchestration and health-check intervals. Provisioning and migrations occur separately before the API starts. SQL execution, Docker process startup, file mounts and readiness polling contribute to wall time. The native service alone took 8.23–10.04 s in K5. Docker inspect bytes are distinct from compressed network transfer. [Layer evidence](../.local/evaluations/phase-k5b/df-final.txt)

| Service | Samples | Median CPU % | Highest CPU % | Highest MiB |
|---|---:|---:|---:|---:|
| API | 15 | 12.89 | 65.03 | 444.6 |
| PostgreSQL | 15 | 5.24 | 23.97 | 83.54 |
| NGINX | 15 | 0.16 | 5.40 | 19.57 |

[Docker stats](../.local/evaluations/phase-k5b/stats.txt) was sampled during a short test window. One CPU core represents 100%. Across the 15 sampling rounds, the combined median was 18.70% CPU and 517.62 MiB, with observed maxima of 70.69% and 536.29 MiB. Individual service peaks can occur at different times. Docker Desktop, WSL and cache overhead are outside these per-container figures. The initial C drive free space was 38,436,286,464 B. It dropped to about 13.4 GB during build work and ended at 23,827,554,304 B. The D drive moved from 133,300,428,800 to 132,235,382,784 B. Other workstation activity affects these differences. No pruning occurred.

## Matched browser laboratory

Five fresh Edge contexts per arm used 390 × 844 CSS pixels, 4× CPU slowdown, 150 ms latency and the existing fixture responses. The Docker run followed regression shutdown and preceded the protected operator runs. API responses were intercepted for this matched rendering experiment. NGINX served the actual compiled static files, and the harness checked gzip delivery. The separate HTTPS workflows exercised actual APIs. Each entry is median / maximum in ms. With five samples nearest-rank P95 equals maximum.

| Location | Home | Market selectors | Largest paint | Chart | Initial CLS |
|---|---:|---:|---:|---:|---:|
| K5 plain | 4,434 / 5,110 | 1,266 / 1,480 | 4,132 / 4,820 | 964 / 987 | 0 |
| K5 native gzip | 2,449 / 3,278 | 1,335 / 1,494 | 2,208 / 2,884 | 997 / 1,128 | 0 |
| K.5B NGINX gzip | 2,170 / 2,987 | 1,153 / 1,254 | 2,036 / 2,672 | 974 / 1,019 | 0 |

The current Home median passes 3,630 ms. Market improved by 182 ms relative to the earlier gzip median but misses 1,022 ms by 131 ms. All five runs made six initial requests and one chart request. Market selection includes route import, catalogue fetches and two selection actions. The later chart fetch is measured separately. Catalogue preparation already overlaps explicit navigation. Profile selection and script cost on target devices before adding more speculative requests. The small runs cannot attribute the timing difference to the container. [Samples](../.local/evaluations/phase-k5b/km5b4fcb9e87f317/mobile.json)

JS entry transfer was 229,225 → 84,055 bytes, shared JS 10,863 → 4,578 and CSS 23,417 → 7,398. NGINX defaults produced a larger JS payload than the 71,486-byte K5 native sample. Compare higher compression levels against CPU before changing gateway defaults.

## Real HTTP operations

| Endpoint or operation | n | Median ms | P95 / max ms | K5 median ms |
|---|---:|---:|---:|---:|
| Login, quiet | 5 | 429.02 | 607.42 | 3,385.18 |
| Home overview, quiet | 5 | 11.56 | 14.30 | 14.69 |
| Database health, quiet | 5 | 6.58 | 7.08 | — |
| Knowledge retrieval, quiet | 5 | 218.22 | 615.86 | 36.86 |
| Finance summary | 5 | 12.31 | 13.04 | 15.92 |
| Selling optimization | 5 | 55.48 | 61.90 | 8.72 |
| Shared transport | 5 | 59.57 | 66.53 | 14.58 |
| Profitability | 5 | 419.21 | 459.79 | 37.60 |
| Irrigation | 5 | 49.29 | 52.08 | 4.93 |
| Environmental review | 5 | 31.50 | 91.36 | 27.67 |
| Evidence download | 5 | 66.69 | 69.46 | 19.49 |
| Multi-tool manager | 5 | 1,829.42 | 2,156.71 | 209.57 |
| Concurrent managers | 6 | 1,244.42 | 2,732.45 | 458.12 |
| Three-worker mixed operations | 12 | 36.14 | 262.50 | 34.64 |

[Quiet checks](../.local/evaluations/phase-k5b/km5b4fcb9e87f317/quiet.json) ran on the default restricted gateway. [Lifecycle measures](../.local/evaluations/phase-k5b/km5b4fcb9e87f317/readiness-load.json) and [manager timings](../.local/evaluations/phase-k5b/km5b4fcb9e87f317/manager-benchmark.json) overlap the separate native regression workload. Those timings are subject to contention. All 12 mixed requests and six concurrent managers completed. A separate eight-request planner burst produced four successes and four 429 responses. Password hashing settings were unchanged. Slow retrieval and multi-tool tails require investigation before sizing remote infrastructure. No physical phone, sustained throughput or cloud results are claimed.


## K.5C · Final patched release · 18 December 2026

The final primary cluster initialized in 2.38 s and reached database readiness with identity verification in 20.89 s. Application health took 21.01 s, full stack after database 36.28 s. These timings exclude initial fixture restoration and the migration chain. The comparable K.5B numbers were 21.71 s and 47.99 s. There was one final startup sample per cluster. See [image sizes](CONTAINER_IMAGE_OPTIMIZATION.md).

[15 Docker stats rounds](../.local/evaluations/phase-k5c/patched/stats.txt) during synthetic workflows measured the following. Percentages use 100% per core. These are sampled container readings. They exclude the OS, WSL, Docker Desktop, disk cache outside the cgroups and other projects.

| Service | CPU median / max % | Memory median / max MiB |
|---|---:|---:|
| API | 27.14 / 91.89 | 431.2 / 495.8 |
| PostgreSQL | 7.08 / 64.35 | 73.95 / 76.48 |
| NGINX | 0.57 / 5.66 | 3.42 / 3.68 |
| Same-round sum | 37.02 / 142.65 | 508.57 / 575.18 |

### Matched HTTP comparison

One first request after service preflight plus five warm iterations per operation and environment. Entries give first / warm median / warm P95 in ms. Nearest-rank warm P95 equals the warm maximum at this sample size. The [native](../.local/evaluations/phase-k5c/native-http.json) and [Docker](../.local/evaluations/phase-k5c/patched/docker-http.json) runs use [one harness](../deploy/k5c_bench.py), synthetic owner fixtures, revision 0008, the same questions and dated archive selection. The native arm uses loopback HTTP and Windows PostgreSQL. Docker uses Linux PostgreSQL and a local TLS tunnel to NGINX. Runs were sequential, not randomized, and unrelated host activity was uncontrolled. An end-to-end difference cannot be assigned solely to NGINX.

| Operation | Native | Final Docker |
|---|---:|---:|
| Login | 3594.56 / 3113.49 / 3498.58 | 657.19 / 432.94 / 454.12 |
| Owner overview | 23.75 / 13.43 / 14.29 | 22.11 / 9.93 / 15.79 |
| Reviewed retrieval | 32.34 / 35.64 / 36.58 | 41.38 / 27.00 / 32.42 |
| Dated market price | 44.60 / 8.88 / 11.88 | 16.30 / 8.85 / 14.28 |
| Two-specialist manager | 274.75 / 165.44 / 197.75 | 172.83 / 142.82 / 152.51 |
| First streaming frame | 5.98 / 6.97 / 8.87 | 5.58 / 4.62 / 8.27 |
| Stream completion | 178.43 / 176.96 / 187.33 | 88.09 / 93.64 / 116.54 |

All six iterations per operation completed in each environment. First-frame and completion timings describe the same stream. The separate 12-request mixed workload had zero errors, 22.34 ms median and 70.00 ms maximum. Six concurrent manager requests completed. A separate eight-request burst produced four expected 429s and four 200s. Those throttles remain enabled. The original K.5B manager ran under concurrent native tests. Only the matched arms above are appropriate for direct comparison.

### Authentication consistency

The native package and Linux mount have identical authentication and farm API files. Passwords use scrypt-v1, N 65536, r 8, p 2, 96 MiB maxmem, a fresh 16-byte random salt and 32-byte output, with constant-time comparison. Unknown accounts also perform the derivation. Each instance retains two non-blocking slots, 20 total attempts, 19 per peer and 12 per identity per minute. Both targets use a single worker and isolated 0008. The same synthetic workflow checks changed credentials, security status, expiry controls, login_checked, session replacement, active sessions, authenticated overview, logout and subsequent 401. The login timer spans POST through parsed 200 and cache-control checks. The later status, overview and logout requests are timed separately or excluded. The native comparison uses HTTP, while NGINX adds TLS and Secure cookies. The independently generated test accounts have different salts and tokens.

A separate [native derivation](../.local/evaluations/phase-k5c/native-derive.json) using a common synthetic input and fixed test-only salt took 1,676.29 ms first, 1,721.82 ms warm median and 1,809.94 ms warm maximum. The corresponding Linux process took 390.03 / 347.77 / 350.03 ms. Each warm set has five samples. The standalone runs demonstrate substantial platform-specific cost even without sessions, HTTP or database work. They ran separately from the HTTP suite and cannot explain the entire difference. Host contention, cryptographic implementation and scheduler effects are unresolved. No hash cost, salt handling, authorization step or session protection was weakened.

## K.6 isolated starts and gateway swap

Two starts, primary then restored, measured in seconds. Database health took 21.04 and 20.70 (median 20.87, P95/max 21.04). API health after database readiness took 26.65 and 20.88 (median 23.76, P95/max 26.65). Both downstream services reached health after 41.56 and 35.90 (median 38.73, P95/max 41.56). These include CLI overhead and exclude dump restoration, migration and image building. The starts used the K.5C gateway. The subsequent K.6 restricted gateway recreation and HTTPS probe including login took 50.2 seconds end to end once. All three RC services were healthy at final inspection.

The retained CPU API is 2,617,562,997 bytes, down from the K.5B 4.30 GB image. The database is 686,386,513 bytes. The gateway grew from 284,363,210 to 286,117,731 bytes through an offline child layer retaining its parent. See [workload measurements](FINAL_PERFORMANCE_EVALUATION_REPORT.md).
