# Database identities

The rehearsal creates a physically separate cluster with SCRAM password authentication. A random bootstrap password is passed through a temporary owner-accessible file removed immediately after initdb. The operator process generates a separate random runtime password and passes its DSN to the child in the environment. Roles and credentials from the development cluster are excluded from the dump.

| Function | Rehearsal and staging boundary |
|---|---|
| Administration and recovery | km_admin owns the disposable cluster and restores the dump. A future break-glass administrator needs independently recoverable credentials. |
| Migration | Admin applies the saved schema during restoration. For staging, use a schema-owner migration login accessible only to the release operator. |
| Ingestion/publication | Offline operator privilege; give an ingestion principal write access only to its data/publication tables. Keep this identity out of API processes. |
| Runtime | km_runtime LOGIN, NOSUPERUSER, NOCREATEDB, NOCREATEROLE. USAGE on public; SELECT on the migration marker and the thirteen serving tables listed in deploy/rehearse.py. INSERT only on sources, acquisitions and weather_snapshots. No table ownership or schema CREATE. |
| Backup | For staging, a dedicated operator login with CONNECT and schema/table read permissions sufficient for a consistent pg_dump. Restoration uses a distinct privileged identity. |

The runtime login executes actual market, knowledge, scheme, decision and weather paths. The smoke check requires an additional stored weather snapshot. A no-row DELETE and a schema creation request must both fail with insufficient privilege. Roles proposed for future migration, ingestion and backup require independent provisioning and acceptance testing. The development superuser was never reconfigured. [Rehearsal results](STAGING_VERIFICATION.md)
