# Frontend audit before Stage 10

The React/Vite app used one long page with health, leaf screening, selling, weather, assistant and research/scheme panels. The overview duplicated links to panels, called the application a foundation preview and included a planned evaluation interface. All panels mounted at startup. Links jumped to fragments and retained state only because the whole page remained mounted. There was no active navigation state or consistent page heading.

| Area | Existing integration | Stage 10 work |
|---|---|---|
| Overview | GET /health validated application identity | Separate health and capability descriptions. Replace planned cards with links to real farmer tools. |
| Market | Discovery, archive prices and replay APIs existed. Selling already used the approved replay catalog. | Add historical prices, dates, provenance, chart, replay and exact actual-price comparison. |
| Disease | Class metadata and multipart model inference, visible research warning, explicit chat handoff | Preserve controls, states and measured field limitation inside the shell. |
| Weather | Crop catalog and weather/risk response, four charts and timestamped hourly data | Preserve stale suppression and forecast-only states. Make the expandable table keyboard-scrollable. |
| Selling | Manual and historical comparison, exact series selection and backend costs/sensitivity | Preserve both modes and expose the existing authoritative calculations in a dedicated workspace. |
| Knowledge and schemes | Evidence cards, topic and crop filters, source dates, scheme search | Preserve source links, announce loading and empty states, and support reviewed state filtering. |
| Chat | Local tool-assisted API, ephemeral sessions and source links | Keep sessions in memory across navigation, improve panel layout and retain reset and retry. |

The browser tests covered the existing service paths, error fixtures and limited mobile overflow checks. Requests had separate timeout/error handling. Some scrollable tables had no keyboard focus target, headings skipped levels, and the dashboard called metadata from several features before a farmer opened them. No developer evaluation endpoint, live mandi quote or hosted assistant capability is needed for this stage.

The Stage 9 integration suite recorded 23 passing browser tests and 176 backend tests. The existing production output was 262,935 bytes of entry JavaScript and 15,175 bytes of CSS. Stage 10 rechecks the live local paths independently. [Stage status](STAGE_STATUS.md)
