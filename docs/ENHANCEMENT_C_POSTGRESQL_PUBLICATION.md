# Phase C Part 3 PostgreSQL publication

Migration `0003` adds the `official_mandi` schema. It reuses the existing source registry through a foreign key and records official collections and receipts in isolated tables. Historical acquisitions have legacy read/write grants and archive semantics. Official collections have separate receipt integrity and publication requirements. No archive rows or historical identifiers are rewritten.

| Relation | Key integrity and purpose |
| --- | --- |
| `policies` | Frozen source-policy digest, fixed resource URL and UUID, source FK, approved unit and evidence, reviewed attribution and optional freshness threshold. Revocation is permanent. |
| `series` | Exact raw state, district, market, commodity, variety and grade within the policy. Trailing whitespace is part of identity. Revocation is permanent. |
| `collections`, `receipts` | Complete validated imports, deterministic identifiers, response SHA-256 and byte length, original retrieval timestamp and receipt metadata. Incomplete and unapproved collections stay in protected diagnostics. |
| `revisions` | Positive ordered NUMERIC(18,4) values, approved original unit, observation date, receipt and optional publication time from the provider. Composite FKs bind policy, receipt, series and predecessor. One root and one successor per branch preserve lineage. |
| `publications`, `latest_reported` | Separate transactional event and published-only security-barrier view. The view filters revoked approvals and selects the latest published revision per exact series. |

The PostgreSQL importer and private SQLite ledger reuse the same receipt verification and row validation. The approved importer checks the frozen policy, validates and hashes retained raw bytes, reparses the envelope, verifies complete contiguous receipt pages, isolates conflicting rows and selects only approved exact identities. The collection, receipts and any new revisions commit together. A replay or equivalent observation creates no duplicate observation. A later correction adds a revision. Missing rows leave earlier evidence intact. Envelope update times are never assigned to individual rows.

The publisher explicitly supplies the revision IDs. One invalid, duplicated, missing, revoked or superseded unpublished ID rejects the batch. Repeating an already published set is idempotent. A staged change never displaces a published value until the publisher approves it. The reviewed commands serialize writes and publication through a transaction advisory lock.

The isolated rehearsal restores the trusted 0002 backup, upgrades to 0003, rolls back to 0002 and re-upgrades to 0003 as the migration role. It compares historic record hashes and the restored inventory. The general recovery inventory now covers the official relations when a 0003 backup is available. A release backup must cover the full database, with object access re-provisioned after no-ACL restore. Approved policy files and the independently retained response bodies need separate protected backup and digest verification. A rollback of 0003 removes its new schema and should be exercised only on a disposable copy or under a separately reviewed recovery procedure. [Permissions](ENHANCEMENT_C_PUBLICATION_PERMISSIONS.md) · [Commands](ENHANCEMENT_C_OPERATOR_COLLECTION_GUIDE.md)

The populated synthetic backup is dumped under the backup role and restored into a second disposable database with ownership and grants reapplied. No-ACL restore does not preserve the original privilege revocations, so provisioning explicitly revokes public publication access and restores the migration owner. The restored runtime must read the published revision while remaining unable to call publication.
