# Screening HTTP 503 investigation

**ROOT CAUSE NOT ESTABLISHED.** Stage 14 recorded one HTTP 503 at 01:04:02 on 24 November 2026 (host IST), request `5239b757-657a-436a-9fed-5f6430cb877e`, with a duration of 15,204 ms. The harness captured status only. This is consistent with the existing 15-second response deadline. It cannot establish which work ran slowly or exclude another 503 path.

The Windows service verifies pointers, metadata and weights at preflight. Native Torch import and loading are lazy. A process-local semaphore covers decode, artifact checking, load and inference. The HTTP await is bounded to 15 seconds. The slot remains held while an already-running native call finishes. PostgreSQL is needed for deployed health and other services. The screening computation itself does not query it.

Phase A added private service events for `completed`, `worker_busy`, `artifact_unavailable`, `model_load_failed`, `response_timeout`, rejected input and unexpected failure. Records contain the generated request identifier, measured duration, known model version, sampled cache and slot states and the normal logger timestamp. Some failures occur before model identity resolves. Neither image, filename, user input nor raw exception detail is logged. Thresholds, timeouts, confidence labels and research warnings were preserved.

| Controlled condition | Observation |
|---|---|
| Initial fresh process | 5,119.9 ms end to end, HTTP 200. Log: 01:26:08 IST, request `cf42c8c0-6eaf-4f1b-bd43-df8332bcce9a`, 5,110 ms application time, empty cache, available slot on completion. |
| Same process, warm | Five successes, median 36.9 ms, range 35.4–37.7 ms. |
| Fresh process after restart | 3,572.1 ms end to end, HTTP 200. Log: 01:26:16 IST, request `0878fe98-dceb-418f-aa0b-30b286a5cf84`, 3,567 ms application time, empty cache and available slot. |
| Intentional busy worker | New API regression holds the only slot and verifies a 503 logged as `worker_busy` with matching request ID. |
| Forced model failure | New API regression injects a loader failure and verifies `model_load_failed` with matching request ID and redaction. Missing artifact and timeout behavior remain covered by the existing suite. |

Both cold runs used model 20261118T050148Z-30a6a2cc and the same approved held-out image. Startup readiness was 2.14 and 1.58 seconds. The API listener peak working set was 445,861,888 bytes during the initial process lifetime. Successful repeats establish bounded evidence and do not resolve the intermittent historical cause. [Phase A test measurements](ENHANCEMENT_A_TEST_REPORT.md)
