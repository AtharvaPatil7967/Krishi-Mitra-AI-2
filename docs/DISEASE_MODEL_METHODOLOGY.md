# Disease model methodology - Stage 5

Scope: seven labels only, potato healthy/early blight/late blight; tomato healthy/bacterial spot/early blight/late blight. No clinical/agronomic diagnosis claims. New pinned PlantVillage color images only for learning; external PlantDoc test images remain untouched for selection. Exact immutable source revisions and licenses: DISEASE_SOURCES.json; acquisition/image SHA and leaf IDs: ignored raw manifest. Original paper confirms CC BY-SA3.0 including trained algorithms, beyond the mirror metadata alone.

CPU strategy: MobileNetV3-small ImageNet1K V1 frozen backbone, classifier replaced by identity for576-dimensional features. Baseline:48 RGB histogram bins plus6 channel moments,54 features. Both use a seven-logit torch Linear head with CrossEntropyLoss, train-feature-only mean/std normalization (minimum std .001), mini-batch32 AdamW lr.003/weight decay.01, up to150 epochs, best validation loss checkpoint, early stopping patience15 and improvement .0001. Seed42, deterministic torch algorithms, two CPU threads. No CUDA, end-to-end deep training, fine-tuning or Colab needed. No augmentation: features cached from deterministic transforms; validation/test never augmented. Selected architecture uses validation macro F1 only. Checkpoint chosen on validation loss, never on test.

Split: official color train/test lists respected. Physical leaf grouping keys resolved from publisher leaf-map; ambiguous/unmapped IDs excluded, not replaced by independent filename guesses. Official training groups ranked with seed42 SHA; first80% assigned training, remaining20% validation, whole group caps applied. Official test groups sampled independently, never reassigned to training. Exact/pixel duplicates and dHash<=4 components unioned; remove development overlaps with official test, and external overlaps with internal data. Audit retained component membership assertions. These safeguards cannot prove absence of all rotated/semantic duplicates. The evaluated subset is not the full official benchmark.

Inference preprocessing: bounded JPEG/PNG/WebP decode with bomb warnings treated as errors, EXIF orientation, RGB conversion; torchvision weight preset resize-short-side256 and center crop224, bilinear interpolation/antialiasing; ImageNet mean .485/.456/.406 and std .229/.224/.225. Same preset for frozen features and runtime. No learned preprocessing on held-out images. Source acquisition date is not capture time.

Uncertainty: raw seven-way softmax explicitly uncalibrated. Validation policy searches observed confidence values to maximize retained supported validation images with >=90% selective accuracy, <=10% false acceptance on separately acquired unsupported-crop validation images and at least10 accepts. Learned threshold .8526319265; validation coverage80.09%, selective accuracy93.64%, OOD false acceptance8.89%. This is an empirical operating choice, not an unknown-disease guarantee. No temperature scaling fitted. ECE and Brier scores are descriptive measurements only (DISEASE_CALIBRATION.json). Final API adds selected-crop consistency and a pixel-variability lower bound measured only from training images (.09557849); not a calibrated blur detector. Full final-service results are separate from softmax-only classifier/threshold metrics. No thresholds were changed using external test performance.

Runtime: only locally trusted SHA-checked metadata/weights, torch.load(weights_only=True,map_location=cpu), cached CPU model, one inference worker slot. Request body bounded to5MiB image plus64KiB multipart envelope before MIME parsing; duplicate/unknown parts rejected; filenames ignored. Actual content/format, MIME match, single frame, minimum32 pixels, maximum4096 per dimension and12MP enforced. Those are operational resource limits, not learned disease thresholds. No persisted user uploads. 15-second response timeout; a timed-out native worker cannot be forcibly killed, so the worker keeps its slot until completion rather than starting unlimited concurrent work.

Reproduce from Project/ with the documented CPU wheel index:

```powershell
.\.venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.lock --extra-index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe scripts\acquire_vision.py
.\.venv\Scripts\python.exe scripts\audit_vision.py
.\.venv\Scripts\python.exe scripts\train_vision.py
.\.venv\Scripts\python.exe scripts\verify_vision.py
.\.venv\Scripts\python.exe scripts\calibration_vision.py
.\.venv\Scripts\python.exe scripts\report_vision.py
```

Training emits a unique run and preserves previous versions. Capture package versions with the lockfile; run UUID/timestamps differ by design. Warm CPU latency measured on20 real held-out images, excluding cold import/load and upload. No pesticides/treatment recommendations; symptoms/guidance/citations remain empty pending reviewed knowledge service. Field accuracy is insufficient, so all functionality is research/demo-only. Stage6 is not implemented here.
