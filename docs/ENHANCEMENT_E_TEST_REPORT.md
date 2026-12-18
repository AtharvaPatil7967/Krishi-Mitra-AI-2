# Phase E verification

## Coverage

The integrated Windows rehearsal uses CPython 3.13.18, one API worker and a disposable loopback PostgreSQL cluster restored from the reviewed backup. Final rehearsal `dbadf2c0272848a093e438d18adf166f` verified the 224-file manifest and stopped the API and cluster cleanly. It checks the packaged same-origin frontend, restricted runtime login, denied writes and schema changes, the allowed weather snapshot write, startup and restart, and representative workspace requests. No rehearsal mutations target the development database.

| Suite | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Full isolated backend | 237 | 0 | 0 |
| Development Edge farmer browser | 31 | 0 | 0 |
| Compiled Edge farmer browser | 31 | 0 | 0 |
| Historical private report Edge | 3 | 0 | 0 |
| Newly rendered private Phase D evidence Edge | 4 | 0 | 0 |

The farmer suite runs 14 axe checkpoints per build mode. They cover Overview, market filters, price chart/table, historical replay, leaf upload and actual result, weather charts and table, selling form and result, research results, expanded scheme details, and assistant conversation, reset and a synthetic error. Both modes completed all 14 checkpoints without detected violations. No automatic rule suppressions were introduced.

The three new recovery cases in each farmer suite exercise an interrupted market selection with an out-of-order response, browser offline followed by real research retry and mobile keyboard focus. The existing weather, leaf, assistant, selling and knowledge checks exercise controlled delays and errors. Real local journeys cover data and model results. The layout test covers six modules at eight viewport widths and two dimensions with 200% root text size.

## Other release checks

TypeScript and production frontend build passed. Python `pip check`, Node dependency tree inspection, Git ignore policy and the sensitive-file scan passed. OpenAPI matched the checked-in 22 paths exactly. The active vision artifact manifest passed integrity checks. The forecast verification exercised 120 artifact round-trips and 20 series/horizon cases, and the live path returned its expected unavailable status. The isolated suite covers FAISS and citation verification, local assistant session isolation and reset, and backend request guardrails.

The first browser run caught two flaws in the new tests. Exact market selectors used label matching where role matching was appropriate, and the keyboard check tabbed before the lazy form was ready. The first run against the private derived snapshot also exposed a test that assumed release readiness was the last section. The updated checks explicitly wait for the form and navigate to the release section. Historical source reports were preserved.

[Accessibility](ENHANCEMENT_E_ACCESSIBILITY_AUDIT.md) · [Network recovery](ENHANCEMENT_E_NETWORK_TESTS.md) · [Private dashboard](ENHANCEMENT_E_DASHBOARD_CONSISTENCY.md)
