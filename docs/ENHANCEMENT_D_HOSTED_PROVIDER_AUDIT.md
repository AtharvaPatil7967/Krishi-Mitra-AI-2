# Phase D hosted Responses audit

**ACTUAL HOSTED PROVIDER — NOT EVALUATED.** Hosted mode remains disabled with a zero request budget. No account/model access, price quote, API credit, billing behavior or actual retention configuration was checked.

| Area | Code and documentation review |
|---|---|
| Endpoint and model | Fixed HTTPS POST /v1/responses. The model catalog lists GPT-5.4 mini with function calling and structured outputs. Keep the configured example and confirm exact model availability and approved snapshot before a real run. |
| Tools and output | Response function definitions use strict schemas with required properties and additionalProperties false. Each tool is bound to a server-owned plan. Responses uses call_id on function_call_output. The adapter uses text.format with a strict evidence-ID schema. Local code renders the resolved cards. |
| Continuation | App reconstructs relevant items rather than depending on a stored provider conversation. store=false and encrypted reasoning continuation are documented. |
| Data treatment | store=false controls application state and does not independently guarantee zero provider retention. The published data-controls table lists up to 30 days of default abuse-monitoring retention and separate eligibility/limitations for reduced retention. Verify actual project controls before sharing data. |
| Operational bounds | Bounded deadline, initial request limit and one 429 retry. Output token maximum per request. Only returned usage fields contribute to the token display. Failed delivery or incomplete usage may still affect cost. Quotas are process-local and reset on restart. |

For a later approved actual run, freeze eight redacted questions spanning single and multiple tools, follow-up context, missing inputs, support/abstention, conflict and relevant source evidence. Include fixed argument and citation expectations. Use a separately approved model snapshot and project and at most eight turns with an overall cap of 32 actual HTTP attempts including retries. Before approval calculate the ceiling from bounded input and maximum output tokens at verified rates, configure a provider-side spending ceiling and record currency and evaluator. Mask identity/credentials and exclude unapproved source excerpts. Stop on unexpected disclosure, exhausted budgets or schema failures. The existing mock-only suites cover the transport boundary, malformed responses, refusal, invalid evidence, rate limits and accounting. Their results establish implementation behavior only.

[Function calling](https://developers.openai.com/api/docs/guides/function-calling) · [Responses migration](https://developers.openai.com/api/docs/guides/migrate-to-responses) · [Provider data controls](https://developers.openai.com/api/docs/guides/your-data) · [Model catalog](https://developers.openai.com/api/docs/models/gpt-5.4-mini)
