# K2 historical reproduction, robustness and interval study

The private rehearsal exports only the fixed price projection from a verified disposable restore. The archive fingerprint is 6ef06048a74737cec0942db073f1e28f over ordered record hashes. Source and gap counts are in [the inventory](AI_DATA_QUALITY_REPORT.md). Scripts check original and restored archive identity. scripts/k2_forecast.py reconstructs samples and refits existing configurations in memory without deserializing candidate pickles. The separate legacy registry replay reproduced 10,787 saved values with maximum absolute discrepancy zero. Its older series and origins differ from the pooled experiment. Do not rank them on unmatched targets.

The paired experiment retains 38 FAQ series by commodity, market, variety and grade in INR per quintal. Minimum counts by partition are 60/45/25/25. The saved expanding development folds begin January, April and July 2024. Development selections were taken from the frozen study. Refit targets precede September 1. Calibration origins start September 1 with targets before November 1. Final origins start November 1 with targets before January 27, 2025. No interpolated labels. Report dates approximate availability. Historical receipt timestamps postdate observations. No historical weather, arrivals or future data were added.

| Days | Paired | Missing within support | Last MAE | Mean of 7 MAE | Selected MAE | Series favoring last |
|---:|---:|---:|---:|---:|---:|---:|
|1|2135|445|277.53|335.87|278.31|22|
|3|2037|477|340.74|398.89|349.76|24|
|7|2156|241|458.53|485.56|448.02|19|
|14|1948|237|575.83|577.07|529.92|15|
|28|1549|181|856.90|905.43|629.11|7|

All ten method columns reproduced within relative tolerance 1e-6 and absolute tolerance 1e-5 including matching seasonal gaps. The selected pooled XGBoost uses price features at one day and calendar additions thereafter. Compare annual naive only on the seasonal-available subgroup. The full private forecast.json gives development metrics, fresh final MAE, RMSE, training-scaled MASE, WAPE percent, signed bias, direction accuracy and runtime by model. It includes ridge, forest, individual, calendar, cross-market and combined variants. Series, crop, market, month, preceding gap above one day, volatility and training density below 365 pairs are separate slices. Gaps approximate reporting sparsity, never verified receipt delays. The 190 series-horizon rows are inspectable in the dashboard.

## Exploratory 90% intervals

Absolute errors use rank ceil(0.9 × (n+1)), floored price bound zero and at least 75 calibration examples. Rolling pools include only outcomes strictly before issue over 45 calendar days. Conditional pools split by whether absolute prior price change reaches the calibration 75th percentile and fall back to the rolling pool when sparse. Only the evaluation slice uses realized changes at or above the calibration 90th percentile. Score equals width plus twenty times distance outside the interval. Lower is better.

| Days | Coverage fixed / rolling / conditional % | Volatile coverage % | Mean widths INR/q | Scores INR/q |
|---|---|---|---|---|
|1|90.8 / 91.2 / 91.3|30.7 / 34.4 / 43.1|1325 / 1352 / 1283|2056 / 2057 / 1949|
|3|87.7 / 91.0 / 91.4|28.2 / 39.5 / 43.2|1505 / 1721 / 1673|2526 / 2512 / 2406|
|7|90.6 / 91.5 / 91.2|54.5 / 57.5 / 58.7|2157 / 2241 / 2204|3071 / 3085 / 3011|
|14|92.2 / 92.7 / 92.6|75.6 / 77.4 / 77.1|2647 / 2696 / 2653|3448 / 3465 / 3451|
|28|96.6 / 96.0 / 96.2|92.5 / 91.5 / 91.1|3612 / 3387 / 3399|3949 / 3762 / 3743|

Conditional widths shrank at one day and widened at three. The score deteriorated slightly at fourteen days and volatile coverage fell at 28. Repeated development exposure and serial dependence preclude independent or distribution-free claims. Direct quantile regression would require new tuning and uncontaminated comparison targets. No historical promotion gate cleared. Preserve simple baselines and the [prospective requirements](PROSPECTIVE_FORECAST_EVALUATION_PLAN.md).

