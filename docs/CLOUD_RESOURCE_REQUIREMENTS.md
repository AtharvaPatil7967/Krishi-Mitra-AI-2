# Cloud resource measurements · DEP.1

Opening logical bytes on 27 December 2026. Nested directories overlap. Private scratch clusters created later are excluded.

|Scope|Bytes|
|---|---:|
|Project including ignored files|22,575,561,283|
|Git metadata|2,324,538|
|Local work area|20,227,095,422|
|Frontend node_modules|117,213,086|
|HTTPS production bundle, 43 files|591,959|
|Backend tree|3,938,173|
|Tested Python environment|1,866,987,885|
|Separate existing .venv|1,898,639,754|
|74 compressed Linux CPU wheels|532,559,606|
|Local data tree|275,120,756|
|Models|42,047,787|
|Original PostgreSQL data directory, offline|144,274,497|
|Restored 0008 database via pg_database_size|39,042,071|
|Embedded FAISS bytes|20,525|

Reserve space for indexes, WAL, backups, migrations and growth separately. The Python environments include interpreter and development files. Neither environments nor wheel caches belong in the source push.

## Memory

Windows CPython 3.13.18, one FastAPI TestClient process, two OpenMP threads. GetProcessMemoryInfo measured resident working set and cumulative process peak in MiB. Startup includes model prewarm, health and OpenAPI. A deterministic synthetic 800 by 800 PNG exercised screening. Results are local sizing evidence, not a Linux cgroup limit.

|Checkpoint|Resident|Peak to date|
|---|---:|---:|
|Startup|398.32|398.32|
|Warm screening|405.15|432.32|
|Four screening attempts|409.51|437.04|
|Embeddings and 11 historical replays warmed|444.01|473.27|
|Concurrent embedding, historical inference and screening|440.27|475.85|

Three simultaneous screening requests returned worker_busy while one ran. This single-slot limit remains in force. The mixed run used the actual selected models. It excludes sustained HTTP uploads, production connection pools, worst-case images and simultaneous password hashing.

|Candidate|Decision|
|---|---|
|512 MB|Reject for the complete backend. Too little margin over the observed peak.|
|2 GB|Recommended first restricted pilot with one worker. Measure cold starts, maximum upload, login bursts, latency and Linux resident and cgroup peaks before accepting traffic.|
|4 GB|Consider only if representative measurements show pressure at 2 GB. More RAM alone does not remove the screening lock.|

No plan purchased. Provider capacity, storage and pricing need confirmation before any paid action.
