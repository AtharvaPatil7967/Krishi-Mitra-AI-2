# K.6 security disposition · external admission blocked

The authenticated application remains suitable for controlled local engineering with synthetic data. Public exposure, provider connectivity and external identities are disabled. Independent review is outstanding.

|Control|Evidence and limits|
|---|---|
|Account access|Unchanged salted scrypt, abuse controls, idle/absolute expiry, CSRF, password change and revoke-all suites. Verified recovery delivery still needed|
|Owner isolation|Scoped sessions and database roles, denied cross-owner requests, protected writes and DDL. Isolated target guard rejected a wrong identity|
|Privacy|Private binary photograph, selected damage evidence integrity, export and deletion-review tests. Review requests do not guarantee deletion from backups|
|Logs and secrets|Event/status checks on regression paths and release credential scan. No general assurance about all host logs. Keep private runner directories access-controlled|
|Ingress|Loopback only, temporary local TLS and pinning, host and request limits, CORS, security headers, no mixed content, default registration denied. No external trust or MFA claim|
|Model and retrieval|Manifest enforcement, refusal on missing/altered pointers, injection tests, read-only tools and provider denial|
|Backup|Authenticated encrypted recovery with current Windows identity, damaged copies and wrong key rejected. Independent key custody and off-host recovery still required|

## Dependency reassessment

On 18 December 2026 the K.6 client repeated 410 public package/version lookups against [OSV](https://osv.dev/), refreshed the [Debian security tracker](https://security-tracker.debian.org/tracker/) and [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) data, then compared Debian versions with dpkg. The protected audit.json hit list matched K.5C exactly. The Debian feed SHA-256 was e5f3b6bd8d6a631ae9e39d6f1b4491f417c5f1ae4ef965975155478ce8d5967d and the KEV feed SHA-256 was 22aede28b1f50d9777764f26cae388f66c6c788e043e532932716de414e3e46c. NVD priority scores and supplemental bulletins were reused from the prior assessment. The same API and database images and unchanged OS parent plus static web layer justify reuse of their package inventory. No fresh binary-level scanner or independent penetration test ran.

- 509 raw rows yielded 503 after removing six duplicate matches. There were 331 normalized IDs across all scopes. The 58 build/historical rows remain separate.
- 445 unresolved runtime rows include 441 needing reachability investigation and four with insufficient evidence. There were zero new confirmed applicable, explicitly non-applicable or vendor-backported rows in this refreshed candidate classification. This does not establish absence of vulnerabilities.
- Of 314 distinct unresolved runtime IDs, 21 carry critical, 101 high, 145 medium, 26 low and 21 unknown upstream priority. No KEV overlap. Upstream severity does not establish local exploitability.
- The earlier 26 confirmed Debian version matches disappeared from affected locations under the verified patched binaries. Linux filelock 4.3.0 retained the lock regression. The historical Windows reference still uses 4.2.4. See the [remediation ledger](SECURITY_FINDINGS_AND_REMEDIATION.md). Assess affected functions and actual configurations with independent reviewers before admission. Refresh stale advisories, remediate applicable risks, and record decisions and expiry for residual risk.

The release scan compares known configured secrets, generated disposable credentials and key signatures with handover inputs. It does not establish the absence of all secret formats, policy compliance or application security.
