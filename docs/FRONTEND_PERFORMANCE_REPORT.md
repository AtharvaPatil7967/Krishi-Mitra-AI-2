# Mobile frontend performance · K.6

Two five-context batches per build on Edge 159.0.4402.55, 390 × 844 viewport, 4× CPU throttling, 150 ms network latency, 100,000/25,000 bytes/s down/up. Local NGINX HTTPS with gzip and a pinned certificate. The archived harness supplies fixed public catalogue and chart responses with 150/750 ms delays. A separate smoke test queries the actual restored archive. No success path was added to the app. The first baseline batch preceded extra waterfall instrumentation. Later runs captured completed request times. No screenshot time enters the Market or chart timings.

|Metric|K.5C rerun median|P95 / max|K.6 median|P95 / max|
|---|---:|---:|---:|---:|
|Home ready ms|2,244|3,773|2,158|2,312|
|LCP ms|2,132|3,280|2,046|2,264|
|Market ready ms|1,119|1,348|1,097|1,138|
|Price chart ms|944|1,051|928.5|952|
|Transport ms|923.5|964|909.5|951|
|Renderer task ms|1,811.5|3,843|1,654|1,888|
|Browser heap bytes|4,788,042|4,803,808|4,753,220|4,901,420|
|Initial CLS|0|0|0|0|

Earlier published medians were 2,141 ms Home and 1,080 ms Market. Home remained below 3,630. Market missed 1,022 by 75 ms in the pooled K.6 measurement. Market batch medians were 1,237 and 1,099 before, 1,067 and 1,102 after. The second pair shows no meaningful improvement. The 22 ms pooled change cannot be attributed confidently to code. CLS covers the initial observation window, not an entire session.

The client now resolves the Market module on arrival with a translated status and retry path. It avoids prefetching catalogues again on return to a mounted panel. Both browser modes checked retained selection and no additional commodity fetch. Public identifiers are the only prefetch. No private cache. Initial requests stayed at six and the chart used one price request, 19 total before transport. Initial JS plus CSS rose from 263,637 to 264,379 raw bytes and 82,976 to 83,144 gzip bytes. JS alone was 240,669 raw and 76,732 compressed on RC1. Market assets remained 34,443 raw bytes. The chart and transport remain separate from Home.

In a candidate trace public catalogues finished around 268 ms, CSS at 386 ms and Market JavaScript at 463 ms. The remaining interval includes React mounting, further requests and browser selection polling. No precise causal split was measured. Next isolate the selector form from replay/secondary panels and profile actual low-end devices before any further change.
