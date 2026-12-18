# Source verification — 15 November 2026

Live tests ran from this Windows workspace. Raw responses and checksums: ignored data/raw/verification/manifest.json and additional_checks.json. Browser-search availability is distinct from direct connectivity. No legacy artifact was used.

| Source/URL | Direct result | Verified capability / limitation |
|---|---|---|
| https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi | HTTP 200, 1,144,284 bytes | Portal HTML only; no usable records/resource ID found in downloaded HTML |
| https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi | HTTP 200, 1,117,549 bytes | Resource page shell, not proof of successful API access |
| https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070 | Two bounded unauthenticated attempts timed out (25s and 15s) | Candidate resource identifier remains unconfirmed by direct successful JSON; latest observation, historical coverage, filtering, pagination, units and limits remain unverified. No key configured. No claim of an observed 401/403 response |
| https://data.gov.in/government-open-data-license-india | Direct HTTP 200, portal shell | Specific resource rights/attribution must be reviewed before import; connector blocks live persistence without KM_MANDI_LICENSE |
| https://agmarknet.gov.in | HTTP 200, React application shell (1003 bytes) | Not downloadable records. Public JS references https://api.agmarknet.gov.in/v1/; undocumented endpoints not treated as verified integrations. No authentication restrictions bypassed |
| https://geocoding-api.open-meteo.com/v1/search?name=Pune&count=3&countryCode=IN | HTTP 200 | First match Pune, Maharashtra, India, latitude 18.51957, longitude 73.85535, timezone Asia/Kolkata; other near-name results not used |
| https://api.open-meteo.com/v1/forecast | HTTP 200 | Real hourly temperature, humidity, precipitation and wind; UTC requested; grid coordinates may differ from city coordinates |
| https://archive-api.open-meteo.com/v1/archive | HTTP 200 | 48 real reanalysis hours for 1–2 October 2026, not station observations; does not establish complete historical availability at all dates |

Open-Meteo documentation: https://open-meteo.com/en/docs ; historical documentation: https://open-meteo.com/en/docs/historical-weather-api . Archive documentation describes long historical reanalysis coverage; only the selected two-day window was smoke-tested. Forecast API returns validity timestamps, not a reliable model issue timestamp; API issued_at is explicitly disclosed as fetch time in warnings. No model run timestamp is invented.

Terms verified from https://open-meteo.com/en/terms : free API is for non-commercial use, less than 10,000 calls/day, 5,000/hour, 600/minute; data CC-BY-4.0 with attribution. Paid access needed for commercial use. Calls here are bounded, single location, short windows. Open-Meteo supplies model/reanalysis estimates, not guaranteed local readings. Timezone parameter UTC gives aware normalized API timestamps.

## Compliant mandi follow-up

Obtain the user's own data.gov.in key and verify the exact resource, response schema, units, license, provider limits and observation dates. Do not use keys discovered in public repositories. Connector defaults to one 100-record page, caps at ten pages, waits six seconds between pages and rejects mismatched state/commodity/market filters. These are conservative application bounds, not verified provider quotas. Current-only history has not been proven.

Official permitted exports remain a candidate; no usable bulk download was confirmed. CEDA Ashoka is a credible alternative: https://api.ceda.ashoka.edu.in/documentation/ documents Agmarknet routes and https://ceda.ashoka.edu.in/api-terms-conditions/ permits non-commercial reuse with specified citation and logo/text credit. Dataset-specific units, raw-vs-cleaned methodology, credentials, actual mandi-level dates and download completeness must be verified before integration. No CEDA data was acquired. Do not substitute retail series, monthly averages or unrelated markets for daily mandi modal prices.

Future sources: PlantVillage and AIKosh/ICAR require dataset-specific license, classes, capture/field conditions and split review; ICAR publications require document rights/date/applicability checks; myScheme/official government portals require permitted acquisition and effective-date review. No images or knowledge documents downloaded in this stage.


## Continuation - verified 18 November 2026

This section supersedes the earlier no-mandi-data status. Direct evidence saved under ignored data/raw/verification/continuation/.

A: The official variety resource and current-price resource pages return HTML application shells (HTTP 200), not downloadable records. The candidate data.gov.in JSON endpoint timed out again after a bounded 15-second unauthenticated request. No user-owned key is configured. Actual variety API resource ID, CSV download URL, historical pagination, latest observation date, provider limits and filter behavior remain unverified; no official API success is claimed.

B: CEDA's own Swagger initializer explicitly specifies https://api.ceda.ashoka.edu.in/v1 with bearerAuth. GET /agmarknet/commodities, GET /agmarknet/geographies and POST /agmarknet/markets and /agmarknet/prices all returned **401**, saying no API key was passed. POST sample bodies used documentation examples for a one-day window; no records acquired. Needs authorized CEDA token; no credentials guessed or borrowed. Prior non-v1 probe was 404, not evidence that CEDA has no API.

C: Selected historical fallback: https://huggingface.co/datasets/DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026 at revision 62ad5b49bc00c60b6303ddf3d74ea0718addb59b. Dataset card and API/tree metadata returned 200. Annual files 2023, 2024, 2025 and 2026 acquired; each SHA-256 matches publisher LFS metadata. Nationwide dates measured directly, not inferred from filenames. 2026 ends 21 April; selected Pune records end 20 April. 2023 added because exact market/variety/grade identities otherwise fragmented seasonal history.

License findings: Hugging Face YAML label is other and its LICENSE file is empty, so neither was accepted as permission by itself. Its README explicitly identifies the original license as GODL-India, links the official Godl page, names AGMARKNET, credits Manas Khandelwal's compilation and links upstream Kaggle. Public Kaggle metadata at https://www.kaggle.com/api/v1/datasets/view/khandelwalmanas/daily-commodity-prices-india likewise explicitly names GODL-India in the description and states price fields are INR per quintal. This consistent published license declaration supports the selected academic analysis use; retain all attribution and transformation notices. Original official license page returned an HTML shell; no independent official-record chain or mirror-specific written permission was obtained. Do not describe the mirror as an official government download or an endorsement. Redistribution beyond the project should recheck source terms and retain attribution. Dataset is already cleaned/aggregated upstream; no assumption that it reproduces untouched official transactions. No arrivals volumes exist.

Attribution: AGMARKNET, Ministry of Agriculture and Farmers Welfare, Government of India; compilation Manas Khandelwal, Daily Market Prices of Commodity India; annual Parquet mirror DHIVAKARNAIDUSUNKARI. Pinned URLs, sizes, SHA-256 and fetch timestamps: docs/HISTORICAL_SOURCE.json. Freshly downloaded annual files are legitimate new external acquisitions; none came from the prior prototype.

D: AGMARKNET home and public JS bundle returned 200. The bundle references public daily-price-arrival/report and daily-price-arrival/filters plus priceTrendFilter/fetchFilterOptions under https://api.agmarknet.gov.in/v1/. Both metadata GETs returned **403 Forbidden** from nginx. No report POST, header imitation, CAPTCHA bypass, token fabrication or access evasion followed. UI linkage does not establish unrestricted programmatic access or permission.

Source selection: use the pinned GODL-declared historical mirror for offline experiments; retain the existing separate credential-gated official updater for future verified current records. It remains unavailable pending user-owned credentials and successful resource/unit/license/filter verification. No archived observations are substituted for live prices. CEDA remains an authorized-token alternative. No cross-provider consistency claims or double-counting: only one historical source imported.
