# K.5C workstation reproduction

Use Windows PowerShell 7 from the project root. The current artifacts and disposable targets are pinned to this machine. No remote action is part of the workflow. Run with Python assertions enabled. Stop on the first failure. Use new evidence and target directories for a fresh run. The saved release is retained for audit.

## Existing candidate

```powershell
Set-Location 'D:\Refine_Krishi_mitra_ai\Project'
. ./deploy/use-d-work.ps1
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
$py='.local/stage13-final/Scripts/python.exe'
$c='.local/evaluations/phase-k5c'
$Dlab="$c/patched"
$env:KM_K5C_PATCHED='1'
$env:npm_config_offline='true'
$docker=Join-Path $env:LOCALAPPDATA 'Programs/DockerDesktop/resources/bin/docker.exe'
$env:DOCKER_HOST='npipe:////./pipe/dockerDesktopLinuxEngine'
$env:DOCKER_CONTEXT=$null
& $docker ps --filter 'label=com.docker.compose.project=km5cpe727a112921e' --format '{{.Names}} {{.Status}}'
& ./deploy/k5c_checks.ps1 -Task verify
& ./deploy/k5c_checks.ps1 -Task health
```

To temporarily view the restricted site while its one-day certificate is valid, use the following. Enter closes the 127.0.0.1-only tunnel. Do not change trust or enable external interfaces.

```powershell
& $py deploy/k5c_runtime.py local
```

## Controlled rebuild

Use the preserved K.5B acquisition caches, anonymous CLI configuration, approved backup and prior operator snapshots. These are prerequisites. Never use the original database for any migration. The native and operators commands require a fresh lab without prior logs. The D setup applies only to the invoking shell. Preserve the tested copies of the downloaded files and checksums. Network acquisition is separate from offline builds. Refreshing the following public inputs creates new evidence and may require new digests and retesting.

```powershell
$env:KM_K5C_PATCHED=$null
$env:DOCKER_CONFIG=(Resolve-Path '.local/evaluations/phase-k5b/anonymous').Path
$env:PATH=(Split-Path $docker)+';'+$env:PATH
& $docker pull python@sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3
& $py deploy/k5c_fetch.py wheel kev debian
& $py deploy/k5c_prepare.py
& ./deploy/k5b_build.ps1 -Part api -K5C
& ./deploy/k5b_build.ps1 -Part web -K5C
& ./deploy/k5c_checks.ps1 -Task native
& ./deploy/k5c_checks.ps1 -Task operators
& $py deploy/k5c_runtime.py seed
```

The first-stage component inventories and original profiling samples are retained in the protected lab. Regenerate the four inventories before querying advisories when the parent images change. The initial Debian data and OSV results are required for the transition comparison. The fixed counts in verification scripts intentionally detect drift.

```powershell
$tags=@{slim='km-k5c-api:local';trixie='km-k5c-web:local';postgres='postgres@sha256:8689d381567b857f523c0ec651a5b9143b352dc8b6c96c6823c566ba54a7458a';node='node@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070'}
foreach($name in $tags.Keys){
  & $docker run --rm --pull never --network none --read-only --cap-drop ALL --entrypoint dpkg-query $tags[$name] -W '-f=${source:Package}\t${source:Version}\t${binary:Package}\t${Version}\n' > "$c/binaries-$name.tsv"
  & $docker run --rm --pull never --network none --read-only --cap-drop ALL --entrypoint dpkg-query $tags[$name] -W '-f=${source:Package}\t${source:Version}\n' > "$c/system-$name.tsv"
}
& $docker run --rm --pull never --network none --read-only --cap-drop ALL --entrypoint python km-k5c-api:local -m pip list --disable-pip-version-check --format json > "$c/linux-installed.json"
& $py -m pip list --disable-pip-version-check --format json > "$c/native-installed.json"
& $py deploy/k5c_audit.py
& $py deploy/k5c_debian.py fetch
& $py deploy/k5c_debian.py slim postgres trixie
& $py deploy/k5c_release.py
& $py deploy/k5c_audit.py --patched
```

The severity and bulletin enrichment commands consume the saved initial row lists and public IDs only. Run against that original inventory, then recalculate both ledgers with exact current dpkg comparisons. The local lock contention evidence and prior advisory ranges are retained alongside the original scan.

```powershell
& $py deploy/k5c_bulletins.py
& $py deploy/k5c_severity.py
& $py deploy/k5c_triage.py
& $py deploy/k5c_triage.py --patched
& $py deploy/k5c_resolution.py
```

## Synthetic integration and rollback gate

The following sequence is for an independent disposable run. The new-project guard rejects an active project. Each new volume gets an independently verified cluster identity. The K.5B recovery and compatible-version rollback are retained. The K.5C runs verify rollback safety by retaining the previous packages and images, exercising failed starts and recovering the same revision into a clean instance. No schema downgrade is part of admission.

```powershell
$env:KM_K5C_PATCHED='1'
& $py deploy/k5c_runtime.py fresh
& $py deploy/k5c_runtime.py start
& $py deploy/k5c_mtls.py
& $py deploy/k5c_runtime.py workflow
& $py deploy/k5c_storage.py --session
& $py deploy/k5c_runtime.py drill
& $py deploy/k5c_runtime.py recover
& $py deploy/k5c_storage.py --restored
& $py deploy/k5c_runtime.py recovery-start --restored
& $py deploy/k5c_runtime.py down --restored
& $py deploy/k5c_ingress.py
& $py deploy/k5c_runtime.py failure
& $py deploy/k5c_runtime.py restrict
& $py deploy/k5c_bench.py
& $py deploy/k5c_compare.py
& $py deploy/k5c_runtime.py mobile
node frontend/tests/measure-frontend.mjs frontend/dist --gzip > "$Dlab/native-mobile.json"
& ./deploy/k5c_checks.ps1 -Task dashboard
& ./deploy/k5c_checks.ps1 -Task verify
```

During workflow, use the same variables in a second terminal for exactly 15 observations.

```powershell
$id=(Get-Content "$Dlab/active.txt").Trim()
if($id -notmatch '^km5cp[a-f0-9]{12}$'){throw 'Unexpected project'}
1..15 | ForEach-Object {
    & $docker stats --no-stream --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}} {{.PIDs}}' "$id-api-1" "$id-database-1" "$id-gateway-1"
} > "$Dlab/stats.txt"
```

The first rehearsal ran the same safety exercises against the intermediate image set. On the final repetition the recovery cluster and failure test used distinct namespaces and partly overlapped after backup. Only one tunnel can own the local ports at a time. Run them serially for reproduction. Never execute a step against an unrelated project. No automatic promotion path exists.

