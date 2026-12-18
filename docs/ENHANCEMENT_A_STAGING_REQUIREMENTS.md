# Protected staging acceptance

| Gate | Operator acceptance evidence |
|---|---|
| Access | Approved host, authorized users and authenticated ingress or verified private network. Disable administrative evaluation serving and publish only the allowlisted static root. |
| TLS and proxy | Verify hostname and real certificate chain from an authorized client. Strip client forwarding headers and trust exact proxy identities only. Validate redirects, CORS, allowed hosts, frame protection, CSP and nosniff. Apply HSTS only on the intended HTTPS site. |
| Identity and secrets | Separate app, migration, backup and operator roles. Use an approved store, log redaction, rotation and recovery. Verify PostgreSQL network binding and firewall from the actual topology. |
| Artifacts | Restrict write privileges, verify signatures using an independent trust anchor and review dataset/weight and package redistribution terms. |
| Runtime | One worker, bounded uploads, admission and timeouts. Keep hosted budget zero. Shared ownership and global quotas are prerequisites for multiple workers. |
| Logging | Keep request ID, outcome and duration. Set approved access and retention. Keep prompts, images, tokens, secret values and connection strings out of durable logs. |
| Recovery and rollback | Verify encrypted restoration on an independent destination. Retain prior release, compatible data and procedure for a protected cutover. Measure downtime and recovery point. |

Offline checks validate loopback hosts and origin, documentation disabled, zero hosted spending, single worker, database revision/identity and verified artifacts. They supply local evidence. The actual ingress, TLS, access boundaries and independent recovery still require verification. [Stage 13 configuration](DEPLOYMENT_SECURITY.md) · [Release checklist](RELEASE_READINESS_CHECKLIST.md)
