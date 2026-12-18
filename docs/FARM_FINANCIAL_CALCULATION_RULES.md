# Financial calculation rules

The ledger uses PostgreSQL NUMERIC and Python Decimal. The currency is INR. Money input supports up to two meaningful decimal places and quantity input up to six. One quintal equals exactly 100 kg. Prices state a separate per-kg or per-quintal unit. A sale multiplies the converted quantity by the manual entered price, then rounds gross once to the nearest paisa, half up. Totals add booked amounts. Break-even rates round upwards to a paisa and display per unit. Other displayed ratios round half up to two decimals.

| Metric | Calculation |
|---|---|
| Recorded expenses | Sum of the latest effective version of each expense. Reversed versions contribute zero. |
| Selling expenses | Storage, transportation, market charges and other selling categories. Sale-entered charges create ordinary expense rows, and a selected existing cost keeps its single logical expense identity. |
| Cultivation expenses | Recorded expenses minus selling expenses. |
| Net sales proceeds | Recorded gross sales minus all recorded selling expenses, including standalone selling costs. |
| Recorded profit or loss | Gross sales less all recorded expenses. This interim cash-independent balance assigns no value to unsold produce. |
| Receivables and cash flow | Gross sales less non-reversed buyer payments. Cash flow uses those payments less expenses explicitly dated as fully paid. |
| Budget monitoring | Current allocation minus recorded expenses. Utilization uses recorded expenses divided by current allocation. Estimates remain separate. Exceeding the budget triggers a local alert and the ledger still accepts real costs. |
| Inventory | Opening stock plus saleable harvest less recorded losses and sold weight. Damaged harvest reduces saleable harvest. |
| Production cost and ROI | Cultivation costs divided by saleable harvested kg, and interim profit divided by total recorded expenses. ROI is a percent. |
| Break-even and recovery | Recorded expenses divided by saleable harvest plus opening stock less recorded losses. Recovery uses positive unrecovered expenses after gross sales and divides them by recorded stock still available. |

Unavailable denominators return null. Missing costs and unpaid sales stay visible as separate facts. Zero allocation has no utilization percentage. Budget alerts derive from the latest totals and appear once per condition. Dates use the calendar in India. Stock and sales must be dated on or after sowing and no later than today. Sale and loss checks enforce nonnegative stock at every subsequent day, including when recording a backdated event. Events on the same date net at day level.

A profitability scenario uses manually supplied cultivation, selling and storage costs, quantity before loss, loss percentage and price. Its sensitivity varies price, yield or cost independently by 10% in both directions. Scenario cost and estimated gross use paisa precision. Recovery uses the greater of zero and recorded expenses minus recorded gross revenue plus the entered incremental selling cost. It uses available recorded inventory and the selected price unit. When that inventory is zero, the recovery rate is unavailable. The scenario has no scheduled or autonomous actions. 
