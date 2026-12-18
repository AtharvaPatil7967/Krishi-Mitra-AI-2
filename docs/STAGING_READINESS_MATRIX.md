# K5 staging readiness and failure review

17 December 2026 · **Hold deployment.** The workstation supports a synthetic HTTPS rehearsal. Admission to a networked environment needs separate evidence and approval.

| Boundary | Established locally | Remaining requirement for admission |
|---|---|---|
| Workstation | Installed client and Linux engine responded. Compose normalized the local topology. | Obtain approved, platform-specific images and offline dependencies. Record base provenance, build timings and sizes. |
| API and gateway | TypeScript, Vite and FastAPI ran natively. Both Dockerfiles and the NGINX policy have offline checks. | Build with verified inputs. Validate permissions, health, routing, graceful termination and restart on the selected Linux runtime. |
| Network | Native services used loopback, offline provider blocks and a restricted browser proxy. Compose publishes only two gateway ports to loopback. | Validate actual namespace, IPv4 and IPv6 ingress, isolation and egress. Exercise the real gateway with malicious header values, rate limits, timeouts and disconnects. |
| Access | Private TLS fixture used Secure cookies, exact origin, two users and password-based revocation. | Independently test registration denial, restricted pre-provisioned accounts, proxy-aware abuse controls, support access, MFA and account recovery before onboarding. |
| Schema and owner isolation | Disposable 0004 → 0008, migration-role rollbacks on empty tables and refusal on populated records. Restricted identity and RLS tested. | Prepare a separate volume with verified identifier, grants and ownership. Never reuse development storage. |
| Private content | Evidence, photos, security and ledger restored to a separate database. Trusted local Windows access only. | Verify non-root file access and persistence across Linux volume recreation, retention, deletion handling and independent recovery. |
| AI and market data | Historical and approved local assets only. No publication, remote tools or live forecast. | Independent redistribution, validation and model approval. Infrastructure approval never unlocks data or AI. |
| Delivery | Manual checks and checksummed candidate. No automated promotion. | Review source, sign an immutable candidate, exercise an isolated runner and verify the exact build and target before manual approval. |
| Observability | Private structured logs, offline metrics and dashboard. | Confirm real alerts, retention, security review, incident owner, escalation, audit storage and operating limits. |
| Recovery | AES-GCM restore with local DPAPI key access and verified compatible application rollback. | Qualify a clean host, independent key custody and off-host restore. Proposed RPO 24 h and RTO 2 h remain unproven. |
| Capacity | Small synthetic sample and matched browser lab. | Repeat on the approved Linux host and physical devices. Determine steady-state throughput, tail latency and saturation. |
| Remote staging | No server, trust relationship, DNS change or public certificate. | Complete [external approvals and runbook](STAGING_DEPLOYMENT_RUNBOOK.md) and obtain independent verification. |
| Production | Blocked | Resolve [K4 security and privacy gates](PRODUCTION_SECURITY_RELEASE_GATES.md), genuine farmer and expert reviews, rights, device validation, reliability and supervised release authorization. |

## Failure evidence

| Scenario | Outcome and boundary |
|---|---|
| Backend offline before launch | Local TLS adapter produced 502. Native service reached readiness on subsequent startup. Container exit and health behavior unknown. |
| Wrong cluster, role or schema | Target validation rejects protected identity and wrong host, port, user or database before connecting. Restricted disposable target passed. No destructive database outage injected. |
| Missing or unsafe settings | Missing release pin, altered configuration, inappropriate worker or grant settings are admission risks. Negative tests cover missing pin, privilege rejection, debug, production, weak credentials and provider activation. |
| Altered assets | Manifest and failure probes cover absent or changed assets and storage failures. Actual volume loss remains untested. |
| Failed release | An unapproved input set was refused before any build. K4 application boot and return to K5 verified on unchanged disposable 0008. No image rollout occurred. |
| Interrupted review | Stream cancellation and partial outcomes exercised. Native service restart and retry behavior covered separately. Actual NGINX restart, proxy timeout and transport failure remain open. |
| Saturation | Four bounded planner requests returned 429. A later retry succeeded. No production concurrency guarantee follows. |
| Archive corruption | Wrong key, modified tag and truncated data rejected. Clean local recovery and owner sign-in succeeded. Host loss untested. |

## Decision procedure

Stop on a failed identity, permission, artifact, privacy, restore or release check. Preserve the private logs and restrict access. Roll back application code only after checking compatibility with the populated revision and data contract. Otherwise isolate the target for an approved forward fix or verified recovery. Keep original migrations and live services disabled. Neither remote staging nor Phase K Part 6 is authorized by these results.

[Execution report](ENHANCEMENT_K_PART5_EXECUTION_REPORT.md) · [Native measurements](STAGING_LOAD_TEST_REPORT.md) · [Verification](K5_VERIFICATION.md) · [Container and storage design](CONTAINER_DEPLOYMENT_ARCHITECTURE.md)



## K.5B update · supersedes the K5 container rows

[Local Docker execution](ENHANCEMENT_K_PART5B_EXECUTION_REPORT.md) passed on two disposable PostgreSQL volumes. The tested topology needs a local byte tunnel on this installation of Docker Desktop. Direct published-port ingress and other hosts remain unverified. A database restart requires both dependent containers to rejoin the new namespace. Runtime identity, TLS, owner checks, persistence, backup and recovery passed with this procedure. Review [OSV findings](SUPPLY_CHAIN_SECURITY_EVALUATION.md) and [performance](CONTAINER_PERFORMANCE_REPORT.md) before staging. External infrastructure, legal rights, public trust, confidential operations, independent reviews and production decisions remain blocked.

## K.5C · 18 December 2026

| Boundary | Decision |
|---|---|
| Offline images, admission checks, database and isolated workflows | Local verification only. See [execution](ENHANCEMENT_K_PART5C_EXECUTION_REPORT.md) |
| Advisory acceptance | Blocked pending independent severity and binary review |
| External network and TLS | Template and offline client-certificate boundary verified. Real hostname, VPN, MFA and trusted ingress pending |
| Owner and privacy | Local synthetic checks only. Account recovery, device and privacy review pending |
| Business continuity | 39 tables compared on the same host. Independent key custody and total-host-loss recovery pending |
| Cloud | [Operator approval required](STAGING_EXTERNAL_AUTHORIZATION_REQUESTS.md). No external deployment or production release |
| Model and data releases | Existing restrictions continue in full |

## K.6 decision · 18 December 2026

Local isolated integration, owner controls, 39-table restore and rollback passed. Market missed its median target by 75 ms. External admission is blocked by 445 unresolved runtime findings, independent review, trusted access, key custody, off-host restore, infrastructure validation and explicit authorization. [Approval conditions](DEPLOYMENT_APPROVAL_REQUEST.md).
