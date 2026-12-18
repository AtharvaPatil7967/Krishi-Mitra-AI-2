# Phase E network recovery and low-bandwidth checks

Representative local user journeys use the restored database, frozen models, approved knowledge and local tools. Provider checks use the existing bounded Pune weather workflow. Other delays, interruptions and failures are Playwright fixtures.

| Workflow | Controlled condition and check |
| --- | --- |
| Market | Hold the first price response as a fixture while changing Pune to Pune (Pimpri). The real new request renders the exact market and the late first response leaves it intact. The date-free search sends one price query per submission. HTTP 503 followed by manual retry also reaches the real archive. |
| Weather | Existing fixture delays the response 350 ms, then tests provider rejection and retry. A stalled response with browser clock advanced to 81 s verifies the 80 s deadline and cleanup. Additional fixtures verify expiry and invalid responses. |
| Research | Toggle the browser offline after UI load, submit and verify the specific offline message. Restore the connection, confirm preserved input, and manually retry to obtain actual evidence. An independent controlled failure test checks loading and retry. |
| Assistant | Hold a synthetic HTTP 503 until loading is visible, then manually retry against local tools. Real flows check clarification, retained history and reset. An in-flight guard prevents duplicate submission. |
| Leaf | A 600 ms abstention fixture verifies progress and an uncertain result. A test-only HTTP 503 is followed by an explicit fresh attempt against the CPU model. Browser deadlines and duplicate guards supplement server-side limits. |
| Selling | Hold and then reject a test comparison, verify loading and error, and retry the scenario. The real regression verifies expected INR totals computed on the backend. |

The shared JSON request helper sets a finite deadline, forwards caller cancellation, releases its timer and surfaces offline versus server/network failure. Editable price and knowledge filters cancel previous requests. A fresh entry cannot be replaced by results from the canceled selection. Weather, selling, replay, photo and assistant operations guard duplicate submits with an in-flight controller while preserving existing waiting states. The UI waits for an explicit retry and does not promise that a server has stopped work if a request times out at the browser.

The controlled performance harness uses 150 ms latency, 100,000 bytes/s down, 25,000 bytes/s up and 4× CPU throttling, with 150 ms fixture delays for catalog and connection responses and 750 ms for archive prices. It records completion and request counts for both builds. This approximates a slow local lab scenario. Rural connectivity, multiple device/network combinations and field performance remain unmeasured. [Performance](ENHANCEMENT_E_PERFORMANCE.md) · [Verification](ENHANCEMENT_E_TEST_REPORT.md)
