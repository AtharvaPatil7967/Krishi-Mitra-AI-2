# Final API compatibility

scripts/k4_verify.py --k5 --k6 verified 91 paths. It compared the full current generated OpenAPI object against docs/openapi.json and compared each historical path definition to the verified prior package e7b941e08c494c8f8cbc40ff04b97d38. No path differences. K.6 changes client loading and evaluation tooling. No backend source change or migration was needed.

|Probe|Observed contract|
|---|---|
|Historical forecast, live request|200 with dated evidence, 503 unavailable|
|Latest reported official prices|503 unavailable|
|Unknown route and private evaluation probes|404|
|Untrusted Host / public registration|421 / 403|
|Oversize auth and disease requests|413|
|Revoked session|401|
|Planner pressure|200 and bounded 429|
|Upstream interruption / DB interruption / timeout|502 / 503 / 504|

Authentication, owner filtering, money and quantity arithmetic, evidence export, dates, abstention, cancellation and malformed input were also exercised in the regression suites. Schema identity alone cannot prove all possible client-visible semantics. Preserve the original path artifact and rerun comparisons after contract changes.
