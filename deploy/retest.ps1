# Re-exercise the same release files in a second disposable cluster.
$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
$env:npm_config_offline='true'
$lab='.local/evaluations/phase-k5'
$log='.local/k5-full.log'
$py='.local/stage13-final/Scripts/python.exe'
for ($i=0;$i -lt 300;$i++){
    if(Select-String -Path $log -Pattern '^server stopped' -Quiet){break}
    Start-Sleep -Seconds 5
}
$line=(Select-String -Path $log -Pattern '^Regression exit codes (.+)$').Matches
if (!$line -or !(Select-String -Path $log -Pattern '^server stopped' -Quiet)) {throw 'Wait for completed rehearsal'}
$exits=$line.Groups[1].Value | ConvertFrom-Json
$arguments=@()
foreach($name in 'backend','development_browser','compiled_browser','operator'){
    if ($exits.$name -ne 0) { $arguments+=@('--regression-suite',$name) }
}
if ($exits.development_browser -ne 0 -or $exits.compiled_browser -ne 0) {
    $arguments=@('--regressions')
}
& $py -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --benchmark --https --study-demo --rollback-check @arguments *> "$lab/regression-repeat.log"
if ($LASTEXITCODE){throw 'Check the private repeat log'}
$run=(Select-String -Path "$lab/regression-repeat.log" -Pattern '^Verified native rehearsal: ([0-9a-f]{32}) ').Matches.Groups[1].Value
& $py -X utf8 -c "import sys; sys.path.insert(0,'scripts'); import k4_controls as c; c.run_checks(sys.argv[1],c.LAB.parent/'phase-k5')" $run *> "$lab/repeat-controls.log"
if($LASTEXITCODE){throw 'Private integrity check failed'}

