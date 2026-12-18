# Vision model registry - research/demo only

Selected run 20261118T050148Z-30a6a2cc. Artifacts under ignored models/vision/20261118T050148Z-30a6a2cc/weights.pt and metadata.json; active.json selects a unique run. DISEASE_RUN.json tracks expected metadata digest. Metadata SHA and weights SHA are checked before load; path traversal is rejected. torch.load uses weights_only=True and CPU mapping; no user-provided model or remote checkpoint load. Native pretrained ImageNet backbone initialization is only done in authorized training, not on API startup.

Model architecture: MobileNetV3-small frozen ImageNet features plus trained seven-class linear head, train-only mean/std. Baseline RGB-histogram head evaluated separately. The checkpoint includes backbone/head weights and normalization tensors; metadata stores classes, image transforms, hyperparameters, versions, source/split checksums, metrics/confusion, abstention, latency, license and code hashes. New training run preserves older runs; do not silently overwrite. No user-image inference history or bytes are persisted.

Data/models and new vision algorithms carry CC BY-SA3.0 per PlantVillage author terms, with original authors and TorchVision attribution; see backend/app/vision/LICENSE.md. PlantDoc test images use publisher CC BY4.0 attribution and never train the head. Full package versions are locked; install CPU wheels using the PyTorch CPU index.

Clinical/agronomic deployment not validated. Seven output labels, limited real-world accuracy and25% unsupported-negative false acceptance remain explicit. Thresholded scores are not calibrated probabilities; no symptoms, treatments or citations invented.
