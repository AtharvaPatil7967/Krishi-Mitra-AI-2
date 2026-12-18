> Historical Day 1 record. Legacy reuse instructions and external-access claims are superseded by AGENTS.md and DATA_SOURCE_STRATEGY.md; not evidence of current integrations.

# Krishi Mitra AI â€” Indian Agricultural Data Sources & API Assessment

**Document Version:** 1.0.0  
**Audit Date:** 2026-10-13  
**Status:** Live-Verified Assessment  
**Compliance Standard:** Verified facts are strictly separated from hypotheses and assumptions. No API is marked accessible unless live request verification succeeded.

---

## 1. Summary of Evaluated Sources

| Source Name | Primary Domain | Public HTTP Connectivity | Live API Status / Authentication | Usability for Project |
| :--- | :--- | :--- | :--- | :--- |
| **AGMARKNET / data.gov.in** | Wholesale Mandi Prices | **HTTP 200** (Catalog accessible) | **API Key Required** (Returns HTTP 400 `Authorization field missing` without key) | **High** (Free personal key obtainable on data.gov.in; offline 5-year sample already available) |
| **India Meteorological Department (IMD)** | Weather & Forecasts | **HTTP 200** (Reference doc accessible) | **HTTP 401 Unauthorized** (Live `/api/v1/` endpoints require auth/credentials) | **Medium / Gated** (Requires developer approval; robust Open-Meteo fallback mandatory) |
| **AIKosh (IndiaAI / ICAR)** | Crop Disease Images | **HTTP 200** (Portal accessible) | **Login / Platform Download** (~970 MB ICAR Rice & Maize dataset) | **High for Expansion** (Subject to login access & ICAR Data Use License) |
| **myScheme (MeitY / NeGD)** | Central & State Schemes | **HTTP 200** (Portal accessible) | **Web Portal Only** (No public open REST API for external querying) | **High for RAG** (Curated document scraping & structured JSON ingestion) |
| **ICAR Publications** | Agronomic Practices | **HTTP 200** (Website accessible) | **Web / PDF Repository** (No public REST search API) | **High for RAG** (Curated document repository with explicit citation tracking) |
| **Open-Meteo API** *(Supplemental Fallback)* | Weather & Historical Reanalysis | **HTTP 200** (Live verified) | **Open Access** (No API key required for non-commercial development) | **High (Immediate Fallback)** (Provides immediate, uninterrupted weather access) |

---

## 2. In-Depth Source Assessment

