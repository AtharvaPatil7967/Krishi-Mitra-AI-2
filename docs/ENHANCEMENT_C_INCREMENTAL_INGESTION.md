# Phase C incremental ingestion and PostgreSQL design

## Private staging

The existing append-only ledger verifies approved policy and exact identity. For OGD, its staging entry point hashes retained response bytes, rechecks the original envelope and counts, applies exact-row review, verifies reported offsets and completeness, checks price units and observation/retrieval time and derives the observation inputs from the saved bytes. Import verifies the same policy fingerprint. The old manually supplied row entry point rejects the OGD resource. A pending identity stays outside the ledger.

Identical rows and repeated imports do not create a new observation. A later changed value for the same series/date appends a revision linked to its immediate predecessor. Conflicted rows in the same capture are quarantined. A failure in ledger validation rolls back that batch. A changed source label requires separate review. A missing row in a later result leaves earlier evidence intact. The envelope timestamp never supplies a publication timestamp. A provider-generated row ID is omitted when absent.

## PostgreSQL publication design

The historical `price_observations` schema and discovery APIs serve archive IDs. Historical rows already have acquisition references, globally unique record hashes and revision numbers. Current discovery and price queries can read those rows as archive evidence. A separate official write model is needed for source-local labels, receipt and availability vintages, predecessor links and an independent publication gate. A proposed Alembic revision should add separate official relations after approval. None is necessary for the current unavailable boundary and no migration ran against development data.

| Proposed relation | Integrity and access |
| --- | --- |
| Resource and approved source policy | Reuse reviewed source provenance where suitable. Key the exact provider and resource, hash the approved policy version, record confirmed denomination, reviewer and effective date. |
| Capture and receipt | Keep successful or incomplete acquisition metadata separate from archive loads. Store digest, length, collection scope, retrieval time and raw file reference. Unique receipt identity and provenance must survive repeat imports. |
| Official exact series and revisions | Resource and case-sensitive raw state, district, market, crop, variety and grade form the series key. Store date, three Decimal prices and unit, receipt FK, retrieved and optional published timestamps, commit time and predecessor. Unique series/day/receipt prevents duplicates. Serialize revision insertion for the exact series/day. Reject overlapping or conflicting capture inputs in the same transaction. |
| Publication event and read view | Publisher authorizes a validated revision separately. Expose only published rows through a read-only view. Reader can select the view while the collector can append staging records without publish grants. A withdrawal or correction needs an explicit reviewed event. |

Before activating PostgreSQL writes, test additive migration, rollback, unique keys, role grants and denied write paths against a new restore. Compare historical counts and lineage checksums before and after. Never inject official rows into the current archive table or package diagnostic directories. [Database design](DATABASE_DESIGN.md) · [Prospective protocol](ENHANCEMENT_C_PROSPECTIVE_PROTOCOL.md)
