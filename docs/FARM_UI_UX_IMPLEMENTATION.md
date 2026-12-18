# My Farm user experience

Open **My Farm** from the existing workspace navigation or use `/#farm` on the loopback site. Register or sign in, save the profile and preferred language, register a farm and plot, then optionally add a crop cycle. Use Back to revisit an earlier step, and review saved records before opening the dashboard. The interface confirms a save after the server responds. Draft changes stay in component state. Saved records persist in PostgreSQL and are available at the next login.

The dashboard displays the farmer's name, active recorded land, plot count, current and completed crop cycles, farmer-reported stage, sowing date and age. It supports adding, editing, completing and archiving as applicable. Nested lists distinguish archived records and provide an empty state. Mobile layouts wrap without horizontal scrolling, form controls have visible text labels, and asynchronous save state is announced. Keyboard focus remains visible and reduced-motion preferences suppress step, detail, timeline and save transitions. The initial load announces its status and uses a static skeleton. Editing stays inline with expandable summaries and no modal focus trap. English is the UI language. Hindi and Marathi preferences are stored for future independently reviewed localization.

Browser verification uses synthetic records, the Edge Playwright projects and axe checks. Local browser coverage does not establish field usability across devices, slow networks, assistive technologies or languages.

[Execution report](ENHANCEMENT_F_PART1_EXECUTION_REPORT.md)


## Crop-cycle finances

Open a farm and plot and select **Open finances** on a crop cycle. The dashboard shows INR amounts in Indian digit grouping and stock in kg, with original units beside saved entries. Use Budget, Expenses, Harvest and stock, Sales and payments, and Check profitability for the corresponding tasks. The farm totals view adds money across all owned cycles. Financial projections show assumptions and sensitivity in a separate view.

Inline disclosure keeps entry forms and transaction history available on small screens. A validated save confirms the server response, while the same unsuccessful payload can retry with its original request ID. The dashboard uses a static loading skeleton and visible status text, accessible budget and category meters, and text values for every meter. Short metric, transaction and chart transitions respect reduced motion. Keyboard focus moves to the selected workspace heading and returns to its trigger when closed. Payment reversal and expense correction are inline and request a reason.
