# Security, privacy and release decisions

| Environment | Decision |
|---|---|
| Trusted local research/demo | **Conditionally ready** with reviewed artifacts, loopback and one worker. |
| Controlled staging | **Blocked** pending target-host technical and operational verification. |
| Public farmer deployment | **Blocked** pending staging gates and agricultural validation. |

The API checks host/origin and input structure, limits JSON to 64 KiB and image uploads to 5 MiB plus multipart overhead, and enforces process-local admission. Image decoding restricts formats and dimensions, rejects malformed inputs and leaves submitted image bytes unpersisted. The assistant ties a capability to one conversation, uses a 20-minute inactivity limit, and retains limited in-memory context. Request correlation and sanitized status logs support diagnosis. Farmer prompts and bearer tokens stay out of persistent application logs. Source URLs and retrieval excerpts follow catalog and citation checks.

One runtime database login can read serving tables and persist weather snapshots and related provenance. Schema modification and historical deletes require operator privileges. Environment variables belong to the server process. Frontend assets contain a public base URL only. Artifact checks cover source files, model metadata, registry and FAISS mapping. The self-contained offline operator report remains outside the web root.

Same-host backup verification recovered database and serving files. A staging deployment still needs an approved protected ingress with real TLS, operational service identities and secret recovery, authenticated or signed manifests, independently recoverable encrypted backups, and redistribution review. Multiple workers require shared session, quota and spending control. External agricultural validation and actual hosted testing must precede those claims. The original development privileged login and dependency baseline remain separate findings. [Finding tracker](SECURITY_FINDINGS.md) · [Deployment security](DEPLOYMENT_SECURITY.md) · [Release checklist](RELEASE_READINESS_CHECKLIST.md)
