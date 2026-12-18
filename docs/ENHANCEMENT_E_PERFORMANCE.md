# Phase E controlled frontend performance

The baseline is a saved Vite production build captured immediately before this phase's frontend changes. Compare it with the production build after the changes using the same Windows host, Edge 158.0.4370.33, Node 22.19.0 and browser fixture. Each build gets five fresh contexts at 390 × 844 CSS px with 4× CPU slowdown, 150 ms network latency, 100,000 bytes/s download and 25,000 bytes/s upload. The runs are sequential after the isolated rehearsal shuts down. The controlled API fixture waits 150 ms for health and catalogue responses and 750 ms for price responses. The static loopback server sends identity encoding. Gzip values describe asset sizes computed with Node zlib at level 9.

From the project root, run `node frontend/tests/measure-frontend.mjs <dist-directory>` once for each build. The script emits per-run samples and asset inventory as JSON. Keep both asset sets and lab output under the ignored local evidence directory. It replaces responses only within the benchmark browser. Operational tests use the real locally restored database and configured weather workflow.

| Asset | Before bytes | After bytes | Before gzip bytes | After gzip bytes |
| --- | ---: | ---: | ---: | ---: |
| Initial JS | 228,697 | 228,755 | 71,168 | 71,191 |
| CSS | 17,350 | 17,921 | 4,732 | 4,833 |
| Market | 13,001 | 13,851 | 4,048 | 4,293 |
| Leaf | 4,360 | 4,787 | 1,892 | 2,042 |
| Weather | 10,913 | 10,870 | 3,818 | 3,827 |
| Selling | 10,198 | 10,355 | 3,406 | 3,481 |
| Knowledge | 5,340 | 5,748 | 1,938 | 2,106 |
| Assistant | 5,747 | 5,958 | 2,283 | 2,361 |
| Shared request helper | 973 | 1,148 | 591 | 689 |

| Browser measurement | Before median (range) | After median (range) |
| --- | ---: | ---: |
| Overview navigation to connected status, ms | 3,528 (3,388–3,982) | 3,545 (3,209–3,687) |
| Initial LCP, ms | 3,300 (3,152–3,656) | 3,300 (3,160–3,428) |
| Initial CLS, short observation window | 0 | 0 |
| Initial requests | 4 | 4 |
| Lazy market navigation until both choices are selected, ms | 934 (926–1,057) | 997 (927–1,502) |
| Price submit until chart visible, ms | 959 (889–1,004) | 920 (891–1,045) |
| Price archive requests for a search without date limits | 2 | 1 |
| Requests across both tasks | 14 | 13 |

Five of five samples completed in each build. The two former requests ran in parallel, and elapsed-time ranges overlap. The measured optimization is the elimination of one archive request. Initial code and CSS grew slightly with the new behavior. The same lazy-loading architecture and URL-backed workspace state remain. Native SVG charts avoid a chart-library bundle. Image preview uses an object URL and releases it when no longer used. Ongoing work could profile large tables and repeated metadata calls. React render counts, preview timings and heap measurements were not collected. No INP or representative field Core Web Vitals are available. [Core Web Vitals](https://web.dev/articles/vitals) · [Network checks](ENHANCEMENT_E_NETWORK_TESTS.md)
