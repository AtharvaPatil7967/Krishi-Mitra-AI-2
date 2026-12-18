# Run after retest.ps1. This workstation-only step checks the original in a read-only transaction.
param([switch]$Render)
$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
$env:npm_config_offline='true'
$lab='.local/evaluations/phase-k5'
$py='.local/stage13-final/Scripts/python.exe'
$log="$lab/regression-repeat.log"
if (!(Select-String -Path $log -Pattern '^server stopped' -Quiet)) {throw 'Wait for rehearsal'}
$run=(Select-String -Path $log -Pattern '^Verified native rehearsal: ([0-9a-f]{32}) ').Matches.Groups[1].Value
if ($run -notmatch '^[0-9a-f]{32}$') {throw 'Missing release identity'}
& $py deploy/release_guard.py $run
if($LASTEXITCODE){throw 'Review deployment manifest'}
& $py scripts/k5_metrics.py
if($LASTEXITCODE){throw 'Review operational measurement inputs'}
function Confirm-LocalEvidence {
    & $py -X utf8 scripts/k4_verify.py --k5 *> .local/k5-verify.log
    if ($LASTEXITCODE) {
        Get-Content .local/k5-verify.log -Tail 1 | ForEach-Object {$_.Substring(0,[math]::Min(110,$_.Length))}
        throw 'Local evidence check failed'
    }
}
if($Render){
    $env:KM_K4_PREVIEW='1'
    try {Confirm-LocalEvidence} finally {Remove-Item Env:KM_K4_PREVIEW}
    & $py scripts/k5_snapshot.py
    if ($LASTEXITCODE){throw 'Dashboard generation failed'}
    $env:KM_EVALUATION_RUN=(Get-Content "$lab/operator-run.txt").Trim()
    $logFile=Join-Path (Get-Location) "$lab/operator-$env:KM_EVALUATION_RUN.log"
    Push-Location frontend
    try {
        node node_modules/@playwright/test/cli.js test -c operator/playwright.config.ts --output ../.local/evaluations/phase-k5/operator-final *> $logFile
        if ($LASTEXITCODE) {throw 'Check protected dashboard test output'}
    } finally {Pop-Location}
}
Confirm-LocalEvidence
$proof=Get-Content "$lab/verification.json" -Raw | ConvertFrom-Json
if (!$proof.operator_id) {throw 'Missing operator snapshot'}
$proof | Select-Object combined_total,private_operator,backend,compiled_browser,development_browser,scanned_artifacts,operator_id

