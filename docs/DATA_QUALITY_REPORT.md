# Mandi data quality - verified 18 November 2026

Newly acquired AGMARKNET-derived annual Parquet mirror. Exact Pune district filter, five target commodities. Raw annual files include nationwide data and are not all imported. All four file SHA-256 hashes match published Hugging Face LFS metadata.

| Year file | Bytes | Nationwide rows scanned | File observation range | Selected Pune rows | Accepted | Quarantined | Duplicate/conflict rows |
|---|---|---|---|---|---|---|---|
| mandi_daily_2023.parquet | 49297458 | 4415064 | 2023-01-01 to 2023-12-31 | 12214 | 12214 | 0 | 0/0 |
| mandi_daily_2024.parquet | 69018866 | 5527169 | 2024-01-01 to 2024-12-31 | 12222 | 12222 | 0 | 0/0 |
| mandi_daily_2025.parquet | 71858358 | 5827604 | 2025-01-01 to 2025-12-31 | 10007 | 10007 | 0 | 0/0 |
| mandi_daily_2026.parquet | 6551916 | 582310 | 2026-01-01 to 2026-04-21 | 1036 | 1036 | 0 | 0/0 |

Total imported: **35479**. Actual selected observation dates: **2023-01-01 to 2026-04-20**. The 2026 annual file ends 21 April nationwide, while our Pune selection ends 20 April. This is not current data on 18 November 2026. No missing required fields, invalid dates, non-finite prices, negative/zero prices, price-order violations, extreme-review values, duplicate canonical records or same-key conflicts were found in the selected rows. This does not certify the entire nationwide files or undo upstream cleaning. All raw source rows and quality/quarantine reports remain available under ignored data/.

Coverage: brinjal, cabbage, onion, potato, tomato; 29 exact market labels; 179 exact commodity/market/variety/grade series. Parent variety/grade diversity, chronological windows, observed target pairs, reporting fractions, maximum gaps and usable 30-day bins (>=20 observations) are in data/processed/mandi/series-readiness.json.

## Initial offline experiment candidates

| Commodity | Exact market | Variety | Grade | Dates | Count | Max gap days |
|---|---|---|---|---|---|---|
| tomato | Pune (Pimpri) | local | FAQ | 2023-01-01 to 2025-01-26 | 710 | 4 |
| onion | Pune (Manjri) | local | FAQ | 2023-01-03 to 2025-01-25 | 661 | 5 |
| potato | Pune (Manjri) | other | FAQ | 2023-01-03 to 2025-01-25 | 654 | 5 |
| cabbage | Pune (Pimpri) | other | FAQ | 2023-01-01 to 2025-01-26 | 684 | 4 |
| brinjal | Pune (Manjri) | other | FAQ | 2023-01-03 to 2025-01-25 | 669 | 5 |

38 series pass the documented baseline-experiment screen; 141 do not. Not-ready series include short APMC-suffix/new-grade segments and sparse markets. Preserve all records but do not pool different markets/varieties/grades. Calendar gaps remain unexplained without a trading calendar. Administrative review bounds (zero/nonfinite/negative, ordering, price >1,000,000 INR/quintal, >4 decimal places) are not learned agronomic limits. Additional statistical anomaly review must remain descriptive and must not fit preprocessing on future test data. No interpolation, outlier-based price alteration or model training occurred.

Stage 4 can be authorized for **historical** chronological baselines on selected series; evaluate 1/3/7-calendar-day horizons first and only score observed targets. There are no validated horizons or measured prediction metrics yet. A full annual seasonal holdout may need older history; short recent APMC/grade segments need registry evidence before alias reconciliation and more history. Live forecasting and selling advice remain blocked by lack of fresh official updates.

Prior weather quality evidence is preserved in DATA_QUALITY_WEATHER_STAGE3.md. Existing weather data/services were not rebuilt. Real re-import before/after evidence: .local/historical-live-verification.json; observation count 35479, acquisition count 7, lineage links 35479 unchanged.
