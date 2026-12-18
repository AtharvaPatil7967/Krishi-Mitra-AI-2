# Weather intelligence

Phase H adds a typed, offline-first view over the existing Open-Meteo adapter and saved model records. The weather workspace can open a pinned Pune model response, load an eligible saved public Pune snapshot by ID, or review explicitly entered field weather. My Farm and both action centers open the same workspace.

| Evidence type | Eligibility | Presentation |
|---|---|---|
| Forecast model | Approved public reference location, valid measurements and targets, a forecast with an unexpired future target and verified retrieval under 15 minutes old | Model hourly values, daily groups, provider and retrieval time |
| Stale forecast | Valid saved forecast whose age or coverage fails the freshness checks | Dated model values with a stale warning |
| Historical reanalysis | Eligible saved public Pune record with reconstructed variables and valid targets | Historical estimate |
| Pinned offline replay | SHA-256 over the exact local bytes matches the pinned digest | Historical forecast reconstruction using the original target times and retrieval date |
| Farmer-reported weather | User entered a timezone-aware past timestamp and at least one condition | Descriptive condition review with farmer-reported provenance |
| Station observations | Valid and independently sourced observations would require a separately approved provider | Unavailable |
| Synthetic verification | Disposable test process only, explicitly tagged | Engineering fixtures and isolated smoke checks |

The underlying adapter verifies provider units, measurement validity, timestamp order and UTC alignment. The view distinguishes retrieval, observation, model issue and forecast target times. Unsupported values including reference ET₀ and grid resolution remain null. The frontend groups model hours on the Asia/Kolkata calendar, showing the number of contributing hours for partial days, with access to exact values in the hourly table.

New public weather routes communicate with no external provider. Saved snapshot IDs are restricted to known public Pune coordinates because the older snapshot table lacks owner provenance. The owner-scoped farm context exposes reported soil and application method locally. See [data source inventory](WEATHER_DATA_SOURCE_INVENTORY.md) and [provider security](WEATHER_PROVIDER_SECURITY.md).
