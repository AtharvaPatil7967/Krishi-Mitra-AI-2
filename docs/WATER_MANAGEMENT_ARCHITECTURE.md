# Private water management records

Migration `0006` adds two private PostgreSQL streams under `farm_environment`. Irrigation rows hold the application date, normalized litres, original unit and quantity, application method, optional duration and farmer-reported rain, costs and notes. One row belongs to one owned crop cycle and its parent plot and farm. Summaries use matching visible records across the selected period. Reports can be filtered and paged.

Irrigation and crop observations share the existing farm session, per-request owner scope, CSRF checks and forced database row-level security. Each stream has a per-owner 1,000-record cap. Create requests use a UUID plus a content digest for idempotent retries. A bounded owner-level transaction lock serializes writes and quota checks. Corrections require a reason and expected revision. Original dates and observation follow-up links are immutable. Archive hides a record from active views and prevents further correction. These rows retain the current fields and last correction reason, rather than a complete ledger of historic field values.

Independent water resource inventories, equipment monitoring, sensors and automatic ledger posting remain outside the working scope. Farm state, cultivation and finance keep their existing data ownership. Only the disposable rehearsal is authorized to use `0006`.
