# Recovery evidence · 17 December 2026

The existing trusted base dump restored in 1.424 seconds to the disposable 55439 cluster. Revision 0004 advanced through 0007 with empty rollback and re-upgrade. Financial, environmental and damage data each prevented populated downgrade.

After the synthetic account workflow and restart, deploy/readiness_checks.py produced a 4,495,280-byte custom dump in 0.688 seconds and restored it transactionally into a fresh database in 1.795 seconds. SHA-256 was 39b445193b38608e9ba1ca7a6039fcc74988ecb440566b840a847bf1be942ebf. Counts and ordered row digests matched across 18 tables covering owner records, private bytea images, damage selections, finance, price archive, index and vectors. The check also verified revision, photo presence and denial of evidence UPDATE to the runtime. The model files are separate release artifacts verified by manifest. Configuration names are documented without secrets.

Use pg_dump in custom format during an authorized consistent window. Store the signed manifest, encrypted dump, separately protected roles and release package with independent custody. Restore roles first in a clean destination, then use pg_restore with --exit-on-error and --single-transaction. Recompute fingerprints, validate RLS, replay one approved retrieval and owner report under test accounts, rotate credentials and invalidate retained sessions before any cutover. Do not overwrite the source. Current recovery reused the same cluster's roles. Off-host restore, managed keys and disaster failover remain unverified.

Proposed targets for planning are a 24-hour recovery point and four-hour recovery time, conditional on daily encrypted backups, tested key retrieval and regular independent restore exercises. Measured times cover local database operations only.



## K4 authenticated recovery · 17 December 2026

[Archive builder](../deploy/secure_backup.py) · [Windows protection helper](../deploy/protect_backup.ps1) · [Rehearsal](../deploy/readiness_checks.py) · [Independent readback command](../scripts/k4_controls.py) · [Private measurements](../.local/staging/e7b941e08c494c8f8cbc40ff04b97d38/recovery.json)

One populated local round trip used a restricted Windows folder and a fresh database on the same disposable PostgreSQL cluster. This supersedes the earlier timing for this workload only. The isolated 0008 dump occupied 4,501,064 bytes. Its protected archive occupied 47,880,299 bytes. It contained 303 payloads plus a manifest, including the dump, 299 release files, release metadata, candidate wheel lock and proxy example. Table bytes include the FAISS index, JPEG derivatives, observations and damage-event references. The serving package includes model artifacts, reviewed references and the built website. Printable reports are regenerated from selected records. There is no backup of farmer-downloaded files or the operating system.

| Stage | Seconds, n = 1 |
|---|---:|
| PostgreSQL custom-format dump | 1.456 |
| Encryption and write including helper startup | 2.460 |
| Authenticated open and member verification | 1.781 |
| Transactional PostgreSQL restore | 4.546 |
| Database comparison and permission check | 1.327 |

Timings exclude some preparation, negative tests and service startup. No production RTO follows from adding them. Process measurements are in the [execution report](ENHANCEMENT_K_PART4_EXECUTION_REPORT.md). Crypto helper peak memory was not isolated. The 128 MiB rehearsal ceiling limits input, with multiple in-memory copies. The implementation is unsuitable for large datasets without a reviewed streaming alternative.

The helper uses the platform RNG for a fresh 32-byte key and 12-byte nonce per archive. The .NET AES-GCM tag is 16 bytes. Associated data binds format and backup ID. The encrypted envelope holds nonce, tag and ciphertext. The separately stored Windows CurrentUser DPAPI-wrapped key uses the same context and an exclusive creation path under the protected evaluation tree. Folder access is limited to operator, local administrators and SYSTEM. Never copy the key with the archive. A compromised logged-in operator is outside this protection.

The authenticated inner inventory includes identity, UTC time, revision, application content digest, model runs, index version, sizes and SHA-256 values. Its status requires restore verification. The separate result records the ciphertext digest and successful checks. The verifier rejects an unavailable key, mismatched identity, missing entries and altered bytes. Wrong-key, altered-tag and truncated trials all failed authentication without returning plaintext. A subsequent independent invocation on the same machine checked all 303 entries. Dumps and open archives travel in memory, with no plaintext dump file written by this workflow. Windows paging, crash dumps, older backups, the staging tree and stopped PostgreSQL data directories still require host controls. No secure deletion or legacy re-encryption has been performed.

### Disaster recovery runbook

1. Stop writes, preserve the original, record the last verified package ID and isolate the target. Use a protected local Windows profile and an approved backup with matching credentials. Never point the rehearsal at an existing service. Check free space, ACLs, PostgreSQL version, parent role provisioning and the external manifest record.
2. Run the [verification sequence](K4_VERIFICATION.md). The archive check authenticates in memory before use. Abort on failure, retain only a safe error category and try an earlier verified copy. Do not patch a checksum or lower a security gate.
3. For a fresh rehearsal, the script inspects the disposable identity at 127.0.0.1 port 55439 and restores the authenticated dump with pg_restore in a single transaction into a new randomly named database. It compares the 18 table counts and ordered row digests including photos, the 35,479-price archive, knowledge mapping and finances. MD5 here is a consistency signal. Cryptographic authentication comes from GCM and SHA-256. It checks damage-event UPDATE denial, schema, manifest, FAISS and restricted runtime startup, then signs in, reads a farm, confirms the pending review and signs out. The recovered service uses the verified local package. No bare-machine rebuild occurred.
4. Keep recovery isolated until an independent reviewer checks record selection, balances, revoked sessions, prior erasures, secrets and access grants. Invalidate sessions and reconcile post-backup changes before any approved cutover. Restore the last compatible package for application rollback. Never force downgrade of populated protected tables. On failure retain the source and investigate privately. No traffic switch is authorized.

