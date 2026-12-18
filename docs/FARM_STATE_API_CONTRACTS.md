# Farm state API contracts

All paths below start with `/api/v1/farm`. Sign in on the same local browser and include credentials with requests. Mutations require an approved `Origin` and `X-KM-Farm: 1`. Requests use JSON. Server-issued UUIDs identify records. The application resolves account ownership only from the session.

| Route | Operations |
|---|---|
| `/auth/register`, `/auth/login`, `/auth/logout` | POST. Registration acknowledges with 202, login starts a session, logout invalidates it. |
| `/account` | GET own profile, PUT editable profile fields and current revision. |
| `/overview` | GET profile, recorded active area, counts and up to 12 current and 12 recently completed cycles. |
| `/farms` | GET list, POST create. The account holds up to 30 total farm records, including archived farms. |
| `/farms/{farm_id}` | GET, PUT. |
| `/farms/{farm_id}/plots` | GET list, POST create. Limit 40 total plots per farm, including archived plots. |
| `/plots/{plot_id}` | GET, PUT. |
| `/plots/{plot_id}/cycles` | GET with limit 1–100 (default 50) and bounded offset, POST create. |
| `/cycles/{cycle_id}` | GET, PUT with revision and lifecycle status. |
| `/farms/{farm_id}/archive`, `/plots/{plot_id}/archive`, `/cycles/{cycle_id}/archive` | POST with the current revision. |
| `/context/{farm_id}` | GET optional `plot_id` and `cycle_id`. Provide the complete parent chain for a cycle. Returns selected records and provenance. |

Create routes return 201. Edits and archives use an optimistic revision and return 409 on a stale write, a conflicting name or state, or a record limit. Unauthenticated requests return 401. Invalid write origin returns 403. Unknown and other-owner record IDs return the same 404. Request validation returns 422. The local auth limit returns 429, and an unavailable or unsafe database connection returns 503. Decimal responses use JSON strings. Crop age uses calendar days in Asia/Kolkata. Future sowing produces null age and completed cycles use the completion date as their age reference.

The canonical crop identifiers are `tomato`, `potato`, `onion`, `cabbage` and `brinjal`. A planned cycle can activate on or after sowing. An active cycle can complete. A farmer can archive any unarchived cycle. Supported language preferences are `en`, `hi` and `mr`. Full typed parameters and responses are in the versioned API schema.

[OpenAPI schema](openapi.json) · [Architecture](FARM_STATE_ARCHITECTURE.md)
