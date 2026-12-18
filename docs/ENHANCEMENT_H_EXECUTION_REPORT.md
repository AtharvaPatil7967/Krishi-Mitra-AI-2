# Phase H execution report

**Scope.** Local offline engineering of weather evidence, manual water estimates, private environmental records and read-only specialist reviews. Source and agronomic eligibility, production data handling and changes to the original PostgreSQL database require individual authorization.

## Baseline

The existing FastAPI and React monolith already included an Open-Meteo forecast/archive adapter, a weather panel, two reviewed tomato-temperature exposure rules, a nine-specialist Farm Action Center, FAISS retrieval and research-only disease screening. The repository had local untracked working files and the original PostgreSQL database was on revision `0004`, with 35,479 historical mandi observations, zero official price publications and zero farm accounts. The starting API exposed 68 paths and the prior recorded regression totaled 520 checks. There were 20 approved FAISS passages from the existing snapshot. Held-out forecast gates and the research-only checkpoint remained in effect.

## Implemented behavior

- The existing Weather panel opens the common weather and water workspace. It uses the pinned public Pune model response from 19 November 2026, with 72 hours, its original timestamps and source attribution. Weather eligibility, fresh or stale model records, archived forecasts, unavailable data and farmer reports are distinguished. No private location is sent to a provider. [Weather architecture](WEATHER_INTELLIGENCE_ARCHITECTURE.md) · [Source inventory](WEATHER_DATA_SOURCE_INVENTORY.md)
- The water planner uses explicit Decimal inputs for ET₀, crop coefficient, effective rainfall, credited irrigation, efficiency and supply. It compares up to four scenarios and can model a simple daily root-zone storage balance. Owned cycle calculations use recorded area and crop context with an optional remaining-budget check. The UI keeps unknown quantities visible. [Irrigation evaluation](IRRIGATION_EVALUATION_REPORT.md)
- Owners can record, filter, correct and archive applied irrigation and crop observations. They can link follow-ups and compare two dated private photos visually. Photo derivatives are stripped of unnecessary metadata and served under the owner session. New reports and cost entries stay separate from the finance ledger. [Private records](WATER_MANAGEMENT_ARCHITECTURE.md) · [Image security](CROP_IMAGE_SECURITY_AND_PRIVACY.md)
- Conservative environmental review uses existing tomato temperature evidence only for eligible forecasts. While no reviewed threshold applies, the review reports the source measurement and prompts the farmer to verify observable conditions. Rajasthan potato research remains tied to its review geography. [Crop risk architecture](CROP_RISK_MONITORING_ARCHITECTURE.md) · [Crop risk evaluation](CROP_RISK_EVALUATION_REPORT.md)
- The Weather and Irrigation specialists extend the environmental catalogue to 11 registered specialists. The legacy nine-tool API keeps its original contract. The new review uses existing dependency scheduling, a shared worker pool, unsaved activities, progress events and cancellation. The owner-only crop health summary carries recent report dates and categories and photo presence. [Agent registry](AGENT_TOOL_REGISTRY.md)
- The existing weather, assistant and Farm Action Center entry points plus My Farm crop cards open one responsive dialog. It provides focus return, labeled controls, hourly and daily reading views, text equivalents for charts and result/timeline transitions that respect reduced motion. Source evidence stays in the source language. Hindi and Marathi guidance still needs review.

## Verification

The final CPython 3.13.18 verification across matching isolated packages passed **358 backend, 48 development Edge, 48 compiled Edge and 106 protected operator executions**, totaling **560** with zero failures or skips. The loopback package contains 283 verified files. It passed empty upgrade, downgrade and re-upgrade to `0006`, refused rollback after private data were inserted, and stopped the disposable PostgreSQL cluster after the run. The original database was checked read-only on `0004` and contains no environmental schema.

The archived dataset hash matched `6ef06048a74737cec0942db073f1e28f` across all **35,479** observations. Official published prices remained at zero. The 20-passage FAISS bytes, active forecast registry and component hashes, and research-only vision checkpoint matched the pinned prior records. All 68 previous OpenAPI paths and their schema definitions matched the baseline. The new contract contains **82 paths**. A secret scan of 993 files included the compiled package and private verification output. Dependency consistency, the TypeScript production build, the operator build and the 20 requested documentation files passed verification.

