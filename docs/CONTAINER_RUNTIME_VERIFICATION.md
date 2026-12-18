# K.5B local Docker verification

Windows PowerShell 7, Docker Desktop Linux, installed Windows candidate, Git OpenSSL and Edge. Run from D:\Refine_Krishi_mitra_ai\Project. The private runtime directory contains machine-bound state. Do not publish it. These instructions use the current local inputs. A new host requires fresh authorization and provisioning. Stop on a nonzero process exit and inspect restricted logs. Run without Python optimization.

## Inspect or view the existing primary

```powershell
$py = '.local/stage13-final/Scripts/python.exe'
$lab = '.local/evaluations/phase-k5b'
$env:PYTHONUTF8 = '1'
$env:npm_config_offline = 'true'
$docker = Join-Path $env:LOCALAPPDATA 'Programs/DockerDesktop/resources/bin/docker.exe'
$env:DOCKER_HOST = 'npipe:////./pipe/dockerDesktopLinuxEngine'
$env:DOCKER_CONTEXT = $null
& $docker ps --filter 'label=com.docker.compose.project=km5b4fcb9e87f317'
& $py deploy/k5b_verify.py
& $py deploy/k5b_runtime.py local
```

While local is active the operator can reach https://127.0.0.1:18443 on this machine. Press Enter to close. A regular browser will not trust this short-lived test certificate. Do not change global trust. For pinned automated verification run the following with the interactive tunnel closed.

```powershell
& $py deploy/k5b_runtime.py probe
```

The verified run left the primary containers healthy with the standard registration denial, the recovery project down and both labelled volumes intact. To retire just the current primary and remove its isolated network while retaining the database, run the following command only when the session is finished.

```powershell
& $py deploy/k5b_runtime.py down
```

## Reproduction from local caches

Preserve the existing evidence, private keys and run pointers before repeating. Use a dedicated evaluation copy with the same verified K4/K5 package and synthetic backup. Do not run two rehearsals against one evidence directory. The recorded project IDs are generated. The new command checks for an existing active project. No shared volume removal or system prune is part of these steps.

The [acquisition manifest](DOCKER_RESOURCE_ACQUISITION_MANIFEST.md) records resolved images. The installed Desktop CLI is outside the ordinary PATH. The temporary Docker configuration in the protected lab selects the installed CLI plugins and has no account credentials. Pulls and package requests have finished. To check local inputs without new network access use the following commands.

```powershell
$env:DOCKER_CONFIG = (Resolve-Path "$lab/anonymous").Path
Get-Content "$lab/bases.json" -Raw | ConvertFrom-Json -AsHashtable | ForEach-Object {
    foreach ($image in $_.Values) { & $docker image inspect --format '{{.Id}} {{.Os}} {{.Architecture}}' $image.digest }
}
& $py deploy/k5b_package.py
& ./deploy/k5b_build.ps1 -Part web
& ./deploy/k5b_build.ps1 -Part api
& $docker system df -v
```

The [build script](../deploy/k5b_build.ps1) checks lock hashes and actual local digests, then builds one image at a time with pulls disabled and network-disabled build steps. The immutable release record pins image IDs, the portable mount and web content. Keep the builder isolated. No private source, training data or Docker socket is mounted into public dependency jobs.

## Local CI components

The prior [manual workflow](../deploy/ci.ps1) contains the native checks. K.5B ran its component commands separately and used the bounded Docker runner for the additional work. The earlier RequireContainers placeholder still stops promotion. It does not represent the K.5B runtime result.

```powershell
& $py -m pip --disable-pip-version-check check
npm.cmd --prefix frontend ls --depth=0 --offline
& $py -m pytest -q scripts/test_k3_study.py scripts/test_k4_operations.py scripts/test_k5_infrastructure.py *> "$lab/unit.log"
npm.cmd --prefix frontend run build *> "$lab/build.log"
& $py -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --regressions --study-demo *> "$lab/native.log"
& $py scripts/k4_verify.py --k5 --k5b *> "$lab/integrity.log"
```

The last workstation check reads the protected original in a read-only transaction. The Docker migration program has no route or credentials for that database. Wait for native server shutdown before the mobile test. Use the existing ACL-protected operators.ps1 runner to recheck the 19 prior snapshots outside the mobile measurement.

## Fresh synthetic exercise

```powershell
& $py -u deploy/k5b_runtime.py fresh
& $py -u deploy/k5b_runtime.py start
& $py -u deploy/k5b_runtime.py workflow
& $py -u deploy/k5b_runtime.py mobile
& pwsh.exe -NoProfile -File "$lab/operators.ps1" *> "$lab/operators.log"
& $py -u deploy/k5b_runtime.py drill
& $py -u deploy/k5b_runtime.py failure
& $py -u deploy/k5b_runtime.py recover
& $py -u deploy/k5b_runtime.py recovery-start --restored
& $py -u deploy/k5b_rollback.py
& $py -u deploy/k5b_runtime.py down --restored
& $py -u deploy/k5b_runtime.py restrict
& $py -u deploy/k5b_private_probe.py
```

Fresh uses a unique label, initializes a separate empty volume, reads pg_controldata, verifies the server's independent identifier and restores only the authenticated 0004 fixture. [Migration runner](../deploy/k5b_database.py) uses a one-shot restricted container and separate administrator authority. The native Windows-to-Linux path correction is limited to the separators in data/knowledge/review.json. All referenced paths are validated against the preserved K5 manifest. Never migrate the original.

If the namespace owner is restarted, independently recreate both dependent services before accepting traffic. The drill implements this sequence and rechecks all 18 fingerprints. If an early rehearsal is interrupted, inspect health and volume identity first. Never reinitialize an existing target. Stop access if any credential, owner, checksum or gate fails.

Collect a matching 15 rounds of resource samples during workflow in a separate terminal with the same Docker environment. Do not run the sampler or regressions during mobile.

```powershell
$id = (Get-Content "$lab/active.txt").Trim()
if ($id -notmatch '^km5b[a-f0-9]{12}$') { throw 'Unexpected project' }
1..15 | ForEach-Object {
    & $docker stats --no-stream --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}} {{.PIDs}}' "$id-api-1" "$id-database-1" "$id-gateway-1"
} > "$lab/stats.txt"
```

## Generate the protected dashboard

```powershell
& $py scripts/k5b_snapshot.py
$env:KM_EVALUATION_RUN = (Get-Content "$lab/operator-run.txt").Trim()
$logfile = Join-Path (Get-Location) "$lab/operator-final.log"
Push-Location frontend
try {
    node node_modules/@playwright/test/cli.js test -c operator/playwright.config.ts --output ../.local/evaluations/phase-k5b/operator-final *> $logfile
} finally { Pop-Location }
& $py deploy/k5b_verify.py
```

The snapshot builder requires the baseline evidence and sample files. Timings, resource readings and random identities differ by run. Do not treat this workstation procedure as a portable hosted workflow.

