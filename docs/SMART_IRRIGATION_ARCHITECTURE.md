# Smart irrigation planner

Manual users can compare up to four scenarios, each independently bounded to 31 days. The same arithmetic is available from an owned cycle. An owned request can use recorded crop/plot area, crop and reported stage, optionally a smaller entered area, and either an explicitly entered budget or the remaining recorded seasonal budget. Recorded budget reads use the existing finance service. Water history remains separate.

The planner compares estimated crop use, supplemental net water, gross delivery, available volume and shortfall. Enter provider-independent ET₀ and reviewed or explicitly hypothetical crop coefficients. Enter credited effective rainfall and net applied water once. Field moisture, crop coefficients, infiltration and irrigation efficiency cannot be inferred from district data.

The parcel calculation is an unsaved decision aid. The Weather Agent provides dated weather context. The Irrigation Agent calculates from entered assumptions only. Neither auto-populates fields from the Pune replay. Finance evaluates available spending capacity separately from cash or agronomic suitability. See [calculation rules](IRRIGATION_CALCULATION_RULES.md) and [records](WATER_MANAGEMENT_ARCHITECTURE.md).
