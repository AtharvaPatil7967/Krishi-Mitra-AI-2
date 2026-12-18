# Krishi Mitra AI — Final technical project report

24 November 2026 · Local research and demonstration

## 2. Abstract

Krishi Mitra AI integrates a dated mandi archive, historical forecast replay, leaf-image research screening, weather exposure rules, scenario arithmetic and cited agricultural retrieval. A local assistant coordinates eight typed tools. An isolated Windows rehearsal verified an end-to-end deployment with a restricted database identity. Evidence supports trusted local research and demonstration under the stated limitations.

## 3. Introduction

Indian users may need to combine market evidence, crop information and cost assumptions during a single decision. The project puts these inputs into one browser application and keeps observations, forecasts and hypothetical scenarios identifiable.

## 4. Problem statement

Provide inspectable agricultural decision support while preserving traceability and making unavailable evidence explicit. The system must avoid treating historical prices as fresh market observations and avoid converting screening output into field diagnosis.

## 5. Existing challenges

Reported market series contain gaps and retrospective revisions. Leaf photographs shift across settings. Weather model forecasts have scope limits, and research snippets may only partially address a question. Permissions and uptime also constrain data access.

## 6. Objectives

Integrate farmer workflows, preserve provenance, compare measured methods, reject unsupported requests and enable another developer to reproduce the trusted local deployment.

## 7. Scope and limitations

The product covers a historical Pune-area archive, research-only screening, Open-Meteo forecasts, tomato exposure thresholds, a scenario calculator and reviewed English retrieval. Controlled staging and public deployment are blocked.

## 8. Proposed system

Six workspaces serve the farmer-facing workflow. The separate offline operator dashboard reads timestamped evaluation evidence and readiness decisions.

## 9. System architecture

React calls a modular FastAPI application with PostgreSQL, checked CPU model assets and an optional weather-provider call. The native package uses one worker and a compiled same-origin frontend. [Architecture diagrams](FINAL_ARCHITECTURE.md)

## 10. Technology stack

React, TypeScript, Vite, Tailwind and Playwright support the browser. Python, FastAPI, Pydantic, SQLAlchemy and PostgreSQL provide the application and storage. Torch, FAISS and the evaluated regression libraries support inference. [Versions and roles](FINAL_TECH_STACK.md)

## 11. Dataset and source information

The archive has 35,479 observations across five crops, 29 market labels and 179 exact series. PlantVillage supplies internal image data and PlantDoc external evidence. Open-Meteo supplies forecasts. Ten licensed abstracts and two scheme references support retrieval. [Data and provenance](FINAL_DATA_AND_PROVENANCE.md)

## 12. Data preprocessing and validation

Ingestion checks required fields, dates, price ordering and canonical duplicates. Vision groups physical leaves and perceptual duplicates, then applies deterministic RGB transforms. Reviewed text retains version identity and chunk offsets. Weather validates forecast structure before exposure evaluation.

## 13. AI/ML methodology

Compare six forecasting methods using chronological splits and a validation-selected winner. Vision freezes MobileNetV3-small and trains a seven-label head. FAISS ranks local embeddings and a deterministic assistant routes tools. [Methods](FINAL_AI_METHODOLOGY.md)

## 14. Backend architecture

Typed routers validate input. Service modules implement replay, inference, exposure, arithmetic and retrieval. Repository functions own database access. Boundary controls limit resource usage and associate errors with request identifiers.

## 15. Database design

Alembic revisions 0001 and 0002 establish relational provenance and knowledge publication/index records. The restricted runtime role reads approved tables and persists weather acquisitions. [Database design and API guide](FINAL_DATABASE_AND_API_GUIDE.md)

## 16. Frontend implementation

Responsive workspaces provide filters and form validation, loading and retry states, evidence links, dates and quantities. The offline evaluation report has a distinct build and resides outside the serving directory.

## 17. Agricultural modules

The UI offers Mandi Prices with historical replay, Crop Disease Screening, Weather, Selling, Knowledge and Schemes, and the assistant. Overview links to each. [User guide](USER_GUIDE.md)

## 18. API and service integration

The checked OpenAPI document defines 22 paths. Serving validates exact replay choices, upload data and chat session capabilities. Retrieval and archive routes return evidence rather than manufacturing unavailable data. [OpenAPI](openapi.json)

## 19. Testing methodology

Backend regressions run with a disposable test database. Edge exercises development, compiled and offline operator views. The isolated rehearsal tests stored artifacts, weather persistence, startup rejection and restart behavior. [Final audit](FINAL_DOCUMENTATION_AUDIT.md)

## 20. Evaluation results

Eleven of 20 forecast combinations support historical replay. Leaf accuracy was 91.86% on 344 internal and 40.91% on 44 external images. Retrieval Recall@3 was 0.75 on eight answerable queries. All 27 curated local assistant routing cases passed. [Results and denominators](FINAL_RESULTS_AND_DISCUSSION.md)

## 21. Security and privacy

Validated request limits, scoped session capabilities, checked sources and restricted database grants bound the local service. The evaluation report and private artifacts stay outside the web root. [Security summary](FINAL_SECURITY_AND_RELEASE_SUMMARY.md)

## 22. Deployment preparation

CPython 3.13.18, hash-locked wheels and the same-origin serving package passed private rehearsal. Restore was verified on the same laptop. [Rehearsal evidence](STAGING_VERIFICATION.md)

## 23. Results and discussion

Software behavior is reproducible under the tested configuration. The external vision gap is material. Forecast replay and operator metrics enable transparent inspection but provide no field performance guarantee.

## 24. Limitations

Current mandi prices, prospective forecasts, calibrated intervals, reliable field screening, expanded regional weather rules and independent multilingual or hosted assistant evidence remain outstanding. Scheme eligibility depends on authorities.

## 25. Future enhancement scope

Prioritize staging and independent recovery, then field data and model validation, legally usable evidence and hosted evaluation, and real-device usability. [Prioritized roadmap](POST_COMPLETION_ENHANCEMENT_ROADMAP.md)

## 26. Conclusion

The project provides a verified local agricultural evidence and scenario workflow. Its readiness remains conditional on trusted operators, bounded claims and reviewed local artifacts.

## 27. References and source attribution

Market evidence cites AGMARKNET-derived Parquet provenance, weather cites Open-Meteo, leaf evidence cites PlantVillage and PlantDoc, and research evidence links to reviewed articles. [Source and license inventory](FINAL_SOURCE_AND_LICENSE_INVENTORY.md) · [Evidence inventory](EVALUATION_EVIDENCE_INVENTORY.md)
