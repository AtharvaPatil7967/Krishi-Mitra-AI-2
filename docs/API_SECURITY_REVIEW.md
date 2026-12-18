# API security and operational policy

The normal launch uses loopback, one Uvicorn worker, `--no-proxy-headers` and `--no-access-log`. The application emits request ID, status and elapsed milliseconds. Unexpected failures log the exception class. HTTP client request logging is suppressed. CORS accepts configured origins and GET/POST with credentials disabled. Local development uses HTTP. External origins must be concrete HTTPS origins, and API Host names are separately allowlisted. Set `KM_DOCS_ENABLED=false` to disable OpenAPI, Swagger and ReDoc in restricted environments.

| Control | Current setting |
|---|---|
| Intake | 64 KiB for JSON, 5 MiB plus 64 KiB multipart envelope, 8 KiB query string, 12 seconds to receive POST body. Both declared and streamed size are checked. |
| Admission | Up to 16 active versioned API requests and 600 admissions in a rolling 60-second process window. Capacity errors use HTTP 429 with Retry-After. Health stays available outside the versioned quota. |
| Content and methods | POST requires JSON except the disease multipart endpoint. Encoded bodies are declined. Routes declare their supported methods. Strict domain schemas reject unknown fields and invalid ranges. |
| Errors and headers | Structured errors carry the generated correlation ID. Unexpected exceptions produce a generic 500. Unknown field names are redacted from validation responses. API responses are no-store, nosniff and frame-denied, with default-deny API content policy. |
| Diagnostics | Aggregate requests, errors, cumulative duration and capacity rejections available in application state. No metrics HTTP endpoint. Aggregate tool events retain the tool name and outcome. |
| DB and external HTTP | Pool size 5, overflow 3, checkout 4 s, connect 5 s, statement 15 s and lock wait 4 s. External JSON uses fixed production service URLs, TLS, no redirects, up to three attempts and 8 MiB decoded body cap. Up to 30 weather upstream attempts per process per minute. |
| Inference | 5 MiB actual image, JPEG/PNG/WebP format matching, one frame, 32–4096 pixels each dimension and 12 MP ceiling. One inference slot, 15 s caller timeout. A running CPU operation holds its slot until it finishes. |

A Host allowlist and CORS provide browser/request-boundary controls. Authentication is provided only for possession of an ephemeral session. Staging needs a private access boundary, verified runtime credentials and disabled development docs. Public deployment needs a trusted TLS terminator, specific proxy identities, global quotas and tested operator controls. The production HTML now embeds a default-deny CSP allowing same-origin scripts and styles and the configured API origin. All 28 browser journeys passed against that bundle. TLS, HSTS and a frame-ancestors response header still require verification at the hosting origin. Stage 11 exercised local HTTP only. [Session review](SESSION_SECURITY_REVIEW.md) · [Finding tracker](SECURITY_FINDINGS.md)
