# Krishi Mitra AI 2.0 — first execution

## Starting point and selected scope

The local repository had Phase D Part 1, the existing Responses adapter and deterministic assistant, and recorded 360 passing regression executions. It did not have a verified Part 2 turn-context and provider boundary or a persistent farmer-account model. The actual contract had 23 OpenAPI paths. The development cluster was on 0003, the archive had 35,479 observations, and the published-only official view was empty. FAISS held 20 approved passages from 10 abstracts at 256 dimensions, and the checksum of the research-only vision checkpoint matched. No database migration was part of this run.

The selected work was **Phase D Part 2 local engineering**. Keep the single API and existing frontend, databases, model pointers, knowledge corpus and protected evidence. Persistent individualized records and financial transactions will use a separately authorized farm-state package.

## Implemented behavior

- Added a turn-scoped crop and optional study state for the five target crops. Explicit question scope takes precedence. Context stays out of general conversation slots and external provider requests. The browser remembers it for a retry of that question only within its bounded in-memory transcript. No durable farmer account or farm record exists yet.
- Reused the gateway adapter and deterministic fallback. Added a provider-independent typed boundary and server validation of the exact bound tool values. The extractive prompt is versioned. Both selectors must return valid current-turn IDs. The renderer resolves tool cards server-side and leaves the evidence wording, numbers, units and source references intact.
- Kept the default outbound gate disabled. Explicit screening, selling scenario and farm-context turns stay local even where a fixture provider is configured. Network selection has bounded time, context bytes, response bytes and request quotas. Simulated provider behavior is labeled separately from hosted selection. No hosted or paid inference was used, and no local generative model was downloaded.
- Added a research context control and cancellation to the existing conversation panel without introducing new farmer workspaces. Scope and uncertainty remain visible through existing status and citation cards. Client abort and server disconnect stop awaiting the turn. A synchronous tool already running may still complete under the existing deadline/capacity safeguards.
- Verified a real potato/Rajasthan research query through the local API with an exact reviewed citation and no configured outbound call. Logged model output and research evidence remain distinct from fixture success and independent agricultural accuracy.

## Product research and architecture decisions

MandiBhav's public pages describe arrival, historical-price, weather, neighboring-market and pooled-forecast workflows, report a historical evaluation and advertise alerts and logistics. KisanYodha describes forecast inputs, cost and profit tools, markets, weather, farmer services and mobile access. Their claims inform the design, with no independent forecast reproduction or proprietary implementation reuse. [MandiBhav methodology](https://mandibhav.in/how-it-works) · [KisanYodha forecasting](https://kisanyodha.com/crop-price-forecasting) · [Comparison](COMPETITOR_FEATURE_ANALYSIS.md)

Prioritize paired local decision scenarios and farmer-confirmed outcomes after ownership and persistence. Start with deterministic Decimal finances and transparent assumptions. Research-only irrigation, advanced market modeling, collective transport and insurance evidence have separate measurement and consent gates. [Feasibility](INNOVATION_FEASIBILITY_REPORT.md) · [Forecast plan](ADVANCED_MARKET_INTELLIGENCE_PLAN.md) · [UI design](UI_UX_2_DESIGN_SYSTEM.md)

## Resource measurement

Measured the i5-12500H host with 16 logical processors and 15.7 GiB physical RAM. A scoped local assistant query took 820 ms on first use, with 46.4 ms wall and 46.9 ms process CPU medians over 12 warm requests. The mixed-workflow package measured approximately 427 MiB peak API working set, and all eight overlapping market reads returned 200. The compiled farmer app occupied about 309 kB before compression. These are bounded local measurements. [Resource report](HARDWARE_RESOURCE_BUDGET.md)

## Verification

| Check | Result |
|---|---|
| Final backend suite | 269 passed. Six additions cover farm-context privacy and non-retention, network gating, disconnect cancellation, duplicate model output properties, canonical numerical evidence and unchanged bound inputs. |
| Farmer browser | 36 development and 36 compiled passed. Two new cases per build exercise the scoped research form at 360 CSS pixels, axe checks and cancellation. |
| Private evaluations | 29 original and derived operator tests passed. |
| Total | **370 passed**, up from 360. Focused reruns and benchmark calls are excluded. |
| Final package | The exact 225-file package `978f1ec2e3024693a12041532c76c135` passed local workflow smoke, restricted runtime-role checks, migration rehearsal and restart. Startup was 10.81 seconds and restart 9.77 seconds. |
| Integrity | The 23 OpenAPI paths match the prior set. Changes are additive to assistant request and response schemas. TypeScript, production build, credential scans, and the original archive, FAISS and vision checks passed. Migration 0003 and the empty official publication view were verified on the original database. |

The resource benchmark and the final correctness rehearsal were separate runs. Intentional browser disconnections produced Windows connection-reset diagnostics; cancellation and subsequent workflow checks passed. This execution did not test ownership of persisted farm data because the farm-state foundation has not been implemented.

## Next bounded work package

Build authenticated, owner-isolated **profile → farm → plot → crop cycle**, then verify migration on a disposable restore and demonstrate the owner-level privacy controls. Add expenses, harvest, sales and financial advice in their own later packages. Independent agricultural evaluation, source approval, prospective forecasting, hosted privacy and cost approval, staging and release remain separate gates. [Farm-state architecture](FARM_STATE_ARCHITECTURE.md) · [2.0 order](KRISHI_MITRA_AI_2_MASTER_ROADMAP.md)
