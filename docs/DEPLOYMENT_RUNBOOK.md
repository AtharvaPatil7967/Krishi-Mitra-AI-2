# Operator runbook for the private Windows rehearsal

Run PowerShell from the project root. The operator needs the trusted same-host backup, project PostgreSQL executables in .local/pgsql/bin, restored local research artifacts for test inputs, installed frontend dependencies, Edge, Node and an isolated Windows x64 Python environment. Ports 18130 and 55439 must be free. Allow the single noncommercial weather smoke request and any bounded service retries.

Provision the candidate using the reviewed CPython 3.13.18 interpreter. The commands assume the project-local interpreter location used in the rehearsal. The wheel lock names exact HTTPS wheel objects and SHA-256 digests. A network connection is required for uncached wheels. The existing development interpreter and environment remain separate.

```powershell
.local/stage13-interpreters/cpython-3.13.18-windows-x86_64-none/python.exe -m venv .local/stage13-final
.local/stage13-final/Scripts/python.exe -m pip install --no-index --only-binary=:all: --require-hashes -r deploy/windows-cp313.lock --report .local/stage13-final/install.json
.local/stage13-final/Scripts/python.exe -m pip check
npm --prefix frontend run typecheck
.local/stage13-final/Scripts/python.exe deploy/rehearse.py be3055dd11f741e68138f78aa4a6f308
```

Add --regressions to the last command to run the complete backend, farmer browser and offline report suites using the temporary cluster. This is the preferred full rehearsal. The rehearsal verifies and copies the backup's serving assets, builds a same-origin frontend, initializes an isolated cluster, restores the dump and creates a restricted login. It then runs negative readiness checks and real HTTP and browser journeys. Startup fails closed if core inputs disagree. A live weather failure causes the rehearsal to fail. The default invocation shuts down the new services and retains a private run directory. To inspect interactively, add `--hold`. Open the printed loopback address and press Enter in the same terminal to stop. A fresh rehearsal always allocates a new directory.

The --regressions invocation starts an additional reserved backend test database inside the disposable cluster, runs both farmer browser configurations against the candidate package and opens the private evaluation report from disk. Its weather writes belong to that rehearsal. For the historical development regression runner run scripts/test_postgres.py only with the designated test database reserved and the correct developer configuration. Release testing uses the isolated mode below.

```powershell
.local/stage13-final/Scripts/python.exe deploy/rehearse.py be3055dd11f741e68138f78aa4a6f308 --regressions
.local/stage13-final/Scripts/python.exe scripts/verify_forecasting.py
.local/stage13-final/Scripts/python.exe scripts/verify_git_policy.py
.local/stage13-final/Scripts/python.exe scripts/check_release_files.py
```

For another trusted machine, provision compatible binaries and a verified backup through an authorized channel, verify rights and local storage ACLs, and rehearse before exposing any service. [Rollback procedure](DEPLOYMENT_ROLLBACK.md) · [Security requirements](DEPLOYMENT_SECURITY.md)