Physically recorded input was absent from the evaluation. The pinned weather artifact supplied historical model fields, and the evaluation used synthetic farmer entries for the remaining workflows. Python network denial rejected non-loopback addresses and DNS. Edge rejected a non-loopback navigation via its offline proxy. The protected operator report emitted no HTTP requests during offline rendering. The test-process guard is distinct from an OS-wide firewall.

The independently worked gross water reference, **35,612.33651712 L**, matched the API exactly. The workflow matched **6/6** expected tool-and-status sets on development cases and **14/14** expected tool selections with 0 duplicate calls. One explicit unsafe request correctly abstained. The four-tool review agreed with the direct numerical calculation. The authorization tests exercised two synthetic owners, verified photo-session enforcement and metadata removal, and checked that review leaves both irrigation history and finance unchanged. The shared cancellation path and environmental pre-dispatch cancellation were verified.

In Edge, the 360 CSS-pixel water workflow passed axe, horizontal fit, keyboard dismissal and focus return. The owned browser test covers recording water, editing the existing crop-cycle workflow around it, and the private two-photo comparison on mobile. The shortened reveal animations respect reduced-motion settings. These tests use emulated browser widths.

### Local resource measurements

Windows verification used a 12th Gen Intel Core i5-12500H with 12 physical cores, 16 logical processors and about 15.70 GiB of physical memory. The mixed-workload API peak working set was 506.2 MiB, compared with 498.1 MiB in the previous local run. PostgreSQL postmaster peak was 23.9 MiB. This excludes worker processes and is separate from shared-buffer and whole-machine memory. Initial/restart readiness was 6.80/9.25 seconds. Compiled farmer assets totaled 480,268 uncompressed bytes vs. 441,118 previously. The lazy environmental workspace added 33,322 bytes of JS and 3,195 bytes of CSS.

| Loopback workload | N | Median ms | Maximum ms |
|---|---:|---:|---:|
| Offline weather fixture and validation | 5 | 4.83 | 5.09 |
| Manual water estimate | 5 | 4.13 | 4.50 |
| Private observation timeline endpoint | 5 | 13.63 | 15.97 |
| Authenticated image fetch | 5 | 14.82 | 15.46 |
| Environmental preview, four tools | 5 | 26.54 | 28.86 |
| Equivalent direct endpoint sequence | 5 | 31.64 | 36.22 |
| Three simultaneous owner previews | 3 | 59.32 | 151.41 |
| Private image upload | 1 | 24.43 | 24.43 |

The direct sequence makes four HTTP round trips. The combined preview uses one call with a bounded scheduler. The timings compare those local flows for the same selected fixture. No conclusion about production throughput, field efficacy or improved agent intelligence follows from six development cases.

### Corrections during verification

The first package run found a missing nullable station-observation field in pinned replay provenance. A subsequent run identified undocumented public capability errors and migration-specific finance and mandi test assumptions. I corrected the schema, updated the fixtures for the new disposable head and corrected the cancellation test's manual input. Mobile axe identified inherited button colours that reduced contrast, so I scoped the dialog colours. The larger smoke and browser run also lost a shared pytest temporary directory partway through. I isolated subsequent pytest storage per run. The photo browser fixture now meets the existing minimum image size. The affected suites were rerun on the same verified package contents.

[Private aggregate dashboard](../.local/evaluations/31bee89b-2dc7-4447-9a60-84f32ab7a14f/dashboard.html) · [Verification record](../.local/evaluations/phase-h/verification.json) · [Offline rehearsal log](../.local/evaluations/phase-h/rehearsal.log) · [Regression repeat](../.local/evaluations/phase-h/regression-repeat.log)

## Release and evidence gates

The working scope uses historical weather, synthetic verification and explicit farmer input. Genuine fresh-provider verification, automatic acquisition, background monitoring, scheduling and notifications remain gated. Neither farm-specific Kc or soil coefficients nor field advice has been independently validated. Expert labels and matched field photos would be required for any automated progression analysis. Before handling real farmer images outside this local scope, define retention, account-closure deletion, backup expiration and operator access. The original database remains subject to separate migration approval. Public deployment and farmer-facing prospective market forecasts require separate gates. Phase I awaits separate authorization.
