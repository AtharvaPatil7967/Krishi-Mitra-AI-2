# K2 retrieval and citation evaluation

scripts/k2_rag.py verifies the position map and FAISS bytes and reconstructs all reviewed citations from ten historical English abstracts. The SHA-256 of the unchanged 20-vector index is b5549ba179f0a7a680a242c2b7c9d1b7d1ae8c01895ece674574a96279eadd85. Pinned Model2Vec potion-base-8M uses normalized 256-dimensional mean embeddings. The approved register carries publisher, rights, version, dates, crop and geography. The fixed development bank contains eight positives and sixteen abstentions. All methods found the correct document first on eight positives, so document recall@3, MRR and nDCG@3 were 1. Fixed-denominator document precision@3 was 0.333 with one judged relevant article per case.

| Method | Direct evidence @3 | Correct abstention | Median ms | New numerical anchors @3 |
|---|---:|---:|---:|---:|
| Prior dense |6/8|15/16|0.70|1/2|
| Scoped dense |6/8|16/16|0.43|1/2|
| Body first |6/8|16/16|0.34|2/2|
| BM25 |7/8|16/16|0.36|2/2|
| Reciprocal rank fusion |6/8|16/16|0.39|1/2|

All five rejected eight further unsupported probes including crop and region mismatch, conflict, ambiguous wording, multiple intents, injection, unsupported scheme eligibility and missing price evidence. Both new positive questions used Rajasthan potato study 2376. Scoped dense returned the mulch rate with its t/ha unit but missed the 20 mm treatment despite returning the right article. The number and unit checks compare literal evidence in the appropriate geographic scope. Treat them as reported research only. They do not certify recommendations or generated claims.

All 20 structured excerpts exactly matched source text, crop, geography and identifiers. Modified body, version and offset were rejected. Code checks and developer judgments lack independent agricultural adjudication. The private rag.json includes ranks at 1, 3, 5 and 10 and annotated extra queries. No reranking model was downloaded.

## Ingestion rehearsal

The approved register, repository checks, section extraction, deterministic chunk IDs, encoder and FAISS builder are reused. The active snapshot has 20 distinct bodies. In-memory chunk size/overlap variants 80/0, 110/1 and 210/1 produced 31, 30 and 14 passages. They found 3, 4 and 4 of four comparable anchors versus 4/4 active and abstained on all 16 negatives. No model or index change justified. Require source registration, rights and duplicate review, regional metadata, evaluation on unseen sources, explicit promotion authorization and rollback per [expansion plan](AGRICULTURAL_KNOWLEDGE_EXPANSION_PLAN.md). No unapproved documents were ingested.

