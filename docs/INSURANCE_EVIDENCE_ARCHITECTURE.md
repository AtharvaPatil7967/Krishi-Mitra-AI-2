# Private damage evidence

In My Farm, open a plot and crop cycle, then choose **Damage evidence**. The workspace loads on demand. A farmer records a date range, a description, a reported category and an optional area in square metres. The backend checks sowing date, current local date and cultivated area before saving.

Migration 0007 adds `farm_environment.damage_events`. The record contains the owner, cycle, UUID, idempotency key, creation time and validated selections. Composite keys bind the cycle to its owner. Forced PostgreSQL row security and authenticated parent checks protect reads and writes. The runtime receives SELECT and INSERT. To revise a damage description, the farmer currently creates another event. A populated downgrade raises an exception.

Only explicitly chosen observations, private JPEG derivatives, irrigation records, current expenses and harvests enter the report. An optional pinned Pune forecast replay requires a matching district, state and overlapping original target dates. Only overlapping hours are included. The weather source describes a grid forecast. Farm measurements require their own evidence.

The API lives under `/api/v1/farm/evidence/{farm_id}/{plot_id}/{cycle_id}`. GET lists events, POST creates one, and GET `/candidates` pages through dated source IDs by kind. An event has a read-only preview and a separate reviewed export. Request IDs support retrying identical creates. The service limits selections to 30 including up to four photographs per event and limits each owner to 1,000 events.

