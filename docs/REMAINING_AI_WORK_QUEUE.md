# Remaining AI implementation queue

Execute one package at a time. Keep the registered evaluation datasets independent of development and require a separate promotion decision for any candidate.

| Order | Work package | Deliverable and prerequisites | Verification |
|---|---|---|---|
| 1 | Field disease screening, Phase B | Obtain licensed Indian field photos with reuse and retention records, independent agronomist labels and a site/date- or farm-separated holdout. Include unknown crops, disorders and low-quality imagery. | Report coverage, per-class recall, macro F1 and uncertainty intervals. Measure unknown-crop rejection, selective risk and calibration on held-out data. Freeze acceptance thresholds before tuning. |
| 2 | Agricultural retrieval and schemes, Phase D | Add independently reviewed publications and scheme pages with jurisdiction, language, revision and source lineage. Build passage-level judgments before tuning retrieval. | Report retrieval recall and ranking, independent claim support, citation accuracy, stale scheme rejection and abstention. Keep scheme applicability tied to verified dates and jurisdiction. |
| 3 | Local assistant orchestration | Build labeled dialogue fixtures for ambiguous markets, units, stale observations, cross-tool conflicts and tool failures. Record trace-level citations and safe fallbacks. Prepare an offline hosted-provider evaluation harness and held-out prompts. | Verify evidence attribution, unsupported-answer rate, offline recovery, provider-off mode, and sensitive-data redaction. Require separately authorized evaluation before contacting any hosted provider. |
| 4 | Hindi, Marathi and code-mixed tasks | Collect independently reviewed terminology, transliteration and locale-specific wording. Build separate held-out examples across markets, schemes, disease, weather and selling. | Measure intent, exact series binding, date and amount extraction, claim support and appropriately localized abstention. Confirm language and terminology with native reviewers before release. |

## Starting evidence and implementation notes

Phase B's frozen checkpoint classified 18 of 44 external reference images correctly and accepted 12 of 48 unsupported-crop images. Prioritize tomato bacterial-spot source coverage and independent groups across all seven labels, including non-leaf and unknown-crop checks. Reuse `scripts/vision_phase_b.py` for permissioned intake and evaluation. [Phase B evidence and protocol](ENHANCEMENT_B_FINAL_REPORT.md)

Phase D's active review contains 10 approved English abstracts, 20 indexed passages and two scheme references. The candidate ranker tied the baseline on the small development comparison. Reuse `scripts/evaluate_phase_d.py` for controlled comparisons once a separate evaluator has supplied independent questions and exact support spans. Keep hosted runs subject to an approved privacy and cost envelope. [Phase D evidence and protocol](ENHANCEMENT_D_FINAL_REPORT.md)

Phase B continuation now has private evaluation of the licensed BARI potato pilot, explicit photograph-quality handling, and measured startup preparation. Retain the active checkpoint for research. Next secure independently reviewed tomato bacterial-spot, healthy potato/tomato, unknown-crop and non-leaf cohorts with plant/session/site groups. Reserve the independent holdout and approval before running a field challenger. [Phase B continuation](ENHANCEMENT_B_REMAINING_IMPLEMENTATION_REPORT.md)

Phase D Part 1 now has private reviewed intake, stricter geographic retrieval, labeled development comparisons and a private evidence dashboard. Next obtain document-specific reuse and retention permission for crop-disease, storage and regional coverage, and commission independent adjudication. Keep hosted activity pending a separate Part 2 authorization, approved model/account privacy and cost controls, and a frozen measured test plan. [Phase D Part 1 execution](ENHANCEMENT_D_PART1_EXECUTION_REPORT.md)

