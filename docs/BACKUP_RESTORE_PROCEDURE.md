# Local backup and restore drill

Run these commands from the project root on the trusted development host. The recovery tool requires the project Python environment, the PostgreSQL programs under `.local/pgsql/bin`, a running loopback cluster and the active model and knowledge directories. Its operator connection needs backup access plus the ability to create and remove disposable databases and roles. Keep that credential separate from an application login.

```powershell
.venv/Scripts/python.exe scripts/verify_recovery.py
```

1. The tool opens a read-only repeatable-read transaction, inventories the source and exports its snapshot to pg_dump. The custom-format dump excludes ownership and ACLs. Coordinate artifact publication with backup creation so files and database refer to the same release.
2. It creates an ignored private directory under `.local/backups/<id>`. It copies the active forecast pointer, registry and referenced files, vision weights, metadata and active pointer, pinned embedding assets, the knowledge review manifest, reviewed article metadata and abstracts, and the root configuration template. The database dump contains the FAISS bytes, vectors and ordered passage mapping. Application secrets are reprovisioned separately.
3. It records SHA-256 digests and database counts, checks those digests and creates a randomly named empty database. pg_restore runs in one transaction. The tool checks relational integrity and exercises restored API reads as a temporary restricted role, using the backed-up artifact paths.
4. After verification the tool disposes connections and drops its own temporary database and role. The backup stays under its generated ID. After a machine or process interruption an administrator should identify leftovers by the specific run's generated identifiers before cleanup. The active development database is never the restore target.

To repeat validation of the saved local drill backup, use its ID. On another authorized host use the ID of the trusted backup placed under that host's private backup directory.

```powershell
.venv/Scripts/python.exe scripts/verify_recovery.py --from-backup be3055dd11f741e68138f78aa4a6f308
```

## Verified 19 November 2026

The repeat restore from the saved set checked 155 file digests and completed in approximately 5.7 seconds on the same host. The restored inventory matched the captured snapshot.

| Restored item | Result |
|---|---:|
| Alembic revision | 0002 |
| Price observations | 35,479 |
| Sources / acquisitions | 16 / 37 |
| Knowledge documents / chunks / vectors | 10 / 20 / 20 |
| FAISS indexes / scheme references | 1 / 2 |
| Public foreign keys / price indexes | 17 / 3 |
| Price rows missing acquisition or source | 0 |

The restored service returned a commodity list, a cited passage for potato irrigation, disease classes after checkpoint verification and a historical forecast with provenance. The full backend suite separately ran CPU inference. The verification is a recovery drill on the same machine. The duration excludes off-host transfer, credential recovery and operator response.

## What an operator must preserve separately

Back up the application revision, migrations, dependency locks, any private package provenance, raw and processed acquisition archives, weather payload files, inactive checkpoints and training/evaluation datasets needed for a full rebuild. Restrict them according to their sources' reuse terms. Preserve the corresponding access policy, PostgreSQL roles, configuration and credentials separately through controlled systems. The drill covers the active serving assets and reviewed abstracts. It does not establish full training reproducibility or archive every raw asset.

Use access-controlled encrypted backup storage, an independent authenticated manifest, off-host copies, a retention policy and a scheduled restore rehearsal before deployment. The local digest file detects accidental changes but is writable by anyone controlling the backup directory. Restore only operator-verified backups. [Database role review](DATABASE_SECURITY_REVIEW.md) · [Release checklist](RELEASE_READINESS_CHECKLIST.md)
