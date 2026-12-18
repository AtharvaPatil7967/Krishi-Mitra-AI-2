# Farm financial evaluation

16 December 2026 · Synthetic local workload

## Correctness

The package runs a reproducible loopback workload on one synthetic crop cycle. Five batches each revise a budget, enter an expense, record a harvest, add a sale and payment, list transactions, read the summary and run a manual scenario. Each batch harvests 105 kg with 5 kg damaged and sells 60 kg at ₹50 per quintal. It books ₹25.00 in paid expenses and ₹12.00 received. The independently derived results per batch are 40 kg of remaining stock, ₹30.00 gross, ₹5.00 interim profit, ₹18.00 receivable and −₹13.00 cash flow. The package checks all five cumulative totals.

Seven backend finance tests cover expense and budget revisions, date and category filters, exact unit and paisa conversion, zero or unavailable denominators, partial and fully paid sales, reversed payments, loss and opening stock, invalid or unauthorized inputs, rollback, repeated requests, concurrent sales and cross-owner access. The browser finance flow checks budget re-entry, expenses, harvested and remaining stock, a partially paid sale, settlement, manually entered scenario assumptions, keyboard focus, axe rules, reduced motion and horizontal fit at 360 CSS pixels. The private dashboard uses aggregate evidence.

## Local timings

The regression package used the pinned CPython 3.13 CPU environment, Edge and PostgreSQL 16 on the Windows 11 i5-12500H laptop. One API worker served loopback traffic. Database timings below are execution round trips on an already-open connection. HTTP sign-in includes all stages. Password verification used the configured scrypt parameters with synthetic credentials, and timings do not establish production capacity.

| Operation | Samples | Median ms | Maximum ms |
|---|---:|---:|---:|
| Add expense | 5 | 12.47 | 15.99 |
| List transactions | 5 | 11.98 | 22.20 |
| Record harvest | 5 | 12.15 | 16.94 |
| Record sale with charge and first payment | 5 | 16.62 | 32.63 |
| Revise budget | 5 | 13.96 | 19.88 |
| Read financial summary | 5 | 15.36 | 27.56 |
| Calculate scenario | 5 | 16.63 | 19.62 |
| Load overview and recent transactions in parallel | 5 | 20.43 | 34.81 |
| HTTP sign-in | 4 | 3445.62 | 3707.14 |
| Credential lookup SQL | 3 | 5.31 | 6.19 |
| Password verification | 3 | 3476.16 | 3626.80 |
| Session creation SQL | 3 | 8.44 | 9.05 |

Eight concurrent summaries completed with four workers in 30.54–150.23 ms each. The prior farm-state overview median was 13.44 ms for a different endpoint. Sign-in measured 3.45 s compared with 3.38 s in Phase F Part 1. A 3.48 s median for password verification accounts for most of the measured time. The isolated database probes measured 5.31 ms for credential lookup and 8.44 ms for session creation. The probes used separate samples, so these component medians cannot be subtracted from an individual sign-in. The hash settings were preserved.

The final package reached readiness in 9.86 s and 10.29 s after restart. API peak working set was 489.7 MiB. The PostgreSQL postmaster peaked at 23.9 MiB, excluding worker processes. Its configuration used 128MB of shared buffers and 4MB work memory. The frontend build was 352,136 bytes uncompressed, 27,589 bytes more than Phase F Part 1 (8.5%). The phase adds a lazy finance chunk. Dashboard timings measure the network requests and exclude browser rendering and cellular latency.

The prior smoke rehearsal crossed a host availability gap during restart. That wall-clock timing was excluded. Independent field usability and OCR accuracy remain unmeasured. [Execution report](ENHANCEMENT_F_PART2_EXECUTION_REPORT.md)
