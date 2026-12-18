# Vision inference performance

Measured on the same Windows CPU and pinned PlantVillage test photo with five fresh processes per configuration. Each process made one first request and eight warm requests using the same multipart API via the ASGI test client. This benchmark excludes browser upload and socket latency.

| Measure | Prior lazy model loading | New startup preparation |
|---|---:|---:|
| Lifespan startup, min / median / max | 27 / 34 / 84 ms | 6,532 / 7,411 / 8,575 ms |
| First request, min / median / max | 6,272 / 7,340 / 8,163 ms | 115 / 121 / 127 ms |
| Startup plus first request, median | 7,375 ms | 7,526 ms |
| Warm median, 40 requests each | 39.2 ms | 38.7 ms |
| Warm p95 | 44.3 ms | 46.1 ms |
| HTTP errors or timeouts | 0/45 | 0/45 |

The first image waits about 7.2 seconds less once the health endpoint is ready. CPU initialization moved into startup, so total time from a stopped service is similar and was slightly higher in this sample. The warm differences are small. Five fresh processes per configuration are too few for a useful cold p95.

The separate loopback deployment rehearsal reached readiness in 10.26 seconds initially and 10.23 seconds on restart. Its first screening probe completed in 61.3 ms, and the observed API peak working set was 450,457,600 bytes, about 430 MiB. Those measurements include the deployment stack and are separate from the test-client experiment.

Startup preparation verifies the champion identity and initializes the CPU model, transform and scoring kernels on a generated neutral input. It uses the existing two-thread CPU setting, one model cache per process and one active request inference slot. A verified byte stream is used for checkpoint loading. The application can start with lazy loading when `KM_VISION_PREWARM=false`. If preparation fails, the other API tools continue to start and screening follows its existing unavailable path.

Five warm pairs of simultaneous image requests each produced one 200 and one deliberate busy 503. A subsequent retry gave 200. The 15-second request deadline remains in place, and CPU work already in progress keeps its slot until it finishes. No model conversion or quantization was used.

Reproduce with `scripts/benchmark_vision.py <private-output> --prewarm`. The preserved prior implementation copy and both raw measurement series are in the private Phase B work folder. [Earlier performance evidence](ENHANCEMENT_B_PERFORMANCE.md)
