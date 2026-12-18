# Farmer dashboard architecture

React renders the app shell and Overview in the entry bundle. Section links use the URL fragment so a shared link opens the correct section and browser back and forward restore the active view. On small screens a labeled select offers the same destinations. The heading and document title identify the selected section. Focus moves to the main region on navigation, and the skip link focuses that region without changing the route.

Each feature loads via React lazy and Suspense when first visited. A visited panel may remain mounted but is hidden and removed from keyboard and screen-reader navigation when inactive. This preserves inputs and results across section changes, including the assistant's bounded conversation. A page reload clears client state. The screening panel hands off the five existing result fields only after the farmer chooses to share the result. It opens the assistant with a draft that the farmer submits.

| Feature | Existing API and source of truth |
|---|---|
| Overview | `GET /health` validates the application connection. Module labels describe supported modes. Individual features check service availability when opened. |
| Market | Discovery reads commodities, mandis and varieties. Prices use the archive with exact filters and paginated rows. Without a date filter the newest-first initial page supplies the latest matching record. With date constraints a separate query finds the latest match across the full archive. Editing filters cancels and invalidates a pending lookup. Replay options come from the selling catalog and run through `POST /markets/forecast`. A target-date lookup displays only a matching series and grade as the actual value. |
| Leaf screening | Class catalog and multipart screening result come from the current model API. |
| Weather | Crop catalog and weather risk API return the provider forecast, freshness and reviewable evidence. Existing expiry logic suppresses stale exposure alerts. |
| Selling | The Stage 7 engine owns both scenarios, units, net proceeds, break-even price and sensitivity. |
| Research and schemes | Licensed passages and reviewed scheme entries carry their sources. Scheme geography filters use the API state parameter. |
| Assistant | The existing chat endpoint supplies evidence cards, tool results, status and citations. Session credentials remain in React refs. |

The typed `requestJson` helper combines optional cancellation with a deadline, sends JSON or form data, disables HTTP caching and surfaces a structured API error with its status and validation fields. The health probe retains its existing identity validation. Features retain their own schema-specific checks, error messages and explicit retry controls. The browser does not retry state-changing requests automatically. Data and source references come from the services. Market and research views share an HTTPS source-link component with chat.

The developer evaluation dashboard is scheduled for Stage 12. Stage 10 has no backend contract changes. [API contracts](API_CONTRACTS.md) · [UI design system](UI_DESIGN_SYSTEM.md) · [Assistant security](AGENT_SECURITY.md)
