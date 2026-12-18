# Krishi Mitra AI 2.0

Krishi Mitra AI is an agricultural decision-support application for Indian farmers. Its React dashboard brings together farm records, historical mandi prices, crop planning and cited agricultural research. The interface supports English, Hindi and Marathi.

The current product candidate is **km-ai-2.0-k6-rc1**, verified for trusted local use and operator-led demonstrations with synthetic inputs. Phase L.0 adds storage inventory, recovery verification and preparation for future AI work. Supervised farmer pilots, remote staging and public deployment remain pending. [K.6 release evidence](docs/ENHANCEMENT_K_PART6_EXECUTION_REPORT.md) · [L.0 status](docs/ENHANCEMENT_L_PART0_EXECUTION_REPORT.md)

## Features

| Area | Current capability |
|---|---|
| My Farm | Owner-scoped plots, crop cycles, costs, harvest, inventory, sales, payments and account settings |
| Market and selling | Explore 35,479 archived Pune-district mandi observations, replay supported historical forecasts and compare what-if selling and transport scenarios |
| Crop planning and water | Compare cultivation costs and profitability assumptions, replay dated weather and estimate irrigation needs |
| Crop health and evidence | Research-only leaf screening with abstention, private observation timelines and reviewed crop damage evidence exports |
| Agricultural assistant | Deterministic, read-only farm review and retrieval of attributed agricultural guidance and scheme references |
| Reliability | Offline operator views for model evaluation, operational checks, security and recovery |

Current official prices, live weather, future price forecasts and hosted AI are disabled. Crop screening has limited field evidence. Planning scenarios depend on the inputs and assumptions shown.

## Run locally

The frontend uses React, TypeScript and Vite. The backend uses FastAPI, PostgreSQL and Alembic, with FAISS and versioned forecasting and vision artifacts. The verified Windows candidate uses PowerShell 7, Python 3.13, Node 22, PostgreSQL 16 and Microsoft Edge for browser tests.

For a frontend build, install the locked dependencies from the repository root and run Vite on loopback.

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run dev -- --host 127.0.0.1
```

Open [the local frontend](http://127.0.0.1:5173/). Data-backed workflows require the backend, the approved database and verified artifacts. Use the [operator guide](docs/FINAL_OPERATOR_GUIDE.md) to prepare and run a disposable full-stack demo. The [synthetic demonstration guide](docs/FINAL_DEMONSTRATION_GUIDE.md) walks through one practice season.

This source repository includes application code, migrations, tests, dependency locks, configuration examples, operational tooling and documentation. Runtime credentials, private records, database backups, datasets and trained model binaries are kept outside Git. Obtain approved data and artifacts separately using the [dataset policy](docs/DATASET_STORAGE_AND_PROVENANCE_POLICY.md) and [model policy](docs/MODEL_STORAGE_AND_VERSIONING_POLICY.md). Use environment examples as templates.

## Verification and documentation

K.6 recorded **535 distinct passing checks**. L.0 recorded **546 distinct passing checks** across the application and storage suites. These are recorded local results. The operator guide documents prerequisites for reproducing database, browser, model and recovery checks.

- [System architecture](docs/COMPLETE_SYSTEM_ARCHITECTURE.md) and [OpenAPI contract](docs/openapi.json)
- [Farmer guide](docs/USER_GUIDE.md) and [project report](docs/KRISHI_MITRA_AI_2_FINAL_PROJECT_REPORT.md)
- [Release readiness](docs/SYSTEM_RELEASE_READINESS_MATRIX.md) and [Phase L roadmap](docs/PHASE_L_MASTER_ROADMAP.md)
