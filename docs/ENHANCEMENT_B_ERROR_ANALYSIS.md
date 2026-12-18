# Phase B historical error analysis

Derived from the frozen checkpoint metadata confusion matrices, with rows as reference and columns as prediction. Recall denominators count reference labels. A dash means the external set lacks that reference label.

| Class | Internal correct / support | External correct / support |
|---|---:|---:|
| Potato early blight | 52/52 | 2/8 |
| Potato late blight | 46/52 | 2/8 |
| Potato healthy | 32/32 | — |
| Tomato bacterial spot | 52/52 | 1/9 |
| Tomato early blight | 34/52 | 9/9 |
| Tomato late blight | 48/52 | 4/10 |
| Tomato healthy | 52/52 | — |

Internally, 18 tomato early-blight images became five potato early-blight, four potato late-blight, three tomato bacterial-spot and six tomato late-blight predictions. Externally the model predicted tomato early blight **21** times. Only nine matched the reference, for 42.9% precision. Six of nine external bacterial-spot images and four of ten external tomato late-blight images were assigned tomato early blight. This reversal motivates comparing both precision and recall. External healthy-reference performance remains unevaluated.

PlantVillage and PlantDoc have different acquisition populations, labeling processes and backgrounds. Complex backgrounds, nonuniform light, orientation, camera quality, sharpness, leaf size, overlapping leaves, symptom severity, crop mismatch and label ambiguity are plausible explanations. The saved records do not contain reliable per-image adjudication of these factors. Cohort differences and label prevalence can change aggregate scores. Use a future blinded reviewer rubric for leaf occupancy, focus/lighting, occlusion, symptom visibility and disputed labels before comparing outcomes by stratum. Avoid choosing crops, preprocessing or thresholds based on these historical test failures. [Frozen confusion data and notes](DISEASE_MODEL_EVALUATION.md)
