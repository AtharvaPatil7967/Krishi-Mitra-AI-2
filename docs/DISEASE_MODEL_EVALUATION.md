# Disease model evaluation - research/demo only

Selection used validation macro-F1 only. Internal held-out score does not establish field reliability. All images real newly acquired; negative automated-test bytes are not training data.

| Approach | Validation macro F1 | Internal test accuracy | Internal test macro F1 |
|---|---|---|---|
| color_baseline | 0.6978 | 0.7471 | 0.7528 |
| mobilenet_v3_small | 0.8728 | 0.9186 | 0.9189 |

Selected mobilenet_v3_small. Test precision/recall (macro): 0.9216737214602059 / 0.9230769230769231.

| Class | Train/val/test | Precision | Recall | F1 | Support |
|---|---|---|---|---|---|
| Potato___Early_blight | 100/32/52 | 0.9123 | 1.0000 | 0.9541 | 52.0 |
| Potato___Late_blight | 100/32/52 | 0.9020 | 0.8846 | 0.8932 | 52.0 |
| Potato___healthy | 96/24/32 | 0.9697 | 1.0000 | 0.9846 | 32.0 |
| Tomato___Bacterial_spot | 96/32/52 | 0.9455 | 1.0000 | 0.9720 | 52.0 |
| Tomato___Early_blight | 100/32/52 | 0.8947 | 0.6538 | 0.7556 | 52.0 |
| Tomato___Late_blight | 100/32/52 | 0.8276 | 0.9231 | 0.8727 | 52.0 |
| Tomato___healthy | 100/32/52 | 1.0000 | 1.0000 | 1.0000 | 52.0 |

Confusion matrix row=true, column=predicted, in class order above:

```json
[
  [
    52,
    0,
    0,
    0,
    0,
    0,
    0
  ],
  [
    0,
    46,
    1,
    0,
    1,
    4,
    0
  ],
  [
    0,
    0,
    32,
    0,
    0,
    0,
    0
  ],
  [
    0,
    0,
    0,
    52,
    0,
    0,
    0
  ],
  [
    5,
    4,
    0,
    3,
    34,
    6,
    0
  ],
  [
    0,
    1,
    0,
    0,
    3,
    48,
    0
  ],
  [
    0,
    0,
    0,
    0,
    0,
    0,
    52
  ]
]
```

Tomato early blight has the weakest internal recall (34/52); errors include potato and tomato blights. Confusion plot: figures/vision/confusion.png.

External PlantDoc (44 images, five matched classes): raw accuracy 0.4090909090909091, all-seven-output macro F1 0.26092796092796094, matched-five-label macro F1 0.3652991452991453. Two healthy labels have zero external support and must not be presented as externally validated. Raw external class report/confusion and all model metadata: local models/vision run. Small internet-image sample, not Indian farmer deployment validation. External results were not used for model selection or retuning.

## Abstention and reliability

{
  "threshold": 0.8526319265365601,
  "validation_coverage": 0.8009259259259259,
  "validation_selective_accuracy": 0.9364161849710982,
  "validation_ood_false_accept": 0.08888888888888889,
  "reason": "Max coverage with >=90% selective accuracy, <=10% OOD false acceptance, >=10 accepted validation images"
}

Softmax-only internal test policy: {"accepted": 282, "n": 344, "coverage": 0.8197674418604651, "selective_accuracy": 0.975177304964539}. External softmax-only policy: {"accepted": 28, "n": 44, "coverage": 0.6363636363636364, "selective_accuracy": 0.4642857142857143}. Unsupported held-out negatives: {"n": 48, "false_accept_rate": 0.25}.

Final API policy also checks caller crop consistency and pixel variability below minimum observed training standard deviation (0.09557848982891184). This is not a general blur/OOD detector. Final actual service evaluation: {"policy": "Actual API service with caller-provided correct crop for supported images, optional crop absent for unknown crops; confidence, training-derived quality bound and crop-consistency gates; no retuning", "results": {"unsupported_test": {"n": 48, "accepted": 12, "correct": 0, "coverage": 0.25, "selective_accuracy": 0.0}, "test": {"n": 344, "accepted": 278, "correct": 275, "coverage": 0.8081395348837209, "selective_accuracy": 0.9892086330935251}, "external": {"n": 44, "accepted": 22, "correct": 13, "coverage": 0.5, "selective_accuracy": 0.5909090909090909}}}. The correct supported crop was supplied for internal/external examples; absent crop used for unsupported negatives. Do not compare those selective results to forced-classifier accuracy as if coverage were equal. Production scores remain explicitly uncalibrated. ECE/Brier measurements: DISEASE_CALIBRATION.json; no temperature fitting or calibrated-probability claim.

CPU warm median/p95: 23.22515001287684 / 29.4205200043507 ms across20 actual test images; two threads, includes decode/transform/head/backbone, excludes cold import/load/upload. API first-load can take seconds; bounded15-second response deadline and one worker slot. No GPU/Colab required. Field selective accuracy remains poor; release is research/demo-only with prominent UI warning and no treatment recommendations.
