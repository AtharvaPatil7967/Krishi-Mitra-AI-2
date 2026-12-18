# Market intelligence architecture

The farmer workspace separates archived prices, latest reported prices, historical replay, price outlook, market comparison and profitability scenarios. It keeps the original archive and published-only price routes. Archive comparisons require the same crop, variety, grade, unit and observation date and return gaps when either market lacks an exact observation.

| Route | Contract |
|---|---|
| GET `/api/v1/markets/archive-series` | Paged exact archive series with dates, record counts, price units and approved historical replay horizons. |
| POST `/api/v1/markets/outlook` | Calculates the requested calendar horizon from today's India date. Accepts 1, 3, 7, 14 or 28 days, or an exact date that resolves to one of those horizons. Returns the archive date and a typed unavailable result. |
| GET `/api/v1/markets/archive-comparison` | Returns two same-date archive records and their second-minus-first difference when both records exist. Each record carries its own source and retrieval date. |
| GET `/api/v1/farm/cycles/{cycle_id}/market-context` | Authenticated financial projection with recorded cost, sales, budget, payment and inventory values. |

Historical replay retains the pinned registry, exact model versions, date validation and existing result shape. The dedicated outlook response has no prediction or interval field. It does not publish a date as an issue in the prospective ledger. Latest reported prices still read the official publication view. The research model evaluation contract is the protected, hashed snapshot and its tables. Farmer routes cannot read the research artifacts.

The study reads the archive in a repeatable-read read-only transaction. Candidate models, predictions and checksums are stored under the protected local evaluation directory. The private operator viewer renders replay evidence, exact-series results, interval bands and readiness. No dev migration is needed for the market routes. Financial routes use the existing finance schema where installed, including through the isolated package rehearsal.

[Feature engineering](FORECAST_FEATURE_ENGINEERING.md) · [Model limitations](FORECAST_MODEL_LIMITATIONS.md) · [API schema](openapi.json)
