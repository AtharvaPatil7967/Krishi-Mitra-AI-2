# Crop profitability planner architecture

The planner is an unsaved workflow inside **My Farm**. A manual calculation uses entered land and budget. A plot or finance entry point opens the same workspace with server-verified ownership and separately selected current and historical crop cycles. The API reads ledger balances and crop-cycle commitments in a repeatable-read, read-only transaction. It uses the existing five-crop farm taxonomy.

| Entry point | Behavior |
|---|---|
| `POST /api/v1/decisions/crop-profitability` | Compares up to five manual crop scenarios using typed amounts and resource limits. |
| `GET /api/v1/farm/plots/{plot_id}/crop-profitability` | Returns the selected plot, land commitments, optional current ledger and up to three chosen historical crop cycles. |
| `POST /api/v1/farm/plots/{plot_id}/crop-profitability` | Re-reads owned context before comparing. Supports an entered or recorded remaining budget. |
| `POST /api/v1/decisions/budget-aware` and `POST /api/v1/farm/plots/{plot_id}/budget-aware` | Run the local evidence and constraint workflow. The owned version validates the selected plot and any crop cycles. |

The React dialog has season and capacity inputs, itemized crop assumptions, and separate financial, resource and evidence results. It supports exact archive selection and confirms any published price through Phase G Part 2’s published-only reference route. A historical price is labeled as a what-if assumption. Projected future prices come from farmer input or a deliberately selected observed historical/published price used as a scenario assumption.

Backend code lives in `backend/app/cultivation`. It reuses the finance ledger’s Decimal arithmetic, farm area conversions, owned SQL session and published mandi boundary. Current/previous recorded economics are displayed for review. Only the explicitly selected remaining current-season budget can replace the manual budget input. No crop-cycle, expense, stock, sale or payment writes are available through these endpoints. No new schema or dependencies are required.
