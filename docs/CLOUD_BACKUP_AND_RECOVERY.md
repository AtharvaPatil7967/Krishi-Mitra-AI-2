# Staging backup and recovery · DEP.2

## Repeatable local synthetic verification

From the project root on Windows, with the existing PostgreSQL 16 binaries in .local/pgsql/bin, Git for Windows OpenSSL, PowerShell 7 and the existing private DPAPI key directory, run

    .local/stage13-final/Scripts/python.exe deploy/dep2_rehearse.py

The script uses a fresh loopback-only cluster on port 55792 and a one-day local certificate. The original cluster is never opened. It checks verified TLS, hostname rejection, the empty migration, runtime denials and synthetic application writes. pg_dump creates a custom-format archive in memory. deploy/secure_backup.py authenticates the encrypted file with AES-GCM and a Windows CurrentUser key. The script reopens the file, compares bytes and runs pg_restore with exit-on-error and a single transaction into a fresh database called verified. It checks revision, a synthetic location, a budget and anonymous denial. The temporary cluster stops in finally. Stopped scratch data, test certificates and encrypted files remain in ignored local storage. No existing backups are replaced.

This local mechanism is bounded at 128 MiB and depends on the same Windows identity and DPAPI key material. It does not provide independent disaster recovery. The local custom dump exercise and historical K.6 archive are separate. K.6 restoration matched 39 UTC fingerprints, a 20-vector FAISS index, and the complete historical observation count.

## Future managed backup

Define an authorized recovery point, retention period and restore objective before admitting real records. Keep encrypted copies and recovery keys under separate custody. Verify the project ID, database version, schema ownership, extension list, grants and snapshot revision. Use a scoped maintenance role capable of reading all required rows under RLS and fail on any omission. Configure a private libpq service file and protected credential store with verify-full and a pinned CA. Never pass passwords on the command line. Example commands below require approved isolated service definitions and a fresh encrypted workspace.

    pg_dump --dbname=service=km_staging_backup --format=custom --no-owner --no-acl --schema=public --schema=farm_state --schema=farm_finance --schema=farm_environment --schema=official_mandi --file=app.dump
    pg_restore --list app.dump
    pg_restore --dbname=service=km_recovery_empty --single-transaction --exit-on-error --no-owner --no-acl app.dump

Restrict the public schema export to verified app objects and inspect the table of contents before restoring. Never restore into a populated project. Recreate ownership, grants and policy restrictions under an isolated migration identity before exposing any connection. Validate every row count and digest at UTC, all keys, constraints, indexes, login, owner denial and historical reads. Authenticate encrypted copies and rehearse retrieval independently. Database dumps exclude Storage object bytes, external secrets and provider settings. Back up any later approved object versions and policy definitions separately.

On failure freeze staging writes, keep the previous endpoint and immutable evidence, revoke candidate credentials, then restore into another approved empty target. Do not drop databases, reset Supabase, replace local data or change routing until verification succeeds.
