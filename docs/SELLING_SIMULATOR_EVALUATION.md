# Stage 7 execution report

**Complete for Manual What-If and Historical Replay.** The simulator uses deterministic Decimal calculations in Python. React collects explicit quantities, prices or replay selectors, and cost and loss assumptions, then renders the validated API response. The responsive UI shows gross revenue, cost breakdown, estimated net proceeds, the signed difference, break-even and a five-row sensitivity table. Its service failure state supports retry.

## Financial verification

The hypothetical 100-quintal fixture verified 95 quintals remaining, gross proceeds of INR 200,000 and INR 209,000, and estimated net proceeds of INR 196,000 and INR 194,000. The difference is INR −2,000 and break-even is approximately INR 2,221.05 per quintal. Tests also cover negative net proceeds, zero prices, ties, 100% loss, fractional kilograms, decimal limits, negative break-even and a missing explicit cost. See SELLING_SIMULATOR_CALCULATIONS.md for the formulas, units and rounding.

## Replay verification

A read-only API check used one eligible held-out origin from each of the 11 supported combinations. All 11 returned HTTP 200 with the real PostgreSQL observation and saved forecast. The check asserted the exact starting date and the stale source marker for every combination. The preserved Stage 4 gate continues to reject a withheld horizon, unsupported exact IDs and unrecorded origins.

For tomato, Pune (Pimpri), Local, FAQ, the real 6 October 2024 observation was INR 3,750 per quintal. The replay predicted INR 3,750 for 7 October 2024. Applying the fixture's hypothetical quantity and costs gave INR 371,000 and INR 341,250 in estimated net proceeds, a difference of INR −29,750 and a break-even future price of INR 4,063.16. The expenses and quantity in this calculation remain assumptions.

## Test results

| Check | Result |
|---|---|
| Isolated PostgreSQL backend regression suite | 127 passed in 10.26 s, including 31 selling cases |
| Playwright production-path and regression tests | 18 passed in 29.9 s, including three selling workflows |
| TypeScript and production bundle | Passed using npm run build |
| Historical API smoke across the active registry | All 11 combinations returned 200 with archived observations |
| Stage 4 artifact verifier | 120 artifact round trips and 20 series/horizon checks passed |

The browser verified the manual fixture at 360 px, historical replay against real local artifacts and PostgreSQL, and a simulated 503 followed by successful retry. The first replay display assertion caught trailing decimal zeros in the quantity. The UI now formats quantity without insignificant zeros, and the full suite passed after the fix. The backend retains the existing Starlette HTTPX deprecation warning.

## API and files

The selling API implements POST /api/v1/decisions/selling and GET /api/v1/decisions/selling/options. Invalid inputs and unsupported selections return 422, missing observations 404, inconsistent observations 409, and service outages 503. The Stage 2 decisions/compare stub keeps its existing behavior. The simulator needs no migration or dependency change.

- Added backend/app/schemas/selling.py, backend/app/services/selling_service.py and backend/tests/test_selling.py.
- Updated the v1 router, forecasting service, market service and contract regression checks.
- Added frontend/src/components/SellingPanel.tsx and frontend/tests/selling.spec.ts. Updated App.tsx and styles.css.
- Added this report, calculator and architecture notes, and ENHANCEMENT_BACKLOG.md. Updated API_CONTRACTS.md, openapi.json, STAGE_STATUS.md and README.md.

## Limits and handoff

Price sensitivity varies future price only. Loss, storage and other expenses are explicit assumptions and can be edited. Historical evidence is limited to the active registry and has no calibrated intervals. Live market-price acquisition and verified current selling guidance remain unavailable. Simulations are computed per request. Stage 8 remains a separate authorization for the agricultural and scheme knowledge base.

