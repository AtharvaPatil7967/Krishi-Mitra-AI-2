# Financial API contracts

All routes below use the existing local farm cookie and prefix `/api/v1/farm`. The cycle prefix is `/cycles/{cycle_id}/finance`. POST and PUT require an allowed Origin and `X-KM-Farm: 1`. Ledger mutations accept a client-generated `request_id` UUID and return a record identifier and revision after commit. A retry with the same cycle, UUID and body returns the original receipt. A changed command with the same UUID returns HTTP 409. The calculation route is read-only and takes scenario assumptions.

| Relative route | Operations |
|---|---|
| `/budget` | GET revision history and POST a revision. Supply current `expected_revision`, or zero for the first allocation. |
| `/expenses` | GET current records with category and date filters, POST an expense. |
| `/expenses/{expense_id}` | GET current version, PUT an audited correction. |
| `/expenses/{expense_id}/history` and `/expenses/{expense_id}/reverse` | GET history and POST reversal with reason and expected revision, respectively. |
| `/harvests` and `/inventory` | GET stock history and POST a harvest, opening or loss event. GET inventory totals. |
| `/sales` | GET sales with current charges and payment status. POST a sale with optional charges, linked expenses and first payment. |
| `/sales/{sale_id}/payments` | GET payments including reversal history, POST a payment. |
| `/payments/{payment_id}/reverse` | POST audited reversal with reason. |
| `/transactions` | GET mixed history, optionally limited to a kind and date range. |
| `/summary` and `/context` | GET deterministic totals or a narrow owner-authorized projection. |
| `/scenario` | POST manual profitability and recovery assumptions. Results stay outside the ledger. |
| `/farms/{farm_id}/finance/summary` | GET farm-wide monetary amounts across owned crop cycles. Uses the farm prefix directly. |

List routes default to 30 entries and take a limit of 1 to 100 and offset up to 100,000. Date filters are inclusive. Original and normalized units are represented explicitly. Decimals are returned as strings. Invalid fields produce 422, stock, payment and revision conflicts produce 409, and unknown or unowned records produce the same 404. An absent or expired session produces 401. The versioned schema has 53 paths. The previous 38 path definitions and every existing model definition matched during regeneration. [OpenAPI](openapi.json)
