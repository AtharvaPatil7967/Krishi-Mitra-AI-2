# Shared delivery simulation

Market and the multi-mandi planner load the same optional React form. The public POST /api/v1/decisions/collective-selling accepts manual participants. The farm endpoint /api/v1/farm/collective-selling/{farm_id}/{plot_id}/{cycle_id} reads the owner's selected cycle under a repeatable-read transaction, validates its crop and substitutes all available kilograms for the first lot. Other participants remain manual. Neither endpoint saves a scenario.

The service reuses the planner's quantity, date, currency and percent constraints and the finance inventory calculation. A common destination, intersecting dates and an explicit compatibility assumption for mixed produce are required. Users supply trip and participant costs. The result includes vehicle loads, total and per-person impacts and a +10% fixed charge sensitivity case. No matching, booking, settlement, routing or stock reservation occurs.

