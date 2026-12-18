# Integrated evaluation · 17 December 2026

The disposable package runs deploy/environment_checks.py and deploy/readiness_checks.py against the same synthetic owner. Tests register and sign in, save Marathi preferences, create a farm and plot, run a tomato profitability scenario, create a cycle, set an INR 500 budget, record INR 20.50 seed expense, calculate water, post 500 litres of irrigation, add a photo observation, read its tagged series, harvest one quintal, verify 100 kg available, retrieve a dated historical reference and run manual and collective selling calculations.

The historical reference is independently labeled as an archived what-if. It does not automatically replace the owner's sale price. The collective calculation uses the current recorded quantity plus 3 kg manual stock. Planning leaves the financial summary unchanged. Posting 60 kg at INR 10/kg and recording INR 400 payment yields 40 kg inventory, INR 200 outstanding and INR 579.50 recorded profit. The next group simulation reads 43 kg. Identical harvest, irrigation and payment request IDs return identical receipts. The same account selects the expense, irrigation and JPEG for a report, verifies the checksum, reviews and exports, runs Action Center checks, logs out and signs in again. The preview, balance and language survive reauthentication. Session expiry, interruptions, cancellation, stale evidence, wrong-parent, ownership and simultaneous writes have separate regression fixtures. The lifecycle uses the packaged HTTP API with complementary browser tests.

## Local HTTP sample

Each row contains five successful calls and zero errors. Nearest-rank P95 equals the maximum for five observations. Reauthentication includes logout, a denied read and login. Home measures the authenticated overview API. Three workers completed six additional summary requests. This is a bounded local workload.

| Operation | Median ms | P95 and maximum ms |
|---|---:|---:|
| Home | 10.71 | 12.37 |
| Reauthentication | 1751.45 | 1908.44 |
| Financial summary | 14.44 | 15.11 |
| Profitability | 23.19 | 28.67 |
| Selling planner | 6.50 | 6.91 |
| Collective logistics | 9.96 | 12.17 |
| Irrigation | 2.07 | 2.14 |
| Knowledge | 17.81 | 19.65 |
| Environmental Action Center | 16.05 | 18.23 |
| Reviewed evidence export | 11.92 | 19.86 |
| Observation series | 10.55 | 11.34 |

The separate 100-solve CPU experiment with 20 participants and 200 trips took 125 ms process CPU time. Wall-clock median was 1.33 ms, P95 1.98 ms and maximum 2.79 ms. All 150 independent small-case comparisons passed. API peak working set was 531,857,408 bytes, PostgreSQL postmaster peak 25,079,808 bytes excluding workers, shared buffers 128 MB and work memory 4 MB. Startup and restart readiness took 8.27 and 7.70 seconds. Host scheduling, concurrent local workloads and the small samples limit generalization.

The browser suite exercised core labels, token parity, language persistence, keyboard focus, reduced motion, date and INR formatting, mobile widths, evidence photos and accessibility scans. English remains the fallback for specialized guidance. Independent language, assistive technology and accessibility review is outstanding. [Performance details](FRONTEND_PERFORMANCE_REPORT.md)

