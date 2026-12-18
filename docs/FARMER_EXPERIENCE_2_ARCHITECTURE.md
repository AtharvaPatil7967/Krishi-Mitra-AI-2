# Farmer Experience 2.0

The React shell groups the same FastAPI tools around planning, cultivation, monitoring, harvest, selling, finance and the next season. Home fetches a single owner-scoped overview. A farmer can select a crop cycle before opening financial summaries and environmental histories. The crop is resolved against the selected farm's owned plot list. Home reads only bounded summaries and the latest observation date. Private files remain in the existing photo workspace.

Farm selection and contextual actions live in React memory. The existing My Farm component resolves the requested farm, plots and crop through owner-scoped endpoints again before displaying a task. Add expense and Record harvest open the existing ledger editors. Reported budget, available inventory, recorded profit, water history and crop observations come from existing contracts and keep missing values visible. A financial estimate remains a calculation until the existing explicit record form is submitted.

The crop, budget, marketplace and evidence tools remain independent application services. There are no new API paths, models, databases or migrations in this phase. The app shell loads route chunks and language bundles on demand. Original URL hashes, assistant follow-ups and archive-to-selling handoffs remain supported.

See [navigation](FRONTEND_NAVIGATION_ARCHITECTURE.md), [workflow inventory](FARMER_WORKFLOW_DESIGN.md) and [execution](ENHANCEMENT_I_EXECUTION_REPORT.md).
