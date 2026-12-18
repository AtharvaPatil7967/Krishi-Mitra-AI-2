# Security release decision · Phase K Part 4

**Controlled staging and production remain blocked.** Local research and synthetic demonstration remain conditional. The labels refer only to the named controls. Review [test evidence](API_SECURITY_EVALUATION_REPORT.md), [operations](OPERATIONS_AND_MONITORING_RUNBOOK.md) and [recovery](BACKUP_AND_RECOVERY_REPORT.md).

| Gate | State | Evidence or condition to open |
|---|---|---|
| Authentication | Verified in isolation | Salted scrypt, generic failure, authenticated change, abuse and busy-slot tests |
| Account recovery | Awaiting external dependency | No verified delivery or challenge issuance. Require expiry, single use, replay, enumeration and revocation review |
| Administrative access | Blocked | No public interface. Named administrator MFA, emergency access, audit and role separation pending |
| Authorization | Verified in isolation | Runtime role, RLS, cross-owner selection, evidence, ledger and export tests |
| Session security | Verified in isolation | Idle and absolute checks, token replacement and revocation. Require separate TLS validation |
| API security | Verified locally | 90 preserved contracts, strict validation, bounded ingress and no-store |
| File and report security | Verified in isolation | Normalized private images and reviewed, escaped downloads. Recipient copies unmanaged |
| Privacy and retention | Awaiting independent assessment | Draft notice, correction and inventory. Legal review, translations, holds and purge policy pending |
| Data export | Verified in isolation | Bounded owner JSON. File portability and oversized assisted copies pending |
| Deletion requests | Verified in isolation | Review timestamp only. Permanent erasure blocked |
| AI security | Verified locally | Deterministic denials and validated tool contracts. Genuine generator approval and evaluation pending |
| Provider restrictions | Verified locally | Preflight denials, Python guard and browser proxy. Independent host egress checks pending |
| Backup encryption | Verified in isolation | Authenticated local archive and restored synthetic data |
| Off-host recovery | Awaiting external dependency | Separate authorization, recoverable enterprise key custody and clean-machine drill |
| Dependency audit | Awaiting external dependency | Offline inventory only. Require fresh advisories, provenance and binary review |
| Logging | Verified locally | Structured event categories, redaction and correlation. Private rotation and durable access audit still needed |
| Monitoring | Structurally prepared | Liveness, startup preflight and local measurements. No independent alerts or on-call exercise |
| HTTPS | Structurally prepared | Inactive template only. Require certificates, origin, HSTS rollout, proxy integration and secure cookie checks |
| Container runtime | Blocked | Native Windows rehearsal only. Image supply chain, permissions, volumes, limits and network policies pending |
| Original database change | Blocked | Separate explicit approval required for any migration |
| Independent security review | Awaiting independent assessment | External assessment and remediation retest require separate approval |

## Independent assessment handoff

Provide an approved reviewer with a read-only code snapshot, OpenAPI, sanitised run summaries, threat and privacy documents, deployment template and [repeatable local commands](K4_VERIFICATION.md). Provision separate synthetic identities and a fresh isolated target. Keep actual records, raw logs, private dashboards, environment files, database backups and keys under operator control. No external transfer is authorized by this handoff.

Agree in writing on target identity, allowable volume, window, incident contact, stop conditions, retention, reporting and destruction. Stop on unexpected data, outbound access or ambiguity about the target. Request coverage of account lifecycle, role grants, concurrent revocation, object ownership, downloads, shared devices, privacy rights, provider boundaries, supply chain, AI evidence, recovery and operational detection. Record severity, affected build, sanitized reproduction, impact, owner, deadline and independent retest. Require separate privacy, operations and security sign-off before any deployment decision. This engineering report confers no certification.

## K.5C

The isolated contract now has 91 paths. [Current advisory decision](DEPENDENCY_VULNERABILITY_TRIAGE.md), [private ingress tests](PRODUCTION_INGRESS_READINESS.md) and [operator approvals](STAGING_EXTERNAL_AUTHORIZATION_REQUESTS.md) supersede earlier runtime availability statements. Security assessment, account recovery, privacy, operational custody and real ingress gates remain closed.
