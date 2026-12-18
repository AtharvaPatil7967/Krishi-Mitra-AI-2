# Retrieval evaluation, 18 November 2026

Ten approved English abstracts supplied the evidence. Eight development queries and fifteen separate held-out queries use publisher article IDs as relevance labels. Three scheme queries test the independent directory. Cases are curated from this collection and do not represent farmer traffic or an independent agronomist evaluation. [Questions and expected sources](RAG_EVAL_CASES.json)

## Development

Six development questions have a relevant document and two require abstention. Sentence targets of 75/0, 110/1, 150/1 and 250/0 words/overlapping sentences produced 34, 30, 20 and 10 passages. Each configuration achieved document recall@3 and MRR of 1.00 and abstained on both negatives. With that tie, 150/1 retained trial context while allowing multiple excerpts for longer abstracts. No held-out example was used to select the chunk size or similarity threshold. [Development results](RAG_DEVELOPMENT.json)

## Held-out results

| Measure | Measured result | Denominator |
|---|---:|---|
| Document recall@3 | 0.75 | 6 of 8 answerable questions retrieved the labelled study |
| Precision@3 | 0.25 | 6 labelled hits across 24 available slots, counting empty slots |
| Mean reciprocal rank | 0.75 | All six hits ranked first. Two misses scored zero |
| Abstention on unsupported questions | 1.00 | 7 of 7, including ambiguous, region-filtered, conflicting-scope, time-sensitive and injection examples |
| Citation resolution | 6/6 | Document identity, title and exact normalized text slice |
| Passage directly supports the requested detail | 5/6 | Content inspection of the six returned excerpts |
| Scheme discovery | 3/3 | Two expected top references and one empty result |
| Local service latency | 2.32 ms median, 241.00 ms maximum and nearest-rank p95 | 15 sequential service calls, including the first model load |
| FAISS serialized index | 20,525 bytes | 20 vectors of 256 float32 values and header |
| Embedding matrix | 30,236,672 bytes | Resident weight array only. Tokenizer, runtime and SQL buffers are additional |

The service abstained on answerable onion bulb-diameter and brinjal fruit-quality questions. The returned leaf-curl passage identifies the experiment and high-yielding lines, but does not identify which lines showed lower leaf-curl severity. The other five excerpts directly support the requested detail within their study settings. A document hit alone would overstate coverage. [Complete per-query output](RAG_HELD_OUT.json)

After the first evaluation, separate exploratory QA uncovered sugarcane retrieval borrowing an onion trial and a Punjab potato request borrowing a Rajasthan trial. Scope checks were tightened and those examples added to regression tests. On rerun the frozen held-out outcomes were unchanged. The rerun uses the same test set and does not add independent evidence of generalization.

The source text injection fixture was rejected during parsing. Synthetic tests exercise missing and corrupt artifacts, license refusal, non-public addresses, invalid queries, failed publication rollback, deletion and restoration. End-to-end browser cases use actual licensed passages and department links. The final run passed 144 backend cases, 20 Edge browser cases, TypeScript checking and the production build.

There was no authorized hosted model credential or generated answer. Generated-answer faithfulness, unsupported-claim rate and generation latency were therefore unmeasured. The five-of-six content review measures support for retrieval only.
