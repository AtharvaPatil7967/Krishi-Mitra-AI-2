# Offline only. Operates on the D-drive project and its separate evaluation lab.
param([ValidateSet('native','operators','dashboard','verify','health')][string]$Task='verify')
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
Set-Location (Join-Path $PSScriptRoot '..')
. ./deploy/use-d-work.ps1
$py='.local/stage13-final/Scripts/python.exe'
$env:npm_config_offline='true'
$env:npm_config_update_notifier='false'
$env:KM_K5C_PATCHED='1'
$lab='.local/evaluations/phase-k5b'
$c='.local/evaluations/phase-k5c'
switch($Task) {
 'native' {
    if(Test-Path "$c/native.log"){throw 'Preserve existing evidence. Use a fresh evaluation copy.'}
    & $py -m pip --disable-pip-version-check check
    npm.cmd --prefix frontend ls --depth=0 --offline *> "$c/npm.log"
    npm.cmd --prefix frontend run build *> "$c/build.log"
    & $py -m pytest -q scripts/test_k3_study.py scripts/test_k4_operations.py scripts/test_k5_infrastructure.py *> "$c/unit.log"
    & $py -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --regressions --study-demo --k5c *> "$c/native.log"
    & $py scripts/k4_verify.py --k5 --k5c *> "$c/integrity.log"
 }
 'operators' {
    if(Test-Path "$c/operators.log"){throw 'Preserve existing operator results first.'}
    $prev=(Get-Content "$lab/operator-run.txt").Trim()
    if($prev -ne 'f6209ce4-83af-42c9-b4b5-a1c96d259043'){throw 'Unexpected inherited dashboard'}
    (Get-Content "$lab/operators.ps1" -Raw).Replace('Set-Location $root',('$prior+='+"'"+$prev+"'"+[Environment]::NewLine+'Set-Location $root')) |Set-Content "$c/operators.ps1"
    & pwsh.exe -NoProfile -File "$c/operators.ps1" *> "$c/operators.log"
 }
 'health' {
    & $py deploy/k5c_runtime.py probe
 }
 'dashboard' {
    & $py scripts/k5c_snapshot.py
    $env:KM_EVALUATION_RUN=(Get-Content "$c/operator-run.txt").Trim()
    $output=Join-Path (Get-Location) "$c/operator-final.log"
    Push-Location frontend
    try {
        node node_modules/@playwright/test/cli.js test -c operator/playwright.config.ts --output ../.local/evaluations/phase-k5c/operator-final *> $output
    } finally {Pop-Location}
    & $py deploy/k5c_verify.py
 }
 'verify' {
    & $py deploy/k5c_verify.py
 }
}
Write-Output 'Local evidence only. Remote deployment requires independent clearance and manual authorization.'

