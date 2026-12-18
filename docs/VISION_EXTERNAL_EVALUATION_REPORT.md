# Phase B external vision evaluation

The active MobileNetV3-small artifact was re-run on the pinned splits. Both saved confusion matrices reproduced exactly. The champion was tested with the existing raw softmax threshold and separately with the additional photograph-quality checks. Known PlantVillage and PlantDoc examples used the correct crop as in the original service audit. The potato pilot was run both without a crop hint and with Potato selected.

| Metric | PlantVillage test, n=344 | PlantDoc, n=44 |
|---|---:|---:|
| Forced top-1 accuracy | 316/344 (91.9%) | 18/44 (40.9%) |
| Macro precision across present reference labels | 0.922 | 0.412 |
| Macro recall across present reference labels | 0.923 | 0.402 |
| Seven-class macro F1 | 0.919 | Unavailable, two healthy classes absent |
| Weighted F1 | 0.915 | 0.370 |
| Healthy versus diseased correct | 343/344 | 42/44, all references diseased |
| Existing service accepted | 278/344 | 22/44 |
| Correct among accepted | 275/278 | 13/22 |
| Supported rejection | 66/344 | 22/44 |
| Additional quality rejections | 0 | 0 |

Raw internal errors clustered around tomato early blight, with 18/52 wrong. PlantDoc tomato early blight was 9/9 top-1. The other four reference labels together were 9/35, including 1/9 for tomato bacterial spot. Population support differs substantially across classes. All per-class metrics and confusion matrices are retained in the private comparison and operator view.

## Bangladesh potato pilot

| Publisher label | Files after audit | Accepted by service | Accepted correct supported label |
|---|---:|---:|---:|
| Healthy | 4 | 0 | 0 |
| Fungal Late Blight | 20 | 11 | 0 |
| Bacterial Soft Rot | 7 | 4 | Outside taxonomy |
| Viral Leaf Roll | 33 | 15 | Outside taxonomy |
| Viral PVX | 5 | 4 | Outside taxonomy |
| Viral PVY | 2 | 2 | Outside taxonomy |

Eleven of 24 supported images were accepted and zero of those produced the publisher’s supported reference label. The service falsely accepted **25/47** images carrying an unsupported disease label. All 36 accepted classifications without a hint were labeled tomato. With Potato selected, the service abstained on all 71 images, including all 24 with supported reference labels. The full archive includes many augmentations. The pilot froze 71 original-named files after excluding 13 potential duplicates and prior to inference. Publisher labels and a single site support a descriptive pilot. Independent label adjudication and capture groups are unavailable. None of these images was used for training, threshold selection, or temperature fitting. [Publisher data and license](https://data.mendeley.com/datasets/d5b3fzpw3g/1) · [Dataset inventory](VISION_DATASET_INVENTORY.md)

## Calibration and unknown-input diagnostics

A scalar temperature of **1.292** was fitted by minimizing negative log likelihood on the 216 known historical validation images. The code left acceptance and forced top-1 decisions fixed for the calibration comparison.

| Measure | Internal test raw → scaled | PlantDoc raw → scaled |
|---|---:|---:|
| 10-bin ECE | 0.0295 → 0.0398 | 0.4560 → 0.4287 |
| Multiclass Brier | 0.1366 → 0.1373 | 0.9867 → 0.9404 |

Maximum softmax, negative entropy and cosine similarity to training class centroids respectively achieved AUROC 0.865, 0.877 and 0.909 on the historical internal supported-versus-unknown cohort. Their validation AUROCs were 0.896, 0.928 and 0.887. The active operating point still accepted **12/48** internal unknown-crop inputs. These ranking measurements provide no release threshold and do not establish open-set rejection. No independent non-plant cohort was available. Raw scores remain labeled uncalibrated in the application.

The new photo checks rejected no supported images in the historical PlantDoc sample or the supported potato pilot. The synthetic API tests verify extreme darkness, brightness and very low detail. These checks do not measure the prevalence of real blurry or overexposed field uploads. [Model comparison](VISION_MODEL_COMPARISON.md)
