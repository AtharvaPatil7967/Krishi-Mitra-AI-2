# Operator decision package · K.5C

**Decision today — hold remote staging.** The following proposal is for review. No provider, budget, region, identity system or external data transfer is authorized.

| Operator decision | Proposed terms and evidence required |
|---|---|
| Host | Choose a provider, operator-owned separate project, billing owner and approved region. Prefer one Linux amd64 host, 4 vCPU, 8 GiB RAM and 80 GiB encrypted SSD. Keep build workers separate. |
| Cost | [Capacity and cost worksheet](CLOUD_INFRASTRUCTURE_PLAN.md) gives illustrative 30-day base costs of $26.60 and $44.60 under hypothetical rates. Authorize a current regional pricing check first. Require a complete quote, currency, spending cap, expiry and teardown owner. |
| Administration | Name primary and recovery administrators. Enforce MFA, least privilege, short-lived sessions and audited emergency access. No shared credentials or farmer privileges. |
| Access | Approve synthetic testers, their devices, private network, identity provider, private 443 only and deny-by-default firewall and egress. No public DNS, public IP listener or open registration. |
| Certificates | Supply an approved private hostname, server chain, independent client issuer, renewal and revocation process. Verify [ingress](PRODUCTION_INGRESS_READINESS.md) before admission. |
| Recovery | Approve separate immutable storage, two key custodians, recovery region, rotation, retention and clean-host restore. DPAPI alone is insufficient. No backup leaves this machine under current authority. |
| Security | Resolve [remaining high-priority advisories](DEPENDENCY_VULNERABILITY_TRIAGE.md), legacy development pins, supply-chain provenance and account recovery. Validate host controls, monitoring and shared-peer limits. |
| Independent review | Commission a bounded security review and retest, privacy and rights review, operator restore drill and ingress assessment under separate written authority. No independent sign-off exists. |
| Distribution | Obtain explicit licenses for each archive, model, study passage and static asset. Approve the exact image IDs and payload hashes. Exclude credentials, local evaluations, records, raw images and backups. Use synthetic accounts exclusively. |
| Change | Sign the immutable manifest, test a fresh compatible database, deploy isolated without admission, verify health, rights and owner tests, then request a separate traffic decision. Roll back all compatible components together. Never downgrade the original database. |

## Separate approvals in order

1. Permit provider-specific pricing research and agree the time-limited budget. No provisioning.
2. Name the responsible administrators, reviewers and key custodians. Approve their scopes and evidence access.
3. After the blockers close, explicitly authorize creation of the private network, host, storage, keys and monitoring. Authorize hostname and certificate operations separately.
4. Authorize specific artifact transfers and any independent recovery copy by hash, recipient and retention policy. Approve only disposable migrations through 0008 on a verified new cluster.
5. Approve the isolated release and rollback window. After restricted health and security acceptance, separately approve named pilot access and its expiry.
6. Approve teardown or renewal. Public release, production data, hosted AI, hosted CI, original migrations, model promotion and K Part 6 remain outside this request.

The pilot must stop on an ownership or authorization failure, unknown image, changed checksum, unapproved egress, failed backup, unresolved severe exposure or unexpected real data. Preserve evidence and revoke access before recovery.

