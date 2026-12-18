# Agricultural assistant

The assistant serves a single chat endpoint in the existing FastAPI process. React sends the farmer's question and, on follow-ups, a conversation ID and its separate bearer token. Results appear as tool-assisted evidence, clarification, abstention or a hosted extractive composition. The Stage 8 answer service continues to operate independently.

```mermaid
flowchart TD
  UI[React chat] --> API[Validate turn and session]
  API --> B[Extract explicit crop, place, date and assumptions]
  B --> R[Local routing or configured Responses adapter]
  R --> G[Allowlist and Pydantic argument validation]
  G --> S[Existing agricultural services]
  S --> E[Validate result, provenance and evidence cards]
  E --> UI
  E --> H[Optional hosted selection of supported evidence]
  H --> E2[Resolve evidence IDs locally]
  E2 --> UI
```

**Inputs and context.** English routing recognizes market names from the project archive, supported crop aliases, ISO dates, day horizons and labelled cost assumptions. Pune has an existing reviewed coordinate preset. Other weather locations require latitude and longitude. An omitted location triggers clarification. A follow-up can reuse previously supplied fields. A fresh standalone question starts with fresh inputs. Only six prior tool-name tuples, the pending intent and bounded extracted slots are held server-side. The React panel retains the latest twelve turns in memory.

**Planning and execution.** A registry maps eight tool names to specific service adapters and parameter models. A provider function receives an opaque binding to a farmer-supplied request. The server binds and validates the underlying values. A compound question can use several services. Weather and exposure share the same snapshot within a turn, and the existing weather service applies its own freshness check. The assistant does not cache scheme eligibility or personalize an archived price.

**Result contract.** Every execution has a named trace with a status, an optional record ID and structured cards. A card has a semantic kind, readable facts, typed service data serialized to JSON, and the available citations or acquisition provenance. The server resolves any model-selected evidence ID against the current turn. In fallback mode a missing service produces an unavailable trace. Missing facts produce a clarification or abstention.

**Examples verified against local services.**

- “What is the tomato price?” asks for a mandi. “Pune” retrieves a dated observation. “What about onion?” retains Pune and queries onion independently.
- “Weather in Pune and tomato heat risk at flowering” obtains one forecast and applies the activated exposure rules to it.
- “Tell me about potato irrigation” returns a licensed excerpt with its source and study geography.
- A manual comparison can collect missing assumptions across turns. API callers can supply the existing Stage 7 structured scenario for exact historical replay.
- After an actual image upload the user can choose **Discuss this screening result** and send the model/version/label metadata. The assistant checks the supplied summary against supported classes, labels it user-supplied, and explains research limitations. It receives no image.

**Current limits.** English fallback uses explicit patterns and can miss paraphrases, compound references or unfamiliar names. A local session belongs to one worker. Hosted generative performance has not been verified. The scheme catalog, research corpus, price archive, field-screening evidence and forecast replay gate retain their earlier limitations. [Service inventory](AGENT_TOOL_REGISTRY.md) · [Session and provider boundaries](AGENT_SECURITY.md)
