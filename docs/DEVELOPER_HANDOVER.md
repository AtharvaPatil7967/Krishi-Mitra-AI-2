# Developer handover

Start with an authorized source copy and the relevant operator records. Obtain PostgreSQL binaries, a verified database export, active forecast registry, weights and metadata, embedding/tokenizer files and reviewed knowledge content through an approved private channel. Use the private package manifest to check identities. Git ignores the data, serving models, databases, virtual environments, backups and offline evaluation outputs. The serving package cannot reproduce training without the original approved corpora and acquisition manifests.

## Environments

- **Original developer setup.** The existing Python 3.11.0 environment uses the development dependency lock and a local PostgreSQL configuration. Preserve it for earlier evidence. The existing development principal and Soup Sieve findings remain recorded.
- **Patched candidate.** Use CPython 3.13.18 x64 and the hashed Windows wheel lock. Keep Vite environment entries limited to public frontend settings.
- **Disposable tests and rehearsal.** The --regressions flag creates an isolated restored cluster and a separate backend test database inside it. The application uses a restricted role. The launcher validates startup, tests real workflows and stops owned services.
- **Future staging.** Obtain a separately approved host, operator credentials, protected ingress, real TLS and independently verified recovery. Use distinct database administration, migration and serving roles.

```powershell
.local/stage13-interpreters/cpython-3.13.18-windows-x86_64-none/python.exe -m venv .local/stage13-final
.local/stage13-final/Scripts/python.exe -m pip install --no-index --only-binary=:all: --require-hashes -r deploy/windows-cp313.lock
npm --prefix frontend ci
npm --prefix frontend run typecheck
.local/stage13-final/Scripts/python.exe deploy/rehearse.py be3055dd11f741e68138f78aa4a6f308 --regressions
```

The operator prepares a private development database and stores its connection setting server-side. Run Alembic from the backend directory with the migration role before importing into an empty authorized database. Rehearsal restores the already migrated revision 0002 instead. Restore the reviewed publication and artifact set together.

```powershell
Push-Location backend
..\.local\stage13-final\Scripts\python.exe -m alembic upgrade head
Pop-Location
.local/stage13-final/Scripts/python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-proxy-headers --no-access-log
```

From another terminal run `npm --prefix frontend run dev`. Stop each foreground developer process with Ctrl+C. For the rehearsal use --hold and press Enter at its prompt. The standalone backend suite uses [the disposable test runner](../scripts/test_postgres.py). Development and compiled browser suites are documented in the deployment runbook.

## Operator verification and troubleshooting

```powershell
npm --prefix frontend run build:evaluation
.local/stage13-final/Scripts/python.exe scripts/evaluate_system.py
.local/stage13-final/Scripts/python.exe scripts/verify_forecasting.py
.local/stage13-final/Scripts/python.exe scripts/check_release_files.py
```

Keep the generated report in its protected directory. For checksum mismatch, compare against the approved manifest and recover the matching artifact set. For failed readiness, check occupied ports, PostgreSQL migration revision, runtime grants, metadata and index mapping. For native inference 503, read the structured response category and retry after the busy worker completes. For missing market evidence, check the exact series and observation period. Preserve acquisition hashes, license records and notices when updating any dataset. [Deployment runbook](DEPLOYMENT_RUNBOOK.md) · [Recovery](DEPLOYMENT_BACKUP_RECOVERY.md) · [Evaluation guide](EVALUATION_DASHBOARD_GUIDE.md) · [Source rights](FINAL_SOURCE_AND_LICENSE_INVENTORY.md)
