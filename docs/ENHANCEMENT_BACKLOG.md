# Enhancement backlog

- Connect newly verified official mandi prices with observation dates, source attribution and freshness checks.
- Validate live forecasting by exact market series and horizon before enabling any current-price comparison.
- Calibrate forecast intervals and verify empirical coverage against held-out data.
- Evaluate storage loss by commodity, storage conditions and duration using independently verified data.
- Compare mandis with explicit transport fees, fees at sale and equivalent grades.
- Add optional farmer cost profiles with consent and clear edit and deletion controls.
- Explore broader sensitivity analysis after validating any additional assumptions.



## Stage 8 follow-up

- Obtain explicit permission for relevant ICAR or TNAU extension guides and verify field applicability, especially Maharashtra-specific precautions, disease symptoms and soil guidance.
- Add separately reviewed Marathi and Hindi sources and evaluate an appropriate multilingual encoder on new farmer questions.
- Collect an independent agronomist-labelled passage-level set. Investigate the two missed paraphrases and the incomplete leaf-curl excerpt using new development data. Assess free-text geography, compound crop questions and conflicting studies before permitting synthesis.
- Recheck official scheme references weekly and after department changes. Extend the short directory only where terms, dates and official fields can be traced.
- Hosted answers require authorized credentials, model selection, cost and timeout controls, claim-to-passage validation and a separate generation evaluation. Stage 9 remains gated.


## Stage 9 follow-up

- Verify hosted single- and multi-turn tool calling with an explicitly authorized key, model and spending budget. Review generated evidence selections and omitted or conflicting passages. Record provider latency, tokens and cost separately from deterministic tests.
- Collect independent farmer questions and agronomist-reviewed passage-to-claim labels. Evaluate unfamiliar phrasing, multilingual input and geography before expanding supported coverage.
- If deployed across workers, implement shared session isolation and a durable global request and spend limit. The current local sessions and quotas expire or reset within each process.
- Stage 10 dashboard integration requires separate authorization.

## Stage 10 follow-up

- Evaluate Hindi and Marathi copy, labels, number formatting and assistant routing with native speakers.
- Conduct farmer usability sessions on low-bandwidth connections and physical devices. Add screen-reader and cross-browser checks beyond the local Edge run.
- Connect current mandi sources, additional crop exposure rules and broader field screening only after their data, provenance and evaluation gates pass.
- Keep hosted generation verification in the Stage 9 follow-up. Schedule integration and security hardening under Stage 11 and the evaluation dashboard under Stage 12.

## Stage 11 release follow-up (19 November 2026)

| Priority | Work | Acceptance evidence |
|---|---|---|
| Before staging | Rebuild the locked Python environment on a supported patched interpreter, update Soup Sieve and review CPU wheel provenance. | All three advisories cleared, distributor assessment for two CPU packages, dependency checks and full regressions. |
| Before staging | Separate migration/backup credentials from a non-owner application login. Restrict staging access, logs and artifact writers. | Secret rotation and end-to-end reads and weather write as the deployed login; denied destructive privileges. |
| Before staging | Protect backup contents, manifests, keys and off-host copies. | Independent recovery drill from a verified backup and restored application reads. |
| Before public or multi-worker use | Verify proxy, TLS, header policy, shared session ownership and global rate/spend controls. | Intended deployment topology tested through restart, concurrent use and capacity rejection. |
| Evaluation inputs for separately authorized Stage 12 | Reuse measured timings, failure cases and process counters; extend evidence on field accuracy and coverage. | Reproducible evaluations clearly distinguish provider fixtures, real observations, model limitations and unavailable results. |

[Stage 11 findings](SECURITY_FINDINGS.md) / [Release decision](RELEASE_READINESS_CHECKLIST.md)

## Stage 12 evidence-based priorities

Ranked for safety and farmer usefulness. Complexity describes expected implementation and validation effort. The acceptance evidence is required before expanding claims or promoting the release.

| Rank | Improvement and measured reason | Safety / farmer benefit | Complexity and dependency | Acceptance evidence |
|---|---|---|---|---|
| 1 | Patch Python and Soup Sieve, verify both CPU distributions, provision a least-privilege runtime login. Three dependency findings and a development superuser remain. | Critical data and service protection; broad benefit | Medium; compatible interpreter, reviewed wheels, database operator and credentials | Clean advisory disposition, end-to-end restricted reads and weather writes, denied destructive access and full regression |
| 2 | Protect staging ingress and TLS, exercise independent off-host recovery, design shared session and spend controls where multiple instances are intended. | Critical operational safety; broad benefit | High; staging identity, keys, backup storage and target topology | Independent restore and protected staging test, no cross-worker ownership or quota bypass |
| 3 | Improve external leaf screening and unknown-crop rejection. PlantDoc scored 18/44 correct; 12/48 unsupported images passed. | High risk of incorrect field advice; high benefit | High; consented regional images, additional unsupported species and expert labels | Separate prospective evaluation by crop/site with abstention and external class support before field use |
| 4 | Obtain verified fresh mandi prices and target-date coverage. Latest stored observation was 213 days old at capture. | High financial relevance | High; licensed current provider and trading-calendar data | Independently verified date, source, units and freshness; ingestion outage/coverage tests |
| 5 | Prospectively validate forecast methods and uncertainty. Eleven of twenty historical combinations passed an exploratory gate. | High decision relevance | High; fresh independent periods and frozen predeclared policy | Prospective baseline comparison, interval coverage and error by market/horizon |
| 6 | Expand licensed retrieval and independent agronomist review. Six of eight answerable queries found a labelled document; five of six excerpts fully supported the detail. | High impact on grounded advice | Medium/high; source permissions, independent questions and reviewers | Measure document and passage support separately on new questions including abstentions |
| 7 | Evaluate hosted grounding and Hindi/Marathi tool use. Current evidence is 27 curated English local cases. | Medium/high for broader access | High; approved budget/credentials, language reviewers and privacy review | Measured real provider outcomes, language-specific errors and spending controls |
| 8 | Conduct field usability, mobile accessibility and low-bandwidth studies. Existing browser coverage uses local Edge and five viewports. | High accessibility benefit | Medium; representative devices, network conditions and farmer participants | Document task completion, comprehension, accessibility and latency under actual conditions |

