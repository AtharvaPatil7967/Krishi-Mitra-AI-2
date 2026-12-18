# Final AI and ML evaluation · 18 December 2026

The offline K.6 run reused the K.2 protocols in new processes with seed 42. Private outputs are in phase-k6/ai. Code hashes, library versions, CPU seconds and peak process working sets accompany each result. The retrospective forecast comparison refits its frozen methods in memory. No new champion, model acquisition or live inference was enabled.

## Vision

The CPU checkpoint 20261118T050148Z-30a6a2cc has SHA-256 `5664a34d2343322d0d28f95ce938c86f358a0b97094fc293d71bcaee720fc7b7`. The original seven-class classifier uses the archived training and validation splits and a frozen refusal threshold of 0.852632. See [training and screening diagnostics](VISION_REPRODUCTION_REPORT.md).

|Population|Result|Interpretation|
|---|---|---|
|PlantVillage internal|316/344, 91.86%|Controlled images|
|PlantDoc supported, forced|18/44, 40.91%, Wilson 95% 27.69–55.59%|Five represented disease labels, neither healthy class represented|
|Accepted external|13/22, 59.09%, Wilson 95% 38.73–76.74%|50% coverage, nine accepted errors|
|Unknown crop test|12/48 accepted, 25%|Material risk from unsupported inputs|

Twelve of the 26 external errors crossed crops. Two diseased images were forced into healthy tomato. Potato early and late blight each scored 2/8. Tomato bacterial spot scored 1/9, early blight 9/9 and late blight 4/10. Quality screening rejected no additional supported external examples. Technical quality checks and crop hints cannot establish diagnosis. Temperature 1.292 fitted on historical validation reduced external ten-bin calibration error from 0.456 to 0.429, still poor. CPU service calls on 44 supported images took 55.79 ms median, 338.99 ms P95 and 748.16 ms maximum under concurrent load. Keep research-only.

## Historical price research

[Full error and series tables](FINAL_MODEL_COMPARISON_REPORT.md) cover 38 exact series and five horizons. The strongest aggregate change was at 28 days. One-day high-volatility coverage was just 30.73% for the fixed nominal 90% band. The historical archive does not establish reporting delay, prospective performance or current availability. Preserve historical replay and refuse live estimates.

## Reviewed retrieval

Ten reviewed documents map to 20 passages, 256 dimensions. The restored 20,525-byte FAISS artifact matched SHA-256 `b5549ba179f0a7a680a242c2b7c9d1b7d1ae8c01895ece674574a96279eadd85`. All 20 identifiers reconciled and three tamper probes were rejected. See [source review](RAG_SOURCE_VERIFICATION.md). The 24 development prompts include eight answerable and 16 unsupported. All five ranking variants hit the expected document first for 8/8. Top passage hits were 6/8 for prior dense, scoped dense, body-first and reciprocal rank fusion, 7/8 for scoped BM25. Prior dense abstained 15/16 times, scoped variants 16/16. Preserve crop and geographic constraints, approval metadata and citation checks. Refusal and injection tests exercise engineering controls. No independent agricultural answer score exists. No new documents published.

## Farm Action Center

Registered read-only specialists are budget, cultivation, farm, finance, health, irrigation, knowledge, market, schemes, selling and weather. Deterministic routing selected exact routes on 8/8 matched prompts for both arms with 7/7 required calls and four correct abstentions. Extended exact routing was 6/12 for the scoped assistant and 11/12 for the manager. Three valid structured plans passed and 18 invalid plans were rejected. The integrated environment review matched 14 tool assignments over six synthetic cases. Six concurrent requests completed with three workers. Dependency validation, partial results, cancellation, timeouts, authorization, evidence preservation and non-mutation are exercised by test_manager, test_environment, test_agent and deploy/manager_checks.py. This is bounded orchestration. The genuine local and hosted generation arms remain unmeasured. No farmer benefit or autonomous reasoning claim follows.
