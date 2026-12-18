# Reviewed crop-weather evidence — 18 November 2026

Only two tomato temperature exposure rules are active, version 1.0.0. They run independently of Stage 5 image inference and use no LLM. These are advisory screening classifications, not validated probabilities of infection, yield loss or damage. Source publication dates below are unknown unless stated; retrieval/review date is 18 November 2026.

## Active rules

| ID / crop | Source and context | Threshold / implementation | Precaution and limits |
|---|---|---|---|
| tomato-heat-exposure / Tomato | [National Horticulture Board: Tomato — Soil & Climate, p.1](https://nhb.gov.in/bulletin_files/vegetable/tomato/tom012.pdf); Indian cultivation guidance, fruit set/development; undated | Strictly above 32 °C; evaluate only caller-declared flowering/fruiting. Count future hourly 2 m forecast samples in the requested period. | [NHB: Tomato — Irrigation, p.1](https://nhb.gov.in/pdf/vegetable/tomato/tom006.pdf) supports moisture care during reproductive development and cautions against abrupt heavy watering after drought. Check soil/rainfall before irrigation. No water dose inferred. |
| tomato-cold-exposure / Tomato | Same NHB Soil & Climate publication; plant tissue/physiological activity, no stage restriction stated | Strictly below 10 °C; future hourly samples. | Consider site/planting suitability with an extension adviser. This is a cold exposure screen, not a frost forecast; 2 m temperature cannot establish canopy frost. |

Neither publication specifies an exposure duration or categorical severity scale. Counting at least one crossing is an **engineering exposure-screen policy**, not an agronomic duration threshold. “Moderate” means crossing; “low” means none in complete data; “unknown” displays as insufficient data. No high category, calibrated probability, continuous-duration claim or crop safety claim is assigned. Cultivar, soil, irrigation and microclimate can change the outcome. Sources are linked, not ingested into RAG or redistributed in full.

Evaluation starts at the next UTC whole hour (or the current whole hour if exact), ends at UTC midnight after `days` provider calendar days, and excludes past hours. Every expected hourly sample must exist once; missing evidence, stage, freshness or coverage prevents evaluation. No extrapolation. Legacy and archive snapshots cannot generate current alerts. Version/citations/measurements/period accompany each result.

## Investigated but inactive

| Crop / candidate | Evidence investigated | Why inactive |
|---|---|---|
| Tomato / wet weather | [TNAU ICT-AAS Tomato](https://agritech.tnau.ac.in/govt_schemes_services/aas/tomato.html), climate/soil section: qualitative excess-rain concern and drainage context; undated | Annual rainfall context cannot become an hourly or daily disease threshold. |
| Onion / waterlogging | [ICAR-DOGR authors: Screening of Onion Genotypes for Waterlogging Tolerance](https://pmc.ncbi.nlm.nih.gov/articles/PMC8766973/), 2022, Pune experiments | Experimental waterlogging response varies by genotype/stage. Rainfall alone does not measure field waterlogging; no numeric rainfall rule inferred. |
| Potato / heat | [ICAR Indian Farming, potato cultivation in NEH region](https://epubs.icar.org.in/index.php/IndFarm/article/download/151955/54626/414080) | An optimum tuber-growth range in regional guidance is not a tested hourly stress trigger. |
| Cabbage / heat | [Checklist of Commercial Varieties of Vegetables, cabbage section](https://agritech.tnau.ac.in/horticulture/pdf/tech_bulletin/national/Checklist-of-Commercial-Varieties-of-Vegetables.pdf) | Heat-tolerant/tropical varieties invalidate a universal threshold; variety applicability unverified. |
| Brinjal / cold or frost | [NHB: Brinjal — Soil & Climate](https://nhb.gov.in/bulletin_files/vegetable/brinjal/bri011.pdf), undated | Sensitivity documented, but field applicability and precaution review not completed for a separate tested rule. |
| All crops / heavy rain | [IMD forecasting SOP, Table 5.2](https://mausam.imd.gov.in/imd_latest/contents/pdf/forecasting_sop.pdf) gives meteorological daily rainfall classes | Meteorological intensity is not a crop-loss threshold. IMD 08:30 IST rainfall days also differ from provider hourly endpoints; do not silently apply this to UTC days. |
| All crops / humidity, wet duration, wind | No adequate reviewed crop/stage numerical trigger selected | No fabricated thresholds, infection claims or pesticide advice. |

Onion, potato, cabbage and brinjal explicitly remain forecast-only. Weather crop IDs use canonical commodity IDs; they do not inherit Stage 5 disease labels.

## Candidate portals and provider review

[IMD Agromet](https://imdagrimet.gov.in/) is accessible and publishes regional bulletins; no IMD observational API was integrated. Regional/date-specific bulletins are not standing Pune advisories. The requested [ICAR advisory page](https://www.icar.gov.in/en/weather-based-crop-advisory) repeatedly timed out during review; it is not evidence for an activated rule. TNAU's guessed horticulture tomato URL and an older WorldVeg guide URL returned 404 and were not used as rule evidence.

[Open-Meteo variable definitions](https://open-meteo.com/en/docs) distinguish instantaneous temperature/humidity/wind from preceding-hour precipitation totals. Precipitation includes rain/snow water equivalent; do not label it measured rain or sum overlapping intervals. Archive output is reanalysis, not a forecast available at a past decision time. No local station observations or provider model initialization time are available in this adapter; `issued_at` is retrieval time, `model_issued_at=null`. UTC storage and Asia/Kolkata display remain explicit.

[Open-Meteo terms](https://open-meteo.com/en/terms) require attribution under CC BY 4.0 and restrict the free API to noncommercial use, below 10,000 calls/day, 5,000/hour and 600/minute. Current use is local research/demo; commercial deployment requires a suitable plan. A 900-second freshness ceiling and bounded process cache reduce calls; no service availability guarantee is implied.
