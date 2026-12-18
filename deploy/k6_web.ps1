# Local offline build from an approved parent. Preserve all earlier tags.
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
Set-Location (Join-Path $PSScriptRoot '..')
. ./deploy/use-d-work.ps1
$docker=Join-Path $env:LOCALAPPDATA 'Programs/DockerDesktop/resources/bin/docker.exe'
$env:DOCKER_HOST='npipe:////./pipe/dockerDesktopLinuxEngine'
$env:DOCKER_CONTEXT=$null
$env:DOCKER_CONFIG=(Resolve-Path '.local/evaluations/phase-k5c/anonymous').Path
$env:PATH=(Split-Path $docker)+';'+$env:PATH
$k='.local/evaluations/phase-k6'
& .local/stage13-final/Scripts/python.exe deploy/l0_storage.py --preflight --c-required 1 --d-required 1
if ($LASTEXITCODE -ne 0) { throw 'Web build storage preflight failed' }
$parent='sha256:ca0ab5c232ced587f992d843538291cb259032423fab9a1040cc360955677bf3'
if ((& $docker image inspect --format '{{.Id}}' km-k5c-web:patched) -ne $parent){throw 'Unknown parent'}
$ctx=Join-Path $workD 'Builds\k6-web-rc1'
$tag='km-k6-web:rc1'
if ((Test-Path $ctx) -or (& $docker image ls -q $tag)){throw 'Preserve existing candidate'}
New-Item -ItemType Directory -Path $ctx | Out-Null
$env:VITE_API_BASE_URL='/'
Push-Location frontend
try {node node_modules/vite/bin/vite.js build --outDir "$ctx\dist" *> "../$k/vite.log"}
finally {Pop-Location}
$files=Get-ChildItem "$ctx\dist" -File -Force -Recurse
if (!$files -or ($files|Where-Object {$_.LinkType -or $_.Extension -notin '.js','.css','.html','.svg','.ico'})){throw 'Unexpected web asset'}
Copy-Item -LiteralPath deploy/k6.Dockerfile -Destination "$ctx\Dockerfile"
& $docker build --network none --pull=false --progress plain -t $tag $ctx *> "$k/gateway-build.log"
$m=(& $docker image inspect $tag | ConvertFrom-Json)[0]
if ($m.Config.User -ne '101:101'){throw 'Unexpected user'}
@{id=$m.Id;tag=$tag;parent=$parent;size=$m.Size;user=$m.Config.User} | ConvertTo-Json > "$k/candidate-web.json"

