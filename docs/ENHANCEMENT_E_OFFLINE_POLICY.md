# Phase E offline and cache policy

Krishi Mitra AI requires access to its local application and, for weather, a reachable or already available provider forecast according to the existing freshness policy. A failed feature request checks browser offline state separately from API errors. Overview verifies application health. A method-specific provider error stays in the relevant workspace.

| Resource | Handling |
| --- | --- |
| App shell and versioned static assets | Normal browser HTTP behavior under the existing server. Workspaces load on demand. |
| Archived prices and non-sensitive metadata | Fetch through the API with the existing no-store request policy. Label archive dates independently of connectivity. A mounted workspace can retain its in-memory result until inputs change or the page reloads. |
| Weather | The server's established dated snapshots and expiry apply. The browser suppresses stale exposure alerts. Forecast timestamps and provider status remain visible. |
| Photos and previews | Hold the selected file and object URL in the page. Revoke the old preview URL when the selection changes or the workspace unmounts. The existing upload endpoint applies the existing temporary processing limits. |
| Assistant | Keep session capabilities, input and chat in React memory during the visit. Reset discards the local context and asks the server to reset it. Existing server expiry covers unreachable resets. |
| Private data | Keep database credentials, hosted keys and operator evidence outside browser persistence and public assets. Operator reports stay in protected local storage with an offline content policy. |

The current scope has no service worker or supported offline-first workflow. A failed request requires a user-controlled retry. Reconnecting alone sends no automatic replay of an upload, question or calculation. [Network checks](ENHANCEMENT_E_NETWORK_TESTS.md)
