# Farm Action Center · K.5C

The combined environment registry has eleven unique read-only tools. Nine are available in the manual manager. Weather and irrigation extend that set and the environment review specializes health. The [standalone process](../deploy/k5c_profile.py) checks the actual registry. The routing graph retains validation, up to three parallel tools, four pool workers, cancellation, a ten-second deadline, partial results and no hosted provider.

## Read-only two-specialist profile

The same tomato research and exact dated archive comparison used a new process per storage method. There were six samples per arm. Entries are first / warm median / warm P95 in ms. P95 equals the warm maximum. Timers overlap across workers and include nested calls.

| Measurement | Windows bind | Linux release volume |
|---|---:|---:|
| End to end | 277.09 / 246.77 / 279.90 | 101.99 / 89.98 / 94.40 |
| Bind and route inputs | 2.78 / 0.137 / 0.222 | 3.18 / 0.145 / 0.185 |
| Build graph | 1.16 / 0.054 / 0.083 | 1.14 / 0.054 / 0.081 |
| Database cursor time | 79.81 / 76.29 / 91.17 | 86.64 / 84.39 / 87.94 |
| Knowledge search | 269.52 / 245.53 / 278.76 | 21.47 / 13.32 / 18.83 |
| Aggregate checked specialist work | 358.45 / 325.77 / 357.92 | 119.20 / 101.50 / 110.75 |
| Response assembly | 0.094 / 0.045 / 0.066 | 0.052 / 0.046 / 0.067 |

Each request performed one retrieval, two specialist checks and ten cursor operations. Context was supplied manually in this comparison. Owner-bound facts were exercised separately through the synthetic environment lifecycle. There is no isolated owner-context timer. Six environment development cases reported 14 of 14 expected tools, no duplicate dispatch and one correct abstention. No owner data, ledger, weather or selection caching was introduced. The measured filesystem improvement reduced repeated source access while retaining fresh read-only context.

## Actual gateway

The [gateway benchmark](../.local/evaluations/phase-k5c/patched/km5cpe727a112921e/manager-benchmark.json) used a separate three-tool task. Five parallel requests, measured sequentially with internal specialist concurrency, had median 93.78 ms and maximum 103.34. Equivalent sequential calls measured 231.97 / 247.96 ms. Six multi-tool tasks with three concurrent callers all completed at median 456.19 ms and maximum 650.63. A separate routing-only HTTP case took 50.17 / 52.48 ms. The K.5B 1,829 ms median had competing native regression traffic. The direct process comparison better isolates the change.

The [matched two-tool HTTP comparison](CONTAINER_PERFORMANCE_REPORT.md) includes first-frame and completion latency. Streaming returned its first frame at median 4.62 ms. The client observed a final frame and valid complete result. Explicit cancellation received 202, unavailable and partial cases were checked, and duplicate dispatch did not increase. Network, TLS, tunnel and response scheduling are included. The data cannot isolate a precise proxy-only delay. Database time is now the largest measured component in the two-tool process. Investigate query plans on approved synthetic data before changing SQL or owner checks.

