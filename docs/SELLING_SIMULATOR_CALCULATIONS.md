# Selling calculations

Prices are INR per quintal. Quantity accepts quintals or kilograms, with 100 kg per quintal. Every cost is an explicit total in INR for the scenario. Storage charges and losses apply only to Sell Later. The user enters any other costs separately for each scenario and supplies zero when an expense does not apply.

| Output | Calculation |
|---|---|
| Remaining quantity | Original quantity in quintals × (1 − storage loss percent / 100) |
| Sell Now gross | Original quantity × starting price |
| Sell Later gross | Remaining quantity × future price |
| Sell Now net | Sell Now gross minus immediate transport and other costs |
| Sell Later net | Sell Later gross minus later transport, total storage and later other costs |
| Difference | Sell Later net minus Sell Now net |
| Break-even future price | (Sell Now net + total Sell Later costs) / remaining quantity |

A positive difference favors the later scenario under the assumptions. A negative difference favors the immediate scenario. Zero means a tie. Net proceeds include only entered costs. At 100% quantity loss the future gross is zero, costs still apply, and the break-even price is unavailable. A negative algebraic break-even means the later scenario leads at every admissible price.

Inputs allow up to four decimal places. Quantity has at most nine integer digits and each assumed price or cost at most twelve. Loss can range from 0% to 100% inclusive. Storage duration is a whole number of calendar days from 1 to 365, with narrower historical limits enforced by the registry. Calculation uses a 50-digit local Decimal context and compares unrounded amounts. The API returns exact finite result amounts as decimal strings and rounds break-even to the nearest paise, half up. The UI displays money to the nearest paise, so very small nonzero differences can display as zero while retaining their mathematical direction.

Sensitivity varies only the future price by −10%, −5%, 0%, +5% and +10%. Quantity, loss and costs stay fixed. Users can enter another loss assumption and compare again. These illustrative cases carry no calibrated prediction interval or probability.

## Hypothetical verification fixture

With 100 quintals, prices of ₹2,000 and ₹2,200 per quintal, 5% loss, ₹10,000 in storage, transport of ₹4,000 and ₹5,000, and zero other costs, the remaining quantity is 95 quintals. Gross proceeds are ₹2,00,000 and ₹2,09,000. Net proceeds are ₹1,96,000 and ₹1,94,000. The immediate scenario leads by ₹2,000 and the break-even future price is approximately ₹2,221.05 per quintal. All inputs in this example are hypothetical.

