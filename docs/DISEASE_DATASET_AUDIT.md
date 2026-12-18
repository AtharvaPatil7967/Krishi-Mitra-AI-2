# Disease dataset audit - 18 November 2026

New acquisitions only, no prototype images/weights. Sources: https://huggingface.co/datasets/mohanty/PlantVillage and https://github.com/spMohanty/PlantVillage-Dataset ; external https://github.com/pratikkayal/PlantDoc-Dataset .

Pinned revisions: PlantVillage GitHub 7f7ecc7e1eaca78107e3affe7cb5abd9427e139a, HF 9e97599868962bd0079b8db4b7f1efa9185fa1e7, PlantDoc 5467f6012d78d1c446145d5f582da6096f852ae8. SHA-256, URLs, fetch timestamps, source paths, bytes and class/group/split membership per image: ignored data/raw/images/manifest.json. Acquisition script fetches only selected individual raw images, not 2.18 GB data.zip or unrelated crops. Total acquired 1393 images / 34811828 bytes. Capture dates unknown; paper/commit/download dates are not capture dates.

## Licensing evidence

PlantVillage HF card explicitly declares CC BY-SA 3.0. Original GitHub has no explicit root LICENSE in inspected tree, and HF loader contains an assumption comment; neither is silently treated as a separate license. Primary author paper https://arxiv.org/pdf/1511.08060 page7 explicitly releases data under CC BY-SA 3.0 and applies it to trained algorithms. This supports new acquisition and research training; vision algorithms/artifacts retain that license and attribution. Authors: David Hughes and Marcel Salathe; dataset/model paper Mohanty, Hughes and Salathe (2016), DOI10.3389/fpls.2016.01419. Code loader Apache header is not an image license. PlantDoc publisher LICENSE.txt explicitly CC BY4.0; cite Singh, Jain, Jain, Kayal, Kumawat and Batra, PlantDoc (2020), DOI10.1145/3371158.3371196. It contains internet-sourced examples; publisher labels are not independently pathologist-verified here.

## Selected class distributions

| Class | Official available train/test | Acquired train | Validation | Held-out internal | External |
|---|---|---|---|---|---|
| Potato___Early_blight | 836/164 | 100 | 32 | 52 | 8 |
| Potato___Late_blight | 788/212 | 100 | 32 | 52 | 8 |
| Potato___healthy | 120/32 | 96 | 24 | 32 | 0 |
| Tomato___Bacterial_spot | 1691/436 | 96 | 32 | 52 | 9 |
| Tomato___Early_blight | 785/215 | 100 | 32 | 52 | 9 |
| Tomato___Late_blight | 1534/375 | 100 | 32 | 52 | 10 |
| Tomato___healthy | 1261/330 | 100 | 32 | 52 | 0 |

Source metadata declares38 classes and54k color images; we measured selected-class official file-list counts above, not a census of all image bytes. Selection prioritizes tomato/potato only, capped by whole leaf groups (~100/30/50 per class, so caps can be exceeded by a few images from the final group). Internal test is a subset of official leaf-group-aware test and never moved into training. Validation is deterministically selected from official training leaf groups (seed42 hash ordering). Official-test membership retained even when conflicting development images are excluded. 2776 candidate images lacked a uniquely matched leaf group and were excluded before sampling; do not assume missing IDs prove independent leaves. This conservative subset is not the complete official benchmark.

Audit: 1393 acquired, 1389 retained, 4 excluded; 0 exact byte duplicate extras; 0 decoded-pixel duplicate extras; 1 candidate group/hash cross-partition pairs. Conservative union of known leaf ID, decoded-pixel hash and64-bit dHash Hamming<=4; no retained component crosses train/validation/test/external. Training images overlapping official test are excluded; external overlaps with internal are excluded. This checks selected data only, not unacquired images. Per-image reasons and reproducible split assignments: data/processed/images/splits.json. Difference hashing is imperfect; no guarantee of all semantic near-duplicates.

44 matched external images: Potato early/late blight, Tomato early/late blight and bacterial spot. Original PlantDoc test partition only; no external training or threshold selection. Tomato leaf and unmatched disease labels were not forced into healthy labels. External healthy classes absent. Unsupported-crop validation/test negatives: Apple healthy and bell-pepper healthy; the proposed corn class lacked usable mapped groups and was not used. Unknown negatives never enter seven-class head training. Healthy-class recognition is not disease-free certification. Onion/cabbage/brinjal/other crops and unlisted tomato/potato diseases unsupported.

Preprocessing: decode/EXIF transpose/RGB, documented bounds, torchvision ImageNet resize256/center-crop224/normalization. Corrupt or unsafe decode excluded. No augmentation used; frozen-feature extraction avoids label-changing transformations and validation/test augmentation. No learned image preprocessing fitted to test data. Model head standardization uses training features only. AIKosh/ICAR public page returned HTTP200 HTML; no authenticated download/license entitlement verified and no rice/maize data acquired. Future-only source; no restriction bypass.
