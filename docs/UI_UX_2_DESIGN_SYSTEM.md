# Farmer Experience 2.0 design system

The shell uses evergreen, crop green, cream and harvest gold with dark text. A compact desktop sidebar pairs with five touch-oriented destinations on smaller screens. The home uses a short task grid, season navigation and independently sourced private summaries. The decorative farm landscape uses local CSS geometry and stops at the edge of the welcome card.

| Token | Role |
|---|---|
| `--green`, `--green-dark`, `--gold` | Primary controls, text links and key actions |
| `--surface`, `--soft`, `--line` | Work surfaces, secondary controls and outlines |
| `--focus`, `--control-border` | Keyboard focus and form input boundaries |
| `--radius`, `--elevation` | Card and panel radius and hierarchy |
| `--motion-short` | Brief arrival or update feedback when motion is allowed |

Use system Aptos or Segoe UI for Latin. The Devanagari locales use installed Nirmala UI and Mangal with platform fallbacks. Pages make no font or image service requests. The design keeps native inputs, charts with accessible labels and tables, disclosure widgets and dialogs. Each browser action is paired with text and visible focus. Styles live in `frontend/src/farmer-experience.css` and the existing feature stylesheets.
