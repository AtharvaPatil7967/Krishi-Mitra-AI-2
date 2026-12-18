# Local K5 verification

Use PowerShell 7 at the project root on this workstation. All commands below use installed tools and local artifacts. Never supply original database credentials to the test runner. Keep the private .local tree and use a separately preserved evidence copy before rerunning commands that refresh logs. Avoid optimized Python because verification uses assertions.

## Inspect current evidence

```powershell
$py = '.local/stage13-final/Scripts/python.exe'
$lab = '.local/evaluations/phase-k5'
$env:PYTHONUTF8 = '1'
$env:npm_config_offline = 'true'
& ./deploy/preflight.ps1
& pwsh.exe -NoProfile -File deploy/check_compose.ps1
& $py -m pytest -q scripts/test_k5_infrastructure.py
& ./deploy/verify_k5.ps1
```

The final command reads the protected original in a read-only transaction, verifies the known identity and baseline, compares previous and current OpenAPI objects, checks model and history fingerprints, scans configured credentials locally without printing their values, verifies local test logs and checks dashboard identity. It requires the prior protected evidence. The independent CI route below avoids any dependency on the running original database.

## Native candidate workflow

[ci.ps1](../deploy/ci.ps1) is a manually initiated Windows job using the local fixture and installed dependencies. Run it in a dedicated local evaluation workspace, with the ACL-protected fixture tree, preserved K4 package, installed Edge, OpenSSL and the private local test harness. It creates another isolated cluster and release inventory. It has no hosted trigger. The job requires Compose and a local Docker engine for configuration checks. It never needs cloud or registry access.

```powershell
& pwsh.exe -NoProfile -File deploy/ci.ps1
```

Run deploy/container_gate.py to check whether the approved offline build inputs exist. An absent approval causes an intentional nonzero exit. The manual workflow with -RequireContainers must stay blocked without separately reviewed container evidence. See [build requirements](CONTAINER_DEPLOYMENT_ARCHITECTURE.md).

## Exact workstation assessment sequence

Run steps serially and inspect exits. The first integrated invocation reports errors even if one suite fails. Let it finish and stop PostgreSQL. The second invocation also exercises the K4 version rollback. It repeats failed suites, running the complete matrix when a browser suite failed. A passing retained suite is accepted only when the release inventories match. Never count repeated tests twice. Hold the ports listed below exclusively during rehearsal.

```powershell
& ./deploy/preflight.ps1 > "$lab/preflight.json"
& pwsh.exe -NoProfile -File deploy/check_compose.ps1
& $py -m pip --disable-pip-version-check check
npm.cmd --prefix frontend ls --depth=0 --offline
& $py -c "import sys; sys.path.insert(0,'scripts'); import k4_inventory as m; m.inventory(m.LAB.parent/'phase-k5')"
& $py -m pytest -q scripts/test_k3_study.py *> "$lab/study-tests.log"
& $py -m pytest -q scripts/test_k4_operations.py *> "$lab/ops.log"
& $py -m pytest -q scripts/test_k5_infrastructure.py *> "$lab/infra.log"
& "$lab/operator-prior.ps1"
npm.cmd --prefix frontend run build *> .local/k5-build.log
& $py -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --regressions --benchmark --study-demo --https *> .local/k5-full.log
& ./deploy/retest.ps1
if ($LASTEXITCODE) { throw 'Review the isolated retest before continuing' }
& ./deploy/measure_k5.ps1
& ./deploy/verify_k5.ps1 -Render
```

For a supplementary worker measurement run deploy/sample_runtime.ps1 in a second local terminal while the test browser API is listening on port 8000. It takes 30 one-second samples. No diagnostic process should compete with the separate matched mobile measurement. Main HTTP and TLS listeners use 18130, 18080 and 18443. The disposable cluster uses 55439. Browser development and preview reuse 5173 sequentially. No port forwarding or external firewall changes are needed.

## How to interpret the outputs

- An isolated baseline restore uses the 0004 backup with zero farmer accounts, restores required reference assets locally and runs the complete applicable upgrade sequence. Scripts generate fresh synthetic credentials and request IDs. Ledger, plant, irrigation, evidence, account and privacy state are reproducible in meaning. Random secrets, hashes and timings vary.
- The existing study checks remain synthetic. Keep operator fixtures, raw test logs, source inventories, screenshots and backup material private. Never copy dashboard.html or snapshot.json under the public web root.
- The Node TLS proxy creates no remote listeners. The helper generates a short-lived local certificate using the installed Git OpenSSL. The test HTTP client trusts only that certificate. The temporary Edge smoke process accepts the ephemeral public-key pin. System trust is untouched. The TLS files live in a protected temporary directory and are removed on exit. Hosting this adapter remotely is unsupported.
- The paired mobile lab uses exactly the same-origin assets and five fresh contexts for each encoding. The synthetic endpoint delays, 390 × 844 viewport, fourfold CPU slowdown and 150 ms network delay remain constant. The gzip variant applies only to JS and CSS. The lab measures rendering and catalogue selection separately from the first chart request. It is independent of NGINX.
- Recheck all paths and grants before reusing a recorded release. If a test is interrupted by host sleep, repeat the affected suite on a fresh target. Do not bypass expiry or grant the runtime broader database rights.
