# Selling planner architecture

The React selling workspace opens a manual scenario from the existing simulator. The archive search can hand off a specific price observation. The finance workspace opens the same planner with the selected farm, plot and crop cycle. The four steps cover produce, destinations and costs, storage and cash, and results. The modal includes keyboard focus, a 44-pixel action target, a reduced-motion mode, and text equivalents for the allocation bars.

| HTTP contract | Behavior |
|---|---|
| `GET /api/v1/decisions/selling-planner/reference` | Looks up a selected archived observation or a confirmed-publication candidate by UUID. Returns identity, unit, dates and source provenance. |
| `POST /api/v1/decisions/selling-planner` | Calculates a manual stock scenario with optional prior crop costs. |
| `GET /api/v1/farm/cycles/{cycle_id}/selling-planner` | Returns the ledger snapshot for the authenticated owner and the supplied farm and plot. |
| `POST /api/v1/farm/cycles/{cycle_id}/selling-planner` | Reads the same owner-validated ledger and computes against its remaining stock. |

The planner code is in `backend/app/planner`. Typed contracts validate decimals, dates, units, capacities and required assumptions. Source resolution checks the selected crop, variety and grade, and rejects an observation dated after the planning date. For official prices it also checks the publication date in India Standard Time. Archive and published prices remain distinct and apply to planning-day scenarios. Farmers enter every delayed-sale price manually. Official references come from `official_mandi.latest_reported`. The zero-row view yields an unavailable result.

The farm route uses the finance module’s read-only snapshot and verifies every owned parent in the hierarchy. It returns a derived summary of reported harvests, sales, expenses, receipts, outstanding balances and budget. The browser can model some or all of the reported remaining stock. Authenticated responses inherit the API’s `no-store` policy. Mutating-style HTTP requests use the existing farm request marker and origin validation. No records are saved. Private context remains confined to these owner routes.

The API admits two simultaneous calculations per process, and sends HTTP 429 and `Retry-After: 1` when busy. It caps scenarios at six destinations, 40 whole lots, one million kg, a 90-day storage window, a 120-day buyer interval and 10–750 ms of search time. Existing HTTP intake caps JSON at 64 KiB. Typed invalid inputs return 422, insufficient owned inventory returns 409, and a calculation verification failure returns 503. A timeout reports any feasible incumbent. See [calculation rules](SELLING_OPTIMIZATION_CALCULATION_RULES.md) and [limits](SELLING_OPTIMIZATION_LIMITATIONS.md).
