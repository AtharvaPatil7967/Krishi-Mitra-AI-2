# Manual local workflow. No hosted trigger, install, image pull, push or deployment.
param([switch]$RequireContainers)
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
Set-Location (Join-Path $PSScriptRoot '..')
$env:PYTHONUTF8='1'
$env:npm_config_offline='true'
$env:npm_config_update_notifier='false'
$py='.local/stage13-final/Scripts/python.exe'
$lab='.local/evaluations/phase-k5'
$work=Join-Path $lab ([Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $work | Out-Null
& $py -c "import sys; sys.path.insert(0,'deploy'); from release_guard import source_check; print('Reviewed source files',len(source_check()))"
& $py -m pip --disable-pip-version-check check
npm.cmd --prefix frontend ls --depth=0 --offline
& $py -c "import sys; sys.path.insert(0,'scripts'); import k4_inventory as inv; inv.inventory(inv.LAB.parent/'phase-k5')"
& pwsh.exe -NoProfile -File deploy/check_compose.ps1
& $py -m pytest -q scripts/test_k3_study.py scripts/test_k4_operations.py scripts/test_k5_infrastructure.py *> "$work/checks.log"
npm.cmd --prefix frontend run build *> "$work/build.log"
& $py -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --benchmark --https --rollback-check --regressions --study-demo *> "$work/integration.log"
$run=(Select-String -Path "$work/integration.log" -Pattern '^Verified native rehearsal: ([0-9a-f]{32}) ').Matches.Groups[1].Value
if ($run -notmatch '^[a-f0-9]{32}$') {throw 'Missing package'}
& $py deploy/release_guard.py $run
Copy-Item "$lab/candidate.json","$lab/sources.json","$lab/inventory.json" -Destination $work
if ($RequireContainers) {
    & $py deploy/container_gate.py
    throw 'Local input check only. An independent operator must authorize and verify the build and container smoke before promotion.'
}
Write-Output 'Native checks completed. Deployment and container promotion are blocked.'

