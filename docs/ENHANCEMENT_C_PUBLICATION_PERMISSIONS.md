# Phase C Part 3 publication permissions

The rehearsal provisions dedicated no-login roles and uses them on the disposable restore. Bind each role to a separate trusted login as appropriate for a reviewed installation. Keep migration and backup identities outside the application runtime.

| Identity | Granted scope |
| --- | --- |
| `km_mandi_migration` | Owns the new schema and runs the 0003 migration with narrowly required access to the existing source FK and Alembic version table. |
| `km_mandi_reviewer` | Registers reviewed source versions and exact series. Can set revocation timestamps. Owns neither data nor publish controls. |
| `km_mandi_collector` | Reads private collection provenance and inserts complete collections, receipts and validated revisions through the trusted collector. Has no approval, publication, update or delete grant. |
| `km_mandi_publisher` | Executes the fixed publication function and reads the same published-only view. Has no base table update or insert grant. |
| `km_runtime` | Selects the published-only view in the official schema. Existing archive reads and weather permissions stay separate. |
| `km_mandi_backup` | Reads tables and view for backup and checks. Restoring a new copy is an explicit controlled maintenance action. |

The publication function runs as the migration owner, fixes its search path to `pg_catalog`, uses fully qualified relation names and revokes default public execute. Runtime has no official-table reads or writes, no approval or revoke powers and no ability to invoke publication. Verification includes denied access to receipt metadata, raw revisions, publication and archive or migration writes. Diagnostic files are never opened by the web backend.