[Stage 12 results](SYSTEM_EVALUATION_REPORT.md) / [Existing release gates](RELEASE_READINESS_CHECKLIST.md)

## Stage 13 follow-up

Before staging promotion, provision and test the target-specific private ingress, service identity and certificate chain, independently encrypted backup and recovery keys, release signing and rights/notice inventory. Verify the intended host with the exact candidate wheel set and measure memory, startup and concurrent load there. The rehearsal's restricted login and single worker provide local evidence. Shared session/rate/spend controls still require a separate design for multiple instances. External disease validation, fresh market data and hosted assistant evaluation retain their Stage 12 priorities. [Release decisions](RELEASE_READINESS_CHECKLIST.md)

## Stage 14 roadmap handoff

The post-completion plan sequences operational gates, agricultural evidence, knowledge and assistant validation, then field usability. It records effort, dependencies and acceptance evidence for each priority. [Prioritized roadmap](POST_COMPLETION_ENHANCEMENT_ROADMAP.md)

## Phase A local work verified

Screening diagnostics, stricter preflight and runtime-role checks now have local evidence. Retain investigation of the intermittent screening timeout, target-specific native dependency review, real protected ingress and signed release custody, and independent encrypted recovery as open follow-ups. Phase B remains a separately authorized effort. [Phase A report](ENHANCEMENT_A_FINAL_REPORT.md)

## Phase B data and evaluation handoff

Prioritize image-specific rights, site/session metadata and expert adjudication for geographically appropriate field samples, especially tomato bacterial spot and the independent negative cohorts. Request a bounded reviewed grouped subset from identified depositors, estimate uncertainty and lock the held-out design before authorizing training. Preserve the original 44 external and 48 unsupported samples for historical comparison only. [Source review](ENHANCEMENT_B_DATA_SOURCE_REVIEW.md) · [Protocol](ENHANCEMENT_B_EVALUATION_PROTOCOL.md)

## Phase C market-data handoff

Prioritize a verified publisher-approved access route. Record exact terms and quotas, validate sample observation dates and units, and resolve source-local market IDs. Collect frozen prospective inputs and outcomes only after the documented protocol and authority gates. Prediction intervals and selling recommendations require separate evidence. [Official source review](ENHANCEMENT_C_OFFICIAL_SOURCE_REVIEW.md)

## Phase D knowledge and language handoff

Resolve complete and licensed document revisions and independent reviewer availability. Build grouped language holdouts, exact evidence labels and a separate privacy-reviewed hosted assessment. The curated ranker comparison provided no gain, so continue from the preserved index and improve passage recall under a prespecified scope. [Phase D protocol](ENHANCEMENT_D_EVALUATION_PROTOCOL.md)

## Enhancement Phase E follow-ups

Run a separately authorized consented formative study with actual farmers, including those with limited smartphone experience. Check interpretation of dates, replay, external screening accuracy and hypothetical proceeds. Verify physical phones, screen readers, manual keyboard and native zoom, and representative intermittent connectivity. Measure field performance and independently review Hindi, Marathi and mixed-language output before broader claims. The shared retry and layout behavior has local browser evidence. [Study protocol](ENHANCEMENT_E_FARMER_STUDY_PROTOCOL.md) · [Phase E report](ENHANCEMENT_E_FINAL_REPORT.md)

## Phase C Part 2 remaining gates

The official connector, bounded manual collector and private receipt-staging path have local engineering evidence. To approve the resource, obtain explicit confirmation of its numeric price units and authorized recurring access and retention terms. Have the operator review the 32 exact source-local Pune candidates before any approved ledger import. A separately reviewed PostgreSQL migration and distinct publication grants are required before exposing current prices. Rates by market and hour, reporting gaps and prospective outcomes remain unmeasured. [Part 2 report](ENHANCEMENT_C_CONTINUATION_PART2_REPORT.md)

## Phase C Part 3 publication gates

The additive 0003 migration, separate publication roles and published-only API are available for reviewed local use. Real activation remains pending endpoint-specific unit semantics, reviewed access allowance and retention terms, selection of approved raw series and explicit publication authorization. A later run needs actual newly retained API response bytes. Keep the approved-flow fixtures isolated and the development listener recovery separate from the publication work. [Part 3 report](ENHANCEMENT_C_CONTINUATION_PART3_REPORT.md)
