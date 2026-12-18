# Phase I execution report

## Starting point

The repository had the untracked local code baseline. The immutable Phase H package recorded 560 checks, 82 API paths, nine standard and eleven environmental specialists, and 480,268 compiled frontend bytes. The original database was on `0004`. Finance and environmental operations were previously verified in disposable `0005` and `0006` restores. The existing archive contains 35,479 mandi observations. Official publication, future price forecasts, live weather and hosted inference remain disabled. The workflow audit found a generic tool home, a mobile picker and repeated farm, plot and crop selection for common actions. [Workflow audit](FARMER_WORKFLOW_DESIGN.md)

## Implemented scope

- Built the responsive home and lifecycle navigation with a desktop sidebar and five mobile destinations. Kept deep links and browser history. Home shows real owner-selected crop and season records when available, and opens manual tools for anonymous users. [Architecture](FARMER_EXPERIENCE_2_ARCHITECTURE.md) · [Navigation](FRONTEND_NAVIGATION_ARCHITECTURE.md)
- Added owned crop-cycle shortcuts into expense entry, harvest, finances, irrigation, private health history and Farm Action Center review. Existing ledgers, equipment restrictions, photo protection, pricing provenance and model gates are still enforced by the existing endpoints. The selected pane remains in memory during normal route navigation.
- Added clearer market navigation between recorded prices, historical replay and selling. Kept exact variety, grade, date and mandi filters. Cultivation, selling and water retain their guided comparison forms and evidence limitations.
- Integrated visible read-only specialist activity groups, evidence and actual progress. Anonymous users can use the existing English research assistant. Owner review requires the selected farm and crop cycle. [Farm Action Center](FARM_ACTION_CENTER_IMPLEMENTATION.md)
- Added local English, Hindi and Marathi resources, Indian date and exact amount formatting in the home view, translatable headings and common operations, and explicit English fallback for specialized text. The assistant and original research claims remain English. [Localization](MULTILINGUAL_IMPLEMENTATION.md) · [Evaluation](LOCALIZATION_EVALUATION_REPORT.md)
- Added voice capability discovery to the assistant. Its current state is unavailable. The browser stays with editable text when a verified local recognizer is absent. [Voice architecture](VOICE_INTERACTION_ARCHITECTURE.md) · [Privacy](VOICE_PRIVACY_AND_LIMITATIONS.md)
- Added scoped offline alerts and safe recovery using existing explicit retries. Introduced compact cards, task navigation, localized labels, focused controls and reduced-motion styling. [Design system](UI_UX_2_DESIGN_SYSTEM.md) · [Accessibility](ACCESSIBILITY_EVALUATION_REPORT.md) · [Low connectivity](LOW_CONNECTIVITY_ARCHITECTURE.md)

## Verification

**581 passing executions** across the offline verification suites, including 358 backend, 51 development Edge, 51 compiled Edge and 121 protected operator checks. All 15 checks passed on the new protected dashboard. TypeScript, the production build, package smoke and restart, and checked artifact integrity passed. Package file count was 286. The check covered 1023 files for configured credentials. Browser tests exercised the reusable navigation, exact historical archive route, guided farm onboarding, selected-cycle expense entry, profile language persistence, private photos, original agent cancellation, retry, local language recovery and offline voice. Existing owner controls and read-only reviews preserved financial semantics. The browser's denied non-loopback navigation and offline dashboard rendering exercised the Phase H isolation policy.

Read-only checks verified the original database at `0004`, with neither protected schema active there. Integration used disposable `0006` restores. All 82 API paths and their published schemas matched the Phase H package. The archive checksum, 35,479 market observations, 20-passage FAISS payload, active forecast artifacts and research-only vision checkpoint matched baseline. The official published view retained zero rows. No private session, photograph or credential was included in the evaluation display.

