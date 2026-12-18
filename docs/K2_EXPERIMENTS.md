# Offline experiment configuration

Run from the Project directory in PowerShell with the pinned local environment and protected evaluation directory. Preserve the pinned K1 parent and Phase G, B and D evidence. Keep each completed run before rerunning because the phase-k2 working outputs are replaceable. The UUID dashboard is immutable by convention and checksum verified. No package delivery includes the research outputs.

```powershell
$env:PYTHONUTF8='1'
$python='.local/stage13-final/Scripts/python.exe'
$lab='.local/evaluations/phase-k2'
& $python scripts/k2_data.py
& $python scripts/k2_vision.py
& $python scripts/k2_candidates.py
npm.cmd --prefix frontend run build
& $python -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --regressions --benchmark --research-export *> .local/k2-full.log
& $python scripts/k2_forecast.py
& $python scripts/k2_ledger.py
& $python scripts/k2_rag.py
& $python scripts/k2_agents.py
& "$lab/operator-prior.ps1"
& $python scripts/ai_snapshot.py
$env:KM_EVALUATION_RUN=(Get-Content "$lab/operator-run.txt").Trim()
$logFile=Join-Path (Get-Location) "$lab/operator-$env:KM_EVALUATION_RUN.log"
Push-Location frontend
try {
  node node_modules/@playwright/test/cli.js test -c operator/playwright.config.ts --output ../.local/evaluations/phase-k2/operator-final *> $logFile
} finally { Pop-Location }
& $python "$lab/verify.py"
```

Stop on a nonzero command exit. Rehearsal uses the established script to restore the backup into a new temporary cluster at 127.0.0.1 port 55439 and stops that server after testing. The opt-in export is limited to the historical price projection. Original port 55432 is checked inside a read-only transaction by verify.py. The separate operator-prior.ps1 and verify.py are private local verification tools retained beside the evidence.

scripts/k2_common.py installs the Python loopback policy, seeds Python and NumPy with 42 and records UTC start, wall and CPU time, peak working set, versions and script hash. Torch uses seed 42 and two threads. Existing tree configurations use at most four worker threads per fit. No distributed search or model downloads. The fixed study is 20261216T133039166635Z. Its protocol, code and prediction hashes are checked. The reporting runner checks each current experiment script digest before rendering.

The generated data.json, vision.json, forecast.json, ledger.json, rag.json, agents.json and candidates.json contain measured outputs. registry.json contains development expectations. aggregate.json is the private AI section. verification.json contains integrity, API, recovery and regression checks. The registry and historical inputs are development-exposed. Retain the existing independent and prospective gates.

