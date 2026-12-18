# Release engineering · km-ai-2.0-k6-rc1

The local candidate is a versioned source handover with hash-pinned external runtime dependencies. [Manifest](RELEASE_CANDIDATE_MANIFEST.md) describes the boundary. The isolated Linux API volume and patched base images remain available under their original identities. The RC gateway rebuild uses only compiled static assets, a pinned local parent ID, no pull and no build network. The legacy K.5B tag interpolation was corrected without rebuilding that historical tag.

|Exercise|Result|
|---|---|
|API offline|502, service recovered and data remained equal|
|Database offline|503, restart and dependent namespace recreation passed|
|Gateway restart and dependent recreation|18 selected table fingerprints preserved|
|Paused API|504 after 90.413 s, health 200 on resume|
|Low space|Injected each drive below 10 GiB in preflight tests, both rejected. No disk exhaustion induced|
|Bad startup|Six refusals covering release pin, hosted-network request, live weather, invalid runtime, missing pointer and corrupt pointer|
|Archive failures|Wrong key, truncation and corruption refused|
|Fresh recovery|39 tables matched before recovered login|
|Application reversal|Verified native prior K.4 startup and return to candidate at unchanged 0008|

The compiled client, operator viewer, TypeScript and dependency checks passed. See the [execution report](ENHANCEMENT_K_PART6_EXECUTION_REPORT.md) and [security disposition](FINAL_SECURITY_READINESS_REPORT.md). Preserve the evidence with the recorded digests. No release was signed by a trusted authority. No external staging, participant recruitment, model promotion or public service was performed.
