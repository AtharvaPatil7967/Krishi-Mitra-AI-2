# Proposed preregistration for independent field screening

Freeze the current checkpoint, preprocessing, threshold, device profile and evaluation code before recruitment. Obtain consent and image rights. Reserve at least three independent regions and multiple farms per region. Target at least 100 independent plants per supported label and 300 unsupported examples including unrelated crops, other conditions, backgrounds and non-plant objects. Include potato early blight, late blight and healthy, plus tomato bacterial spot, early blight, late blight and healthy. Balance lighting, backgrounds, camera quality, poor focus and growth stage. Keep plants, bursts, capture groups and farms disjoint from development records. Audit near duplicates. Require two blinded expert labels and adjudicate disagreements. Record unresolved cases separately.

Report forced and accepted confusion matrices, macro F1, each class recall, correct accepted divided by accepted, accepted coverage, abstention, unsupported false acceptance, calibration error across ten fixed confidence bins and CPU median and P95 latency. Count abstentions as missed supported cases in unconditional recall. Report 95% farm-cluster bootstrap intervals, denominators and subgroup variation. Test known crop and absent crop separately.

Proposed gates before any future review are lower confidence bounds of 0.80 macro F1, 0.75 each recall, 0.90 accepted accuracy and 0.70 coverage, upper bounds 0.05 unsupported acceptance and 0.08 calibration error, and P95 under two seconds on the declared CPU. Require adequate support per stratum and no unresolved safety issue. Freeze these criteria with independent reviewers before collecting outcomes. Passing would trigger review only.

The current service replay used 344 internal, 44 external and 48 unsupported images. Accepted results were 275 correct of 278, 13 of 22 and zero of 12 respectively. The historical forced accuracies of 316/344 and 18/44 use a different denominator. This work measured no independent field outcome.



## Phase K Part 2 · 17 December 2026

Freeze the above gates as the K2 internal preregistration. Use at least 100 independent unsupported crops, 100 unknown diseases and 100 non-plant negatives. Require at least ten farms per region, one primary image per plant, and 10,000 farm-cluster bootstrap replicates with seed 42. Report Wilson bounds alongside cluster intervals and mark sparse or missing strata inconclusive. Freeze reviewer sign-off, manifest hashes and blinded labels before opening any holdout.
