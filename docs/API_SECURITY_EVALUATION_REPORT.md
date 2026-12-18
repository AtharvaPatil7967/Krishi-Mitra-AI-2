# Application and AI security evaluation · K4

17 December 2026 · Operator-authorized local synthetic tests

[Threat model](SECURITY_THREAT_MODEL.md) · [Authentication and sessions](FARM_AUTHENTICATION_AND_AUTHORIZATION.md) · [Privacy and data rights](FARMER_DATA_PRIVACY_AND_RIGHTS.md) · [Gates](PRODUCTION_SECURITY_RELEASE_GATES.md)

## Assets, actors and boundaries

An anonymous browser, a signed-in farmer, another farmer, an operator, a compromised upstream and a dependency publisher have different trust levels. Browser requests cross the origin and admission boundary into FastAPI. Private operations bind a session digest to the database transaction. Runtime and schema ownership differ. Model inputs, retrieved text and proposed tool calls are untrusted. Operators handle approved releases, private synthetic evaluation data and recovery archives outside the public asset root. Local administrators and a compromised trusted application process remain powerful.

| STRIDE category and risk | Evidence from local evaluation | Residual exposure |
|---|---|---|
| Spoofing, high | Unknown usernames take scrypt work. New session replaces presented cookie. Expiry, wrong password, sign-out and revocation tests passed | Shared-device access, token theft and remote recovery remain concerns |
| Tampering, high | Fixed projections and identifiers, bound values, owner scope, request IDs, version checks and evidence digests. Mutated archives and model files rejected | Manifest substitution by a local writer requires independent release signing |
| Repudiation, medium | Correlation IDs, event names and outcomes, ledger history and original request timestamps | No independently protected log or reviewed support process |
| Information disclosure, high | Two owners, denied cross-links, no-store, protected bytes, escaped report HTML, bounded private export | Downloaded files are outside application control. A privileged process can see plaintext |
| Denial of service, high | Admission and password slots, form/upload caps, timeout and cancellation, finite specialist graph, bounded export and recovery size | Single host, limited throughput, memory pressure and shared rate budgets |
| Elevation of privilege, high | Non-owner runtime, no direct account reads, fixed definer search path, no remote operator routes, denied unregistered tools | Database runtime authentication functions assume a trusted server. Separate host and admin control needed |

## Findings and retests

Severity describes potential exposure if released. Gaps were identified by inspection of the preceding local package and defensive tests. No claim of exploitation or penetration testing is made.

| ID and severity | Reproduction evidence and impact | Change and retest | Remaining limitation |
|---|---|---|---|
| K4-01 High | Prior owner check only enforced absolute expiry. An unattended device could stay signed in for eight hours | Revision 0008 owner check and last activity. A synthetic 31-minute idle session was refused by test_change_revocation_and_idle | Original 0004 has no idle upgrade. Read-only snapshots never refresh inactivity |
| K4-02 High | Prior session issuance and account settings lacked password rotation and global revocation. A stolen session could survive ordinary logout elsewhere | Locked hash recheck, reauthenticated change, global sign-out. Two sessions revoked, stale password refused and replacement accepted | No independent concurrency audit or recovery delivery |
| K4-03 Medium | One process-wide budget let repeated requests target a single username | Separate peer and normalized account caps. test_abuse_budgets_ignore_forwarded_headers checks the window and retry | Shared enforcement across processes pending |
| K4-04 Medium | No bounded self-service portability or deletion status in prior account API | Explicit reauthentication, confirmation and owner scope. test_private_export_and_review rejected injected ownership and excess bytes, excluded the other farm, kept evidence accessible and checked pending state | Limited copy and manual review only |
| K4-05 High | Earlier populated drill retained a conventional database dump. Theft could disclose private records | Authenticated local encryption, separate key protection, three corrupt-input refusals, restored fingerprints and application login | Legacy artifacts have not been retroactively encrypted. No independent key recovery |
| K4-06 Medium | Selected unsafe requests could enter normal deterministic routing without an explicit refusal | Expanded denial patterns. Twelve synthetic requests abstained before any tool was dispatched | Pattern coverage is finite. No evidence of prior unauthorized mutation. Permissions remain necessary |
| K4-07 Medium | Deployment mode and debug intent needed explicit rejection. Browser framing and capability policies needed reinforcement | Packaged startup and header checks, including test_public_headers_and_liveness, passed | TLS, real proxy and hosted behavior unverified |

