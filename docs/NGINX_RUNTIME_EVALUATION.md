# NGINX runtime evaluation · K.5B

The final image runs NGINX 1.30.9 as UID 101. The packaged [configuration](../deploy/nginx.conf) passed nginx -t inside the container. The final default configuration was compared byte-for-byte after trimming end whitespace, with no test mount left at /etc/nginx/nginx.conf.

| Verification | Observed result |
|---|---|
| Static and SPA | React HTML and the deep route returned the same shell. Index JS, shared JS and CSS decoded identically to uncompressed responses. Versioned assets had immutable caching. |
| API | /health and the database readiness route returned 200. Unknown API paths, developer docs, operator content and reserved evaluation content returned 404. |
| Privacy | Shell and private responses tested as no-store. Frame denial present. Authenticated JPEG retrieval and reviewed HTML report worked. A second owner could neither read the first farm nor export its contents. |
| Ingress | Unknown Host 421, wrong Origin 403, registration without fixture authorization 403. Supplied forwarding headers did not redirect the health request. Configuration clears incoming forwarding addresses and sets a fixed upstream Host and HTTPS protocol. Uvicorn ignores proxy headers. No backend header echo endpoint was added. |
| Size limits | 65,537-byte ordinary request and 5,308,417-byte prediction request returned 413. A valid synthetic observation photo upload and a separate CPU inference request succeeded. |
| Streaming | Start event received, cancellation request accepted at 202, cancelled terminal result received. Partial review and six concurrent reviews verified. |
| Failure | Stopped API 502. Paused API 504 after 90.489 s, followed by 200 after unpause. Stopped database 503 on database readiness. A direct gateway restart retained all 18 compared tables. |
| Release gates | Archived forecast succeeded. Live forecast and unpublished latest price view returned 503. The browser still rendered historical prices. |

Docker Desktop did not bind the host ports for the internal network. The [local byte transport](../deploy/k5b_tunnel.py) multiplexes the two fixed endpoints over a Docker exec stream inside the API container. It never terminates TLS and never accepts arbitrary destinations. The browser and HTTPX used this route. During API interruption the test used curl inside the gateway itself so the test channel remained independent. No external network or third-party tunnel was used. Direct published-port connectivity remains unverified for future staging.

[HTTPS controls](CONTAINER_HTTPS_VERIFICATION.md) · [Performance](CONTAINER_PERFORMANCE_REPORT.md) · [Runtime evidence](../.local/evaluations/phase-k5b/km5b4fcb9e87f317/results.json)