### 2.1 AGMARKNET / Open Government Data Platform India (`data.gov.in`)
- **Reference URLs:**  
  - [data.gov.in](https://www.data.gov.in/)  
  - [AGMARKNET Daily Mandi Prices Resource](https://www.data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi)  
  - [Variety-Wise Daily Market Prices](https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity)
- **Relevant Data Available:** Daily wholesale agricultural commodity arrivals and transaction prices across Agricultural Produce Market Committees (APMCs) across India.
- **Data Fields:**
  - `state` (State name, e.g., Maharashtra)
  - `district` (District name, e.g., Pune)
  - `market` (APMC Mandi name, e.g., Pune)
  - `commodity` (Crop name, e.g., Tomato)
  - `variety` (Crop variety, e.g., Deshi, Hybrid, Other)
  - `arrival_date` (Date of trade, formatted as `DD/MM/YYYY`)
  - `min_price` (Minimum recorded price in INR / Quintal)
  - `max_price` (Maximum recorded price in INR / Quintal)
  - `modal_price` (Modal transaction price in INR / Quintal â€” **Target Variable**)
- **Historical Coverage:** Daily transactions from 2002 to present across active mandis. (Coverage varies by mandi reporting consistency; major mandis have near-continuous coverage).
- **Access Method & Authentication:**
  - **Verified Finding:** Direct queries to `https://api.data.gov.in/resource/<id>?format=json` without an `api-key` return:
    ```json
    { "error": "Authorization field missing" }
    ```
    (HTTP 400 Bad Request).
  - An API key is obtained for free upon creating a developer account on `data.gov.in`.
  - Rate limit: Standard limit is 10 requests/minute, 10,000 requests/day, maximum 1,000 records per API page (`limit=1000`).
- **Licensing:** **Government Open Data License - India (GODL)** under the National Data Sharing and Accessibility Policy (NDSAP). Permits free commercial and non-commercial reuse, provided attribution is given and data is not distorted.
- **Offline Alternative Discovered:** `FinaliseDEMO.csv` located at `D:\project\hackthon_ViT\ml_model\FinaliseDEMO.csv` provides 52,672 clean historical records (2020 to 2025) for 10 commodities across 7 Maharashtra mandis, allowing development without API key bottlenecks.

---

### 2.2 India Meteorological Department (IMD)
- **Reference URL:** [IMD API Reference](https://api.imd.gov.in/public/api_reference.html)
- **Relevant Data Available:**
  - 7-day city weather forecast (`/api/v1/cityforecast`)
  - District-wise nowcast & warnings (`/api/v1/districtnowcast`, `/api/v1/districtwarning`)
  - Automatic Weather Station observations (`/api/v1/aws_data`)
  - Subdivision & district rainfall forecasts (`/api/v1/subdivision_rainfall_forecast`, `/api/v1/state_district_rainfall_forecast`)
  - Agromet Advisory Bulletins
- **Data Fields (Verified from Schema):**
  - `Date` (Observation date, `YYYY-MM-DD`)
  - `Station_Code` / `Station_Name`
  - `Today_Max_temp` / `Today_Min_temp` (Â°C)
  - `Past_24_hrs_Rainfall` (mm recorded 0830 to 0830 IST)
  - `Relative_Humidity_at_0830` & `Relative_Humidity_at_1730` (%)
  - `Todays_Forecast_Max_Temp` & `Todays_Forecast_Min_Temp` (Â°C)
- **Historical Coverage:** Real-time observations and rolling 5â€“7 day forward forecasts. Archive access typically requires offline gridded data requests.
- **Access Method & Authentication:**
  - **Verified Finding:** Direct queries to public endpoints (e.g., `https://api.imd.gov.in/api/v1/cityforecast?id=42182` or `https://api.imd.gov.in/api/v1/cityforecast_mapping`) returned:
    ```
    HTTP 401 Unauthorized
    ```
  - The documentation HTML does not embed public keys; authentication headers or institutional API Setu tokens are required for programmatic access.
- **Licensing:** Government of India / Ministry of Earth Sciences terms.
- **Engineering Strategy & Mitigation:**  
  Because live IMD endpoints are currently gated behind 401 authorization, Krishi Mitra AI will implement an **Abstract Weather Provider** pattern:
  - `IMDWeatherProvider`: Configured to use IMD credentials once granted.
  - `OpenMeteoWeatherProvider`: Utilized as the default live development provider. Open-Meteo provides free, open, hourly and daily forecasts (temperature, relative humidity, rain) and historical reanalysis for any Indian latitude/longitude without API keys.

---

### 2.3 IndiaAI AIKosh & ICAR Crop Disease Dataset
- **Reference URL:** [AIKosh ICAR Rice and Maize Dataset](https://aikosh.indiaai.gov.in/home/datasets/details/crop_disease_and_insect_pest_image_dataset_for_rice_and_maize.html)
- **Verified Dataset Metadata:**
  - **Dataset ID:** `2448fb9b-d9c5-4f68-a3e2-dea280d6a73d`
  - **Publisher:** DARE / ICAR (ICAR-IASRI, New Delhi)
  - **Publication Year:** 2025
  - **Size on Disk:** 970,886,204 bytes (~970.8 MB)
  - **Format:** Structured annotated image archive
  - **Collection Conditions:** Real-field agricultural conditions across different plant growth stages.
  - **Target Crops & Classes:**
    - **Rice (*Oryza sativa*):** Bacterial Leaf Blight, Brown Spot, False Smut, Leaf Sheath Blight, Leaf Folder, Rice Skipper, White Stem Borer, Yellow Stem Borer, and Healthy.
    - **Maize (*Zea mays*):** Maydis Leaf Blight, Turcicum Leaf Blight, Curvularia Leaf Spot, Sorghum Downy Mildew, Fall Armyworm symptoms, Aphid infestations, and Healthy.
- **Access Method & Authentication:** Web download via IndiaAI AIKosh portal requires authenticated user registration (mobile OTP / Google / IndiaAI login). Not directly downloadable via an anonymous HTTP curl/wget.
- **Licensing:** **ICAR Data Use License**. Citation requirement:  
  *ICAR-IASRI (2025). Crop Disease-Pest Identification Image Data Set. Indian Council of Agricultural Research, New Delhi.*
- **Engineering Plan:**  
  For Day 9/10, evaluate whether to ingest this ~970 MB ICAR dataset or use an initial compact tomato leaf dataset (e.g., PlantVillage / Indian field tomato subsets of ~200â€“300 MB) to respect laptop memory and CPU training time limits.

---

### 2.4 myScheme Government Schemes Portal
- **Reference URL:** [myScheme.gov.in](https://www.myscheme.gov.in/)
- **Relevant Data Available:** Comprehensive policy rules, benefits, eligibility criteria, required documents, and application workflows for Indian central and state welfare schemes.
- **Relevant Agricultural Schemes:**
  - Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)
  - Pradhan Mantri Fasal Bima Yojana (PMFBY - Crop Insurance)
  - Pradhan Mantri Krishi Sinchayee Yojana (PMKSY)
  - Kisan Credit Card (KCC)
  - Soil Health Card Scheme
  - Paramparagat Krishi Vikas Yojana (PKVY)
  - Sub-Mission on Agricultural Mechanization (SMAM)
- **Access Method:** Public web pages (no open REST API for full-text dump).
- **Intended Use in Krishi Mitra AI:** Curate and index 15â€“20 high-impact agricultural schemes into structured Markdown/JSON documents within `data/knowledge/schemes/`. Documents are embedded and retrieved via RAG with source links to `myscheme.gov.in`.

---

### 2.5 ICAR Publications & Extension Guidelines
- **Reference URL:** [ICAR Official Portal](https://icar.org.in/)
- **Relevant Data Available:** Official Package of Practices (POP), disease identification charts, Krishi Vigyan Kendra (KVK) advisories, and integrated pest management (IPM) guidelines.
- **Access Method:** PDF publications, technical bulletins, and website advisories.
- **Intended Use in Krishi Mitra AI:** Ingest crop-specific management advisories (e.g., tomato early/late blight symptoms, chemical vs. biological control measures, dosages) into `data/knowledge/icar/`.
- **Licensing:** Government of India educational/extension copyright. Must be cited with document title, publication year, ICAR institute, and source URL.

---

## 3. Data Integration & Risk Summary

| Source | Integration Timeline | Risk Level | Primary Mitigation |
| :--- | :--- | :--- | :--- |
| **AGMARKNET / data.gov.in** | Days 4â€“5 | Low | Use `FinaliseDEMO.csv` for initial development; obtain personal data.gov.in API key for sync. |
| **IMD Weather** | Day 18 | Medium | Implement Open-Meteo as active fallback; support IMD via modular adapter. |
| **AIKosh / ICAR Images** | Days 9â€“10 | Medium | Curate compact, balanced subsets ($\le 1.0\text{ GB}$) to adhere to CPU memory and disk limits. |
| **myScheme / ICAR Docs** | Days 15â€“16 | Low | Manually verify and store frozen source Markdown files with publisher URLs and dates. |
