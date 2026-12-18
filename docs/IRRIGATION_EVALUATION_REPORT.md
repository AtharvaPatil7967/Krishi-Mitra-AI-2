# Irrigation development evaluation

The cases exercise synthetic arithmetic and software constraints using fixed reference inputs. They provide no agronomic validation of the entered coefficients, field moisture or effectiveness.

| Reference case | Independently computed expectation |
|---|---|
| One acre, ET₀ 4 mm/day, Kc 1.2, two days | Crop depth 9.6 mm and crop use 38,849.82165504 L |
| Three mm effective rain, zero prior net irrigation | Net requirement 26,709.25238784 L |
| 75% efficiency and 30 m³ supply | Gross 35,612.33651712 L and shortfall 5,612.33651712 L |
| ₹12.50/m³, ₹10 electricity, ₹20 labour, ₹400 budget | Estimated ₹475.15 and budget gap ₹75.15 |
| Daily bucket with starting water 5 mm and limit 6 mm | Total overflow 6 mm, supplemental net 3 mm and zero final water |
| 1,000 m² and 75% efficiency for the daily bucket case | Gross 4,000 L and shortfall 4,000 L with an explicitly entered zero supply |
| Missing ET₀ or an invalid coefficient, efficiency or unit | Unknown dependent estimates or HTTP 422 for invalid inputs |
| High credited rainfall | Zero net and gross demand under the entered period assumptions |

The PostgreSQL checks exercise the ledger and operating record boundaries. Water and finance previews leave existing records unchanged. Estimates preserve null values and distinguish unavailable costs or budget from zero. No estimate is automatically recorded as an irrigation event.

See the [Phase H execution report](ENHANCEMENT_H_EXECUTION_REPORT.md) for actual suite and package benchmark results.