The local catalogues contain **289 keys per locale** with zero missing canonical keys and matching template variables. Older specialized content and evidence outside that catalogue still use English. Tests verified Hindi and Marathi navigation and persistence and no horizontal overflow at representative widths from 320 to 1440 CSS pixels. Automated accessibility checks covered the home and established module workflows. The review includes contrast, keyboard navigation, reduced motion, larger text, labels, error presentation and chart equivalents. A complete conformance audit and physical-device or assistive-technology testing remain separate.

### Performance and navigation

The prior and current production packages were measured with five fresh Edge contexts each. The 390 × 844 CSS-pixel browser used 4× CPU slowdown and 150 ms emulated network latency. The numbers describe synthetic loopback engineering workloads.

| Metric | Phase H median | Phase I median |
|---|---:|---:|
| Home readiness, ms | 3,630.00 | 4,162.00 |
| Largest contentful paint, ms | 3,360.00 | 4,108.00 |
| Cumulative layout shift | 0.00 | 0.00 |
| Market form ready, ms | 1,131.00 | 1,022.00 |
| Price chart rendered, ms | 983.00 | 959.00 |
| Initial browser requests | 4.00 | 6.00 |
| Initial route asset bytes | 248,657.00 | 273,271.00 |
| Additional Market route asset bytes | 29,042.00 | 28,301.00 |
| JS heap snapshot after chart, bytes | 4,503,420.00 | 4,805,584.00 |
| Renderer task duration, ms | 1,475.00 | 1,273.00 |

Compiled assets changed from 480,268 to 561,795 uncompressed bytes. That total includes lazy feature and regional-locale bundles. Core index assets identified by their build names total 248,657 and 262,464 bytes respectively. The finite browser JS heap sample is taken after rendering the chart. Renderer task duration is a browser process metric. The packaged API peak working set was 501.8 MiB, with 23.9 MiB for the PostgreSQL postmaster excluding its workers. The laptop uses the existing CPU inference environment. See the [performance method](FRONTEND_PERFORMANCE_REPORT.md).

The selected-cycle expense, harvest and photo-history tasks took two navigation actions from Home on the one-farm account, including one crop selection, compared with five in Phase H. The market filters remained one action from Home. These are matched walkthrough counts for entry into the form or view, excluding input and submission time, and are separate from independent usability evidence. [Task-by-task comparison](FARMER_WORKFLOW_DESIGN.md)

### Corrections during verification

The initial typecheck found a mismatch in the farm selection promise types and a misplaced selling locale hook. The first browser run flagged home contrast during entry motion. The final design removed the fade and darkened text. Browser feedback also identified cramped targets under the sticky mobile navigation, so the navigation now scrolls with the page. The obsolete home tile and tab-order assertions were updated for the new regional and mobile navigation. Both browser suites were repeated on the corrected package. The backend sources, model files, data and dependency locks matched the original passing backend run. The final suite totals count successful executions only. Four additional focused public workflow checks passed with the original `0004` runtime and are outside the regression total.

[Protected operator dashboard](../.local/evaluations/8365e02d-c4af-43e5-8124-caa8989fc582/dashboard.html) · [Native verification log](../.local/evaluations/phase-i/rehearsal.log) · [Aggregate verification record](../.local/evaluations/phase-i/verification.json)

### Screenshots

[Desktop home](../.local/evaluations/phase-i/farmer-home-desktop.png) · [Hindi mobile home](../.local/evaluations/phase-i/farmer-home-hindi-mobile.png) · [Synthetic owner home](../.local/evaluations/phase-i/synthetic-farm-home-mobile.png)

## Release boundaries

Phase I remains local. Original protected migrations require separate approval. Further scope includes independent farmer usability, native-speaking and agronomic review, broader specialist translation, production privacy and accessibility evaluation, and a verified on-device speech adapter. Phase J requires separate authorization. [Independent farmer evaluation plan](FARMER_USABILITY_EVALUATION_PLAN.md)
