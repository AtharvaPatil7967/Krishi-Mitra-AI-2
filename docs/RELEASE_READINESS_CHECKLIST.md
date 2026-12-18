# Stage 11 release-readiness decision

Decision dated 19 November 2026. Stage 11 engineering is complete for the assessed local configuration. Approval for broader exposure depends on the gates below.

| Target | Decision | Allowed use and required action |
|---|---|---|
| Local research/demo | **Conditionally ready** | Trusted operator and local browser, loopback services, one worker, known reviewed assets, disabled hosted provider. Show the product limitations below. Keep database credentials and private backups under operator control. |
| Controlled staging | **Blocked on the current configuration** | Rebuild on a patched Python version, resolve the Soup Sieve findings, verify the CPU wheels, provision a non-owner login and test all runtime reads plus a weather write. Isolate access, configure TLS and allowed origins, restrict logs and artifact writers, and verify independent backup recovery. Re-run regressions on the candidate. |
| Public farmer-facing deployment | **Blocked** | Close staging gates plus verify proxy/header handling, shared session and quota design, provider terms, artifact provenance, access controls, monitoring, backup retention and operational recovery. Validate the agricultural capabilities claimed for the release with representative external data. |
| Stage 12 evaluation work | **Inputs available, authorization required** | Existing tests, failure matrix, counters and benchmarks provide an input to evaluation. The three release decisions above remain in effect. |

## Checklist by control

| Control | Local result | Broader release evidence still required |
|---|---|---|
| API access and resource limits | Host, origin, content, time, size, concurrency and database limits exercised. Development docs switch available. | Protected staging ingress, production HTTPS/HSTS, trusted proxy identities, verified response headers, global quotas and traffic fairness. |
| Authentication and sessions | Anonymous reads/calculations; ephemeral assistant capability, expiry, reset and cross-session rejection verified. | Single worker enforced by operator startup. Shared tenancy, lifecycle, restart and cost controls before multiple workers or hosted spending. |
| Data and credentials | Restored provenance, revision and index checks passed. Configured credential search of bundle clean. Development role is a cluster superuser. | Least-privilege runtime login, separate operator identity, managed secrets, rotated keys, deployment access review. |
| Model and artifact handling | CPU inference, research warning, checkpoint digests and restored registry/FAISS read-back passed. | Trusted writers, authenticated manifests, independent backups, external model evaluation and appropriate release claims. |
| Dependency maintenance | npm reported zero advisories. Three Soup Sieve advisories persist. Two CPU builds fell outside the Python scanner's coverage. | Fix findings on compatible patched interpreter, validate distributor evidence, rerun audit, pip check and both suites. |
| Availability and operations | A private local restore succeeded twice. Process counters, request IDs, deadlines and bounded failure paths verified. | Off-host recovery and key recovery rehearsal, service objectives, actionable alerts, retention, incident response and independent restore testing. |
| Providers, licensing and privacy | Local tool paths, mocked hosted path and restricted destinations reviewed. Session tokens/chat and leaf images remain ephemeral. | Verify actual provider access and terms for the intended use. Review privacy/retention at any proxy and external service; hosted evaluation requires separate authorization. |

## Farmer-facing limits

The market archive has 35,479 historical Pune-area records. There is no verified live mandi feed. Forecasting covers eleven historical series/horizon combinations without calibrated intervals. Selling compares user assumptions or historical replay. Screening achieved 40.91% external PlantDoc accuracy and can accept unsupported crops. It is research/demo only. Weather is a provider forecast with reviewed temperature exposure rules only for tomato and no validated crop-loss probability. Retrieval covers ten historical research abstracts. Scheme opening windows and personal eligibility can be unverified. Eight assistant adapters work locally; hosted grounding and tool calling remain mock-tested only.

The release owner should repeat these checks against the intended environment before changing its decision. [Security findings](SECURITY_FINDINGS.md) · [Integration verification](INTEGRATION_TEST_REPORT.md) · [Reliability measurements](RELIABILITY_TEST_REPORT.md) · [Recovery procedure](BACKUP_RESTORE_PROCEDURE.md)

## Stage 13 environment decisions

Trusted local research/demo remains conditionally ready for a trusted operator, one worker and the previously reviewed product claims. Controlled staging remains blocked pending protected ingress and real TLS, an independently recovered backup, operational identities and approval for the intended data/provider use. Public farmer deployment remains blocked by those gates, historical-only prices/forecasts, limited retrieval and inadequate external screening performance. The native rehearsal and candidate dependencies have their own dated evidence. [Stage 13 verification](STAGING_VERIFICATION.md)

## Enhancement Phase A release decision

Trusted local research/demo remains conditionally ready after a new isolated rehearsal. Controlled staging and public farmer release remain blocked. Real protected ingress, TLS, operational identities, independently encrypted recovery, signed artifact custody and release-specific licensing/agricultural evidence remain acceptance gates. [Operator staging requirements](ENHANCEMENT_A_STAGING_REQUIREMENTS.md)
