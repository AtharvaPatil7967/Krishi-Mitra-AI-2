# Final system architecture

## A. System overview

```mermaid
flowchart LR
  Farmer[Farmer browser] --> UI[React dashboard]
  UI --> API[One FastAPI application]
  API --> PG[(PostgreSQL)]
  API --> Models[Local CPU model files]
  API --> Weather[Open-Meteo]
  Operator[Operator] --> Report[Private offline evaluation report]
```

FastAPI hosts modular services. The operator reads evaluation snapshots from a private local file.

## B. Browser request

```mermaid
sequenceDiagram
  participant U as React
  participant A as FastAPI boundary
  participant S as Module service
  U->>A: Typed query or upload
  A->>A: Host, size and admission checks
  A->>S: Validated input
  S-->>A: Data, provenance or error
  A-->>U: Result and request identifier
```

The dashboard displays loading, error, empty and unsupported states. Development uses separate ports and the native package serves one origin.

## C. Provenance

```mermaid
flowchart LR
  Pinned[Reviewed source revision] --> Check[Parse and validate]
  Check --> A[Acquisition with checksum]
  Source[(Source records)] --> A
  A --> P[(Price observations)]
  P --> Reply[Prices with source and observation date]
```

A repository query joins the stored observation and acquisition lineage. Acquisition timestamps record when evidence was collected.

## D. Historical forecast

```mermaid
flowchart LR
  Archive[Exact series] --> Past[Features through historical origin]
  Past --> Model[Selected frozen model]
  Registry[Verified registry and replay gate] --> Model
  Model --> Check[Compare inference with saved prediction]
  Check --> Result[Dated prediction and archived actual]
```

The registry limits serving to approved series, origins and horizons. The UI reads the actual comparison from the archive.

## E. Leaf screening

```mermaid
flowchart LR
  Upload[Bounded image upload] --> Decode[Decode and normalize RGB]
  Decode --> Encoder[Frozen MobileNetV3-small]
  Encoder --> Head[Seven-label linear head]
  Head --> Gate[Confidence, image variation and crop checks]
  Gate --> Screen[Research screening or abstention]
```

The CPU model produces an uncalibrated softmax score. The response describes the research limits.

## F. Weather and risk

```mermaid
flowchart LR
  Place[GPS coordinates and days] --> W[Open-Meteo hourly forecast]
  W --> V[Validate units, times and completeness]
  V --> Snapshot[(Dated snapshot)]
  Snapshot --> R[Tomato exposure rules]
  R --> Out[Triggered, not triggered or insufficient]
```

The two active rules evaluate forecast-temperature exposure. Other crops can receive forecasts.

## G. Selling

```mermaid
flowchart LR
  Manual[User assumptions] --> Calc[Decimal calculation]
  Replay[Approved historical price pair] --> Calc
  Costs[Costs, quantity and storage loss] --> Calc
  Calc --> Net[Net proceeds and difference]
  Calc --> Break[Break-even and sensitivity]
```

Both modes compare explicit scenarios in INR. Storage changes the later quantity and costs.

## H. Retrieval

```mermaid
flowchart LR
  Rights[Reviewed licensed abstract] --> Chunks[Sentences and stable offsets]
  Chunks --> Enc[Local tokenizer and embeddings]
  Enc --> IDX[(FAISS and ordered mapping)]
  Question[Search query and filters] --> Rank[Embed, match and rank]
  IDX --> Rank
  Rank --> Cite[Exact excerpt and citation or abstention]
```

Publication stores the serialized index and passage mapping in PostgreSQL. Runtime resolves returned IDs to approved source metadata.

## I. Assistant

```mermaid
flowchart LR
  Turn[Question and session] --> Local[Deterministic intent and context]
  Local --> Validate[Allowlisted typed tools]
  Turn -. optional .-> Hosted[OpenAI Responses adapter - real use unverified]
  Hosted -. proposed calls .-> Validate
  Validate --> Services[Eight internal adapters]
  Services --> Trace[Evidence, clarification or abstention]
```

Context stays in memory. The server validates tool arguments and checks evidence IDs before constructing the response.

## J. Native private rehearsal

```mermaid
flowchart LR
  Restore[Operator restore and manifests] --> PG[(Disposable PostgreSQL loopback cluster)]
  Edge[Local Edge] --> Uni[One loopback Uvicorn worker]
  Uni --> Static[Compiled static directory]
  Uni --> PG
  Uni --> Pack[Verified serving assets]
```

The rehearsal uses a restricted runtime login and serves HTML and API from port 18130. PostgreSQL listens separately on 55439.

## K. Administrative boundaries

```mermaid
flowchart TB
  Public[Farmer interface] --> Gateway[Validated API boundary]
  Gateway --> Runtime[Runtime database privileges]
  Ops[Trusted operator] --> Restore[Backup, restore and migrations]
  Ops --> Eval[Private evaluation folder]
  Restore --> Storage[(Isolated deployment data)]
  Runtime --> Storage
```

Administrative commands run outside the web serving root. The reserved evaluation endpoint returns 501 in the current package. [Deployment security](DEPLOYMENT_SECURITY.md) · [Database and API guide](FINAL_DATABASE_AND_API_GUIDE.md)
