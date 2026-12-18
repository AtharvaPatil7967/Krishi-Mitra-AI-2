# Security readiness · local engineering review

The packaged startup now rejects live weather, a separate farm database URL, an inherited government API credential and web assets outside the file inventory. Startup installs the Python loopback guard. Native negative probes cover weather, hosted AI, alternate farm URL, missing vision pointer, changed web content, extra public file, incorrect migration and FAISS checksum. Synthetic tests also exercise the existing service limits and session isolation. The review confirmation rejects numeric 1 even though Python equality could accept it as true. The OpenAPI literal stays unchanged.

The service uses salted scrypt (N 65536, r 8, p 2) with two hash slots, 20 authentication attempts per minute and eight-hour sessions. HttpOnly SameSite strict cookies use the farm path. Farm writes check Origin and X-KM-Farm. CORS and trusted hosts use concrete origins. SQL parameters bind values and the evidence registry supplies fixed identifiers. The API enforces 64 KiB JSON, a 5 MiB upload plus multipart allowance, 16 in-flight requests and 600 arrivals per minute per worker. Optimization has separate bounds. Error bodies and logs use correlation IDs and categories. Verify upstream body limits and distributed abuse prevention before wider access.

HTML export uses an owner-scoped repeatable read, selection digest, strict confirmation, escaped text, attachment headers, no-store, restrictive document CSP and embedded JPEG data. Archived and changed sources trigger review. SHA-256 establishes byte consistency only. Private images require authentication and use normalized derivatives, short-lived blob URLs and revocation. No farmer-provided filename becomes a server path.

Production remains blocked on independent application assessment, host and backup controls, signed releases, credential rotation, authorization for wider authentication, verified TLS and secure cookies. The Python guard is process-local. Native egress and OS firewalls require separate verification. The configured-value scan cannot detect all unknown credentials. The review covered bounded local defensive tests.



## K4 assessment

For the latest session controls, privacy copy and review workflow, backup evidence, findings and independent assessment requirements see the [execution report](ENHANCEMENT_K_PART4_EXECUTION_REPORT.md) and [security gates](PRODUCTION_SECURITY_RELEASE_GATES.md). The new 30-minute idle rule applies on isolated 0008. The original environment has not been upgraded.
