# Krishi Mitra AI 2.0 · technical handover

**18 December 2026 · km-ai-2.0-k6-rc1 · supervised local demonstration**

## The agricultural problem

A farmer may have a dated wholesale quote, input receipts, a planned harvest, a photo and a buyer's partial payment in separate places. The highest quoted price may leave less cash after transport. Recorded profit can be positive while cash flow is negative. A confident disease label can also be wrong under field conditions. The design goal is to help an operator inspect these distinctions in one crop-cycle context.

Standalone price bulletins, spreadsheets, irrigation calculators and classifiers each solve part of that workflow. This implementation connects a manually maintained digital twin to transparent scenarios, dated evidence and explicitly limited research tools. There has been no comparative user study.

## Design and implementation

React provides route-loaded workspaces, retained form state and English, Marathi and Hindi interface controls. Local NGINX terminates rehearsal HTTPS. FastAPI validates requests, binds ownership, runs bounded computations and exposes 91 paths. PostgreSQL stores farms, plots and cycles, versioned budgets, finance events, monitoring records, reviewed sources and the index. It keeps the historical price archive separate from official publication. Ledger events determine stock, outstandings and cash flow. The [architecture atlas](figures/K6_ARCHITECTURE.md) shows ten flows and [schema boundaries](COMPLETE_SYSTEM_ARCHITECTURE.md).

Historical replay uses exact dated series. Vision uses a frozen CPU checkpoint with quality and abstention controls. Agricultural retrieval searches a small reviewed index, checks applicability and returns citations. The Action Center selects read-only tools deterministically, respects dependencies, supports cancellation and reports partial results. No generative provider is enabled. See [methods and outcomes](FINAL_AI_ML_EVALUATION_REPORT.md), [model comparisons](FINAL_MODEL_COMPARISON_REPORT.md) and the [capability matrix](AI_CAPABILITY_READINESS_MATRIX.md).

A restricted Compose rehearsal uses a non-root gateway, API and PostgreSQL, a read-only release mount and a disposable database. Sessions, owner checks, input limits, archive authentication and isolated migration guards protect the demonstration. The operator dashboard opens offline outside the farmer UI. [Security](FINAL_SECURITY_READINESS_REPORT.md) and [recovery evidence](FINAL_DATABASE_INTEGRITY_REPORT.md) describe the remaining trust boundaries.

## Evidence and interpretation

The [26 modules](PROJECT_FEATURE_INVENTORY.md) support the [synthetic season walkthrough](FINAL_DEMONSTRATION_GUIDE.md). There were 535 distinct passing test cases. Local recovery matched 39 tables. In ten throttled contexts Home took 2,158 ms median and Market 1,097 ms. Market missed target by 75 ms. [Measurements](FINAL_PERFORMANCE_EVALUATION_REPORT.md) show significant between-run variation.

The historical price model lost to last price at one and three days. The external vision sample yielded 18 correct forced classifications in 44 cases. These results constrain deployment. Independent farmers, agronomists, native speakers and field observations are required before any benefit claim. See [limitations](FINAL_PROJECT_LIMITATIONS.md), [future work](POST_K6_FUTURE_ROADMAP.md) and the [release decision](ENHANCEMENT_K_PART6_EXECUTION_REPORT.md).
