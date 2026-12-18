# Final performance evaluation · K.6

Matched means the same local synthetic operations, browser settings, CPU-only runtime and latency controls. Separate processes, background load, OS paging and caches still vary. All P95s use the nearest rank. With fewer than 20 samples the P95 equals the maximum. These are engineering observations, with no inference about population percentiles.

## Serving measurements

The API and database images were unchanged. Each HTTPS benchmark has one first call and five subsequent samples. Prior values are from the corresponding K.5C patched Docker run. Times in ms.

|Operation|Earlier warm median|K.6 first|K.6 warm median|K.6 warm P95 / max|
|---|---:|---:|---:|---:|
|Login|432.94|544.52|420.36|434.10|
|Owner overview|9.93|13.90|13.48|16.49|
|Reviewed retrieval|27.00|37.93|26.98|29.40|
|Historical prices|8.85|12.93|13.95|17.79|
|Manual two-tool review|142.82|185.48|156.42|186.70|
|First stream event|4.62|6.63|5.93|12.52|
|Complete stream|93.64|118.81|96.36|121.76|

The increased overview, price and manager medians merit a larger quiet-host sample. Retrieval includes verified citation output. No checks were bypassed. Eight read-only EXPLAIN ANALYZE probes of the same exact archived series and origin used an index scan. PostgreSQL execution median was 0.088 ms and P95/max 0.227 ms, excluding planning, HTTP and process overhead. A database index change was unjustified.

## Decision review

The synthetic multi-tool workload took 112.85 ms median, 130.61 ms P95/max versus sequential HTTP at 296.10 and 337.93 ms, five samples per arm. Routing without tools took 50.17 and 51.86 ms. Three workers completed six multi-tool requests at 409.20 and 829.10 ms. First event latency does not represent completion.

See [mobile timing and transfers](FRONTEND_PERFORMANCE_REPORT.md), [CPU and memory](CPU_RESOURCE_OPTIMIZATION_REPORT.md) and [container startup](CONTAINER_PERFORMANCE_REPORT.md). Market remains outside target. Avoid generalizing two batches of five to rural devices.
