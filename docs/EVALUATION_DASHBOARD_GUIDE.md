# Private evaluation dashboard

From the project root, use the verified Python environment, Node dependencies, running loopback PostgreSQL cluster and active model and knowledge artifacts. Run the following in PowerShell as the trusted operator.

```powershell
npm --prefix frontend run build:evaluation
.venv/Scripts/python.exe scripts/evaluate_system.py
```

Open `.local/evaluations/<printed-run-UUID>/dashboard.html` directly in a browser. The HTML works offline. The timestamp above each section is the capture time. The sources panel lists measurement dates, model identities, dataset descriptions and hashes. Forecast selectors choose the exact series and calendar horizon. The price chart uses recorded target dates and the adjacent table gives the underlying values. The table navigation exposes all rows.

The reviewed Stage 12 run is `428148ff-d138-4509-9d0b-88e06e3af591`. The example below verifies its snapshot, rebuilds the offline HTML with the existing viewer bundle, generates aggregate reports inside its private directory and tests the dashboard with Edge.

```powershell
$env:KM_EVALUATION_RUN = '428148ff-d138-4509-9d0b-88e06e3af591'
.venv/Scripts/python.exe scripts/evaluate_system.py --verify $env:KM_EVALUATION_RUN
.venv/Scripts/python.exe scripts/report_evaluation.py $env:KM_EVALUATION_RUN
npm --prefix frontend run test:evaluation
```

Pass `--no-viewer` for JSON-only evaluation. To promote the four reviewed aggregate Markdown reports to docs, run the report generator with `--docs`. Source changes require review, an updated pin and a newly captured run. The snapshot file and its digest support accidental-corruption checks. Back up reviewed source versions and saved runs together when historical reproduction is required.

Optional checks below preserve the authoritative previous evaluations. Forecast verification writes its existing ignored local verification result. Vision verification runs CPU inference on 436 supported and unsupported held-out images. Full assistant replay may retrieve a bounded Open-Meteo forecast. It forces hosted generation off. Give each repeat a fresh output filename.

```powershell
.venv/Scripts/python.exe scripts/verify_forecasting.py
.venv/Scripts/python.exe scripts/verify_vision.py ".local/evaluations/$env:KM_EVALUATION_RUN/vision-repeat.json"
.venv/Scripts/python.exe scripts/calibration_vision.py ".local/evaluations/$env:KM_EVALUATION_RUN/calibration-repeat-2.json"
.venv/Scripts/python.exe scripts/evaluate_agent.py --output ".local/evaluations/$env:KM_EVALUATION_RUN/assistant-repeat-2.json"
```

The runner requires no paid provider credentials. Published farmer pages and the anonymous API do not serve the report. Opening a source link is an explicit navigation to its publisher. Keep the generated file in operator-controlled storage. [Architecture](EVALUATION_ARCHITECTURE.md) · [Evaluation methodology](EVALUATION_METHODOLOGY.md) · [Release checklist](RELEASE_READINESS_CHECKLIST.md)
