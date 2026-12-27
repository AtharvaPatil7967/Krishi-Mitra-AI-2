# Empty database migration and comparison · DEP.2

The schema author is the existing Alembic chain in backend/migrations/versions. The initial metadata is frozen in backend/migrations/initial_schema.py. Runtime SQLAlchemy definitions reside in backend/app/repositories/tables.py. Later revisions use SQL schemas, functions and policies. The chain covers data, knowledge, official mandi, farm identity, finance, environment, damage and account security. The tested PostgreSQL 16.16 restore had plpgsql only. FAISS is a Python index stored as bytes. No pgvector installation is required.

## Empty staging only

Run the [synthetic rehearsal](CLOUD_BACKUP_AND_RECOVERY.md) first. Review the target from the dashboard. With a one-time administrator session on the dedicated empty project, create independent LOGIN roles km_migration and km_runtime with separate random secrets, NOSUPERUSER, NOCREATEDB, NOCREATEROLE, NOREPLICATION and NOBYPASSRLS. Grant neither membership in privileged roles. Grant the migration identity CREATE on the project database and USAGE, CREATE on public. Confirm the runtime has no CREATE on public. Do not grant runtime membership in migration, backup or mandi roles. No publication operators are needed. Disable the Data API and inspect default grants before any objects are created.

Inject KM_STAGING_REF and KM_MIGRATION_URL in the operator process. Use postgresql+psycopg, km_migration, direct db.<ref>.supabase.co port 5432, database postgres, sslmode=verify-full and sslrootcert pointing to an absolute local CA file. Percent-encode URL components. Never paste the URL into command arguments. From the project root, only after the above checks, use

    python deploy/dep2_schema.py --empty-staging <confirmed-project-ref>

The installer checks the database TLS session and role privileges, rejects existing app schemas or public relations and functions, runs through 0008 in one transaction and verifies grants. An unexpected provider object is a stop condition. Inspect it instead of dropping it. Revoke migration CREATE rights after installation and disable its login outside a maintenance window. Repeat the grant audit after future revisions. Use km_runtime with its own password for the two application URLs. Review any inherited role grants and verify actual denials using a second connection.

The local test deliberately gave anonymous, authenticated and service roles default table privileges before the installer revoked them. Owner policies and FORCE RLS protect 13 farm tables. Accounts and sessions use restricted SECURITY DEFINER functions with fixed search paths and no runtime table access. The application sets the hashed session identity transaction-locally. Historical access is read-only. There are no runtime grants to insert official reports or execute publication. This is a trusted backend role and must never be given to clients.

## Source decision

The original development database was last verified at 0004 and was left untouched. The K.6 source is an isolated 0008 rehearsal, identified by its original release record, archive hash and table manifest. It is appropriate for local recovery comparisons only. It contains account, session, farm and financial rows. Treat all as restricted even where labeled synthetic. A later local rehearsal archive has a different dump hash. Neither snapshot proves current production ownership, freshness or transfer permission.

If the owner separately approves a specific export, review permitted columns and provenance, omit credentials, session state, personal records and local paths, and use a new staging target. Import only approved rows with pg_restore or COPY through a restricted import identity. Never replay the entire K.6 archive. Before writes, compare the approved manifest, revision, per-table counts and UTC fingerprints, primary keys, foreign keys, constraints, indexes and role denials. The full local archive has 35,479 observations with ordered record MD5 6ef06048a74737cec0942db073f1e28f. MD5 is a legacy comparison value. SHA-256 and authenticated encryption protect the archive. For a subset, use a separate approved manifest. Stop on any mismatch.
