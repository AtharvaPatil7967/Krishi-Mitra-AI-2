# Functionality and release matrix

All rows are blocked from public production. Paths are relative to /api/v1. Public means anonymous access on the local service. Owned means authenticated farm session with parent and row checks. Revisions indicate the earliest relevant local schema. The integrated test baseline is 0007. [Full path and contract inventory](openapi.json)

| Surface and related routes | Revision, inputs and access | Current classification and verification | Remaining gate |
|---|---|---|---|
| Home and My Farm · farm/account, farm/overview, farms, plots, cycles | 0004, owner profile and cycle | Implemented and locally verified, mobile onboarding, session expiry and language persistence | Independent usability and privacy review |
| Farm finances · farm/cycles/{id}/finance | 0005, owned budget, expenses, stock, sale and payments | Implemented and verified in isolation, Decimal ledger, reconciliation, concurrency | Accounting review and activation |
| Market · markets/prices, archive-series, archive-comparison | 0004 baseline, historical archive, public | Locally verified, exact series and dated INR per quintal | Archive redistribution rights and independent provenance review |
| Market latest · markets/latest-reported | 0003 publication schema, approved reports only | Awaiting external data, empty publication verified | Unit, license, timeliness and publication approval |
| Market replay · markets/forecast, outlook | 0004 baseline, historical champion and registry, public | Historical research only, integrity and live refusal tested | Future forecasts disabled by policy pending prospective evaluation |
| Selling · decisions/selling, selling-planner | Manual public or owned 0005 stock, archived or explicit price | Locally verified, bounded optimizer and exhaustive references | Transport and cash assumptions need independent validation |
| Shared transport · decisions/collective-selling, farm/collective-selling | Manual or 0005 owned stock, no trained model | Isolated verification including 150 references and non-mutation | Divisible compatible loads and identical vehicles only |
| Crop planning · decisions/crop-profitability, budget-aware | Manual or owned 0005 finance, farmer assumptions, approved research | Isolated verification of feasibility and sensitivity | Regional yield, cost and agronomic validation |
| Weather and water · environment/weather, risk, irrigation/plan | Public pinned Pune response or manual inputs, 0006 owner history | Local replay, risk rules and water arithmetic tested | Live provider disabled by policy, field applicability pending |
| Leaf screening · disease/classes, predict | Public local CPU MobileNetV3-small, seven labels | Research-only, image guard and saved split replay | Independent cross-site validation |
| Crop observations · farm/environment/{farm}/{plot}/{cycle}/series and compare | 0006 private JPEG derivatives and tagged history | Isolated chronology and quality checks | Disease progression deferred, verified labels and masks absent |
| Damage evidence · farm/evidence/{farm}/{plot}/{cycle} | 0007 owned event, selected records and dated replay | Isolated reviewed HTML export, cross-owner and stale rejection | Independent policy review, no certification |
| Research and schemes · knowledge/search, answer, schemes | 0004 baseline, approved 20-passage index and fixed references, public | Local retrieval and citation checks | Awaiting broader licensed sources and expert support review |
| Ask AI and Action Center · assistant/chat, decisions/farm-manager, environment/review | Public deterministic tools or selected owner records through 0007 | Local and isolated tests of routing, cancellation, partial results, 11 unique keys | Hosted models and speech disabled by policy, independent comparisons pending |
| Operator dashboard · offline dashboard.html | Protected aggregate snapshots only | Verified offline, reserved evaluation endpoint unavailable | Independent signing, access and retention review |



## Phase K Part 2 · 17 December 2026

Local AI replay verified. Independent validation, live data and production remain blocked. [K2 evidence](ENHANCEMENT_K_PART2_EXECUTION_REPORT.md).


## Phase K Part 3

Local synthetic study rehearsal verified. Human usability, native-language review, independent agricultural review, physical devices and production release remain pending. [Evidence and constraints](ENHANCEMENT_K_PART3_EXECUTION_REPORT.md).


## Phase K Part 4

The [security gate matrix and external assessment handoff](PRODUCTION_SECURITY_RELEASE_GATES.md) govern this candidate. Private Windows rehearsal only. External deployment, original schema changes, independent studies, real-world AI claims and off-host recovery remain unapproved.


## Phase K Part 5

[Staging decision and failure evidence](STAGING_READINESS_MATRIX.md) · [Results](ENHANCEMENT_K_PART5_EXECUTION_REPORT.md). Native synthetic HTTPS, private recovery and compatible version rollback passed. No container runtime validation of the application, remote environment or release approval. Keep public registration, original migrations, official prices and external providers closed.


## K.5B

Local container runtime and encrypted Docker recovery verified. [Decision and remaining blockers](ENHANCEMENT_K_PART5B_EXECUTION_REPORT.md). No remote staging approval, original migration authorization, external AI release or public deployment. Resolve supply-chain and operational risks before any networked service.

## K.5C

Remote staging, public access and production remain blocked. [Review the operator decisions](STAGING_EXTERNAL_AUTHORIZATION_REQUESTS.md). Existing agricultural AI restrictions continue. Local testing and same-host recovery confer no independent certification.

## K.6 decision · 18 December 2026

|Environment|Decision|Conditions|
|---|---|---|
|Trusted local research|Conditional|Authorized operator, isolated data, no external claims|
|Local demonstration|Conditional|Synthetic walkthrough, private loopback, researcher present|
|Supervised farmer pilot|Blocked|Independent farmer, expert, language, field, privacy and security evidence pending|
|Controlled cloud staging|Blocked|Dependency disposition, private ingress, independent recovery and explicit approval pending|
|Public production|Blocked|All preceding gates plus validated outcomes and service operations|

[Execution report](ENHANCEMENT_K_PART6_EXECUTION_REPORT.md) · [Limitations](FINAL_PROJECT_LIMITATIONS.md)
