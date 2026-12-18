$ErrorActionPreference='Stop'
$lab='.local/evaluations/phase-k5'
$log="$lab/regression-repeat.log"
if (!(Select-String -Path $log -Pattern '^server stopped' -Quiet)) {throw 'Wait for the native rehearsal to finish'}
$run=(Select-String -Path $log -Pattern '^Verified native rehearsal: ([0-9a-f]{32}) ').Matches.Groups[1].Value
if ($run -notmatch '^[a-f0-9]{32}$') {throw 'Missing package'}
foreach($mode in 'plain','gzip'){
    $options=@()
    if ($mode -eq 'gzip') {$options+='--gzip'}
    node frontend/tests/measure-frontend.mjs ".local/staging/$run/package/web" @options > "$lab/$mode.json" 2> "$lab/$mode-errors.log"
    if ($LASTEXITCODE){throw 'Offline measurement failed'}
}

