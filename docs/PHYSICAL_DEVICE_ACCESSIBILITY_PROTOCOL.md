# Accessibility and device worksheet · K3-v1

**Physical-device results pending.** Use a separately approved local-only setup. Do not bind the demonstration server to a public interface or enable a tunnel. If safe access to a device is unavailable, mark blocked. No recording, telemetry, microphone or external accessibility service.

Device code ______  OS/browser version ______  RAM class ______  Display ______  Language ______  Input mode ______  Assistive technology ______  Build ______

Run on a low-memory Android phone with a small display and TalkBack, a larger Android handset and a desktop browser with keyboard plus a local screen reader. Use default then largest practical text, 200% desktop zoom and narrow reflow. Repeat English, Hindi and Marathi. Log actual devices separately from Edge viewport emulation.

| Task | Expected observation | Pass / fail / blocked and evidence |
|---|---|---|
| Open home and skip navigation | Logical reading order, one active heading, visible focus | |
| Switch language and reload | Devanagari glyphs remain intact, controls wrap, language announced | |
| Navigate forms using Tab, Shift+Tab, Enter and Space | Labels and units spoken, no inaccessible control or clipped focus | |
| Submit an empty or invalid quantity | Error announced and associated with the field, valid inputs retained | |
| Open a modal then dismiss using Escape and Close | Named dialog, contained focus and return to opener | |
| Compare market and water charts | Text summary and table available, dates, units and status distinguishable without color | |
| Check touch targets with one hand | Aim for 44 CSS pixels, record size and accidental activations | |
| Check contrast and reduced motion | Inspect normal, error, disabled and focus states. Record contrast ratios and motion after preference change | |
| Interrupt a request and retry | Status announced once, prior crop stage retained, no duplicated mutation | |
| Cancel a review and log out | Cancellation announced, no late result replaces it, Back hides records | |

Use the browser tests for controlled 350–400 ms delay, lost connection, retry, offline status and reduced motion. For manual runs use offline emulation during a read request only. Restore the local route and check the submitted fields and one final result. Do not submit real financial entries. Record measured timing, action count, discomfort, severity, workaround and retest result. Browser scans and emulation establish neither physical-device use nor general conformance.

