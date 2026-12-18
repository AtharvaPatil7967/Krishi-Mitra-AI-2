# Phase B experiments

| Track | Disposition and reason |
|---|---|
| Frozen baseline | Verified pointers, saved evaluation evidence, local image integrity and CPU serving. The held-out records were used only as historical diagnostics. |
| Frozen head retraining | Registered design only. No approved training/development/independent bundle with the necessary coverage and provenance. |
| Limited layer fine-tune | Deferred until grouped evidence shows whether the simpler head is insufficient. |
| Separate crop gate or feature-distance rejection | Deferred until suitable unknown development and independent negative populations are available. |
| Calibration | Existing metrics audited. Candidate scaling was not fitted. |
| Data and pairing infrastructure | Exercised approved/disallowed sources, invalid paths and checksums, labels, exact/resized duplicates, study and capture separation, paired coverage and invalid probabilities with synthetic tests. These tests are software evidence. |

No experimental weights, training logs, epochs or new accuracy values exist. Future runs need versioned manifests, seed, transform and hyperparameter records, selected epoch, architecture and normalization, exact package versions, verified checkpoint hashes, hardware and reproducible inference measurements. Store candidates under versioned private directories and keep the active pointer separate. [Pretraining protocol](ENHANCEMENT_B_EVALUATION_PROTOCOL.md)
