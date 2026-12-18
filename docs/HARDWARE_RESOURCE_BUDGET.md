# Local resource budget and measurements

The measured host reported Intel Core i5-12500H, 16 logical processors, Windows 11, and 16,858,320,896 bytes of physical memory (15.7 GiB). The D: workspace volume had 262.1 GB capacity and 140.2 GB free at sampling. This measures the volume rather than the capacity of the physical SSD. Tests used the pinned CPython 3.13 CPU environment and installed Edge. No local LLM, GPU workload or new training run was started.

| Measurement | Observed in this execution |
|---|---:|
| First scoped local assistant turn, ASGI test client | 820 ms |
| Warm scoped assistant median, 12 turns | 46.4 ms wall / 46.9 ms process CPU |
| Median loopback database index-count query, 20 calls | 0.39 ms |
| Packaged API start to readiness and restart | 15.89 s / 10.32 s |
| Packaged API peak working set across mixed smoke workflows | 447,369,216 bytes (about 427 MiB) |
| Warm vision HTTP latency, 5 calls | 38.5 ms median (35.8–45.8 ms) |
| Packaged knowledge HTTP median, 5 calls | 39.2 ms |
| Packaged assistant HTTP median, 5 calls | 174.7 ms |
| Market HTTP test, 4 workers and 8 requests | 8/8 HTTP 200, 13.7–27.6 ms |
| Uncompressed compiled farmer app | 308,928 bytes across 10 JS chunks plus other assets |
| Existing forecast champion, registry and artifacts | 7,238,374 bytes |
| Existing vision checkpoint | 3,858,583 bytes |

The ASGI assistant query used potato, Rajasthan and approved research. Packaged mixed-workflow probes covered additional operations and exercise a different assistant prompt. CPU time describes the test-client Python process and excludes PostgreSQL server CPU. These are small local samples. They do not establish production throughput, slow-network behavior or a global farm-user concurrency limit.

Keep the single API process and bounded existing executor. Retain the two-thread vision runtime and use fresh test processes for cold-start measurements. Before catalog expansion or offline model training, measure peak process and database memory, set thread limits, and start with one training job and bounded samples. Reserve workspace for private backups. Consider a separately authorized cloud or Colab job only if a specific GPU experiment exceeds that budget. No training duration was measured in this run.

For the next local rehearsal, use a proposed 30-second readiness and 1-second median warm assistant budget, and reserve 2 GiB combined for API, database and web tooling while testing. Measure system headroom separately before running a training job. These are development budgets and do not set public service limits.

## Phase F Part 1 farm-state rehearsal

The same Windows CPU host used one packaged API worker, PostgreSQL 16, CPython 3.13 and Edge. The farm workload used one synthetic account with five farms, plots and crop cycles. Startup and restart were 12.20 and 9.78 seconds, compared with 15.89 and 10.32 seconds in the previous resource benchmark. Peak API working set was 489.0 MiB across mixed smoke and farm authentication, compared with about 427 MiB for the previous mixed smoke. The PostgreSQL postmaster peaked at 23.6 MiB. This excludes database workers and is separate from 128MB shared buffers and the 4MB work-memory setting.

Five local login requests had a 3.38-second median. Password work uses about 64 MiB per concurrent hash with a two-slot bound. Farm-list and overview medians were 8.74 ms and 13.44 ms. Eight overview requests with four workers all succeeded in 12.20–113.72 ms. Warm local measurements exclude slow-device rendering and cellular network latency.

The main compiled app totaled 324,547 uncompressed bytes across 11 JavaScript chunks plus other assets, up 15,619 bytes (5.1%). The lazy My Farm JavaScript and CSS contribute 15,213 uncompressed bytes. The earlier assistant result measures a different workload. [Full measurement table](ENHANCEMENT_F_PART1_EXECUTION_REPORT.md)

## Phase G Part 1 forecasting study

The Windows 11 CPU host used a maximum of four model threads. Three expanding development folds, five horizons and final refits completed in 108.84 wall seconds and 342.31 CPU seconds. The average 3.15 active logical cores represented 19.7% of the host's logical CPU capacity. Process memory peaked at 634.6 MiB. The model groups occupied 6,104,877 private bytes. Batch inference per row is distinct from API latency.

Build output was 361,617 bytes uncompressed, an increase of 9,481 bytes from Phase F Part 2. The isolated mixed-workload API peaked at 491.7 MiB. Its measured startup and restart to readiness were 12.63 s and 13.17 s. [Full evaluation](ENHANCEMENT_G_PART1_EXECUTION_REPORT.md)


## Phase H environmental verification

The Windows i5-12500H development host has 12 physical cores, 16 logical processors and about 15.70 GiB of physical memory. The mixed-workload package API peaked at 506.2 MiB working set and the PostgreSQL postmaster at 23.9 MiB. These are process measures. Data for PostgreSQL worker processes and total system load are separate.

Five local runs of the four-tool preview had a median of 26.54 ms, compared with 31.64 ms for an approximately equivalent four-endpoint sequence. Three concurrent previews completed with a maximum of 151.41 ms. The frontend grew from 441,118 to 480,268 uncompressed bytes. The Phase H chunk is lazy-loaded and uses the existing frontend and Python dependencies. [Timing samples and boundaries](ENHANCEMENT_H_EXECUTION_REPORT.md)


## Phase K Part 2 · 17 December 2026

K2 measured peak process MiB of 267.9 inventory, 1170.5 vision, 588.1 synthetic sizing, 597.9 forecast, 203.1 ledger, 283.4 retrieval and 250.5 agent harness. Respective wall seconds were 7.126, 24.269, 2.180, 25.447, 0.262, 1.020 and 5.365. Per-model fit and batch times are in private forecast.json. Peaks include loaded libraries and exclude sibling processes. Concurrent regression load affects timings. No whole-machine peak or power measurement.
