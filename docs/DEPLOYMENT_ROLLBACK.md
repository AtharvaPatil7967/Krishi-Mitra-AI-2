# Rollback and interrupted runs

A new UUID directory and a new cluster are created for every rehearsal. Startup rejects mismatched frontend bytes, missing model assets, invalid schema revision, unavailable database, multiple workers or a corrupt knowledge index. A scripted interruption terminates the API, starts a fresh instance on the same restored database and checks that the earlier chat capability is rejected. The finalizer stops the owned API and issues a fast, waited PostgreSQL shutdown.

For a failed release, keep traffic on the earlier verified version. Rebuild the previous package and restore its corresponding compatible database snapshot in a new isolated directory. Run readiness and workflow tests before switching users. This rehearsal incurs downtime and discards process-local session and counter state. It does not perform an in-place production downgrade.

If the operator shell or machine terminates unexpectedly, verify the PID, command line and actual pgdata directory against the specific rehearsal UUID. Stop only that identified PostgreSQL instance using the private pg_ctl with its exact -D directory. Never target the development cluster. Rehearse reconciliation of legitimate post-backup writes on an approved staging host before a real cutover.
