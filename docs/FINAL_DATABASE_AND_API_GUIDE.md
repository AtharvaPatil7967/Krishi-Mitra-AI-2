# Final database and API guide

Alembic 0001 establishes the data schema. Sources connect to dated acquisitions with a checksum and collection range. Historical observations link to the acquisition and exact market, commodity, variety and grade. Price observations retain min/modal/max and reporting date. Weather snapshots hold source and hourly data. Revision 0002 adds document identities, versions, chunks with offsets, vector-to-chunk order, a serialized FAISS index, evaluation records and scheme references. The active index and mapping are validated together. Serving uses the restricted role, with reads across approved tables and inserts for weather provenance and snapshots. Migrations, imports and deletes require separate privileges. [Logical schema](DATABASE_DESIGN.md) · [Runtime grants](DATABASE_RUNTIME_ROLES.md)

| Method and path | Purpose |
|---|---|
| GET /health | Process liveness |
| GET /api/v1/health/database | Database connectivity |
| GET /api/v1/commodities, /api/v1/markets, /api/v1/varieties | Archive filter catalogs |
| GET /api/v1/markets/prices | Bounded historical observations |
| POST /api/v1/markets/forecast | Approved historical replay |
| GET /api/v1/disease/classes; POST /api/v1/disease/predict | Model classes and multipart research screening |
| GET /api/v1/weather, /api/v1/weather/rules; POST /api/v1/weather/risks | Forecast, supported rules and evaluation |
| GET /api/v1/decisions/selling/options; POST /api/v1/decisions/selling | Replay catalog and scenario comparison |
| GET or POST /api/v1/knowledge/search; POST /api/v1/knowledge/answer | Retrieval evidence |
| GET /api/v1/schemes, /api/v1/schemes/search, /api/v1/schemes/{scheme_id} | Scheme discovery and reviewed details |
| POST /api/v1/assistant/chat | Local assistant turn |
| POST /api/v1/decisions/compare; GET /api/v1/evaluation/summary | Reserved endpoints returning 501 |

On the running loopback rehearsal, PowerShell can replay the versioned historical fixture and query the reviewed corpus.

```powershell
$api = 'http://127.0.0.1:18130'
Invoke-RestMethod "$api/health"
Invoke-RestMethod "$api/api/v1/markets/forecast" -Method Post -ContentType 'application/json' -InFile 'docs/FORECAST_REQUEST.json'
Invoke-RestMethod "$api/api/v1/knowledge/search?q=potato%20irrigation"
Invoke-RestMethod "$api/api/v1/schemes/pm-kisan"
Invoke-RestMethod "$api/api/v1/assistant/chat" -Method Post -ContentType 'application/json' -Body '{"message":"What is the tomato price?"}'
```

Forecast responses expose historical origin, target, price and uncertainty status. The demo records the comparison to an actual observation through the separate price endpoint. Retrieval returns excerpt evidence and citation fields. The first assistant turn can clarify the mandi and issues an ephemeral session capability. Follow-up requests supply the conversation identifier and token from that response. Keep capability values in memory. Missing fields or unsupported exact replay may return 422. Lookups can return 404. Payload size and media restrictions return 413 or 415. Capacity rejection returns 429. Missing services and unavailable live forecasting return 503. Inspect the actual API response and request identifier on errors. [Checked OpenAPI](openapi.json) · [Contracts](API_CONTRACTS.md) · [Forecast request fixture](FORECAST_REQUEST.json)
