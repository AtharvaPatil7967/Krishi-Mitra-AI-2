# Phase B continuation execution report

**15 December 2026.** Completed the local screening, data assessment and evaluation engineering scope. A field-ready classifier and an independent promotion holdout remain open.

## Baseline and data

The active model is `20261118T050148Z-30a6a2cc`, a frozen ImageNet MobileNetV3-small with a standardized linear head and seven potato and tomato labels. The original group-separated PlantVillage training/validation pipeline selected a 0.852632 softmax abstention threshold with unknown validation examples. The checkpoint and selector remained pinned.

Recovered **316/344 (91.9%)** forced top-1 outcomes on the internal test and **18/44 (40.9%)** on historical PlantDoc. The public API retains raw-score semantics and supported crop/label handling. The private dashboard separates internal and external class-level metrics and confusion matrices.

Acquired and checksum-verified the CC BY 4.0 Banu and Deb potato archive. Of 2,351 archived JPEGs, 84 carried original filenames and 71 remained after the within-pilot duplicate screen. Without a crop hint, 11/24 images with supported reference labels received a label, all wrong, and **25/47** unsupported-disease images received a label. All accepted labels identified tomato. With Potato selected, all 71 images abstained. This is one publisher-labeled Bangladesh site, with no capture-group map or independent label audit. It remains separate from training and calibration. [Publisher record](https://data.mendeley.com/datasets/d5b3fzpw3g/1) · [Dataset inventory](VISION_DATASET_INVENTORY.md) · [External evaluation](VISION_EXTERNAL_EVALUATION_REPORT.md)

## Implemented improvements

- Added checks for extreme darkness, overexposure and insufficient visible detail before scoring. Corrupt, oversized, incompatible and invalid-dimension uploads still go through the existing validation and HTTP error contract. Additional quality checks did not reject any of the 44 PlantDoc images or the 24 supported potato pilot images. Ordinary field blur and non-plant rejection remain unvalidated.
- Added optional API screening states for disease, healthy, uncertain, unsupported crop and insufficient-quality photographs. Added a quality reason field. The dashboard distinguishes those outcomes, offers a retake path, and withholds an uncalibrated model score on abstention. Existing status, outcome and assistant handoff contracts are preserved. Reviewed management guidance remains unavailable.
- Implemented protected version 2 intake with separate calibration, field training and evaluation partitions. The historical scorer now reports class-level and aggregate metrics, healthy/diseased breakdown, unknown acceptance, and post-quality coverage. The challenger trainer accepts only audited train and development inputs and saves candidate artifacts separately from the active selector.
- Compared validation-only scalar temperature, maximum softmax, predictive entropy and training-centroid similarity offline. Temperature scaling lowered PlantDoc ECE from 0.4560 to 0.4287 and worsened internal ECE from 0.0295 to 0.0398. The serving operating point retains raw scores and accepted 12/48 historical unsupported-crop inputs. No calibration or unknown-class gate was promoted.
- Prepared the champion at startup, kept single-slot bounded inference and verified checkpoint bytes before deserialization. Across five fresh processes per arm, median first upload after readiness fell from **7,340 ms to 121 ms**. Startup plus first request was similar at 7,375 vs 7,526 ms. Warm medians were 39.2 and 38.7 ms. Five overlapping pairs each returned one success and one expected busy response. Retry succeeded. [Performance distributions](VISION_INFERENCE_PERFORMANCE.md)
- Rendered the Phase B comparison in private operator snapshot `66799ab3-a213-4522-8382-7168176a221f`, with the previous evaluation and mandi evidence inherited. [Model and promotion status](VISION_MODEL_COMPARISON.md) · [Known limitations](VISION_MODEL_LIMITATIONS.md)

## Verification

| Check | Result |
|---|---|
| Backend | 261 passed, including 29 focused vision and intake cases. |
| Development and compiled Edge | 34 passed in each build, including accessibility checks and the new retake flow. |
| Private operator Edge | 22 passed across the baseline and derived snapshots. |
| Execution total | 351 passed, up from 339. The increase is four backend cases, one per farmer build, and six new private snapshot cases. Reruns and manual smokes are excluded from this total. |
| Contracts and integrity | 23 OpenAPI paths preserved, with optional disease response additions. TypeScript, production build, Python package consistency, immutable champion checks and credential scanning passed. |
| Database | Rehearsed with the restricted login from the verified backup. The original development database remains on revision 0003. Its historical sequence checksum and all 35,479 observations match the prior report. The FAISS index still has 20 vectors of 256 dimensions. |

The first offline report export failed on a NumPy scalar. Predictions were normalized to JSON-native numeric values, and the replay and export passed. The pilot scoring was checked against the API’s canonical crop IDs and was rerun with and without the selected crop. A manual smoke also verified a genuine healthy retained result and the later extreme narrow-image guard. The final 225-file package `30fdf44787b6487ea0082c0bff979bfd` matched that source, passed the restricted-runtime smoke and restart, and stopped cleanly.

## Promotion and next dependencies

No challenger was trained or promoted. Keep the system conditionally available for trusted local research and demonstration. Controlled staging and public release remain blocked. Before another model attempt, acquire independently reviewed tomato bacterial-spot, healthy potato and tomato, unsupported crop and non-leaf cohorts with capture groups. Preregister minimum per-class coverage, acceptable unknown acceptance, useful supported coverage and CPU limits before opening the independent holdout. [Prioritized work queue](REMAINING_AI_WORK_QUEUE.md)
