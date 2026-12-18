# Original activation runbook · separate approval required

Target only 127.0.0.1:55432, database krishi_mitra, PostgreSQL system identifier 7708424738918446024. Expected revision 0004, intended revision 0007. The rehearsal targets 55439. Never substitute the bootstrap or test runner for an activation command.

1. Obtain recorded activation authority and a maintenance window. Stop application writers and collection jobs. Query current_database(), inet_server_port(), pg_control_system() and alembic_version. Stop on identity mismatch, unexpected schema, active writers or storage pressure.
2. Capture a fresh restricted custom-format dump, role definitions, model pointers, approved FAISS identity, configuration names and counts. Record SHA-256. Verify a separate restore including owner isolation, archive count 35,479 and ordered record_hash MD5 6ef06048a74737cec0942db073f1e28f. Reconcile any later legitimate changes before approval.
3. Use the existing migration connection and km_mandi_migration role with deploy/mandi_database.py migrate. Execute one transaction per target, first 0005 finance, then 0006 irrigation and observations, then 0007 damage events. Check version and expected tables after each transaction. Preserve the pre-existing farm owner and security functions.
4. Apply grant_finance_runtime and grant_environment_runtime to the reviewed restricted application identity, then grant only SELECT and INSERT on farm_environment.damage_events. Verify forced row security, owner predicates, foreign keys, view invoker rights, absence of DDL and cross-owner access. Verify that the runtime never owns the tables or bypasses row security.
5. Recheck all old counts and hashes, index readback and release identities. Start the approved process with one worker. Check health, database health, unavailable providers and authorized read-only summaries. Reopen writes only after sign-off.

On failure freeze writes and preserve logs. Roll back the current transaction. Only empty revisions qualify for tested reverse steps. Never suppress populated downgrade exceptions. Restore the verified backup into a separate database, reconcile post-backup writes, validate access and obtain cutover approval before switching. This procedure was prepared for review. Original activation remains pending.