Phase D Part 2 delivered local assistant engineering. Phase F Part 1 delivers the persistent profile, farm, plot and season records for trusted local testing. Phase F Part 2 implements the owner-isolated financial ledger with Decimal arithmetic, history and manual scenarios. Financial context is available to the authenticated owner. Production retention, data rights and independent usability are pending. Phase G Part 1 evaluated chronological archive candidates and preserved the prospective promotion gate. Phase G Part 2 delivers stateless selling plans, shared limits and deterministic sensitivity. Farm-linked use on the original database requires separate authorization for `0005`. Phase G Part 3 delivers stateless crop profitability comparison and budget-aware research. Reviewed plot-level coefficients, crop compatibility and independent agronomic, device and language evidence remain open. Phase D Part 3 delivers the local read-only Farm Action Center. Independent workflow validation, farm-language review and broader reviewed evidence remain pending. Phase H delivers a dated local weather replay, explicit water calculations and isolated private timelines. Separate approvals remain required for the original database migrations, production photo retention/deletion, new weather sources and live calls. Local crop coefficients and field water-balance inputs require reviewed regional research and an independent evaluation. Phase I implements Farmer Experience 2.0 under its local authorization. Phase J requires a separate instruction. [Phase H execution](ENHANCEMENT_H_EXECUTION_REPORT.md) [Farm Action Center](FARM_ACTION_CENTER_IMPLEMENTATION.md) [Agricultural decision limits](AGRICULTURAL_DECISION_LIMITATIONS.md) · [Selling planner limits](SELLING_OPTIMIZATION_LIMITATIONS.md) Review approved arrivals and as-issued weather sources, verify exact cohorts, and freeze prospective evaluation before forecast promotion. [2.0 roadmap](KRISHI_MITRA_AI_2_MASTER_ROADMAP.md) · [Farm-state foundation](FARM_STATE_ARCHITECTURE.md)


## After the Phase J engineering checks

Keep original-database activation gated on separate authorization, backup review, grants and rollback rehearsal. Independent farmer usability, language, accessibility, insurance documentation, transport compatibility and field capture reviews remain open. Recheck Home performance on representative phones. Longitudinal training depends on approved consent, datasets and held-out masks. Live service activation, external acquisition and deployment require separate authorization.


## Phase K Part 1 handoff

Prioritize independent rights and security review, verified encrypted recovery on another host, controlled container validation and real-device performance. Require field screening evidence, source authorization, prospectively paired targets, blinded retrieval review and consented farmer studies before changing release status. Phase K Part 2 awaits authorization.


## Phase K Part 2 · 17 December 2026

Prioritize consented field negatives, volatile-series prospective testing, numerical evidence recall and blinded language cases. Model acquisition and hosted access require separate decisions. [K2 report](ENHANCEMENT_K_PART2_EXECUTION_REPORT.md).


## Phase K Part 3

Obtain independent safety, ethics and privacy review before recruitment. Approve genuine data handling and native consent versions separately. Keep [validation acquisitions](AI_DATA_ACQUISITION_REQUESTS.md) and model gates separate. [Pilot request](SUPERVISED_PILOT_APPROVAL_REQUEST.md).


## After K4

Maintain disabled release flags. Separately authorize independent application and model review, current supply-chain checks, genuine inference evaluation, participant studies, key custody, off-host recovery, supervised data rights handling and deployment infrastructure. Validate mobile performance on representative devices. K5 awaits an explicit request. [Decision record](PRODUCTION_SECURITY_RELEASE_GATES.md).


## After K5

Maintain all research, provider and data restrictions. Review [external requests A–F](STAGING_DEPLOYMENT_RUNBOOK.md), beginning with approved local Linux build inputs. Verify the real stack, authorization boundary, resource use, service interruption, volume persistence, off-host recovery and current dependency risks. Profile Market selectors on target devices. Preserve independent usability, domain, language, security and privacy gates. No K6 work initiated.


## After K.5B

Keep the publication, inference, research and autonomous-action restrictions. Triage [dependency findings](SUPPLY_CHAIN_SECURITY_EVALUATION.md), profile retrieval latency and Market selection, validate host-specific ingress and coordinated restart behavior independently, confirm package and data rights, then obtain independent security, key custody and infrastructure decisions before staging. Do not infer model approval from successful CPU inference or container readiness. Part 6 remains separately gated.

## After K.5C

Hold all external operations. Review the remaining upstream priority IDs, Windows and builder dependencies and host kernel. Qualify recovery, privacy and account delivery independently. Verify ownership, real MFA and ingress, buyer and artifact rights, off-host restore and pricing before any provisioning. Retest the remaining 58 ms Market gap on target devices and investigate platform-specific password costs without reducing work factors. Keep the original database and model gates unchanged. [Pending decisions](STAGING_EXTERNAL_AUTHORIZATION_REQUESTS.md).
