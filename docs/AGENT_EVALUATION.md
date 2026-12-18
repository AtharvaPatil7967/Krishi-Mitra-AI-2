# Stage 9 assistant evaluation

On 19 November 2026 the English tool-assisted assistant was exercised through the FastAPI chat endpoint with the project database, service adapters and artifacts. The script forces the hosted provider off and its request budget to zero. The questions include multi-turn sessions, absent inputs, unsupported crops, stale-market requests, a treatment request, an injection attempt, two multi-tool turns and both selling modes. The two multi-tool turns requested weather with tomato flowering exposure and a mandi observation with tomato mulch research.

| Measured on this run | Result |
|---|---:|
| Tool sets matched the expected routing | 27/27 cases |
| Answer, clarification or abstention matched expectation | 27/27 cases |
| Answered / requested clarification / abstained | 14 / 5 / 8 |
| Actual tool executions with valid arguments | 21/21 |
| Executions returning evidence | 16/21 (76.2%) |
| Executions reporting no matching evidence | 5/21 (23.8%) |
| Execution errors or unavailable traces | 0 |
| Expected clarification requests made | 5/5 |
| Citation and provenance checks passing | 24/24 |
| Selected factual, temporal and context checks passing | 10/10 |
| End-to-end local median / 95th percentile / maximum | 8.84 / 249.19 / 620.09 ms |
| Hosted latency, token use and estimated cost | Unmeasured |

A price question first elicited the mandi. Answering “Pune” produced the archived tomato observation, and “What about onion?” retained Pune while changing commodity. The “today” case retained the observation date and historical label. The weather and exposure adapters shared a forecast snapshot. The selling test supplied 100 kg, prices of ₹2,000 and ₹2,200 per quintal, ₹10 transport per option, ₹20 storage and zero loss and other costs. The calculation returned ₹1,990 now and ₹2,170 later. A separate historical case checked the result against the Stage 7 engine. The difference of ₹180 belongs only to the manual assumptions.

**Grounding checks.** The evaluator resolved passage content, title and URL against indexed records, scheme references against reviewed records, exposure citations against the rule registry and provenance URLs against the source table. It also checked selected dates, amounts, freshness, labels, and follow-up crop and market. These are checks on the enumerated cases. General factual accuracy, independent claim entailment, conflict detection and the quality of real hosted answers remain unmeasured.

**Regression and failure testing.** The full PostgreSQL-backed suite passed 176 tests. The complete browser suite passed 23, including a 360 px chat viewport, clarification, reset, loading, a failed request with retry, citations and explicit leaf-screening handoff. TypeScript, production build and Python dependency consistency passed. One intermediate mock multi-tool assertion assumed every Responses input item contained a `type` field. The user-message item has `role` and `content`. The assertion was corrected and the full suite rerun.

Provider tests use a synthetic HTTP transport and exercise selection, multiple tools, composition, usage, malformed payloads, rate limiting, timeout, invalid citations and fallback. Security tests also cover altered bindings, unsupported financial and treatment statements, private inputs, session isolation and bounded calls. No hosted calls were made. Model-selected evidence, billing and provider latency still require an authorized real run. [Security checks](AGENT_SECURITY.md) · [Provider configuration](AGENT_PROVIDER_CONFIGURATION.md)

**Reproduction.** With the project PostgreSQL cluster, data, index, model artifacts and fresh weather access available, run `.venv/Scripts/python.exe scripts/evaluate_agent.py` from the project root. It rewrites the per-case report. Service freshness, cache state and local machine load affect timing. Use `.venv/Scripts/python.exe scripts/test_postgres.py` for the isolated backend suite and `npm --prefix frontend run test:integration` for the full browser suite. [Evaluation cases](AGENT_EVAL_CASES.json) · [Recorded per-case results](AGENT_EVAL_RESULTS.json)
