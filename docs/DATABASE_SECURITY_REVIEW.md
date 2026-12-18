# PostgreSQL access and integrity review

The application currently reaches PostgreSQL on loopback. The configured development principal tested positive for both superuser and CREATEDB. Anyone who obtains that credential can change the cluster. Use this environment only as a trusted local development system. Provision a separate login before staging. The browser bundle scan checked for the configured credential values without printing them.

## Runtime permissions

The runtime reads market and knowledge data and may insert weather snapshots with source lineage. Migrations, publication and historical imports have separate operational purposes. The recovery drill executed the following grants on a temporary role in the restored database. The example uses a descriptive role name in place of the generated identifier.

```sql
CREATE ROLE km_runtime NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
GRANT USAGE ON SCHEMA public TO km_runtime;
GRANT SELECT ON price_observations, commodities, locations, varieties,
    sources, acquisitions, weather_snapshots, knowledge_chunks, knowledge_documents,
    knowledge_versions, knowledge_index, knowledge_vectors, scheme_references
    TO km_runtime;
GRANT INSERT ON sources, acquisitions, weather_snapshots TO km_runtime;
```

The restored API connections executed SET ROLE. Verification asserted the active role, its ability to insert into weather_snapshots, and its lack of price DELETE privilege. Market reads, knowledge retrieval and forecast replay succeeded. The drill checked the INSERT privilege directly. The ordinary weather integration test exercised a real insert under its test principal. Before staging, provision a separate non-owner LOGIN through the secret manager, grant it the validated role and test an end-to-end weather write through that login. Review inherited PUBLIC/database privileges, pg_hba.conf, schema ownership, secret rotation and TLS with the intended host and database. Keep backup, migration and ingestion credentials outside the application.

## Transactions and schema

The runtime uses SQLAlchemy expressions and bound values. Closed internal identifiers select tables and columns. The recovery script derives its disposable SQL identifiers from generated UUIDs and uses fixed inventory table names. The database engine bounds pool checkout at four seconds, connect at five seconds, statement execution at fifteen seconds and lock wait at four seconds. Pool size is five with three overflow connections per process.

Alembic revisions 0001 and 0002 establish relational identity, unique constraints, provenance and knowledge mappings. The isolated suite migrates a reserved database and exercises duplicate ingestion, rollback and publication/revocation. The fixture now checks the parsed test database name exactly and requires it to differ from the development database. Reserve krishi_stage3_test exclusively for those tests.

The recovery drill observed revision 0002, seventeen public foreign keys, three price indexes and zero broken price-to-acquisition-to-source relationships. Search returned evidence from the restored index and document mappings. These checks cover the measured relations and representative reads. See the [recovery inventory](BACKUP_RESTORE_PROCEDURE.md) and [release gates](RELEASE_READINESS_CHECKLIST.md).
