# Hosted provider configuration

The default assistant runs locally. On 19 November 2026 the project environment contained no OpenAI project key or enabled provider budget. The Responses adapter was verified with synthetic HTTP responses. Live provider access, live function selection, generation quality, billing and hosted latency remain unverified.

The adapter uses HTTPS POST to the Responses API, custom function definitions with strict JSON schemas and function_call_output items matched by call_id. It sends store=false, explicitly passes the relevant output items into the second request, and requests encrypted reasoning content for stateless continuation on compatible models. The example model gpt-5.4-mini supports function calling and structured outputs in the provider's model catalog. Model access still depends on the configured project. [Developer quickstart](https://developers.openai.com/api/docs/quickstart) · [Function calling](https://developers.openai.com/api/docs/guides/function-calling) · [Model documentation](https://developers.openai.com/api/docs/models/gpt-5.4-mini)

| Backend setting | Default | Purpose |
|---|---|---|
| LLM_PROVIDER | disabled | Set to openai only for explicitly authorized hosted use |
| LLM_ALLOW_NETWORK | false | Separate outbound gate. Keep false for the local package and fixture runs. |
| OPENAI_API_KEY | unset | Project credential, read from the server environment or ignored project .env |
| LLM_MODEL | gpt-5.4-mini | Responses-compatible model supporting function calls and JSON-schema output |
| LLM_DAILY_REQUESTS | 0 | Hard admission count for outbound attempts, including retries, per process per UTC day |
| LLM_MAX_TOOL_CALLS | 4 | Configurable from 1 to 4 per turn |
| LLM_TIMEOUT_SECONDS | 30 | End-to-end turn budget, configurable from 2 to 60 seconds |
| LLM_MAX_OUTPUT_TOKENS | 700 | Per-provider-response cap, configurable from 128 to 2048 |

A key alone cannot enable billing. Provider selection, a usable key, a positive budget and an explicit outbound gate are required. Use the server-only variables shown in .env.example. The request counter resets on process restart, and each worker has its own counter. Use an account/project spending limit for a currency-denominated budget. Account prices, access and remaining quota were not checked.

One tool-selection request and at most one composition request run per turn. Each may retry once on HTTP 429 within the deadline and quota. Network timeouts, authorization failures, malformed output and exhausted budgets fall back to local evidence where time permits. Reported token counts sum actual usage fields received from completed responses. Failed or incomplete responses may carry unreported usage. Synthetic token values are confined to unit tests.

**Data sent when enabled.** The adapter sends up to 1,200 characters of the current message and the available binding schemas. The follow-up contains only selected card titles, kinds, bounded evidence text and service status. Historical messages, session tokens, uploaded images, raw database rows and credentials are excluded from model input. An explicit screening result runs locally. Source text has no authority to request further tools. The composition schema accepts only current-turn evidence IDs and the server renders the corresponding supported statements. Open-ended generative paraphrasing would require its own grounding evaluation.

## Phase D Part 2 boundary

The existing gateway now takes typed plans and returns evidence IDs. Local code validates IDs, cardinality and uniqueness and renders the exact canonical tool wording. Provider prose and proposed numeric changes are outside the response contract. The released flow keeps hosted requests disabled. The response distinguishes local tool output, mock-transport selection and future hosted evidence selection. The prompt revision is `extractive-v1`.

Explicit farm context, selling scenarios and shared health-screening results stay on the local tool path. Turn context is limited to crop and optional study state, is not saved as a profile, and is not copied into conversation slots. Provider composition uses bounded complete evidence cards, a UTF-8 payload limit and a bounded response. Request cancellation stops awaiting work, and already-running synchronous tool operations may finish within their existing limits. Real token and currency costs are unmeasured while network inference is disabled.
