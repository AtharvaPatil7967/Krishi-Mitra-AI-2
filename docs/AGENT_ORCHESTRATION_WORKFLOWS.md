# Farm review requests and execution limits

| Route | Purpose |
|---|---|
| `GET /api/v1/decisions/farm-manager/capabilities` | Static allowlist, operating modes, prerequisites, evidence requirements, and execution limits. |
| `POST /api/v1/decisions/farm-manager` | Manual or research review with typed optional market, selling, profitability and budget scenarios. |
| `POST /api/v1/farm/manager/review` | Owner-validated review using explicit farm, plot and crop-cycle selection. |
| `POST /api/v1/decisions/farm-manager/cancel` | Cancel an active streamed review using its opaque capability. The uniform receipt reveals no run state. |

Both review paths return the typed final result as JSON. With `stream=true` they produce newline-delimited JSON. The first event carries the per-run cancellation capability. Subsequent events identify a tool that actually started or finished, and the final event carries structured results and proposed activities. No synthetic progress percentage is emitted.

Each run may contain at most nine distinct tools. At most three workflows are admitted per process, with up to three simultaneous jobs per review and four actual worker slots process-wide. Per-tool limits range from two to six seconds, with a ten-second workflow deadline. Operations wait within their already bounded graph for a free worker slot. No second work queue or recursive delegation is used. Typed request payloads use the application's existing JSON size limit. A dependency cycle, unknown dispatch entry or duplicate graph node fails validation. Normal routing deduplicates shared prerequisites.

Cancellation stops scheduling and discards unfinished results. An already running synchronous service operation cannot be forcibly interrupted by cancelling its Python wait. It may finish under the service's own bounds, and its worker slot remains occupied until it does. Completed results can still be returned with the cancelled or timed-out status. A stream disconnect also cleans up the per-request state. Failed dependencies prevent dependent execution. Independent tool results can still support a partial preview. There are no automatic retries.

Future scheduler integration would require a separate, owner-scoped recurrence record, explicit consent, idempotent dispatch, cancellation and retention controls. A water-risk or irrigation extension would need typed location, source observation time, units, crop stage and applicability. Neither interface currently performs requests, scheduling or external effects.