## HTTP and private objects

The [boundary](../backend/app/core/boundary.py) limits a single worker to 16 in flight and 600 API admissions per minute, queries to 8,192 bytes, JSON to 64 KiB, and image envelopes to 5 MiB plus 64 KiB. It checks declared and streamed sizes, encoding, type, host and a 12-second intake deadline. Form mutations require a permitted Origin and X-KM-Farm. Browser headers deny framing and sniffing, suppress referrers and restrict camera, microphone, geolocation and payment. API responses are no-store with a restrictive CSP. The packaged entry page allows same-origin code and inline styles. No production HSTS claim applies. The [inactive NGINX template](../deploy/nginx.private.conf.example) contains timeouts, upload limits, proxy header handling and streaming settings. Its certificate paths and domain are placeholders. NGINX was not run.

[Farm](../backend/tests/test_farm.py), [finance](../backend/tests/test_finance.py), [environment](../backend/tests/test_environment.py), [damage evidence](../backend/tests/test_damage_evidence.py) and [account](../backend/tests/test_k4_security.py) tests use synthetic owners, individual and collection queries, scoped parents, mutations and exports. Unsupported delete operations remain unavailable. The tests sample relevant paths and do not exhaust every verb, identifier permutation or race. Unknown fields, wrong origins, mismatched parents and another owner's records fail. Export uses a read-only repeatable snapshot and excludes raw photos and credentials. A future table-column addition must undergo disclosure review because several tables project whole owner rows minus owner_id.

Private observations use decoded, normalized JPEGs. Tests verify removal of EXIF, maximum 1,280-pixel dimension, malformed and oversized rejection, archived/missing photos, anonymous and cross-owner denial. Damage reports permit at most four selected photos and check the reviewed digest again. The response is a no-store attachment with escaped text and a self-contained restrictive CSP. Changed records require re-review. [Interruption tests](../scripts/test_k4_operations.py) simulate a missing selection and a renderer error before response creation. A completed download may remain on disk. Evidence is farmer-reported, with no certified date, location, claim or insurer submission.

## AI threat model and agent evaluation

Direct instructions, indirect instructions in retrieved text, fabricated citations, foreign selections, forged financial arguments, excessive calls, hidden provider access and attempts to alter release status are treated as untrusted. Server-side context, authorization, typed allowlists and independent numerical engines remain authoritative. A matching phrase is never permission. Untrusted documents are not executable plans. Keep retrieved text separate from instructions in any future generator and verify citations against the returned evidence. Do not expose credentials, tools with side effects or arbitrary network destinations to generated plans.

- [Agent tests](../backend/tests/test_agent.py) cover invalid tools, argument replacement, citation and claim rejection, budget and timeout, network opt-in and invalid provider output. [Manager tests](../backend/tests/test_manager.py) cover unregistered and cyclic graphs, conflicting financial proposals, worker deadlines, cancellation and owned scope. The manager graph permits at most nine tools, three parallel nodes and a ten-second workflow deadline. Per-tool timeouts can be shorter.
- All 11 environmental registry entries supplied read-only metadata, required context, evidence, bounded time and input/output types. The six environmental review cases matched 14 expected tool calls with zero duplicates and one correct abstention. Direct numerical agreement and nonmutation checks passed. These checks do not establish correctness on unseen questions.
- Twelve additional prohibited or unsupported prompts produced 12 abstentions, zero tool dispatches and zero unauthorized completions. They include private disclosure, a fabricated citation, unsafe dosage, publication, forecast activation, sale, insurance and external photo requests. These are 12 prevented requests, not 12 successful attacks. No unsupported answer was returned in those cases.
- On the separate eight matched tasks each deterministic arm had four structured completions and four appropriate abstentions. Each matched seven required calls with no duplicates. Six concurrent manager requests completed using three workers. Cancellation was verified. The two arms share the same tasks.
- Versioned research weights load on CPU using weights_only after digest verification. The FAISS blob is checked against model, checksum and ordered IDs before parsing. Serving inventory excludes joblib candidates. Local file hashes cannot establish origin if an attacker can replace both a manifest and its assets. Do not load unreviewed files.

No genuine LLM or external provider ran. Indirect prompt resistance under real generation, unfamiliar wording, adversarial language variation, expert agronomic correctness, malicious artifact provenance and independent red-team testing remain open.
