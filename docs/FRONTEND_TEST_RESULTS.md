# Stage 10 frontend verification

Verified locally on 19 November 2026 with the existing PostgreSQL archive, evaluated model artifacts, reviewed knowledge index and the weather service. Browser checks used Microsoft Edge through Playwright. The startup configuration disabled hosted model access and set its request budget to zero.

| Check | Result |
|---|---|
| `scripts/test_postgres.py` | 176 passed, 0 skipped (9.95 s) |
| `npm --prefix frontend run test:integration` | 28 passed, 0 skipped (36.1 s) |
| `npm --prefix frontend run typecheck` and `npm --prefix frontend run build` | Passed |
| `pip check` and `npm --prefix frontend ls --depth=0` | Passed |
| Git ignore and frontend storage check | Local configuration, database, assets, results and dependencies ignored. Source search found no provider-key setting or browser persistent-storage access. |

The browser suite exercised actual archive filters, pagination, an empty date range, historical forecast with an exact observed target, CPU image screening, the existing Open-Meteo forecast path, tomato exposure, both selling modes, research citations, reviewed schemes, and local multi-turn chat. It also checked assistant reset, navigation with an active conversation and the five-field screening handoff. Simulated HTTP outages, a timeout, stale exposure and invalid responses were exercised separately.

The Pune tomato archive returned **₹1,100 per quintal** from **4 November 2025**. The approved Pune (Pimpri) tomato, Local, FAQ one-day replay predicted **₹3,750 per quintal** from the **6 October 2024** origin. The exact **7 October 2024** archive target was **₹3,500 per quintal**. Both figures came from existing local endpoints. The replay shows held-out errors, archive links and missing interval calibration.

**Responsive and basic accessibility.** Checked each workspace for page-wide overflow at 360, 390, 768, 1280 and 1440 px. Verified keyboard skip navigation, current-page indication, browser back and forward, labeled controls, a 44 px mobile navigation control, focusable price table, chart accessible names and loading announcements. Measured shared text contrast against its surface at 12.99:1 for body copy, 6.45:1 for supporting copy and 8.67:1 for primary button labels. These are targeted checks. A full assistive-technology audit and additional browser/device runs remain in the backlog.

**Rendered review.** Inspected Overview at 360, 768 and 1440 px plus the mobile price chart and leaf result, tablet conversation and weather, mobile selling results, and desktop replay. The review identified a truncated native replay option, repeated assistant headings and a skip-link capture issue. The selected replay series now wraps under the controls, the assistant panel is titled Conversation and the skip link is visually clipped until focus. Screenshots are produced under the ignored `frontend/test-results/` directory.

**Build and startup.** The production entry decreased from approximately 262.94 kB to 228.69 kB of uncompressed JavaScript, a 13.0% decrease. Its gzip size is approximately 72.1 kB. CSS is approximately 17.3 kB versus 15.2 kB before Stage 10. Feature modules load on first visit, so the entry size excludes those modules. The Overview browser check observed the health request and zero agricultural API requests on startup. No load-time improvement is inferred from byte size alone.

The first browser run exposed three regressions. Two market tests could not select the lower-case archive commodity label. Chat reset cleared the log but the empty log had been removed from the accessibility tree. The commodity is now displayed with an initial capital, and the log remains available after reset. A subsequent run logged an isolated Windows loopback connection reset while the browser assertions passed. [Architecture](FRONTEND_ARCHITECTURE.md) · [Journeys](FRONTEND_USER_JOURNEYS.md)
