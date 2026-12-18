# Historical price model comparison · K.6

10,787 legacy predictions replayed with zero maximum absolute deviation. The separate frozen comparison has 9,825 target rows across 38 series. Ten methods reproduced to the original tolerances, including missing seasonal comparators. Training targets precede calibration origins and calibration targets precede test origins. Model selection was frozen before this replay. Prices and absolute errors use INR per quintal. WAPE and coverage are percentages. Positive bias indicates overprediction under the study convention.

|Days|Rows|Last MAE|Selected MAE|RMSE|WAPE|MASE|Bias|Direction %|Fixed 90% coverage|Last wins / 38|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1|2135|277.53|278.31|442.27|13.27|1.40|13.63|45.62|90.82|22|
|3|2037|340.74|349.76|534.89|16.77|1.76|13.82|48.99|87.68|24|
|7|2156|458.53|448.02|657.49|21.99|2.31|31.92|52.64|90.58|19|
|14|1948|575.83|529.92|748.30|27.04|2.82|95.37|53.39|92.20|15|
|28|1549|856.90|629.11|818.88|34.77|3.48|231.47|66.82|96.58|7|

Pooled XGBoost used price features at one day and calendar features thereafter. Last price wins in aggregate at one and three days. Longer-horizon gains vary by series. Historical intervals miss their nominal level at three days. No model was promoted.

## Volatility slice

Large absolute moves use the frozen horizon-specific threshold from development. The actual target is used only for retrospective scoring.

|Days|Rows|Last MAE|Selected MAE|Fixed coverage %|Rolling %|Conditional %|
|---:|---:|---:|---:|---:|---:|---:|
|1|218|1139.68|909.18|30.73|34.40|43.12|
|3|220|1315.73|1067.72|28.18|39.55|43.18|
|7|341|1453.65|1105.91|54.55|57.48|58.65|
|14|279|1834.18|1072.42|75.63|77.42|77.06|
|28|213|2315.85|869.45|92.49|91.55|91.08|

## Per-series comparison

Each cell shows last / selected MAE. Preserve the exact crop, market, variety, grade and date. Forecast controls for user-selected horizon and target date remain subject to availability. The research grid does not extend the serving contract. See [study details](FORECAST_REPRODUCTION_REPORT.md) and the protected ai/forecast.json for sample sizes, all methods, splits and error slices.

