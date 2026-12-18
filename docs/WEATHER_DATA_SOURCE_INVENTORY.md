# Weather data source inventory

This inventory uses the repository's existing weather documentation and the already-retained response. No provider was contacted to refresh catalogues, terms or credentials during Phase H.

| Source | Existing acquisition and coverage | Variables and time semantics | Rights / activation |
|---|---|---|---|
| Open-Meteo Forecast API | Existing adapter accepts coordinates with up to seven UTC calendar days. Phase H exposes the fixed Pune archive and eligible saved public Pune reference snapshots. | Hourly air temperature °C, humidity %, preceding-hour precipitation mm and wind at 10 m km/h. Model issue time is unavailable in this response. Target timestamps are UTC. Retrieval time is recorded separately. | Repository documents a CC BY 4.0 data attribution and restrictions for the non-commercial free service. Rate limits, current redistribution terms, commercial use and deployed retention remain to be verified before any live approval. |
| Open-Meteo archive | Existing adapter supports an ordered 32-day maximum per archived query. This is a reanalysis model. | Same requested variables. No independently observed station measurements were acquired. | Disabled by default with the same approval boundary. |
| India Meteorological Department | Candidate for Indian regional, station or warning data. | Coverage, resolution, fields, rate limits and issue timestamps have no current verification in this repository. | Access, retention, licensing and redistribution remain pending. |
| Other government or reviewed agricultural services | Candidates only. | No eligible endpoint, documented resolution or interval was verified in Phase H. | Separate approval and privacy review required. |

The pinned source is the prior Pune response retrieved **19 November 2026, 23:19 IST**. It has 72 hourly model targets from **19 November 2026, 05:30 IST** through **22 November 2026, 04:30 IST**. The data provider selected its own grid coordinates. SHA-256 is `04ef52ad2ddd37fb1bdb6d6243e738c80c153873aa6980184cdfdca331d13511`. Its time window is retained verbatim, while the interface displays it in IST. See the [stored adapter specification](WEATHER_INTELLIGENCE_ARCHITECTURE.md), [forecast API documentation](https://open-meteo.com/en/docs) and [data license linked by the existing integration](https://creativecommons.org/licenses/by/4.0/).
