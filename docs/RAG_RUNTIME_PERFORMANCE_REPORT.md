# Retrieval performance · K.5C

The [matched probe](../deploy/k5c_compare.py) ran the same patched Linux image, application package, database, two OpenMP threads and question in two fresh processes. The first mounted the Windows directory, the second used the Linux release volume. The only intended serving difference was filesystem placement. Samples were sequential. Host and filesystem caches were not flushed. Instrumentation runs in a test process only.

| Timing, ms | Windows bind first | Bind warm median / P95 | Linux first | Linux warm median / P95 |
|---|---:|---:|---:|---:|
| Whole lookup | 905.90 | 300.40 / 337.68 | 465.54 | 14.84 / 15.88 |
| SQL calls | 2.92 | 1.80 / 2.66 | 5.35 | 2.16 / 2.75 |
| Restore and check FAISS | 0.25 | 0.145 / 0.173 | 0.38 | 0.145 / 0.157 |
| Query embedding | 288.72 | 0.176 / 0.247 | 118.02 | 0.178 / 0.193 |
| Dense search | 0.085 | 0.032 / 0.045 | 0.068 | 0.031 / 0.034 |
| Metadata matching | 0.037 | 0.025 / 0.035 | 0.037 | 0.025 / 0.030 |
| Ranking including embedding | 289.47 | 0.657 / 0.828 | 118.92 | 0.647 / 0.727 |
| File reads | 295.35 | 105.31 / 172.75 | 52.40 | 0.505 / 0.606 |
| Path resolution | 167.96 | 147.19 / 214.70 | 0.64 | 0.713 / 0.974 |
| Verify reviewed passages | 398.34 | 295.96 / 333.74 | 140.84 | 9.895 / 11.557 |

One cold and five warm lookups per arm. Warm P95 is the maximum. Timers nest, so do not add the rows. Application imports took 5.36 and 3.06 seconds respectively. The first request includes lazy dependency initialization. For the separate exploratory RRF run, BM25 lexical scoring across three samples took about 0.19 ms on either path. The production search still uses its original semantic ranking. No reranker or model was changed.

The expensive work was 22 reads and 20 path resolutions during source validation. The process loaded embedding assets once, with eight cache hits across retrieval experiments. The index was still reconstructed on every request, with negligible observed cost. No evidence justified changing thread limits or removing any validation. The read-only, labeled Linux volume is seeded from the checked manifest and verified at application startup. Every result still checks active database rows, publication state, source checksums, context and citation content.

Both [bind](../.local/evaluations/phase-k5c/matched-bind.json) and [Linux](../.local/evaluations/phase-k5c/matched-linux.json) runs returned the same serialized passage digest. The unsupported forecast check abstained. Regression tests retained crop and geographic filters. The original FAISS checksum remains b5549ba179f0a7a680a242c2b7c9d1b7d1ae8c01895ece674574a96279eadd85 with 20 vectors of dimension 256. No source, embedding or model was downloaded or promoted.

The final warm HTTP median was 27.00 ms through NGINX versus 35.64 ms native. K.5B had measured 218.22 ms through the prior mount. The direct comparison above controls more variables than the cross-phase numbers. There is no physical-device or remote performance claim.

