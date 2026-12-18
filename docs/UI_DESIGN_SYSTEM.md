# Dashboard design system

| Token | Value or use |
|---|---|
| Page and card surfaces | `#f5f7f2` page, `#ffffff` card and `#edf4e8` evidence or selected state |
| Primary action and hero | `#1f553b` primary green and `#173e2d` deep green |
| Text | `#1b3027` ink, `#4f6357` supporting text |
| Borders and focus | `#d7e0d5` panel border, `#738877` form-control border, `#956013` 3 px focus outline |
| Spacing | 16 px default gap, 14 px card radius, fluid panel padding of 15–27 px |
| Type | Inter if installed, Segoe UI and system sans-serif fallbacks. Base body uses 1 rem. Main and section headings scale within bounded sizes. |
| Controls | Labeled native controls, 44 px minimum form-control height, text labels for every data mode and result state |

The shell uses a side navigation above 820 px and a compact select below that width. Overview tiles run in three, two or one columns as space allows. A linked heading makes each tile a single navigation target. Feature panels share surfaces, headings, input styling, result cards and focus treatment. Primary actions use white text on green. Secondary actions use pale surfaces and dark labels. Source links have underlines, and long text can wrap. Placeholders use the supporting text color. Keyboard focus on main is drawn around the workspace heading. Existing labeled native disclosure controls keep leaf-screening limitations, scheme details and exact weather values available without custom dialogs.

Charts have accessible date or value ranges and companion tables. Mandi points represent individual observations and use the actual observation date on the x-axis. The chart describes the current record page and does not interpolate prices. Tables can scroll within labeled keyboard-focusable regions. Historical, hypothetical, research-only, and tool-assisted states are communicated with words in addition to color.
