# K.6 storage management · 18 December 2026

## L.0.3 recovery checkpoint · 18 December 2026, 17:20 IST

Free bytes immediately before handoff were 25,060,974,592 on C and 129,899,175,936 on D. The nine verified encrypted archives total 247,618,164 bytes. Two earlier test archives retained outside the verified set. No cache cleanup.

[Maintenance dashboard](../.local/evaluations/1c8bdef2-c028-4674-bb8a-b427351b391e/dashboard.html) · Earlier entries below are historical.

## L.0.3 · 18 December 2026 IST

Before relocation, C had 24,898,691,072 bytes free (23.19 GiB) and D had 130,202,857,472 (121.26 GiB). The C data disk measured 21,957,181,440 bytes logical length and the main disk 109,051,904 bytes. These lengths do not predict physical savings. The empty fixed NTFS destination met the 51.1 GiB planning reserve. Confirm the Desktop estimate again before applying. No move took place, so there is no after sample or measured recovery. Zero service interruption for this preflight. Docker reported 12.21 GB of build cache retained. Shared caches untouched.

### Earlier measurements

The initial Windows filesystem counters in the protected phase-k6/drives.json measured C at 224,402,608,128 used and 23,793,565,696 free bytes. D measured 131,127,013,376 used and 131,015,933,952 free. Both are laptop storage. Two partitions do not provide independent disaster recovery.

Docker Desktop's C data disk measured 21,688,745,984 bytes and its companion ext4 disk 109,051,904 bytes by file length. Dynamic VHDX lengths, Windows allocation and Docker logical accounting differ. Do not sum them. The largest disposable-looking categories are caches, but no cache or volume has been deleted. [Inventory](LOCAL_RESOURCE_INVENTORY.md) gives ownership and overlap.

Dot-source `./deploy/use-d-work.ps1` in each project shell. The process redirects TEMP, TMP, TMPDIR, pip, npm, Torch, Hugging Face and XDG caching to D under Krishi_Mitra_Work. K.6 also directs npm logs, joblib scratch, Matplotlib and uv there. The web context is in Builds. Project-private evidence, backups, wheels, databases and compiled outputs already live under D. No global environment settings changed. Docker still writes layers on C. The local runner and build check both drives with a conservative 10 GiB free floor for this bounded exercise. Re-estimate working space before larger runs. An interrupted test must preserve evidence and rollback resources.

Global relocation awaits an explicit decision. See the [supported move and rollback procedure](DOCKER_STORAGE_RELOCATION_RUNBOOK.md).

## After integration

C measured 225,050,628,096 used and 23,145,545,728 free bytes (21.56 GiB). D measured 131,644,674,048 used and 130,498,273,280 free (121.54 GiB). These are point samples before final packaging. C temporarily fell to about 16 GiB during overlapping runs. Docker data VHDX length was 21,923,627,008 bytes (20.42 GiB). Docker remained on C. Global relocation and all pruning remain unperformed.

## L.0 opening and closing samples · 18 December 2026

|Drive|Opening used / free GiB|Closing used / free GiB|Projected warning / block below GiB|
|---|---:|---:|---:|
|C|209.58 / 21.57|209.62 / 21.53|15 / 10|
|D|122.60 / 121.54|122.88 / 121.26|25 / 15|

Equivalent opening free bytes were 23,164,182,528 and 130,502,225,920. Closing free bytes were 23,118,008,320 and 130,204,880,896. These dashboard samples bracket the workspace and regression work. C fell to 16.01 GiB during testing and recovered after shutdown. Do not attribute transient changes to a specific application without further measurement.

The Docker data disk remained on C and increased from 20.42 to 20.45 GiB. No Docker cleanup, global relocation or shared cache deletion took place. **Zero bytes reclaimed through deletion or relocation.** Windows defaults for pip, npm and temp still point to C outside the project shell. Python and Node reported D in the initialized session. Verified one locked wheel and one npm tarball with offline, isolated installs. The current Linux wheelhouse and npm build inputs remain intact. No full cold reinstall or global cache independence was assumed.

Use the [resource inventory](LOCAL_RESOURCE_INVENTORY.md), [monitoring procedure](STORAGE_MONITORING_RUNBOOK.md) and [operator relocation decision](DOCKER_STORAGE_RELOCATION_RUNBOOK.md).
