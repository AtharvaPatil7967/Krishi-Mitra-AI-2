# Phase D retrieval experiments

Both variants used the same in-memory reconstruction of the frozen corpus, original embedding, index fingerprint, geographic/crop gates and per-document return cap. Baseline orders eligible paragraphs by semantic similarity. The candidate orders the same eligible set by exact query anchor coverage in the passage body, breaking ties by semantic rank. No change was made to the active rank order. Eight English development questions included four answerable and four unsupported cases.

| Configuration | Recall@1 / @3 | Precision@3 | MRR | Passage Recall@3 / nDCG@3 | Abstained |
|---|---:|---:|---:|---:|---:|
| Semantic baseline | 1.00 / 1.00 | 0.333 | 1.00 | 0.50 / 0.50 | 4/4 |
| Body-first candidate | 1.00 / 1.00 | 0.333 | 1.00 | 0.50 / 0.50 | 4/4 |

Both returned four matching article IDs and two directly supporting excerpts. Raipur tomato treatment arms and Kota potato reference variety were supported. The selected excerpts for mulch outcomes and cabbage morphology did not support the asked details. The candidate cannot recover passages removed by the existing quality gates. The study provides no measured ranking gain and no independent accuracy claim.

Run `python scripts/evaluate_phase_d.py` with the existing approved local assets. It writes aggregate and per-case JSON to stdout. Add `--dashboard-from 428148ff-d138-4509-9d0b-88e06e3af591` to create a new private operator snapshot with the development table and unmeasured status labels. Original reports remain available under their original identity. [Evaluation protocol](ENHANCEMENT_D_EVALUATION_PROTOCOL.md)
