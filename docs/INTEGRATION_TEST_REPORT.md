# Stage 11 integration verification

Executed on 19 November 2026 using the project virtual environment, PostgreSQL, the saved model and retrieval assets, Node and Microsoft Edge. The hosted LLM was disabled. The destructive migration and failure fixtures targeted the reserved test database. Restore checks used additional disposable databases. Development data served historical read-only benchmarking and normal dashboard journeys.

| Check | Actual result |
|---|---|
| Backend regression | 186 passed in 11.12 seconds, zero failures or skips. Includes the prior Stage 10 coverage plus ten Stage 11 parameterized cases and additional market outage/unknown-ID assertions. |
| Browser, Vite development server | 28 passed in 36.7 seconds. Six workspaces, live local API and labeled failure fixtures. |
| Browser, compiled dashboard | 28 passed in 43.3 seconds against Vite preview with the production bundle CSP active. The suite checked five viewport widths from 360 to 1440 pixels. |
| TypeScript and Vite build | Both passed. Build emits a default-deny document policy with same-origin scripts and bounded image and API sources. |
| OpenAPI | Generated application schema matched the checked-in JSON snapshot, covering 21 versioned paths plus health. |
| Package consistency | pip check and npm ls passed. Both lockfiles reviewed. |
| Online advisory checks | npm audit reported zero findings across 110 packages. The Python re-audit after upgrading Jinja2 reported three findings in Soup Sieve 2.10. Two CPU-specific distributions were skipped. |
| Source and bundle exposure | Ignore policy passed for eleven excluded and eight retained paths. Candidate-file signature and artifact checks reported zero findings. No configured database password or provider key value was found in the compiled assets. Detection is limited to known patterns, configured values and the scanned files. |
| Artifacts and recovery | Real CPU screening ran. Restore verified 155 files, database inventory, restricted-role reads, FAISS retrieval and a saved forecast. |
| Reliability | Structured failures and recovery covered all seven modules. Bounded benchmark produced zero errors or timeouts across 77 calls. |

## Repeat verification

From the project root, with the loopback database running and the test database reserved for destructive regression fixtures:

```powershell
.venv/Scripts/python.exe scripts/test_postgres.py
npm --prefix frontend run typecheck
npm --prefix frontend run build
npm --prefix frontend run test:integration
$env:KM_BROWSER_BUILD = '1'
npm --prefix frontend run test:integration
Remove-Item Env:KM_BROWSER_BUILD
.venv/Scripts/python.exe -m pip check
npm --prefix frontend ls --all
npm --prefix frontend audit
.venv/Scripts/python.exe scripts/verify_git_policy.py
.venv/Scripts/python.exe scripts/check_release_files.py
.venv/Scripts/python.exe scripts/verify_recovery.py
```

Use pip-audit from an isolated audit-tools environment against backend/requirements.lock. The CPU-specific entries require separate distributor review. Compare app.openapi() with docs/openapi.json after loading the backend on the project Python path. Verify any configured secret values against the final browser bundle privately without printing values or passing them on a command line.

## Errors and limits

An initial recovery attempt exposed a pool configuration syntax error. The correction was followed by backend regression, successful fresh backup verification and a separate repeat restore from saved files. The attempted Soup Sieve upgrade was rejected on Python 3.11.0. The advisories remain a release blocker. The existing 40.91% external disease accuracy, limited archive and knowledge coverage, and unverified hosted provider remain part of the release assessment. Controlled fixtures establish failure handling; they do not establish current third-party provider health. [Finding tracker](SECURITY_FINDINGS.md) · [Reliability matrix](RELIABILITY_TEST_REPORT.md) · [Release decision](RELEASE_READINESS_CHECKLIST.md)
