# Phase G Part 3 execution report

**16 December 2026 IST**

Delivered a stateless crop profitability planner and a deterministic budget-aware research workflow in **My Farm** and **Finance**. The original database remains on revision `0004`. Owner-linked finance, privacy, and rollback checks ran against a separately restored `0005` database.

## Starting state

The prior package recorded 445 passing test executions and exposed 60 OpenAPI paths. A read-only check found 35,479 archived observations, zero published official mandi observations, and zero farmer accounts in the original database. The archive content fingerprint was `6ef06048a74737cec0942db073f1e28f`. The active FAISS payload contained 20 indexed passages.

## Implementation

- Compare up to five scenarios from the existing tomato, potato, onion, cabbage and brinjal taxonomy. The planner handles fractional land, unit-checked quantities and prices, itemized assumptions, break-even, budget shortfall, proceeds, profit, ROI and nine sensitivity cases.
- Check land, water, labour, storage and investment separately. A missing input stays unknown. The planner reduces available plot area when a planned or active cycle overlaps the season. It only compares individual alternatives. Multi-crop allocation was deferred because reviewed crop compatibility and resource coefficients are unavailable.
- Select a current or previous owned crop cycle to inspect recorded budgets, cultivation expenses, past harvest, sale and outstanding buyer amounts. The current remaining budget can be used explicitly. The compared option keeps its own costs and does not reuse past financial outcomes.
- Enter an assumed mandi price or explicitly confirm an exact recorded reference. The backend checks crop, variety, grade, date and official publication eligibility. No live forecasting, published-source updates or automatic sale actions were introduced.
- The local budget workflow checks reviewed evidence before costs. The verified comparisons cover tomato mulch in Chhattisgarh and potato irrigation in Rajasthan as research references. The workflow also returns applicable research and reviewed scheme records, guards against unsupported treatment and prompt-override questions, and fails closed when evidence is mismatched or unavailable.
- React presents a focused, stepwise modal with budget and profit graphics, text equivalents, source citations, expandable expense details, loading feedback and reduced-motion styling. An unsaved result stays separate from the ledger.

## Verification

| Suite | Passed |
|---|---:|
| Backend | 311 |
| Development browser | 44 |
| Compiled browser | 44 |
| Private operator reports | 79 |
| **Total** | **478** |

The previous baseline used the same suite groups and counted 445 executions. The final protected operator report passed 12 checks, including its new crop and budget section and offline rendering. TypeScript, Vite, the packaged market and agricultural workflow, the restricted PostgreSQL upgrade and rollback checks, and the credential scan passed. The verification inspected 883 candidate, compiled, package and private evidence files for configured credentials. The package contained 257 verified files.

The four new paths bring the API to 64 paths, preserving the previous 60 paths and their component contracts. Read-only comparison verified all 35,479 original records, the historical forecast artifacts, the active FAISS payload and the research-only vision checkpoint. Native smoke checked exact and incompatible mandi inputs, research matches and unsuitable questions, credentials, bounded request handling, permitted runtime reads and required rollback behavior.

Initial implementation verification caught an overly narrow TypeScript expense-label mapping. The corrected interface accepts all named expense categories. The first focused browser probe started during the package’s deliberate restart and lost two connections. The same checks passed against the ready private package. An archive browser probe found that a recent-observation default hid older FAQ records. The picker now offers exact variety, grade and observation-date filters, with an end-to-end regression case. The full suite and separate package smoke results are recorded above.

## Remaining boundaries

There is no independent evidence of better farm outcomes, plot-level suitability, crop compatibility or validated Hindi/Marathi agronomy. The published official mandi view is empty. Farm finance on the original cluster requires separate authorization for migration `0005`. Phase D Part 3 remains a separate authorization.

[Crop planning architecture](CROP_PROFITABILITY_ARCHITECTURE.md) · [Calculation rules](CROP_PROFITABILITY_CALCULATION_RULES.md) · [Budget-aware architecture](BUDGET_AWARE_AI_ARCHITECTURE.md) · [Evaluation and workload measurements](BUDGET_AWARE_AI_EVALUATION_REPORT.md) · [Limitations](AGRICULTURAL_DECISION_LIMITATIONS.md)
