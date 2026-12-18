# Local system and reproducible verification

React loads public workspaces by route and the private Home summary only for an authenticated farmer. A single FastAPI process owns request admission, cancellation and transient chat state. Farm cookies select a PostgreSQL owner inside each transaction. Farm, finance, environmental and evidence records live in separate owner-restricted tables. The finance service derives stock and cash from events. PostgreSQL also holds the archive, approved passages and FAISS bytes. Local manifests select forecasting and vision artifacts. Only web assets enter the static mount. Operator reports and backups stay in ACL-restricted local directories.

## Reproduce from the project root

Use the pre-existing Windows x64 CPython 3.13.18 environment, Node 22.19.0, installed frontend modules, Edge and PostgreSQL 16.16 binaries. Keep backup 42f73fb08e8747ef88ab169fa0a13613, its manifest, pinned weather JSON and approved local datasets accessible. Reserve loopback ports 55439, 18130, 8000 and 5173. Use the existing local credential store for read-only original verification. The bootstrap creates disposable credentials in memory. No external fetch is required.

```powershell
$env:PYTHONUTF8='1'
.local/stage13-final/Scripts/python.exe scripts/readiness_inventory.py
.local/stage13-final/Scripts/python.exe -m pip check
npm.cmd --prefix frontend ls --offline --depth=0
npm.cmd --prefix frontend run build
.local/stage13-final/Scripts/python.exe -u deploy/rehearse.py 42f73fb08e8747ef88ab169fa0a13613 --regressions --benchmark
```

The inventory records per-file hashes, dependency versions and runtime identities under .local/evaluations/phase-k1. Each native run builds a unique directory in .local/staging, validates the trusted backup, creates an isolated cluster and stops it in cleanup. Retain the run ID, release.json, recovery.json and readiness-load.json. Validate release hashes before reuse. The Windows candidate lock pins 77 wheel identities and hashes. The development lock pins soupsieve 2.10 while the candidate pins 4.0. Use the lock matching the environment. The inventory verifies installed versions and hash syntax. A cold install would require an approved local wheelhouse and npm cache. URL-based wheel pins can still contact external hosts even with --no-index.

See the [release matrix](SYSTEM_RELEASE_READINESS_MATRIX.md), [runbook](OPERATIONS_AND_MONITORING_RUNBOOK.md) and [deployment design](PRODUCTION_DEPLOYMENT_ARCHITECTURE.md).


## Final local release architecture · K.6

See the [ten implementation diagrams](figures/K6_ARCHITECTURE.md) for the data model, request boundaries, evidence processing, deployment and recovery. The K.6 gateway serves its own static assets. The read-only K.5C application volume supplies unchanged API code, notices and model files. PostgreSQL retains the FAISS bytes and private binary fields. The gateway blocks registration and operator artifacts. Use the [final operator guide](FINAL_OPERATOR_GUIDE.md) for current commands. Earlier run identifiers describe earlier evidence.
