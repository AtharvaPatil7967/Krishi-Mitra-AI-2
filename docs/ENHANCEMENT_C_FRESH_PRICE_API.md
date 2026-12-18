# Phase C latest reported price API

The new public read boundary is `GET /api/v1/markets/latest-reported`. It currently returns HTTP 503 with the standard error envelope and code `OFFICIAL_PRICES_UNAVAILABLE`. It makes no upstream request, accesses no diagnostic storage and does not query the historical archive. OpenAPI adds this 503 route. The former 22 paths and contracts are preserved.

After a reviewed publication migration, a success contract can accept an exact approved series and return the latest published revision with provider/resource, state and district, market, commodity, variety and grade, Decimal minimum/modal/maximum prices, verified unit, observation date, retrieval time, source link, publication state, freshness and limitations. Keep no-match and source-unavailable responses explicit. Provider access health and observation age are independent. The India observation calendar and a reviewed cadence govern age and delayed status. A bounded failed refresh never verifies continuous coverage.

The historical archive and historical replay retain their existing endpoints and purpose. There is no public ingestion interface or publication toggle. [API contracts](API_CONTRACTS.md) · [Database plan](ENHANCEMENT_C_INCREMENTAL_INGESTION.md)
