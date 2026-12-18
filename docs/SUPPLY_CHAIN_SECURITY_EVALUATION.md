# K.5B supply-chain review

**Hold any remote release.** The [OSV audit](../deploy/k5b_audit.py) queried only public component names, versions and ecosystems. No source, lock files, credentials, protected images, records or backups were uploaded. [Raw matches and selected details](../.local/evaluations/phase-k5b/audit.json) · [Component scope](DEPENDENCY_SECURITY_INVENTORY.md) · [OSV version query](https://google.github.io/osv.dev/api/post-v1-querybatch/)

At 23:30 IST on 17 December 2026 the final paginated audit checked 572 coordinates. These comprised 80 PyPI, 112 npm, 265 Debian 12 and 115 Debian 13 entries. There were 4,088 package/advisory pairs and 3,604 distinct identifiers, including distribution records and potential aliases. These totals cannot establish reachable exploit counts or individual container risk.

| Component | Evidence and severity | Action |
|---|---|---|
| filelock 4.2.4 | 30 PyPI matches, 25 low and five moderate. Includes read/write lock directory handling, async availability and Windows-specific issues. | Evaluate the listed 4.2.12 and 4.3.0 fixes, rerun CPU loading and contention tests in a new candidate and rescan before promotion. Avoid untrusted writable lock paths. No blanket update. |
| Soup Sieve 2.10 | Two high and one moderate in the historical development lock, including selector complexity and recursion. | Linux uses the prior serving pin 4.0, with no returned match for that coordinate. Align the historical development environment after compatibility review. |
| npm lock | No OSV hits for 112 queried coordinates. | Review bundled integrity gaps and independent provenance. Test the exact deployed platform. |
| Debian packages | 4,055 distribution matches across all references including the superseded gateway. Individual OS severity remains untriaged. | Resolve distribution backports, component applicability and aliases against upstream advisories before wider access. Minimize build tools and native runtime dependencies in a later tested image. |
| Gateway | The initial official bookworm tag supplied 1.28.0. It appears in affected version ranges including TLS keepalive and request-body handling. | Rebuilt using 1.30.9 on Debian 13 before serving the test workload. Continue monitoring the [NGINX advisories](https://nginx.org/en/security_advisories.html). |

The Python base returned 3,290 matches, including 2,644 on the linux source package. A linux source match in a user-space image does not identify the installed WSL kernel or prove a vulnerable code path. Other image counts were 217 for PostgreSQL, 129 for the Node build environment, 518 for the discarded gateway base and 252 for the final one. Components shared by multiple bases appear in each applicable count. The script retained full ID mappings and bounded the number of separately fetched advisory detail records. Review the actual binaries and host separately. Distribution source queries may miss externally maintained nginx.org and PostgreSQL packages.

The public advisory results include [filelock directory safety](https://osv.dev/vulnerability/GHSA-22wc-j8c9-7gxg), [Soup Sieve selector complexity](https://osv.dev/vulnerability/GHSA-6655-6qjp-jx7x) and [Soup Sieve recursion](https://osv.dev/vulnerability/GHSA-7g44-g9rc-x53w). No independent penetration test, external source scan, signed build attestation, blanket upgrade or deployment took place. Exact configured-value scans cover only the files and credentials examined.


## K.5C update · 18 December 2026

The [normalized triage](DEPENDENCY_VULNERABILITY_TRIAGE.md) and [remediation record](SECURITY_FINDINGS_AND_REMEDIATION.md) supersede the K.5B scan for the new candidate. Linux filelock 4.3.0 and 33 Debian binary upgrades across three runtime images removed 26 distribution version findings at affected runtime locations. Preserve previous images only for restricted rollback. Final runtime triage has 445 unresolved rows across 314 IDs. Independently review 21 critical and 101 high upstream IDs, unscored cases, native and build references and vendor provenance. No matched KEV identifier remained on the final runtime inventory.
