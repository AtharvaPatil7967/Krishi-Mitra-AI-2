# Enhancement Phase C continuation — authenticated OGD mandi observations

**24 November 2026. Authenticated access and same-day observations verified. Approved staging remains pending.**

## Connectivity and source approval

The backend settings loaded the operator's privately configured `KM_DATA_GOV_API_KEY` from both the project root and backend working directory. An authenticated one-row request to resource `9ef84268-d588-465a-a308-a864a43d0070` returned HTTP 200 and API status `ok` at **19:54:04 IST**. The API reported an unfiltered total of 12,609 at the time. That total covers the unfiltered endpoint, not the selected crops or geography.

Two initial HTTPX reads timed out before returning headers, one for Pune tomato and one for Maharashtra. An unauthenticated control reached the same host over TLS 1.3 and returned HTTP 400. The successful retry used the standard Python HTTPS client with certificate verification and no redirects. Four optional sorted probes returned HTTP 200 without the required success envelope and that sweep was stopped. The unsorted sweep returned ten successful pages using the provider's state, district and commodity filters. Calls were sequential with at least six seconds between them, a 100-row cap and no follow-on pagination. The response totals for all ten pages matched their returned row counts and were below the cap.

The authenticated API identifies itself as **Current Daily Price of Various Commodities from Various Markets (Mandi)**. Its `index_name` matches the requested resource UUID. Its `catalog_uuid` matches the official OGD catalog API details page, `6141ea17-a69d-4713-b600-0a43c8fd9a6c`. The catalog attributes the daily wholesale minimum, modal and maximum price series to the Ministry of Agriculture and Farmers Welfare, Department of Agriculture and Farmers Welfare and Directorate of Marketing and Inspection (DMI), sourced from AGMARKNET. It identifies the data release under NDSAP. OGD supplies the Government Open Data License–India notice. The license requires attribution to the provider, source and license, and prohibits implying endorsement. [Official catalog](https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi) · [Catalog API details](https://www.data.gov.in/apis/6141ea17-a69d-4713-b600-0a43c8fd9a6c) · [GODL–India Gazette](https://www.meity.gov.in/static/uploads/2024/02/Gazette-Notification_OpenDataLicense_13.02.2017.pdf)

The official DMI/AGMARKNET procedure specifies **INR per quintal** for wholesale prices, with local market units converted to that source standard. The sampled API returns numeric price fields and omits a price-unit label. The report cites the upstream DMI unit without converting values. The provider's exact endpoint field/unit declaration and account or resource quota for recurring automated use were not independently confirmed. Use the portal-issued personal key and the published resource over HTTPS. The observed successful calls establish access for this sample. [DMI data-entry procedure](https://www.agmarknet.gov.in/DailyDataEntry/Docs/SOP_DEO.pdf) · [OGD registered-user help](https://www.data.gov.in/help)

## Verified response and coverage

The success envelope includes `status`, `title`, `source`, `index_name`, `catalog_uuid`, `field`, `total`, `count`, `limit`, `offset`, `updated_date` and `records`. The authenticated version reported was `2.2.0`. Every returned row exposed the following schema.

| Fields | Observed format |
| --- | --- |
| `state`, `district`, `market`, `commodity`, `variety`, `grade` | Provider text labels. Raw market labels may end in a space. |
| `arrival_date` | Date represented as DD/MM/YYYY in the rows |
| `min_price`, `modal_price`, `max_price` | JSON numbers, with API field metadata declaring double |
| Unit, arrivals, immutable row or market ID, row publication timestamp, row revision | Absent from the sampled record schema |

| Crop | Maharashtra returned / exact valid | Pune district returned / exact valid | Latest exact observation in both scopes | Pune modal price range (DMI INR/quintal standard) |
| --- | ---: | ---: | --- | ---: |
| Tomato | 18 / 18 | 6 / 6 | 24 Nov 2026 | 750–1,500 |
| Potato | 13 / 11 | 6 / 5 | 24 Nov 2026 | 950–1,600 |
| Onion | 32 / 29 | 9 / 7 | 24 Nov 2026 | 2,100–4,100 |
| Cabbage | 15 / 15 | 6 / 6 | 24 Nov 2026 | 300–800 |
| Brinjal | 15 / 15 | 6 / 6 | 24 Nov 2026 | 1,550–5,000 |
| **Total across crop queries** | **93 / 88** | **33 / 30** | | |

Pune is a subset of Maharashtra. These counts describe the successful pages and should not be added across geographies. The exact-matching statewide rows cover 13 distinct district labels across five crops. The crop totals cover the provider result at retrieval and do not establish statewide coverage of all markets or the resource's historical window.

### Pune district observations on 24 November 2026

The source returned distinct market labels for `APMC Khed`, `Khed(Chakan)`, `Junnar(Alephata)`, `Pune(Khadiki)`, `Pune(Manjri)`, `Pune(Moshi)` and `Pune(Pimpri)`. This list removes trailing spaces for display only. These labels have not been mapped to the archived Pune, Pimpri or Manjri series.

| Commodity | Exact market label, displayed without trailing space | Variety | Grade | Min / modal / max (DMI INR/quintal standard) |
| --- | --- | --- | --- | ---: |
| Tomato | Pune(Pimpri) | Local | Local | 1,000 / 1,100 / 1,200 |
| Potato | Pune(Moshi) | Local | Local | 1,200 / 1,350 / 1,500 |
| Onion | Pune(Pimpri) | Local | Local | 3,900 / 3,900 / 3,900 |
| Cabbage | Pune(Pimpri) | Other | Local | 600 / 600 / 600 |
| Brinjal | Pune(Pimpri) | Other | Local | 4,500 / 4,500 / 4,500 |

Other exact Pune varieties included `Chinchwad` and `Fursungi` for Onion and `Other` or `Local` depending on crop. Every sampled exact Pune grade was `Local`.

### Rejections and reporting delay

No sampled row lacked one of the ten core fields. The exact-matching rows had no nonpositive, nonfinite or unordered price triplets, invalid or future dates, duplicate exact series/date records or conflicting prices on the same exact series/date in a page. The provider's Potato filter returned two Sweet Potato rows statewide, one in Pune. Onion returned three Onion Green rows statewide, two in Pune. They were excluded without renaming them. Two follow-up calls reproduced both statewide response hashes and confirmed the exact distinct commodity labels.

All exact-matching target rows were dated the day of retrieval, giving an observation age of zero local calendar days at retrieval. This verifies genuine same-day reporting by the source. The API envelope's update time was 19:30:42 IST. Row publication times and independent trade records were not available, so the reporting lag in hours, trading-calendar gaps, revisions and delivery regularity cannot be inferred from this sample.

## Retrieval receipts

Retrieval times are UTC on 24 November 2026. Each digest is SHA-256 of the response body as received. Sanitized diagnostics also record HTTP status, response length, filters, exact observed identities, date bounds and quality counts. The approved ledger contains no records from this run.

| Scope | Crop | UTC receipt | Response SHA-256 |
| --- | --- | --- | --- |
| Unfiltered, one row | All | 14:24:04.337904 | `2ca61436616423b3f4046cabe5abafd604dc10cbf229c8e3133199461bf37904` |
| Pune | Tomato | 14:26:13.368725 | `05ea5538df4b3fb45c3845fa5c56338ac70a7c6a138cf14721880cb89300a668` |
| Pune | Potato | 14:26:20.063620 | `4d54548bf73ce509dc20cab50b680dbadccc52422bfa810565877cefddbf450d` |
| Pune | Onion | 14:26:26.745429 | `e3fcb8f38e9215c24ab3cc36acf2954a68f24e0bbf28d13649bb9ccc46c04c4c` |
| Pune | Cabbage | 14:26:33.670837 | `200631bf2833a78f1a601d99f4e5bbf5bc69c8062e7b048814ccb32f24cf12c0` |
| Pune | Brinjal | 14:26:40.132695 | `c019f5f9969a2faf223d0b2f72583346fd79ac9cc40d9892d079d7e2c66b9bab` |
| Maharashtra | Tomato | 14:26:46.698337 | `d3fda05d42289b6e2cb927e4a402da5a357fb196501d759ac4b50c5ef6560235` |
| Maharashtra | Potato | 14:26:53.366540 | `2b5b7b7bbadeb4a3b22d5406d39d1ecd9697d1f3aefa5105eaf4a3cc013aa6dd` |
| Maharashtra | Onion | 14:27:00.100449 | `9852f4b680a8894bc59dd0c4e2410283325b1b1945378eab055ed68cba170d2a` |
| Maharashtra | Cabbage | 14:27:13.661970 | `f20e82396d05ef8413d1ab2a29fe49b0358b25c8aa3ffeef4f9a3edb093bef22` |
| Maharashtra | Brinjal | 14:27:20.460533 | `8448809721acdd1210471919b3df84d910494e242ef0ea3644695c365d8e162a` |

The bounded follow-ups reproduced the Maharashtra Potato and Onion hashes at 14:27:43.081623 and 14:27:49.876167 UTC respectively. The credential-free HTTP 400 returned hash `ef57418d0f0a24d74c66abc6872c2dfccc748e4b9dc39ab380c96bb5813d75e3`. The initial timeouts returned no body to hash.

## Connector, staging and verification

The repository's [diagnostic connector](../backend/app/integrations/mandi.py) requires private server settings, explicit units and dry-run mode. It caps paging, rejects repeated/oversized pages and fails on non-exact commodity labels. It has no district filter or receipt-level response hash. For this continuation, separate local diagnostics used district filters and validated each returned row. A future ingestion process needs an explicit rule to quarantine related-but-different crops while retaining valid exact rows. The existing connector and API behavior were preserved.

**Approved private ledger staging was withheld.** The observations are retained as diagnostic summaries, timestamps, response digests and exact-label examples under ignored local storage. The signed-off source policy for the ledger still needs an authoritative resource-specific unit confirmation, a reviewed access allowance for ongoing collection and approved exact series identities. Keep the raw receipt and approval separate before any ledger ingestion. Deployment and live forecasting require their existing independent decision gates. [Ingestion architecture](ENHANCEMENT_C_INGESTION_ARCHITECTURE.md) · [Prospective protocol](ENHANCEMENT_C_PROSPECTIVE_PROTOCOL.md)

The development database connection timed out during a read-only count check. The verified backup manifest and separate restored cluster confirmed the **35,479 historical observations**. The archive received no writes from these diagnostics. The isolated CPython 3.13.18 rehearsal verified the 224-file release package, restricted runtime and restored inventory. It passed **237 backend tests**, including the ingestion pipeline, ledger and connector cases, **31 development and 31 compiled browser tests**, and **3 private report tests**, with no failures or skips. Both rehearsal services stopped cleanly. A literal-credential scan covered Git candidates, compiled assets and target diagnostic logs and receipts. It found no matches. The private configuration and diagnostic evidence are Git-ignored. The existing forecast remains historical replay and no prospective forecast was issued.
