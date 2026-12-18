# Reliability summary

Snapshot `428148ff-d138-4509-9d0b-88e06e3af591` captured 2026-11-19T12:21:57.746645+00:00. Git revision: unavailable (no committed HEAD).

Recorded Stage 11 benchmark: one first use and twelve warm calls per operation; twelve additional calls across four concurrent readers. Process-local diagnostic counters expire with their process. The process sample includes the reserved evaluation route returning HTTP 501.

| Measure | Scope | Condition | Result | n |
| --- | --- | --- | --- | --- |
| median latency | historical benchmark | Health | 1.53 ms | 12 |
| p95 latency | historical benchmark | Health | 1.9 ms | 12 |
| median latency | historical benchmark | Historical price query | 4.03 ms | 12 |
| p95 latency | historical benchmark | Historical price query | 4.53 ms | 12 |
| median latency | historical benchmark | Historical forecast replay | 15.75 ms | 12 |
| p95 latency | historical benchmark | Historical forecast replay | 48.65 ms | 12 |
| median latency | historical benchmark | FAISS retrieval | 4 ms | 12 |
| p95 latency | historical benchmark | FAISS retrieval | 4.37 ms | 12 |
| median latency | historical benchmark | Local assistant market turn | 71.3 ms | 12 |
| p95 latency | historical benchmark | Local assistant market turn | 74.75 ms | 12 |
| requests | historical benchmark | — | 77 count | 77 |
| errors | historical benchmark | — | 0 count | 77 |
| timeouts | historical benchmark | — | 0 count | 77 |
| requests | runner process | — | 3 count | — |
| errors | runner process | — | 1 count | — |
| capacity rejections | runner process | — | 0 count | — |
| database available | runner process | — | 1 count | 1 |
| provider errors | runner process | — | UNAVAILABLE | — |
| timeouts | runner process | — | UNAVAILABLE | — |
| deployment-wide requests | runner process | — | UNAVAILABLE | — |

Stage 11 laptop benchmark included 65 first/warm observations and twelve additional concurrent price requests. Peak memory and sustained capacity remain unmeasured. The process sample is an isolated Stage 12 read-back.
