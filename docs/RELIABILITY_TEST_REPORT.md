# Stage 11 reliability report

Executed on 19 November 2026. Failure checks used controlled inputs, isolated database operations, simulated component outages and browser interception. Real-service journeys separately used the historical database and saved models. Provider outage tests did not require interrupting a provider or the development database.

| Module | Failure cases and observed behavior | Test evidence |
|---|---|---|
| Historical market | Isolated ingestion preserved provenance and identity; an empty date range returned an empty list, an unknown market returned 404 and a simulated database connection failure returned a redacted 503. The dashboard visibly reported a fixture outage, then retried against the actual archive. Dates and historical status remained visible. | test_data_pipeline.py, test_historical.py, dashboard.spec.ts |
| Forecast | Missing registry and changed artifact failed closed. Unsupported series, dates and horizons were rejected. Live prediction remained unavailable. Historical dates, units, provenance and unavailable intervals were checked. | test_forecasting.py, test_selling.py, dashboard.spec.ts |
| Disease | Empty or corrupt content, MIME mismatch, oversize files, unsafe image size, missing checkpoint, busy inference and timeout produced controlled responses. Actual CPU inference ran on a held-out image. A blank fixture abstained and an explicitly unsupported crop returned no disease label. | test_vision.py, disease.spec.ts |
| Weather | Outage, stale/expired cache, missing variables, invalid coordinates, incomplete temperature evidence and unsupported crop/horizon returned an error, insufficient evidence or an unavailable indicator. Browser tests exercised expiry and retry. | test_weather_risk.py, test_data_pipeline.py, weather.spec.ts |
| Selling | Missing costs and invalid values returned 422. Tests verified kilogram conversion, decimal rounding, zero and total-loss cases, unsupported replay, unavailable forecast and absent or changed origin rows. Manual comparisons still worked during the replay outage. | test_selling.py, selling.spec.ts |
| Knowledge and schemes | Missing index, bad digest, reordered IDs and a mismatched embedding model failed integrity checks. Tested empty evidence, unsupported geography, withdrawal and failed publication rollback. Citations matched stored passage text. Scheme opening status could remain unverified. | test_knowledge.py, knowledge.spec.ts |
| Assistant | Tested expired and busy sessions, reset and cross-session credentials, disabled provider, unknown tools, malformed arguments, bounded dispatch, timeout, unavailable data and unsafe instructions. Mocked multi-tool, claim and citation failures remained bounded. | test_agent.py, assistant.spec.ts |
| API boundary | Checked invalid settings and worker count, disabled docs, host checks, bounded intake and admission, permitted preflight and redaction. Structured application errors retained a correlation ID. | test_hardening.py, test_health.py, test_contracts.py |

## Local timing

Windows laptop, Intel Core i5-12500H, 16 GB RAM, one application process. The benchmark used FastAPI TestClient, project model files and read-only operations against the local development database. The local assistant used a temporary session and its market tool. Each row includes one first-use observation and twelve subsequent sequential observations. The warm p95 uses nearest rank and is the maximum of twelve observations. First-use timings share a process. Network transit and web hosting overhead are outside this measurement.

| Operation | First use (ms) | Warm median (ms) | Warm p95 (ms) | Errors |
|---|---:|---:|---:|---:|
| Health | 31.97 | 1.53 | 1.90 | 0 |
| Historical price query | 170.35 | 4.03 | 4.53 | 0 |
| Historical forecast replay | 17.04 | 15.75 | 48.65 | 0 |
| FAISS retrieval | 60.33 | 4.00 | 4.37 | 0 |
| Local assistant market turn | 91.34 | 71.30 | 74.75 | 0 |

Twelve additional price requests across four concurrent readers completed with zero errors and a maximum of 49.14 ms. All 77 requests completed without timeout. Neither paid services nor a weather provider took benchmark traffic. Peak memory, sustained throughput, multiple workers, hosted inference and internet latency were not measured. These timings do not establish a production capacity limit.

To repeat with the same data and artifacts, run `.venv/Scripts/python.exe scripts/measure_local.py` from the project root. [Integration report](INTEGRATION_TEST_REPORT.md) · [Readiness gates](RELEASE_READINESS_CHECKLIST.md)
