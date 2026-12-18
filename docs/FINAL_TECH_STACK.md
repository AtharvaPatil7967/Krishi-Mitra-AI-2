# Final technology stack

| Layer | Locked versions and purpose |
|---|---|
| Browser | React and React DOM 19.3.1 render the six workspaces. TypeScript 7.0.2 checks contracts at build time. Vite 8.3.8 compiles the assets. Tailwind CSS 4.3.5 and project styles provide reusable styling. Playwright 1.65.1 drives real Edge regression flows. |
| API | CPython 3.13.18 is the patched Windows rehearsal runtime. The historical developer environment uses 3.11.0. FastAPI 0.163.1 serves a single modular application. Pydantic 2.14.3 validates contracts. Uvicorn 0.54.0 runs one API worker. |
| Data | PostgreSQL stores acquisition provenance, observations, weather and knowledge. SQLAlchemy 2.1.8 and psycopg 3.3.9 manage connections and bound queries. Alembic 1.20.1 applied revisions 0001 and 0002. |
| Forecast | scikit-learn 1.9.1 provides Ridge and scaling. XGBoost 3.2.0 and CatBoost 1.2.10 were evaluated alongside three baselines. The registry loads the selected method for each supported combination. |
| Vision | torch 2.15.0+cpu and torchvision 0.29.2+cpu support MobileNetV3-small and a learned linear head. A color-statistics classifier was an experimental baseline. |
| Retrieval | Text extraction and sentence-aware chunking feed the pinned potion-base-8M model. Tokenizers 0.23.3 and local CPU embeddings feed FAISS CPU 1.16.0. PostgreSQL stores index bytes, passage order and citation metadata. |
| Assistant | Project Python code manages context and eight validated internal adapters. The optional OpenAI Responses adapter is disabled in rehearsals. Hosted performance remains unverified. |
| External evidence | Open-Meteo supplies model forecasts. A pinned Parquet mirror supplied the historical mandi archive. Reviewed journal abstracts and government reference pages supply source links. |
| Operations | Windows native rehearsal, 77 hash-pinned wheels, compiled same-origin assets, separate runtime database login, private evaluation snapshots and disposable recovery. |

Version authority comes from the [frontend manifest](../frontend/package.json), [development lock](../backend/requirements.lock), [Windows wheel lock](../deploy/windows-cp313.lock) and [deployment artifact manifest](DEPLOYMENT_ARTIFACT_MANIFEST.md).
