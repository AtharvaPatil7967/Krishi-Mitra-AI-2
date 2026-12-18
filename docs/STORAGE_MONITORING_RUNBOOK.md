# Storage checks and runtime verification · L.0

In PowerShell 7 at the Project root, dot-source the D environment. A normal report takes longer than a preflight because it enumerates logical file sizes and queries the local Docker engine.

```powershell
. ./deploy/use-d-work.ps1
$py='.local/stage13-final/Scripts/python.exe'
& $py deploy/l0_storage.py
& $py deploy/l0_storage.py --preflight --c-required 7 --d-required 7
if ($LASTEXITCODE -ne 0) { throw 'Capacity or verification issue' }
```

|Drive|Warn below projected|Block below projected|
|---|---:|---:|
|C|15 GiB|10 GiB|
|D|25 GiB|15 GiB|

The estimate subtracts planned peak additional allocation from current free space. Equality with the reserve allows a warning. Override using --c-warn, --c-floor, --d-warn and --d-floor in GiB. Use positive reserves and finite nonnegative requirements. A blocked check returns 2. Stop on any nonzero exit. Warnings require reviewing concurrent operations. Include compressed and expanded inputs, staging, extraction, database copies, expected page-file pressure and Docker growth. Capacity is a point-in-time check, not an allocation lock.

The existing offline base builder budgets 7 GiB per drive, the incremental gateway budgets 1 GiB each and the wheel fetcher checks summed metadata plus scratch before downloads and rechecks each transfer. These guards do not authorize builds or acquisition. For larger work run a separate conservative preflight as above. The reporting tool never prunes, deletes, migrates or downloads.

The JSON contains current drive bytes, workspace path, local Docker data disk drive and filename, logical Docker summaries, packages, scratch, models, datasets and backup categories. A null size means absent or inaccessible. Skipped entries include reparse points or inaccessible paths. Docker metrics can be unavailable when the engine, endpoint or executable is unavailable. Confirm actual locations and drive ownership before acting. Private reports belong in the D reports directory. The operator screen is a historical snapshot.

## Reproduction

Use a new private evaluation directory for new runs. Retain all phase-l0 and K.6 evidence. The original workstation commands are listed below. Identity-sensitive commands use the pinned local rehearsal and require the original DPAPI account and Docker Desktop. The restart mode interrupts only the K.6 API and gateway. The restore mode uses an isolated, network-disabled tmpfs cluster. No database volume is deleted.

```powershell
& $py -m pytest -q scripts/test_l0_storage.py
& $py -m pytest -q scripts/test_k3_study.py scripts/test_k4_operations.py scripts/test_k5_infrastructure.py scripts/test_k6_package.py
& $py scripts/k4_verify.py --k5 --l0
& $py deploy/l0_integrity.py before
& $py deploy/l0_integrity.py restore
& $py deploy/l0_integrity.py restart
& $py deploy/l0_integrity.py after
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run build:evaluation -- --l0
& $py -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --regressions --study-demo --rollback-check
```

The named evidence files are write-protected by convention and the integrity runner refuses repeat targets. For a repeat, use a fresh lab and retain all prerequisite K.6 inputs. The private operators.ps1 lists 22 inherited reports. scripts/l0_snapshot.py requires the measured inventories, test logs and verified K.6 parent. Run the protected viewer tests with KM_EVALUATION_RUN set to the new UUID, then deploy/l0_verify.py. No watcher, scheduled job or public metric endpoint was installed.
