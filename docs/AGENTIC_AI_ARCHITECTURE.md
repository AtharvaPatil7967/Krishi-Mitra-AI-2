# Farm manager architecture

Phase D Part 3 adds an on-demand, deterministic workflow to the existing FastAPI and React application. Each specialist is a typed local adapter. The assistant chat retains its current Stage 9 and Phase D Part 2 behavior, session boundary and provider contracts. The farm review routes have no model transport. They remain deterministic with the existing gateway disabled, unavailable, or configured separately.

The owner route authenticates and validates the explicit farm, plot and crop-cycle hierarchy before starting the stream. It builds a narrow projection without account identity, contact information or private notes in the response. Where relevant the finance specialist reads the owner ledger once, then passes the same validated quantity and finance snapshot to the selling calculation. The crop planner checks the current plot commitments and its selected budget against the shared facts. The remaining specialists use approved local records and caller-provided assumptions. No tools issue internal HTTP calls.

The scheduler produces an acyclic graph from deterministic intent routing, explicit check selections and provided scenarios. Independent reads can run together. Dependent selling waits for its owned finance snapshot, and crop profitability waits for owned plot context or for finance when using a remaining budget. The planning stage verifies task results and converts them into proposed review activities. Typed financial results, evidence and statuses drive the display directly.

The approved published-price view, historical market rules, active FAISS snapshot and research-only vision checkpoint retain their existing boundaries. The manager cannot invoke weather or irrigation actions. [Registry](AGENT_TOOL_REGISTRY.md) · [Execution and limits](AGENT_ORCHESTRATION_WORKFLOWS.md)

## Phase H environmental review

The short-lived environmental workflow uses the original bounded worker pool, dependency graph validation, NDJSON progress and opaque cancellation receipt. The two environmental tools use local adapters. Each review keeps the existing application deadline of ten seconds, cap of three concurrent reviews, cap of three simultaneously running tools per review and shared four worker slots. The preview can show a partial response and the reason for skipped dependants. Cancelling ends delivery and stops dispatch of pending work. Running read-only work remains inside the bounded executor until it returns.

Reviewed research uses the approved local index and existing applicability filters. The linked health tool passes recent dates, condition categories and photo presence to the result renderer. It does not send reports to an external model or interpret uploaded image content. Preview creates no recurring job, alert or irrigation activity.
