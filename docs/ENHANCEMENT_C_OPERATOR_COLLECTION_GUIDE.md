# Phase C Part 3 manual operator workflow

Run commands from the project root with the verified interpreter. Store the API token in the existing private backend configuration. Keep the role-specific PostgreSQL libpq DSN in the operator's private environment as `KM_MANDI_DATABASE_URL`. The CLI prints stable error classes and safe counts.

| Operation | Command |
| --- | --- |
| Bounded Pune diagnostics | `python scripts/mandi_collect.py --dry-run` |
| Register the reviewed PostgreSQL policy as reviewer | `python scripts/mandi_publish.py approve --policy <private-policy.json>` |
| Capture actual retained bytes under approval | `python scripts/mandi_collect.py --capture-approved --policy <private-policy.json>` |
| Stage a complete retained bundle as collector | `python scripts/mandi_publish.py stage --policy <private-policy.json> --run <private-collection-directory>` |
| Optional private SQLite staging with the same receipt checks | `python scripts/mandi_collect.py --import-run <private-collection-directory> --policy <private-policy.json> --ledger <private-ledger.sqlite>` |
| Publish explicit revision IDs as publisher | `python scripts/mandi_publish.py publish <revision-UUID> [<revision-UUID> ...]` |
| Verify published-only visibility | `python scripts/mandi_publish.py verify` |
| Revoke a policy or individual series as reviewer | `python scripts/mandi_publish.py revoke <policy-digest> [--series <series-UUID>]` |
| Render private diagnostic monitoring | `python scripts/mandi_monitor_snapshot.py <verified-baseline-snapshot-UUID> <pending-diagnostics.json>` |

Order matters. Register the approved evidence and exact series before capturing an approved receipt. Save and verify the full response bytes under the retention policy. The diagnostic files from earlier work cannot be imported as retained responses. A complete collection can stage but still requires separate publication authorization. The pending template cannot register or stage observations. Roles, restore and permissions are exercised by the isolated deployment rehearsal. Never supply credentials on the command line. [Approval checklist](ENHANCEMENT_C_OPERATOR_APPROVAL_CHECKLIST.md) · [Permissions](ENHANCEMENT_C_PUBLICATION_PERMISSIONS.md)

Kiosk and farmer reads never call the upstream service. Scheduling, account quota and retention require reviewed terms and operator authorization. No recurring task was installed.
