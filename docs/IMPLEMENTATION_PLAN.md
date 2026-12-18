# Approved 14-stage implementation plan

Stage gates replace the historical calendar (archived in history/). Estimates are development effort, not promised dates. Work on one explicitly authorized stage, verify acceptance, update STAGE_STATUS.md and stop. Fresh-data-only policy applies throughout.

## Stage 1 — Audit/environment/scaffold

Acceptance: Health/connectivity/environment/build/tests verified.

## Stage 2 — Requirements/architecture/contracts/database design

Acceptance: Seven modules, typed APIs, explicit skeleton errors, PostgreSQL/source design and contract regressions verified.

## Stage 3 — Fresh acquisition/audit/preprocessing

Acceptance: New permitted acquisitions, provenance, reproducible quality pipeline and real connector capability report.

## Stage 4 — Chronological price forecasting/API

Acceptance: Leakage-free walk-forward baselines, horizon/segment MAE/RMSE, saved artifact and endpoint tests.

## Stage 5 — Licensed disease model and upload inference

Acceptance: Held-out class metrics, duplicate-safe splits, CPU model, supported/unsupported upload and abstention tests.

## Stage 6 — Weather and explainable crop risks

Acceptance: Real provider verification, cache/timeouts, cited rule triggers and offline/error tests.

## Stage 7 — Selling calculation engine

Acceptance: Unit-consistent pure calculations, missing/negative/unit edge cases and transparent assumptions.

## Stage 8 — Official agricultural and scheme RAG

Acceptance: Authorized corpus/index, traceable citations and missing/outdated context evaluation.

## Stage 9 — Hosted assistant and tool orchestration

Acceptance: Typed bounded tool execution, real multi-tool logs, prompt-injection/error tests and grounded responses.

## Stage 10 — Farmer-facing workflows

Acceptance: Responsive accessible real workflows, loading/empty/error and uncertainty states.

## Stage 11 — Integration/security

Acceptance: End-to-end journeys, secrets/upload/CORS/privacy/rate and auth controls verified.

## Stage 12 — Evaluation dashboard/QA

Acceptance: Traceable measured metrics, regressions, freshness and limitations report.

## Stage 13 — Deployment

Acceptance: Verified infrastructure startup, SSL, migrations, monitoring and recovery; report unavailable infrastructure honestly.

## Stage 14 — Final documentation/demo/handover

Acceptance: Reproducible setup, licenses, measured results and complete demo/report/presentation.

Dependencies: Stage 3 needs Stage 2 contracts and source review; 4 needs 3; 5 needs licensed fresh image acquisition; 6 needs verified weather access; 7 needs 4; 8 needs authorized fresh documents; 9 needs relevant services 4–8; 10 connects supported services; 11–14 follow integration/evaluation. Heavy dependencies only when needed. No automatic stage advancement.
