# Repeating the K4 checks on this workstation

Run in PowerShell 7 from the project root with the existing private environment, trusted Windows operator profile, approved local backup and installed dependencies. No installations, network access or original migration are required. Keep the existing evidence before a rerun. Use a separate authorized evaluation workspace for new runs if preserving the exact report. Do not use optimized Python, interactive study output, live provider flags or database URLs on the command line.

## Existing evidence check

The original database comparison uses a read-only transaction and checks the known local identity, original revision and counts. The archive readback needs the same DPAPI user profile. The verifier expects the pinned baseline and prior private material from K1–K3. These paths are intentionally outside the web bundle. Treat failure to find them as missing evidence.

```powershell
$env:PYTHONUTF8 = '1'
$py = '.local/stage13-final/Scripts/python.exe'
$lab = '.local/evaluations/phase-k4'
& $py scripts/k4_verify.py
```

## Fresh synthetic drill

Use the same ACL-restricted evaluation tree. Ports 55439, 18130, 8000 and 5173 must be free. The rehearsal creates a new staging directory and a disposable cluster, restores a verified baseline and compares a second database. It closes the application and stops that cluster. It never upgrades the existing 55432 database. Run each step only if the previous one exits successfully. Keep output private. The npm commands use installed packages only.

```powershell
$env:npm_config_offline = 'true'
& $py -m pip --disable-pip-version-check check
npm.cmd --prefix frontend ls --depth=0 --offline
& $py scripts/k4_inventory.py
npm.cmd --prefix frontend run build *> .local/k4-build.log
& $py -m pytest -q scripts/test_k3_study.py *> "$lab/study-tests.log"
& $py -m pytest -q scripts/test_k4_operations.py *> "$lab/ops.log"
& $py -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --regressions --benchmark --study-demo *> .local/k4-full.log
if ($LASTEXITCODE) { throw 'Review the restricted rehearsal log' }
$match = Select-String -Path .local/k4-full.log -Pattern '^Verified native rehearsal: ([a-f0-9]{32}) '
$package = $match.Matches[0].Groups[1].Value
& $py scripts/k4_controls.py $package
node frontend/tests/measure-frontend.mjs frontend/dist > "$lab/quiet.json"
& .local/evaluations/phase-k4/operator-prior.ps1
```

The operator runner replays 17 previous protected snapshots. The first verification excludes the new view so its builder can derive results from completed tests. The final verification checks the new snapshot digest and browser result. Use the same private evidence folder for all steps.

```powershell
$env:KM_K4_PREVIEW = '1'
& $py scripts/k4_verify.py
Remove-Item Env:KM_K4_PREVIEW
& $py scripts/k4_snapshot.py
$env:KM_EVALUATION_RUN = (Get-Content "$lab/operator-run.txt").Trim()
$logFile = Join-Path (Get-Location) "$lab/operator-$env:KM_EVALUATION_RUN.log"
Push-Location frontend
try {
    node node_modules/@playwright/test/cli.js test -c operator/playwright.config.ts --output ../.local/evaluations/phase-k4/operator-final *> $logFile
} finally {
    Pop-Location
}
if ($LASTEXITCODE) { throw 'Review the protected operator check' }
& $py scripts/k4_verify.py
```

Do not share the encrypted archive, Windows key files, log files or the dashboard publicly. An independent installation needs separate approval and a fresh baseline identity. Review any previous suite-repeat log before mixing results. The verifier accepts repeat evidence only under matching package constraints.


### Matched browser performance check

Run after other tests have stopped. Each process uses the installed Edge, five fresh contexts, 390 × 844 CSS pixels, synthetic responses, a 150 ms network delay, 100,000 bytes/s download and fourfold CPU throttling. Compare the same-origin package builds separately from the standalone frontend build. No real smartphone is exercised.

```powershell
node frontend/tests/measure-frontend.mjs .local/staging/58e0efc6587f4719b4c9d56a1a9a221e/package/web > "$lab/prior-build.json"
node frontend/tests/measure-frontend.mjs ".local/staging/$package/package/web" > "$lab/package-build.json"
```
