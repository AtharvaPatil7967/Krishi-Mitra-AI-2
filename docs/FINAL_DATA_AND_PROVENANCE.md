# Final data and provenance

| Data | Coverage and validation |
|---|---|
| Market prices | 35,479 accepted Pune-area observations, 29 market labels and 179 exact commodity/market/variety/grade series. Brinjal, cabbage, onion, potato and tomato span 1 January 2023 to 20 April 2026 in the imported slice. Prices are INR per quintal. Four annual AGMARKNET-derived Parquet files were pinned and verified. |
| PlantVillage | Newly acquired, pinned color images grouped by physical leaf and duplicate component. Preserve official split boundaries, remove overlaps and check exact and perceptual duplicates. The selected seven classes are potato healthy, early blight and late blight and tomato healthy, bacterial spot, early blight and late blight. |
| PlantDoc | The external matched set contains 44 images over five reference labels. It was held out of selection and threshold fitting. Images are decoded, oriented, converted to RGB, resized, cropped to 224 pixels and normalized with ImageNet statistics. |
| Weather | Open-Meteo hourly temperature in °C, humidity in percent, precipitation in mm and wind at 10 m in km/h. Stored forecast snapshots preserve source, coordinates and fetch/validity times. The live cache freshness window is 900 seconds. Hourly display uses IST. The provider does not supply model initialization time in this integration. |
| Knowledge | Ten approved agricultural abstracts and twenty indexed passages. Extracted sentence-aware chunks retain offsets, document versions and publisher attribution. ICAR and other sources without suitable permission remain link-only. |
| Schemes | PM-KISAN and the Maharashtra micro-irrigation reference were verified in the local catalog on 18 November 2026. The directory records official references and reviewed summaries. The authority determines eligibility and opening windows. |

Market ingestion validates required fields, dates, finite positive prices and min/modal/max ordering, then checks canonical records for duplicates and conflicts. The selected slice had zero quarantines, duplicate records or conflicts. The full national mirror contains additional rows. Observation dates identify the reported market event, while acquisition dates identify the retrieval. Original transactions and historical publication vintages are unavailable.

The internal and external leaf sets have different collection conditions. Even physical-leaf and perceptual deduplication cannot exclude every semantic overlap or turn PlantDoc into a prospective field evaluation. [Market quality](DATA_QUALITY_REPORT.md) · [Image source manifest](DISEASE_SOURCES.json) · [Knowledge source review](RAG_SOURCE_VERIFICATION.md) · [Schemes catalog](../backend/app/knowledge/schemes.json) · [Rights inventory](FINAL_SOURCE_AND_LICENSE_INVENTORY.md)
