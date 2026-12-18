# Market and financial integration

The owner-validated market context route projects the selected crop cycle's recorded cultivation and selling expenses, remaining budget, available saleable kilograms, gross sales, outstanding payments and the remaining-stock break-even basis. It uses the existing financial summary, Decimal calculations and protected database session. Buyer names, notes and other profile or ledger fields are outside the response.

The workspace links to My Farm for a selected cycle and to the existing selling tool for manually entered assumptions. When a farmer runs a profitability scenario in My Farm, the scenario uses the submitted selling price, expected stock and costs. These results are read-only and carry their existing manually entered provenance. Archive comparisons, the unavailable price outlook and research results never populate a price or change a ledger entry.

The original local database remains on revision `0004`, pending the separate operator authorization for `0005`. Financial context works in the isolated `0005) package. The forecast research and archive routes work independently of that migration. [Financial rules](FARM_FINANCIAL_CALCULATION_RULES.md)
