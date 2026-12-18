# Final documentation audit

Audit date 24 November 2026. The final README entry and Stage 14 guides describe the implemented system. Stage 1–13 records preserve their dated scope. Earlier plans and placeholder descriptions remain historical. The audit reconciled the archive cutoff, supported replay selector, confidence limits, operator-only reporting and runtime configuration with code, manifests and actual API behavior. Stage 9 retains its partially completed hosted scope.

## Final regression evidence

| Candidate test | Passed | Failed | Skipped | Duration |
|---|---:|---:|---:|---|
| Backend | 209 | 0 | 0 | 15.24 s |
| Development browser | 28 | 0 | 0 | 47.2 s |
| Compiled browser | 28 | 0 | 0 | 43.2 s |
| Private evaluation dashboard | 3 | 0 | 0 | 2.7 s |

The final rehearsal used CPython 3.13.18 and the restored loopback cluster with the restricted database login. Run ID 99af59e72d60465b89d12109881202bc. It verified application readiness, 224 package digests, 120 forecast artifact checks and 20 series/horizon API cases, schema and index checks, real restricted-role weather persistence, restart and shutdown. Edge served the compiled market workflow. The test log confirmed successful backend and cluster shutdown within the rehearsal. TypeScript, production build, Python dependency consistency, Node dependency listing and the exact 22-path OpenAPI comparison passed.

The initial run returned HTTP 503 on the leaf-screening smoke request and stopped the isolated cluster. Its captured summary does not establish a root cause. The repeat passed actual screening and every suite. On the repeat, the exact forecast/observed pair and the three assistant messages were also checked against the running private API. The tomato replay produced 3,750 INR/q against 3,500 INR/q on 7 October 2024. Chat returned one clarification and two successful market evidence turns.

## Document checks and limits

- Rendered all eleven Mermaid blocks to nonempty SVG in Edge. Compared module diagrams with the implemented routes, services and serving package.
- Inspected the actual Overview and historical replay screenshots captured by the compiled suite. Only these farmer views are included in the guide.
- Checked 115 relative link references across the 17 final documents and README, exact API paths, model records, demo fixture, source dates, units and operating commands. Early historical reports remain preserved with their original claims and evidence dates.
- Verified stage results against isolated rehearsal output and model metrics against the pinned demonstration artifacts and evaluation records. The archived weather and research corpus have limited scope. Raw provider availability can change.
- The offline evaluation report, credentials, research assets and backups remain in private directories and outside the static root. The operator tested a separate report from a local file. Public ingress and independent recovery remain unverified.
- The short demonstration flow was checked by underlying browser and API operations. The pacing is an estimate for a presenter. A provider outage can halt the automated rehearsal before the hold prompt, so the demo guide includes an offline fallback.

[Final acceptance](FINAL_ACCEPTANCE_CHECKLIST.md) · [Current release summary](FINAL_SECURITY_AND_RELEASE_SUMMARY.md) · [Stage 13 comparison](STAGING_VERIFICATION.md)
