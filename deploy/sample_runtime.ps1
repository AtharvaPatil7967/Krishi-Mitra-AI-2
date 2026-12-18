# Measure the actual local API listener, never its virtualenv launcher.
param([ValidateSet(8000,18130)][int]$Port=8000)
$ErrorActionPreference='Stop'
$lab=Join-Path $PSScriptRoot '../.local/evaluations/phase-k5'
for ($n=0; $n -lt 200; $n++){
  $listener=Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
  if ($listener){break}
  Start-Sleep -Seconds 3
}
if(!$listener){throw 'No test listener'}
$process=Get-Process -Id $listener.OwningProcess
if ($process.Name -ne 'python') {throw 'Unexpected process'}
$begin=$process.TotalProcessorTime.TotalSeconds
$timer=[Diagnostics.Stopwatch]::StartNew()
$readings=@()
for($i=0;$i -lt 30;$i++){
  Start-Sleep -Seconds 1
  $process.Refresh()
  if($process.HasExited){break}
  $readings+=[ordered]@{elapsed=$timer.Elapsed.TotalSeconds;cpu=$process.TotalProcessorTime.TotalSeconds-$begin;peak=$process.PeakWorkingSet64}
}
if(!$readings.Count){throw 'No samples'}
$readings | ConvertTo-Json > "$lab/listener.json"
$readings[-1] | ConvertTo-Json
