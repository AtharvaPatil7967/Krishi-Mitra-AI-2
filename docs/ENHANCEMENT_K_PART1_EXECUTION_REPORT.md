# Phase K Part 1 · integrated local release review

**Local validation completed on 17 December 2026. Public release remains blocked.** The next decision is whether to authorize Phase K Part 2 planning or additional local remediation. No further phase was started.

## Baseline and reproducibility

Git showed untracked project directories and root files. The work preserved them without cleanup, commit or publication. The frozen Phase J package d9ce3b120b2b476593de47223420a52a and its prior 609 executions provide the reference. The comparison reloaded the frozen FastAPI app and verified every existing path and component against the current generated schema. All 90 paths matched. The two overlapping registries have 11 unique names. English, Hindi and Marathi have 294 matching keys each with zero missing canonical entries.

The local inventory checked 77 candidate wheel versions and hash syntax, 51 installed frontend lock entries, Node 22.19.0, Python 3.13.18 and PostgreSQL 16.16. Python dependency consistency, npm offline top-level checks, TypeScript and Vite production build passed. The two Python locks differ for soupsieve. The Windows candidate uses 4.0 and the development lock specifies 2.10. No dependencies were fetched. A fresh package was assembled from local resources. A cold installation from independently retained archives remains pending. [Setup and architecture](COMPLETE_SYSTEM_ARCHITECTURE.md) · [Release matrix](SYSTEM_RELEASE_READINESS_MATRIX.md)

## Migration, owner workflow and recovery

The original krishi_mitra database on 127.0.0.1:55432, system 7708424738918446024, passed read-only verification at 0004. Archive count 35,479, ordered MD5 6ef06048a74737cec0942db073f1e28f, official publications zero. The eligible disposable restore on 55439 passed 0005, 0006 and 0007 upgrades, empty rollback, re-upgrade, populated refusal, owner isolation and restricted-role checks. A separate populated recovery matched all 18 checked table digests including the private image bytes and evidence associations. Same-host restore took 1.795 seconds. Independent disaster recovery remains pending.

The 25-step synthetic account flow reconciled inventory, budget, payments, selected evidence and login continuity. Timed workloads completed 55/55 serial calls and 6/6 concurrent summary reads. [Lifecycle and load results](INTEGRATED_SYSTEM_EVALUATION_REPORT.md) · [Recovery](BACKUP_AND_RECOVERY_REPORT.md) · [Original activation procedure](DATABASE_MIGRATION_ACTIVATION_RUNBOOK.md)

## Security and operations

Startup now rejects unexpected static files, mismatched farm database configuration, live weather and government credentials. The packaged entry point installs the Python loopback restriction. Reviewed export requires a literal boolean confirmation. Tests cover stale or private evidence, HTML escaping, normalized photographs, forged references, denied access after logout, typed arguments, cancellation, rate limits and credential redaction. Negative preflights verified unavailable database, invalid index, missing pointer and corrupt or unlisted assets. A simulated storage read I/O failure stopped manifest verification and a subsequent real read passed. Actual disk exhaustion was deferred.

The browser proxy denied non-loopback access. Operator rendering stayed offline. A disposable weather fixture was used for chart and adapter checks. Hosted inference, live weather, recurring acquisition, future price service, speech and progression remain disabled. The process-local network controls do not constitute an independent host audit. The private data workflow supports account review, corrections and selected exports. Full portability, automated erasure, retention approval, independent security review and host-level protection remain open. [Security](PRODUCTION_SECURITY_READINESS.md) · [Rights workflow](FARMER_DATA_PRIVACY_AND_RIGHTS.md) · [Operations](OPERATIONS_AND_MONITORING_RUNBOOK.md)

## Research gates and independent validation

The 20-passage FAISS snapshot, 125 forecast artifact checksums and research-only vision weights matched the frozen identities. Saved screening replay accepted 278/344 internal images with 275 correct, 22/44 external with 13 correct, and 12/48 unsupported images. These results block diagnostic release. Earlier retrieval development evidence found the judged passage on 6/8 answerable cases. New content requires source rights, regional applicability and expert review. Forecasting requires seven distinct eligible reports before issuance, 90 calendar days and 30 exact paired targets per series and horizon. No prospective pairs were invented. The deterministic assistant and manager have local coverage. Hosted evaluation arms remain untested.

[Gate policy](MODEL_RELEASE_GATE_POLICY.md) · [Vision study](INDEPENDENT_VISION_EVALUATION_PROTOCOL.md) · [Forecast protocol](PROSPECTIVE_FORECAST_EVALUATION_PLAN.md) · [Knowledge expansion](AGRICULTURAL_KNOWLEDGE_EXPANSION_PLAN.md) · [AI comparison](GENAI_AGENTIC_EVALUATION_PROTOCOL.md) · [Farmer study](FARMER_USABILITY_EVALUATION_PLAN.md)

## Interface, deployment and regression evidence

Deferring private Home code reduced initial assets by 4,556 bytes. A first Market preload attempt measured 1,514 ms. The revised branch begins catalogue discovery on explicit Market navigation. After background suites ended the final five-context median was 3,912 ms Home and 1,085 ms Market, above both proposed targets. Layout shift stayed zero. See [all measured runs](FRONTEND_PERFORMANCE_REPORT.md).

The native package 7e6781e2da944a9e82fd4cf50c418973 passed restart and smoke checks. The final 298-file UI package a52a678597d04b40b8ad973ac0c178e9 matched all non-web hashes. Browser runs used development source and the rebuilt Vite preview. Docker was unavailable. The no-pull Compose example passed YAML structure checks only. No cloud, external CI, proxy, domain or public deployment was activated. [Deployment design](PRODUCTION_DEPLOYMENT_ARCHITECTURE.md)

The 609 inherited checks passed, comprising 368 backend, 52 development Edge, 52 compiled Edge and 137 protected operator checks. The new private snapshot passed 17 additional checks for **626 passing executions**. Standalone workload samples, negative startup probes and vision replay are excluded from the count. The aggregate dashboard records the prior suites before its own verification. The final JSON includes its 17 checks. No final suite failed.

- Protected dashboard — `.local/evaluations/bf22f220-8736-4e5a-b49c-29c0ba0a13ea/dashboard.html`
- Aggregate verification — `.local/evaluations/phase-k1/verification.json`
- Source and dependency inventory — `.local/evaluations/phase-k1/inventory.json`
- Private native log — `.local/k-full.log`

Original activation, independent evaluation, new data, hosted models, model training and deployment each require separate decisions.

