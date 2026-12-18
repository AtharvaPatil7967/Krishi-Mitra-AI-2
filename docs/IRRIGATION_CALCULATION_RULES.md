# Irrigation calculation rules

The engine uses Decimal arithmetic at 45 digits of working precision. The interface displays litres, cubic metres, rupees and entered units explicitly.

| Quantity | Rule |
|---|---|
| Area | 1 acre = 4,046.8564224 m². 1 hectare = 10,000 m². |
| Volume | 1 m³ = 1,000 L. 1 mm over 1 m² = 1 L. |
| Crop evapotranspiration | ETc depth = daily ET₀ × entered Kc × planning days. |
| Period-credit net demand | max(0, (ETc depth − effective rain) × area − net applied litres). |
| Gross demand | Net required litres ÷ (entered efficiency percent ÷ 100). |
| Shortfall | max(0, gross demand − available litres), when both values are known. |
| Cost | Gross demand in cubic metres × entered unit rate, rounded to paise, plus electricity, fuel, labour and other entered costs. |
| Budget | max(0, estimated cost − entered budget or nonnegative recorded remaining funds), when both are known. |

The optional daily root-zone balance adds credited rain and net irrigation to measured or assumed initial storage. It counts overflow above entered capacity, then subtracts daily ETc. Storage is floored at zero and any deficit contributes to supplemental net demand. It omits separate runoff, drainage, deep percolation, capillary supply, changing coefficients, soil-layer dynamics and validated irrigation scheduling. The API accepts separate daily credits. The initial mobile form supports repeated daily credits over the scenario.

Zero rain, prior net irrigation, water availability or cost must be entered when zero is known. Zero or greater than 100% efficiency is invalid. Unavailable and invalid values have distinct states. Water volumes and shortfalls carry their numerical assumptions alongside the result. No local Kc schedule, field moisture threshold or automatic irrigation decision is built in.
