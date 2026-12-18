# Selling planner evaluation

Evaluated on 16 December 2026 IST using Windows and an Intel Core i5-12500H, with Python 3.13.18 and SciPy 1.17.1. `scripts/evaluate_selling_planner.py` regenerates the independent study and its private aggregate benchmark. The study makes no database requests.

| Measured check | Result |
|---|---:|
| Seeded finite reference problems | 60 |
| Exact exhaustive agreement | 60 of 60 |
| Independent SciPy MILP agreement on optimum value or infeasibility | 60 of 60 |
| Feasible and infeasible reference cases | 54 and 6 |
| Constraints independently asserted on reported benchmark plans | 270 |
| Additional seeded shared-cap, retention and cash cases in backend tests | 38 |

MILP and the independent Cartesian reference cover integer-paisa models with binary fixed charges. Additional tests verify half-up rounding, kg/quintal conversion, storage loss and charge timing, zero quotes, full spoilage, negative estimated profit, capping across dates, and both timeout cases. The two-owner PostgreSQL case verified a combined 150 kg harvest, 130 saleable kg, 30 sold kg and 100 kg available. After planning, stock, expenses, sales, buyer payments and transaction results matched the pre-request snapshot. A forged parent returned 404, a valid unauthenticated call 401, a disallowed origin 403 and excessive stock 409.

A synthetic 100 kg illustration routed 40 kg to an immediate buyer and 60 kg to a delayed sale, producing estimated proceeds of ₹1,600 and cash of ₹400 by day zero. Extending buyer payment time preserved eventual net proceeds while causing the cash constraint to fail. The private compiled browser exercised this same calculation with reduced motion, keyboard focus and accessible text at 360 CSS pixels.

| Destinations and dates | Runs | Median total planner calculation | Median search | Proven optimal |
|---|---:|---:|---:|---:|
| 1 | 9 | 0.907 ms | 0.062 ms | 9 |
| 3 | 9 | 2.109 ms | 0.097 ms | 9 |
| 6 | 9 | 3.703 ms | 0.133 ms | 9 |

The equal-price stress case used six alternatives and 40 lots. Its 10 ms search budget produced a timeout at 10.13 ms and a feasible checked incumbent. Peak working set for the Python benchmark process during timing was 83,955,712 bytes. The packaged API peaked at 585,175,040 bytes during the full mixed-workload rehearsal, including model loading and workflow smoke. Median search excludes input validation, precomputing route costs, and preparing the response.

Eight loopback requests from four synchronized workers produced four time-limited results with verified incumbents and four HTTP 429 responses with a retry hint. An ordinary scenario immediately after the pressure test returned an optimum. Accepted requests took 194–203 ms. The focused package browser measured 400 ms to a focused planner and 134 ms from submit to result at 360 CSS pixels in one observed run. These measurements are local engineering evidence. No real-farm outcomes, network-device performance or commercial deployment behavior were measured.

The [execution report](ENHANCEMENT_G_PART2_EXECUTION_REPORT.md) records the build, release compatibility, private operator regression and data-integrity checks.