|Series|1 day|3 days|7 days|14 days|28 days|
|---|---:|---:|---:|---:|---:|
|brinjal / Junnar (Narayangaon) / other / FAQ|509.5 / 463.7|504.4 / 539.2|657.7 / 670.7|787.8 / 811.2|1310.3 / 1001.0|
|brinjal / Junnar (Otur) / other / FAQ|442.5 / 446.5|561.1 / 512.0|747.3 / 684.2|1072.0 / 857.0|1375.6 / 1138.5|
|brinjal / Khed (Chakan) / other / FAQ|398.1 / 442.3|619.6 / 629.5|910.3 / 785.7|1084.9 / 901.3|1682.6 / 730.6|
|brinjal / Manchar / other / FAQ|431.9 / 401.7|484.5 / 499.0|890.5 / 747.6|1082.3 / 930.8|1576.0 / 775.1|
|brinjal / Pune (Khadiki) / other / FAQ|212.5 / 214.1|205.8 / 255.6|337.7 / 367.9|452.2 / 491.8|702.8 / 821.6|
|brinjal / Pune (Manjri) / other / FAQ|601.3 / 627.0|781.1 / 857.2|1290.0 / 1214.2|1619.0 / 1211.0|1694.1 / 961.9|
|brinjal / Pune (Moshi) / other / FAQ|620.9 / 538.8|691.8 / 588.6|709.8 / 594.6|696.4 / 674.2|861.4 / 626.8|
|brinjal / Pune (Pimpri) / other / FAQ|411.5 / 427.9|591.5 / 577.1|982.1 / 806.6|1211.8 / 861.8|1297.4 / 819.7|
|brinjal / Pune / other / FAQ|367.9 / 328.7|406.0 / 463.7|662.3 / 618.3|773.1 / 710.1|1065.5 / 641.4|
|cabbage / Junnar (Narayangaon) / other / FAQ|175.4 / 193.3|206.8 / 223.6|262.6 / 290.6|349.5 / 352.3|728.3 / 607.8|
|cabbage / Junnar (Otur) / other / FAQ|133.0 / 157.8|123.3 / 176.8|176.8 / 252.5|312.0 / 381.2|631.7 / 589.9|
|cabbage / Khed (Chakan) / other / FAQ|194.3 / 225.2|292.3 / 302.1|353.4 / 377.9|469.4 / 446.6|771.6 / 519.4|
|cabbage / Khed / other / FAQ|83.7 / 133.0|110.6 / 156.3|175.0 / 224.8|285.4 / 316.0|456.8 / 474.2|
|cabbage / Manchar / other / FAQ|116.3 / 165.3|166.0 / 215.8|225.0 / 289.4|349.5 / 405.8|749.7 / 589.9|
|cabbage / Pune (Khadiki) / other / FAQ|72.3 / 75.4|75.0 / 91.0|90.6 / 105.2|96.7 / 144.6|151.4 / 210.1|
|cabbage / Pune (Manjri) / other / FAQ|268.4 / 256.6|285.3 / 245.2|333.1 / 298.6|353.9 / 355.0|518.6 / 463.1|
|cabbage / Pune (Moshi) / other / FAQ|315.1 / 266.0|257.5 / 239.2|275.8 / 246.1|326.4 / 298.2|584.5 / 434.7|
|cabbage / Pune (Pimpri) / other / FAQ|193.4 / 192.8|217.4 / 248.3|275.7 / 298.3|402.5 / 388.2|839.6 / 598.7|
|cabbage / Pune / other / FAQ|126.4 / 143.5|174.0 / 170.0|238.1 / 213.6|260.2 / 269.1|555.8 / 385.6|
|onion / Junnar (Narayangaon) / other / FAQ|217.6 / 343.8|446.7 / 552.7|726.4 / 796.5|960.6 / 848.9|1580.0 / 890.2|
|onion / Khed (Chakan) / other / FAQ|267.0 / 337.4|395.7 / 440.8|609.4 / 607.5|738.8 / 724.3|1132.1 / 632.7|
|onion / Pune (Khadiki) / local / FAQ|226.3 / 213.1|295.2 / 298.4|416.1 / 404.3|523.8 / 402.8|830.9 / 498.0|
|onion / Pune (Manjri) / local / FAQ|355.7 / 346.7|433.3 / 416.4|512.7 / 565.8|759.4 / 784.4|947.1 / 1103.6|
|onion / Pune (Moshi) / local / FAQ|358.8 / 292.8|382.1 / 350.6|433.6 / 401.0|486.5 / 459.7|892.5 / 574.3|
|onion / Pune (Pimpri) / local / FAQ|506.9 / 422.3|646.9 / 604.3|757.4 / 659.2|1002.4 / 759.9|1265.0 / 589.5|
|onion / Pune / local / FAQ|197.3 / 248.4|267.6 / 401.9|495.9 / 663.6|708.2 / 852.4|1205.7 / 1050.2|
|potato / Khed (Chakan) / other / FAQ|200.0 / 222.3|225.0 / 215.7|271.9 / 266.6|397.2 / 395.2|763.1 / 393.3|
|potato / Pune (Khadiki) / local / FAQ|51.9 / 67.3|85.0 / 96.1|98.0 / 103.4|153.6 / 130.8|260.3 / 233.7|
|potato / Pune (Manjri) / other / FAQ|142.9 / 153.7|186.3 / 198.0|237.7 / 245.8|307.9 / 250.1|496.0 / 240.4|
|potato / Pune (Moshi) / local / FAQ|164.5 / 158.1|184.5 / 162.9|231.1 / 228.3|318.2 / 317.2|587.5 / 574.6|
|potato / Pune / local / FAQ|144.6 / 148.6|207.4 / 224.5|232.8 / 221.2|323.6 / 299.4|646.6 / 290.2|
|tomato / Junnar (Narayangaon) / local / FAQ|101.1 / 182.5|172.6 / 250.6|301.1 / 395.0|468.8 / 509.4|671.9 / 709.8|
|tomato / Khed (Chakan) / other / FAQ|200.9 / 216.5|252.9 / 264.1|339.0 / 345.8|436.1 / 448.0|870.5 / 736.3|
|tomato / Pune (Khadiki) / local / FAQ|137.9 / 115.6|124.1 / 118.2|132.7 / 148.0|160.9 / 190.2|166.2 / 260.3|
|tomato / Pune (Manjri) / other / FAQ|408.9 / 364.8|452.0 / 444.6|578.9 / 558.0|609.4 / 585.8|794.1 / 750.3|
|tomato / Pune (Moshi) / local / FAQ|626.4 / 586.8|723.6 / 634.7|813.1 / 725.8|736.4 / 655.7|1015.9 / 822.6|
|tomato / Pune (Pimpri) / local / FAQ|215.0 / 210.1|269.7 / 273.3|331.2 / 338.3|391.5 / 365.5|643.3 / 572.8|
|tomato / Pune / local / FAQ|153.6 / 162.1|186.1 / 219.5|295.9 / 300.6|342.7 / 365.0|501.1 / 637.3|
