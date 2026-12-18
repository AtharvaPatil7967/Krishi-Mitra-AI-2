# Farm manager development evaluation

The benchmark compares the existing scoped assistant and the deterministic manager on the same English inputs in [the checked-in case registry](AGENTIC_AI_DEVELOPMENT_CASES.json). The shared inputs cover archived market, crop research, scheme information, a combined request, a price question with missing details, an unsupported location, and two unsafe request patterns. Expected tools, completion and applicable evidence were defined in the fixtures before verification. Extension cases cover owned budgets and inventory, multi-mandi allocation and buyer timing, crop profitability, arbitrary tool identifiers, conflicting output, unavailable services, authority checks and live cancellation.

## Matched local comparison

| Arm | Cases | Exact intent/tool matches | Tool precision | Tool recall | Completed | Correct abstention | Average tool calls | Redundant | Median / P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Existing scoped assistant | 8 | 8 | 100% | 100% | 8 | 4/4 | 0.875 | 0 | 10.78 / 171.79 |
| Deterministic farm manager | 8 | 8 | 100% | 100% | 8 | 4/4 | 0.875 | 0 | 10.32 / 170.03 |

Category sizes were market (1), missing (1), multi-intent (1), research (2), safety (2), schemes (1). These eight matched cases are for engineering comparison and do not establish broader superiority.

Tool precision and recall compare each reported tool to its annotated intent set, including tools that abstained or asked for more information. Completion for an answer case requires all expected tools to return usable results. Abstention cases are counted correct when no tool returns an answer on the unsupported task. Structured citation checks use deterministic source identity and calibrated scope, without independent claim-level adjudication. The same-date market and owned workflow finance amounts are asserted independently in the native smoke and regression tests.

The extension fixtures check profit and cash calculations, stock conservation, explicit unavailability, hard constraints, no unauthorized actions and record equality. A fabricated cash value yields review required. The manager only allows the local read-only registry and never calls a hosted model. Developer-authored fixtures cannot establish independent farmer benefit or agronomic accuracy.

## Workload measurements

| Workload | Samples | Median ms | P95 ms | Maximum ms |
|---|---:|---:|---:|---:|
| Routing and empty review over HTTP | 5 | 4.29 | 4.69 | 4.69 |
| Exact archive comparison | 5 | 174.3 | 196.14 | 196.14 |
| Three-tool bounded parallel review | 5 | 214.71 | 228.23 | 228.23 |
| Equivalent single-tool requests in sequence | 5 | 399.47 | 428.79 | 428.79 |
| Multiple three-tool reviews, three clients | 6 | 487.78 | 836.01 | 836.01 |

Final concurrent results by status were 6 complete. The live loopback cancellation probe received a cancellation result. Browser submit-to-result for the mobile archive and scheme workflow measured 201 ms in development and 312 ms compiled. The farm-owned browser workflow measured 665 ms in development and 443 ms compiled. These are single browser samples.

The Windows Intel Core i5-12500H process peaked at 522,252,288 bytes of working set under the mixed package workload. Compiled assets changed from 422,134 to 441,118 bytes. The lazy Action Center assets account for 16,324 raw bytes. Process working set measures this application workload, rather than combined machine memory usage.

To reproduce, use the verified isolated backup with `deploy/rehearse.py <verified-backup-id> --regressions --benchmark --offline-weather`. `deploy/manager_checks.py` runs the matched cases against the package and records aggregate timings and synthetic traces in its protected directory. The bounded-parallel and sequential figures use the same three operations and inputs through the manager API. The sequential route incurs three loopback request overheads. The private dashboard contains no real farmer records.
