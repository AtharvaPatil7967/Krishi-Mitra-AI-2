# K.5C · Private pilot infrastructure proposal

**Decision pending. No provider selected, account created or services provisioned.** The pilot would use synthetic identities and a separately approved subset of redistributable artifacts only.

## Capacity

Fifteen local Docker samples during the final workflow measured a peak of 575.18 MiB across the three services, and a highest combined CPU of 142.65% of one core. This is a short sample. Host overhead, page cache, cold model loads, a concurrent dump and sustained traffic require more memory. Current container limits total 5.25 GiB and four CPU cores. The API uses one worker, two OpenMP threads and two password slots. Do not add workers without coordinating session limits, cancellation ownership, model memory and rate limiting.

| Option | Proposed use | Decision |
|---|---|---|
| 2 vCPU / 4 GiB | Short single-operator smoke only. With 1 GiB reserved for the host, 0.75 for PostgreSQL, 0.125 for NGINX and 0.375 for telemetry and slack, only 1.75 GiB remains for the API. | Defer. Current hard limits exceed capacity. Requalify cold starts, contention and out-of-memory recovery before considering smaller limits. |
| 4 vCPU / 8 GiB | One restricted Linux amd64 evaluation host. Budget 3.5 GiB API, 1.5 database, 0.25 gateway, 1.25 host and monitoring, 1.5 combined headroom. | Preferred for a measured synthetic pilot, subject to load and failure tests. |
| Larger | No evidence yet to justify a GPU or higher tier. | Reconsider after measured pressure. |

Propose 80 GiB encrypted SSD with provisioned disk monitoring. Reserve 15 GiB OS and updates, 15 images and rollback, 15 PostgreSQL including WAL, 8 private content growth, 7 temporary encrypted backup/restore space, 5 rotated logs and 15 headroom. The current photo data is in PostgreSQL. The private-content allowance covers growth and temporary exports. The observed database is much smaller. Keep builds separate. The local builder had 11.97 GB cache at one inventory. Allow a separate ephemeral builder at least 30 GiB scratch plus its OS, with measured peak disk headroom before jobs. Never mount a Docker socket into the application.

Propose an independently controlled 20 GiB initial backup allowance. Eleven current archives at roughly 48 MB each occupy about 0.53 GB before versions, verification copies and growth. Size to actual change rate and approved retention. No production data-volume estimate is available.

## Pilot operating criteria

Start with one operator and at most three concurrent synthetic manager requests. Replay login, exact archive, retrieval, image and export workloads. Run a cold restart and an overlapping backup. Require authorization, isolation, role, 91-path, recovery and model-gate checks. Alert on sustained CPU above 75%, memory above 80%, storage above 70%, stale backups, unhealthy dependencies or latency regression. These are proposed alert thresholds. Calibrate against measured traffic. Stop admission on failed ownership checks, secret exposure, unexpected egress or integrity failure.

## Cost estimate method

No live pricing or purchase was authorized. For planning only, a 30-day continuous host consumes 720 instance hours, 80 GiB-month of SSD, up to 20 GiB-month of backup storage plus logs, network, security services, key management, snapshots, tax and optional builder time. For a seven-day test substitute 168 hours and prorate only resources that actually support it.

Illustrative arithmetic in USD, using hypothetical unit rates solely to show sensitivity, gives 720 × $0.025 + 80 × $0.10 + 20 × $0.03 = **$26.60 per 30 days** for the small configuration, and 720 × $0.05 + $8 + $0.60 = **$44.60** for the preferred configuration. These are placeholder rate assumptions for estimating, not market quotes or an approved budget. Network access, MFA/VPN, logging, keys, public address, DNS, tax, data transfer and builder costs are excluded and may dominate. Obtain current regional provider pricing, currency, a spending cap and a shutdown date before any purchase.

[Operator decisions](STAGING_EXTERNAL_AUTHORIZATION_REQUESTS.md) · [Ingress](PRODUCTION_INGRESS_READINESS.md)


## K.6 capacity revision · no authorization

Sampled combined median 531 MiB and peak 600 MiB exclude concurrency spikes and cold model load. The hard service limits total 4 CPU and 5.25 GiB RAM. Allow at least **4 vCPU, 8 GiB, 80 GiB** for a single-operator, prebuilt-image synthetic lab if admitted. Recommend **8 vCPU, 16 GiB, 120 GiB** for supervised load and restore drills with more host and telemetry headroom. Keep the builder independent. Neither configuration has been cloud-tested. Build cache measured 12.21 GB locally.

One compressed encrypted synthetic restore point was 47,877,238 bytes. Thirty daily plus four weekly copies at that size consume 1.63 GB before versioning, key material and replication. Plan 20 GB initially, measure private photo growth and require independent recovery. A planning-only 720 hour month using hypothetical USD 0.05/hour, 0.10/GB disk and 0.03/GB backup gives $44.60 minimum. At 0.10/hour and 120 GB the recommended example is $84.60. These assumptions exclude access controls, observability, taxes, egress and regional variation. Obtain a provider quote and spending limit separately.

Alert on failed login bursts, 429s, 5xx, pool waits, certificate expiry, backup age, disk headroom and cold-start failures. Start with one API process. Before replication move rate limits, cancellation ownership and transient state to an approved shared design. Load-test resource limits and prohibit live data until all external gates pass.
