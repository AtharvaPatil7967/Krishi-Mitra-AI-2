# Phase D Part 1 execution report

15 December 2026. The local knowledge system now has a separate reviewed-document candidate builder, stronger crop and geography filtering, checked scheme source identity and expandable farmer-facing citations. Developer comparisons and read-only API replay were captured in a new private operator report. Independent adjudication, additional approved corpus coverage and hosted activation remain separate work.

## Corpus and acquisition

The active baseline is 10 approved English horticulture abstracts, 20 indexed passages, 256 embedding dimensions and two factual scheme references outside FAISS. Crop coverage is four tomato, two potato, two onion, one cabbage and one brinjal article. Topic coverage is four irrigation, four soil nutrition, one disease resistance and one protected cultivation article.

The active index and position map were exported read-only and hashed before editing. Verification after the implementation matched the original artifact and publication version. The embedding model and 150-word, one-sentence-overlap section chunker remain active. No real document or scheme reference was added in this part. Permission-pending source leads stay outside the corpus. The private candidate path was exercised with explicitly synthetic material. [Source inventory](RAG_KNOWLEDGE_SOURCE_INVENTORY.md) · [Ingestion workflow](RAG_INGESTION_PIPELINE.md)

## Retrieval and local answering

- Compared prior dense, scoped dense, body-first, BM25 reranking and reciprocal rank fusion on the same 24 development questions. The active scope change withheld a Rajasthan study from a Pune question. Unsupported abstention improved from 15/16 to 16/16. Document recall remained 8/8, and exact passage support remained 6/8. BM25 reached 7/8 direct passages, with the same unsupported abstention. It remains a candidate pending independent evaluation.
- Compared three bounded section-aware chunk settings. The smallest setting lost one of four directly supported passages on the anchor-labeled subset. The two larger settings tied the active chunker. Private candidate index footprints ranged from 14,381 to 31,789 bytes.
- The local API verified all eight source citations across 24 development calls. The assistant correctly handled the six scripted scenarios, verified its two research citations and excerpts, and abstained in all three unsupported scenarios. It presents reviewed source excerpts, publication context, and limitations. The underlying claim support was judged for this curated set only. Independent accuracy, factual applicability and unsupported-claim rates remain unavailable.
- The historical compatibility replay kept 0.75 Recall@3, 0.25 Precision@3, 0.75 MRR and all seven unsupported abstentions. Returned citations matched the approved excerpts. Warm API median was 13.7 ms and p95 40.6 ms. The assistant median was 23.5 ms across six calls. [Retrieval comparison](RAG_RETRIEVAL_COMPARISON.md) · [Evaluation detail and missing evidence](RAG_EVALUATION_REPORT.md)

## Farmer and operator experience

The assistant shows publisher and publication date beside source links and expands the section or page, review date and license on request. Excerpts remain quotations from the reviewed corpus. Research-only disease handoff, archived market observations, confirmed-only official publication, and replay remain distinct. The programme directory checks stored details against the reviewed source list and keeps its freshness and eligibility cautions.

The private snapshot `1169f195-f00b-442f-b5c2-a20a7a0ea326` contains corpus coverage, both preserved and candidate metrics, exact citation checks, gaps and API timings. The local-only provider contract still has explicit opt-in, a zero default request budget, an allowlisted endpoint, tool/citation binding, bounded output, timeout recovery and usage tracking. No hosted request was made. [Existing hosted preparation](ENHANCEMENT_D_HOSTED_PROVIDER_AUDIT.md)

## Verification

| Check | Result |
|---|---|
| Backend | 263 passed. Two additions cover Markdown and structured extraction, prompt-like source text, reviewed candidate output and duplicate and approval rejection. Existing integration tests also exercise the strengthened geographic gate. |
| Farmer browser | 34 development and 34 compiled passed, including the expanded research citation and accessibility check. |
| Private operator | 29 passed across the original and derived snapshots, including seven checks against the new Part 1 view. |
| Total | **360 test executions**, up from 351 through two backend additions and seven tests on the new private snapshot. |
| Package, type and integrity | Python dependency consistency, TypeScript, production build and exact OpenAPI comparison passed. The 225-file rehearsal `2739c1524f36471a9f29a9c08ec5dbf9` passed runtime permissions, restart and shutdown. Whole-API peak working set in this run was 450,887,680 bytes, about 430 MiB. |
| Data and credentials | All 35,479 historical archive rows and their ordered hash matched. Migration 0003, the empty confirmed-only publication view, active 20×256 FAISS artifact and research-only vision checkpoint were verified. The credential scans found zero matches. |

The first browser run exposed a duplicate clarification rendered both in the assistant answer and in the tool card. Removing the duplicate card text restored the expected single message. Both browser builds passed after that correction. A standalone synthetic candidate built a one-passage FAISS file. A pending-approval fixture left only the private ingestion failure report.

## Readiness

The existing application remains conditionally ready for a trusted local demonstration. Before widening agricultural recommendations or selecting a challenger, obtain exact document permissions and an independent evaluator with source/span and geography judgments. Pesticide instructions, novel disease claims, scheme eligibility and current forecasts require their own reviewed evidence. Phase D Part 2 requires separate authorization and a cost and privacy review before hosted evaluation. Controlled staging and public release remain blocked. [Limitations](RAG_KNOWLEDGE_LIMITATIONS.md) · [AI work queue](REMAINING_AI_WORK_QUEUE.md)
