# Offline structure only. Never run up with these deliberately invalid placeholders.
$ErrorActionPreference='Stop'
$docker=Join-Path $env:LOCALAPPDATA 'Programs/DockerDesktop/resources/bin/docker.exe'
if (!(Test-Path $docker)) { $docker=(Get-Command docker.exe).Source }
$env:DOCKER_HOST='npipe:////./pipe/dockerDesktopLinuxEngine'
$env:DOCKER_CONTEXT=$null
$lab=Join-Path $PSScriptRoot '../.local/evaluations/phase-k5'
$env:RELEASE_ID='structure-only'
$env:KM_CLUSTER_ID='invalid'
$env:KM_RELEASE_SHA256='invalid'
$env:KM_DISPOSABLE_VOLUME='km-invalid-do-not-start'
$env:LINUX_WHEELS='./missing/wheels'
$env:NPM_CACHE_DIR='./missing/cache'
$env:PACKAGE_DIR='./missing/package'
$env:RUNTIME_FILE='./missing/dsn'
$env:CERT_FILE='./missing/cert'
$env:KEY_FILE='./missing/key'
$env:POSTGRES_IMAGE='local/blocked-postgres:invalid'
$env:NGINX_BASE='local/blocked-nginx:invalid'
$env:CPU_BASE='local/blocked-cpu:invalid'
$env:NODE_BASE='local/blocked-node:invalid'
& $docker compose --env-file deploy/compose.empty.env -f deploy/compose.local.yaml config --format json > "$lab/compose.json"
if($LASTEXITCODE){throw 'Compose config failed'}
$versions=& $docker version --format '{{.Client.Version}} {{.Server.Version}}'
if($LASTEXITCODE){throw 'Local engine unavailable'}
$compose=& $docker compose version --short
$images=@(& $docker image ls --format '{{.ID}}')
$info=& $docker info --format '{{.OSType}} {{.Architecture}} {{.NCPU}} {{.MemTotal}}'
if($LASTEXITCODE){throw 'Engine inventory unavailable'}
[ordered]@{versions=$versions;compose=$compose;image_count=$images.Count;engine=$info;config_verified=$true} | ConvertTo-Json > "$lab/docker.json"
Get-Content "$lab/docker.json"

