# Phase G Part 3 evaluation

Engineering fixtures use synthetic quantities, prices and owner accounts. Production research excerpts come from the existing approved FAISS snapshot. The fixtures measure numerical and service behavior. Independent agronomic quality and farmer outcomes have yet to be measured.

| Evaluation | Coverage |
|---|---|
| Seeded Decimal reference | 48 independently computed harvest, saleable weight, revenue, profit and budget/resource expectations |
| Explicit finance edge cases | Fractional acre conversion, unit rejection, zero investment, zero quantity, negative profit, cost omission and unavailable price |
| Deterministic sensitivity | Nine cases per crop, including combined lower price and yield and increased cultivation costs, transport and storage loss |
| Hard constraints | Water, labour, budget, storage and overlapping committed land; zero violations in tested feasible scenarios |
| Grounded question workflow | Two exact named study comparisons, scheme directory reference, missing inputs, over-limit options, rejected region, uncovered cabbage storage, chemical-treatment and instruction-override abstentions |
| Source unavailable | Verified local deterministic fallback under a simulated reviewed-index failure |
| Two-account owner isolation | Cross-account plot, cycle, historical economics, budget context and question access denied; forged parent and origin rejected |
| Financial and record integrity | Before and after owner ledger, sale, transaction and crop-cycle reads matched exactly |
| Package and accessibility | Original archive and model hashes, 60 previous paths, deployment-role permissions, browser focus and reduced motion, small-screen calculation and source views |

The independent numerical oracle uses Decimal arithmetic calculated separately from the application’s response builder. Runtime has no multi-crop solver because the reviewed data cannot support joint allocations.

Measurements used the Windows CPU package on the Intel Core i5-12500H. Reproduce the loopback checks with `deploy/rehearse.py <verified-backup-id> --regressions --benchmark`. The native job runs from a private restore, and `deploy/cultivation_checks.py` generates its aggregate measurements.

| Workload | Samples | Median ms | Maximum ms |
|---|---:|---:|---:|
| Five-crop Decimal and sensitivity calculation | 15 | 3.804 | 7.117 |
| Five-crop comparison with reviewed retrieval over HTTP | 5 | 192.61 | 233.293 |
| Scoped knowledge retrieval over HTTP | 5 | 37.941 | 42.016 |
| Budget question over HTTP | 5 | 71.751 | 84.116 |
| Concurrent five-crop comparisons, 4 workers | 8 | 743.076 | 883.254 |

All concurrent requests returned HTTP 200. The mixed-workload package, including existing model workflows, peaked at 523,362,304 bytes of process working set. Compiled frontend size rose from 387,306 to 422,134 bytes. Planner JavaScript and CSS accounted for 33,293 raw bytes. The small-screen submit-to-result checks measured 309 ms in the development suite and 279 ms in the compiled suite. These are local measurements.

The private dashboard displays aggregate coverage and latency. It is generated from local synthetic tests and published source metadata. It contains no real farmer records.
