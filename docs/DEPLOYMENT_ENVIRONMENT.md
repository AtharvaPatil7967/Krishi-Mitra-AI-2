# Runtime environments

| Target | Effective configuration |
|---|---|
| Development | Existing Python 3.11.0 virtual environment, Vite dev server and local developer database credentials. Keep this environment available for research reproducibility. |
| Rehearsal | Windows x64, Node 22.19.0, project PostgreSQL binaries, Edge for smoke tests, CPU inference, one process. Environment injected by the bootstrapper. Empty separate cluster and a freshly packaged web root per run. |
| Controlled staging | Pending approved host, separate service accounts, TLS ingress, operator secret store, verified restore destination and review of provider rights. |
| Public | Blocked. No public configuration, domain, registry or tunnel provisioned. |

Private settings are KM_DATABASE_URL, KM_TRUSTED_HOSTS (127.0.0.1), KM_CORS_ORIGINS (the exact loopback origin), KM_DOCS_ENABLED=false, WEB_CONCURRENCY=1, LLM_PROVIDER=disabled and LLM_DAILY_REQUESTS=0. Browser build uses VITE_API_BASE_URL=/ only. The launcher fixes ports and disables proxy headers and access logs. Package-relative models/forecasting, models/vision and models/knowledge are read during service. FAISS resides in PostgreSQL. The ingestion service writes weather payloads under package/data/raw/weather. Retain access controls on this working directory.

CPU laptop observations depend on Windows paging, library initialization and which models are loaded. Stage 11 pool bounds remain five connections plus three overflow, 4 s checkout, 5 s connect and 15 s statement. Versioned API admission remains 16 simultaneous requests, 600 arrivals/minute within one process, 64 KiB JSON and 5 MiB image plus multipart envelope. The source machine has 16 GB RAM. Measure capacity on any approved destination. [Rehearsal measurements](STAGING_VERIFICATION.md)
