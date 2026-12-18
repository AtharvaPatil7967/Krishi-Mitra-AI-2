# Final AI and analytical methods

## Historical mandi replay

Build an exact series by commodity, market, variety and grade. Generate 18 features using observations through the origin and known target calendar information. Reject missing exact target dates. Split by ordered dates at 70/15/15 and purge labels crossing cutoffs. Compare last price, seven-observation mean, annual seasonal naive, Ridge with train-fitted scaling, XGBoost and CatBoost. Selection uses validation MAE under comparable coverage. Frozen models are evaluated on rolling held-out origins, with test outcomes excluded from fitting and selection. MAE, RMSE and sMAPE are reported per combination. The registry checks saved predictions and artifact digests when serving. Eleven combinations passed an exploratory replay gate applied after inspecting the test results. Historical publication-vintage uncertainty, prospective error and interval calibration remain unresolved. [Forecast methodology](FORECASTING_METHODOLOGY.md)

## Disease screening

Pinned PlantVillage images provide training/validation and an internal test. PlantDoc provides external matched evaluation. Frozen ImageNet MobileNetV3-small produces 576-dimensional features. The seven-label linear head uses train-only normalization, cross-entropy and AdamW. Validation selected the architecture and checkpoint under the documented macro-F1 and loss criteria. The service combines a validation-selected softmax cutoff, a training-derived variation floor and a user-selected crop consistency check. Confidence is uncalibrated. Report forced-classification accuracy separately from acceptance rate and accuracy conditional on acceptance. [Vision methods](DISEASE_MODEL_METHODOLOGY.md) · [Vision evaluation](DISEASE_MODEL_EVALUATION.md)

## Temperature exposure

Match complete forecast hours to the requested location and period, check freshness and compare strictly above 32 °C for tomato flowering/fruiting or strictly below 10 °C for the cold rule. The service reports counted threshold hours with citations and returns insufficient evidence when applicable. These rules describe modeled exposure. Crop loss and diagnosis remain unevaluated. [Reviewed sources](CROP_WEATHER_RULE_SOURCES.md)

## Retrieval and citations

Review rights, normalize permitted text, chunk by sentence with offsets, embed with the local model and publish FAISS bytes plus the ordered mapping. Apply relevance and scope checks and resolve excerpts against active PostgreSQL versions and approved sources. Return evidence or abstain. The held-out query set measures a small curated collection. Direct support and exact citation resolution are separate checks. [RAG architecture](RAG_ARCHITECTURE.md)

## Assistant

The English router extracts crop, place, time and scenario inputs. Bounded context allows a previous mandi to carry into a follow-up. Eight allowlisted adapters validate Pydantic inputs and invoke internal services for market, forecast, disease, weather, risk, selling, research and schemes. Local responses return evidence cards, clarification or abstention. The optional hosted adapter can propose structured calls, with server-side binding and validation. Real provider tool calling and grounding remain unevaluated. [Assistant architecture](AGENT_ARCHITECTURE.md) · [Tool registry](AGENT_TOOL_REGISTRY.md)
