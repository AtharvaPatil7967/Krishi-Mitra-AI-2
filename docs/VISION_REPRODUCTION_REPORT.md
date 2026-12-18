# K2 screening replay and failure analysis

Run scripts/k2_vision.py in the pinned CPU environment. Both confusion matrices matched the saved checkpoint. All 44 single-image service acceptance decisions matched the batch quality policy after correcting the test harness to canonicalize crop IDs. An earlier assertion failed with raw lowercase names. These cases are all supported. The 48 unknowns are a separate batch cohort without crop hints.

Frozen 20261118T050148Z-30a6a2cc uses MobileNetV3-Small ImageNet V1, deterministic 224 square inputs, RGB means 0.485/0.456/0.406 and SD 0.229/0.224/0.225. Standardized frozen features feed a seven-output linear head. Historical AdamW used learning rate 0.003, batch 32, seed 42, maximum 150 epochs and patience 15. Uncalibrated softmax cutoff 0.852632, quality and crop checks remain unchanged. Weights occupy 3,858,583 bytes with SHA-256 5664a34d2343322d0d28f95ce938c86f358a0b97094fc293d71bcaee720fc7b7.

| Development-exposed set | Forced | Accepted correct | Coverage | Rejected |
|---|---|---|---|---|
| PlantVillage supported | 316/344 | 275/278 | 80.8% | 66 |
| PlantDoc supported | 18/44 | 13/22 | 50% | 22 |
| Unsupported crops | Inapplicable | 0/12 | False acceptance 25% | 36 |

External forced accuracy has an image-level Wilson 95% interval of 27.7–55.6%. Accepted accuracy spans 38.7–76.7%. Unsupported false acceptance spans 14.9–38.8%. No independence across plants or sites is established. The protected dashboard contains the full matrices and class breakdown. External macro F1 over the five represented classes is 0.3653, weighted F1 0.3697 and balanced accuracy 0.4022. Potato early and late blight each achieved 2/8 recall. Tomato bacterial spot achieved 1/9, early blight 9/9 and late blight 4/10. Six spot and four late cases went to tomato early blight. Its precision was 9/21. Neither healthy class had external positives. Two diseased leaves were forced into tomato healthy.

Twelve of 26 errors crossed crops. Mean grayscale brightness was 119.27 on errors versus 116.57 on correct cases. Horizontal absolute pixel difference at 128 square was 10.73 versus 10.00. Landscape fractions were 77% versus 67%. These weak proxies do not isolate camera quality, background, orientation, blur or multiple leaves. No reliable capture annotations, novel-disease or non-plant strata exist here. See private vision.json for sample hashes and disagreements. CPU median 29.08 ms and P95 235.40 ms over 44 service calls under concurrent load.

## Calibration and rejection

The 216 supported validation labels alone fitted temperature 1.29173. Raw to scaled ECE10 and multiclass Brier changed internally from 0.0295 to 0.0398 and 0.1366 to 0.1373. External values changed from 0.4560 to 0.4287 and 0.9867 to 0.9404. Keep raw operation and avoid classwise fitting with small cells. The dashboard gives ten-bin reliability coordinates and eight softmax-only risk points separately from service gates. Supported versus unknown AUROC on the internal test was 0.865 for max softmax, 0.877 for negative entropy and 0.909 for nearest training centroid cosine. Validation favored entropy. No new operating point was selected.

## Challenger research

scripts/k2_candidates.py uses the shared train_head configuration and requires supplied, checksum-verified weights for candidate fitting. Only the Small pretrained file was in the project cache. No fit, network or GPU use occurred. Five warm single-image zero-tensor forwards per untrained backbone on two CPU threads measured the following sizing estimates.

| Backbone | Parameters excluding classifier | Median ms |
|---|---:|---:|
| MobileNetV3 Small | 927008 | 6.17 |
| MobileNetV3 Large | 2971952 | 14.16 |
| EfficientNetV2 S | 20177488 | 82.30 |
| ConvNeXt Tiny | 27818592 | 82.89 |

Request licensed Large weights first if the acquisition is approved. Fit only the frozen development splits and evaluate with the identical class, preprocessing and rejection protocol. Sizing cannot establish performance gains. No scientific need for cloud training has been established. [Independent evaluation protocol](INDEPENDENT_VISION_EVALUATION_PROTOCOL.md)

