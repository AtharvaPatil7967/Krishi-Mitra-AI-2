param([Parameter(Mandatory)][ValidateSet('api','web')]$Part,[switch]$K5C)
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'use-d-work.ps1')
& .local/stage13-final/Scripts/python.exe deploy/l0_storage.py --preflight --c-required 7 --d-required 7
if ($LASTEXITCODE -ne 0) { throw 'Build storage preflight failed' }
$lab='.local/evaluations/phase-k5b'
if($K5C){ $lab='.local/evaluations/phase-k5c' }
$docker=Join-Path $env:LOCALAPPDATA 'Programs/DockerDesktop/resources/bin/docker.exe'
$env:DOCKER_HOST='npipe:////./pipe/dockerDesktopLinuxEngine'
$env:DOCKER_CONTEXT=$null
$env:DOCKER_CONFIG=(Resolve-Path "$lab/anonymous").Path
$env:PATH=(Split-Path $docker)+';'+$env:PATH
$env:DOCKER_BUILDKIT='1'
@{auths=@{};cliPluginsExtraDirs=@((Join-Path (Split-Path (Split-Path $docker)) 'cli-plugins'))}|ConvertTo-Json|Set-Content "$env:DOCKER_CONFIG/config.json" -Encoding ascii
$base=Get-Content "$lab/bases.json" -Raw | ConvertFrom-Json -AsHashtable
$plan=Get-Content "$lab/plan.json" -Raw|ConvertFrom-Json -AsHashtable
foreach($file in $plan.locks.Keys){
 if((Get-FileHash $file).Hash -ne $plan.locks[$file]){throw 'Changed lock'}
}
if((Get-PSDrive C).Free -lt 12GB -or (Get-PSDrive D).Free -lt 12GB){throw 'Disk budget exceeded'}
$inputs=(Resolve-Path '.local/build-inputs/k5b').Path
$flags=@()
if($Part -eq 'web'){
 $keys='NODE_BASE','NGINX_BASE'
 $file='deploy/frontend.Dockerfile'
 $context="npmcache=$inputs/npmcache"
} else {
 $keys=@('CPU_BASE')
 $file='deploy/backend.Dockerfile'
 if($K5C){$file='deploy/k5c.Dockerfile'; $inputs=(Resolve-Path '.local/build-inputs/k5c').Path}
 $context="dependencies=$inputs/wheelhouse"
 if(!(Test-Path "$inputs/wheelhouse/linux-cpu.lock")){throw 'Linux lock required'}
}
foreach($key in $keys){
 $spec=$base[$plan.images[$key]]
 if($spec.arch -ne 'amd64' -or $spec.os -ne 'linux' -or $spec.digest -notmatch '^[a-z]+@sha256:[0-9a-f]{64}$'){throw 'Unexpected base'}
 $id=& $docker image inspect --format '{{.Id}}' $spec.digest
 if($LASTEXITCODE -or $id -ne $spec.id){throw 'Missing pinned local image'}
 $flags+=@('--build-arg',"$key=$($spec.digest)")
}
$tag="km-k5b-$($Part):d2823dd67892"
if($K5C){$tag="km-k5c-$($Part):local"}
$start=Get-Date
& $docker build --network none --pull=false --progress plain --build-context $context @flags -f $file -t $tag . *> "$lab/$Part-build.log"
if($LASTEXITCODE){throw "Review private $Part build log"}
$time=((Get-Date)-$start).TotalSeconds
if($K5C -and $Part -eq 'web'){
 & $docker build --network none --pull=false --progress plain --build-context $context @flags -f $file --target inventory --output "type=local,dest=$lab/inventory" . *> "$lab/npm-inventory.log"
 if($LASTEXITCODE){throw 'Build inventory failed'}
}
$meta=(& $docker image inspect $tag|ConvertFrom-Json)[0]
[ordered]@{tag=$tag;id=$meta.Id;size=$meta.Size;user=$meta.Config.User;seconds=$time;layers=$meta.RootFS.Layers} | ConvertTo-Json > "$lab/$Part-image.json"
Write-Output "$Part built in $time s"

