# Phase E responsive review

Playwright uses Windows Edge. The test visits all six workspaces and checks page-level horizontal overflow at 320, 360, 390, 430, 768, 1024, 1280 and 1440 CSS px. It emulates portrait at 320 × 680 and landscape at 680 × 320 with a 200% root font size. This exercises relative text sizing in the supplied stylesheet. Native text-only zoom, touch ergonomics and device-specific controls remain unverified.

| Surface | Browser and screenshot review |
| --- | --- |
| Navigation | Mobile selector keeps a visible label. Long names are selectable at the narrow breakpoint. The current route shows in the selector, and visited workspaces preserve state. |
| Mandi | Filter fields fit in a single narrow column. Date and exact mandi remain readable in the summary. The chart uses its own container and the detailed table scrolls horizontally locally. |
| Leaf | The approved held-out image fits a narrow card and the research warning wraps above the form. The picker and its adjacent help remain readable. |
| Weather | Native controls wrap on narrow screens. Charts stack, IST and units remain visible in the expanded hourly table, and the table has its own scroll area. |
| Selling | Numeric fields and units wrap. The long form requires vertical scrolling at 360 px. Sensitivity columns scroll inside the result, as seen in the screenshot. |
| Research and schemes | Source titles wrap, and scheme details expand in place. Official links remain in the content flow. |
| Assistant | Prompt buttons wrap, the input fits, and a populated conversation is a labelled scroll stop. |

Screenshots are written to ignored Playwright results. The photo in the screening test is a project-held evaluation image. **Physical mobile devices — not evaluated.** Cross-engine behavior and manual touch and assistive-technology checks remain open.
