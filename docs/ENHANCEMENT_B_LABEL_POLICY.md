# Phase B label policy

Use the seven current public labels exactly as listed by the active class registry. Store crop species, condition and reference evidence separately during review. Healthy is crop-specific and describes the reference assessment. Leave visually uncertain or multiply affected items ambiguous unless the evaluator can verify a single target using source evidence. Do not infer diagnosis from a filename alone.

| Private category | Definition |
|---|---|
| unknown_crop | A reviewed species outside tomato and potato. |
| unknown_disease | A known target crop with a reviewed condition outside the seven-class training set. |
| ambiguous | Insufficient evidence, reviewer disagreement, unclear crop or multiple competing conditions. |
| non_leaf | A verified background or other object without an assessable leaf. |
| unusable | Focus, obstruction, framing or quality makes screening unassessable. Unsafe decodes are reported as input rejection before model scoring. |

Keep the new categories in the offline manifest only. Record source label, evidence, independent reviewer identifier and disagreement decision for the external set. Use pseudonymous capture and data-owner identifiers. Do not ingest precise location, faces or personal EXIF fields unnecessarily. Strip identification metadata from authorized working copies and fingerprint the actual retained bytes. Resolve conflicting duplicates with a reviewer or quarantine the entire component. [Prediction contract](API_CONTRACTS.md)