### Future off-host plan

Proposed RPO 24 hours and RTO 8 hours. Obtain approval for an access-separated encrypted object store with immutable versions, monitored daily backups, seven daily and four weekly copies and a reviewed hold exception. Price storage, retrieval, transfer, key service and test compute before choosing a supplier. Give the writer no delete permission. Require two custodians to approve recovery with MFA and audited time-limited access. Use a separately recoverable managed wrapping key with a tested offline escrow and rotation policy. A single Windows profile cannot meet this requirement after machine loss. Rebuild on a clean host from signed runtime, dependency archives, role bootstrap and configuration templates. Restore only after authentication and expiry reconciliation. Run quarterly clean-host drills and repeat after key changes. No storage, upload, escrow, independent recovery or schedule was activated.


## K5 isolated deployment rehearsal

The second K5 package produced a 4,501,561-byte dump and a 47,880,853-byte protected archive with 303 authenticated payloads. The same crypto and identity checks as K4 rejected all three invalid inputs. This single run took 1.269 s for pg_dump, 1.414 s for encryption and write, 1.625 s for decryption and inventory verification, 2.275 s for pg_restore and 0.849 s for comparison. [Private measurements](../.local/staging/145b4a5a3e5d4c2591ba7d9553745a7a/recovery.json).

The full-row comparison covers 18 tables including 0008 account and session fields. The restored service accepted a fresh sign-in, exposed the owner's farm and retained the pending review. These are same-host results in a separate database within the disposable cluster. The Windows helper and its DPAPI profile do not automatically transfer to a Linux host. Hosted storage and independent keys remain pending. [Revised K5 objectives and loss-of-machine procedure](STAGING_DEPLOYMENT_RUNBOOK.md).


## K.5B · Two isolated Docker volumes

The primary project created a 4,497,588-byte dump. Dump and Docker transport took 7.06 s. The AES-256-GCM archive contains 303 payloads and totals 47,876,540 bytes. Encryption and write took 2.402 s, decryption and file verification 1.590 s. Wrong key, modified authentication tag and truncation were rejected. The separate DPAPI wrapper remains local under the private recovery key directory. The protected backup includes application payloads and the database with transactional photos. Linux images, registry caches and TLS keys require separate reconstruction from the release inventory.

A second volume received a new cluster identifier and new runtime credentials. Authentication, role setup, restore and related Docker commands took 29.484 s before the separate fingerprint check. Full fingerprints of all 18 tables matched, including accounts, sessions, ledger, damage evidence and photos. The recovered application served the correct owner and pending privacy review. After prior application rollback and the return to K5, sign-in passed again. The recovery services and network were removed while retaining the volume. No external upload, independent key custody or clean-host restore occurred. The 24 h RPO and 2 h RTO remain proposals. [Reproduction](CONTAINER_RUNTIME_VERIFICATION.md).

## K.5C · 18 December 2026

The final synthetic backup contains 303 authenticated entries, including a full 4,497,526-byte PostgreSQL dump, the serving manifest and all its referenced files. The encrypted archive is 47,877,243 bytes. Dump time was 6.87 seconds, encryption 0.833 seconds and decrypt/verify 0.892 seconds. Altered ciphertext, wrong key and truncation failed closed. Database recovery into a separate volume with independent credentials took 27.51 seconds including role setup after database provisioning. This is a local timing, excluding independent key access and operator recovery.

The previous sample compared 15 tables across farm_state, farm_finance and farm_environment and three public tables for index, vectors and price observations. A catalog-driven check now compares 39 non-system tables across those schemas, public and official_mandi. Full-row, order-independent fingerprints include four synthetic accounts with salted password values, one password change, one pending deletion, a last-seen session record and one private photo. The initial workflow logged every account out. The expanded test therefore created one synthetic session for the comparison and discarded the client cookie. The only bytea columns are the private observation photo and the FAISS artifact. Both are covered by the dump. Owner authorization and revocation remain application checks. MD5 is used only to compare table contents. AES-GCM authenticates the archive and SHA-256 checks each payload. [Scope verifier](../deploy/k5c_storage.py) · [Backup evidence](../.local/evaluations/phase-k5c/patched/km5cpe727a112921e/results.json)

The archive does not recreate OS accounts, the Windows user profile, image layers, external certificates or VM configuration. Rebuild those separately from approved digests and configuration. Before any off-host use, wrap a distinct data key under an independently controlled key service with MFA and two custodians, maintain auditable restore-only access and test key rotation while preserving older authorized versions. Use immutable storage under a separate administrator with encryption in transit, region approval and write-only backup identity. Propose daily backups, seven daily and four weekly versions, quarterly key and restore drills and immediate rotation on suspected compromise. Confirm retention against pending deletion and legal holds. Preserve a separately controlled deletion journal. Reapply deletions, invalidate sessions and rotate credentials before recovered access. The proposed 24-hour RPO and two-hour RTO still require a clean-host test. Nothing was uploaded.
