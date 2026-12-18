# Phase B CPU performance

Measured the active baseline, version `20261118T050148Z-30a6a2cc`, with the same approved held-out image on the patched Windows CPython 3.13.18 candidate. There is no candidate model to time. The isolated HTTP rehearsal used one worker and the existing screening semaphore.

| Measure | Result |
|---|---:|
| Cold HTTP screening, two processes | 5,186.7 and 4,203.4 ms |
| Warm HTTP screening, five sequential requests | Median 36.1 ms, max 37.8 ms |
| Screening errors and timeouts | 0/7 |
| API peak working set, whole rehearsal | 444,932,096 bytes, about 424 MiB |
| Torch and model module imports, separate fresh process | 2,124.75 ms |
| Checkpoint initialization after imports | 2,778.22 ms |
| Median warm decode / preprocess / forward and scoring, five runs | 1.21 / 2.68 / 15.41 ms |

The separate process measured each component around the existing decode, transform and frozen model calls. It excludes HTTP, safety gating and response formatting. The HTTP samples are too small for a useful p95. Existing regressions cover deliberate busy rejection, timeout and redacted correlation. Phase A's 15-second API timeout and input limits remain in effect.

Rehearsal run `784d23ed174b4538928bfd7b0d22fa2b` verified the 224 serving files, known FAISS index, restricted database role, restart and shutdown. CPU figures are local measurements. They establish neither throughput nor an improvement over a comparable candidate. [Phase A diagnostics](ENHANCEMENT_A_SCREENING_RELIABILITY.md)
