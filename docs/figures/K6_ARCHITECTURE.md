# Architecture atlas · K.6

All endpoints shown are local. External publication, current feeds and generation are disabled. Each diagram describes the implemented path. The synthetic registration override is excluded from the default topology.

## 1 · System overview

```mermaid
flowchart LR
  User[Farmer on local browser] --> UI[React]
  UI --> Web[NGINX]
  Web --> API[FastAPI]
  API --> DB[(PostgreSQL)]
  API --> Models[Read-only artifacts]
  Scripts[Offline evaluation scripts] --> Evidence[Protected snapshots]
  Evidence --> Operator[Offline operator viewer]
  Scripts --> Restore[(Isolated restore)]
```

## 2 · Request and ownership

```mermaid
sequenceDiagram
  actor Farmer
  participant React
  participant NGINX
  participant FastAPI
  participant PostgreSQL
  Farmer->>React: Select an owned crop cycle
  React->>NGINX: HTTPS request with session
  NGINX->>FastAPI: Restricted proxy
  FastAPI->>PostgreSQL: Validate session and bind owner
  PostgreSQL-->>FastAPI: Scoped rows or no match
  FastAPI-->>NGINX: Typed result or denial
  NGINX-->>React: Response with security headers
  React-->>Farmer: Summary or recovery prompt
```

## 3 · Research screening

```mermaid
flowchart LR
  Input[Image and optional crop] --> Limits{Size and decode checks}
  Limits -->|Reject| Retry[Retake or unavailable]
  Limits -->|Pass| Quality[Photo quality checks]
  Quality --> Model[Checksum-verified CPU model]
  Model --> Gate{Confidence and crop checks}
  Gate -->|Abstain| Retry
  Gate -->|Accept| Label[Research label and limitations]
```

## 4 · Price modelling

```mermaid
flowchart TD
  Archive[(Historical observations)] --> S[Exact commodity / market / variety / grade]
  S --> Split[Chronological training, calibration, test]
  Split --> Models[Last price and challenger backtests]
  Models --> Eval[Errors and interval coverage]
  S --> Request[Historical origin and horizon]
  Request --> Replay[Verified replay artifacts]
  Replay --> Chart[Historical result and provenance]
  Future[Live request] --> Denied[Unavailable]
```

## 5 · Agricultural retrieval

```mermaid
flowchart LR
  Approved[Reviewed documents] --> Chunks[Passages and metadata]
  Chunks --> Index[(FAISS bytes and ID map)]
  Query[Question and scope] --> Embed[Local embeddings]
  Embed --> Search[Search and scope filters]
  Index --> Search
  Search --> Verify{Citation and applicability checks}
  Verify -->|Sufficient| Result[Evidence with sources]
  Verify -->|Insufficient| Refuse[Abstain or clarify]
```

## 6 · Farm Action Center

```mermaid
flowchart TD
  Prompt[Question and selection] --> Route[Deterministic intent router]
  Route --> Bind[Bind authorized context]
  Bind --> Graph[Validate specialist dependencies]
  Graph --> Pool[Bounded read-only tasks]
  Pool --> Complete[Results and evidence]
  Pool --> Partial[Timeout or failed tasks]
  Cancel[Cancellation] --> Pool
  Complete --> Summary[Structured review]
  Partial --> Summary
```

## 7 · Farm relationships

Logical associations, with ownership enforced on private operations.

```mermaid
erDiagram
  ACCOUNT ||--o{ SESSION : authorizes
  ACCOUNT ||--o{ FARM : owns
  FARM ||--o{ PLOT : contains
  PLOT ||--o{ CYCLE : supports
  CYCLE ||--o{ BUDGET_VERSION : allocates
  CYCLE ||--o{ EXPENSE : costs
  CYCLE ||--o{ INVENTORY_EVENT : changes
  CYCLE ||--o{ SALE : records
  SALE ||--o{ PAYMENT : collects
  PAYMENT ||--o| PAYMENT_REVERSAL : reverses
  CYCLE ||--o{ OBSERVATION : monitors
  CYCLE ||--o{ IRRIGATION : logs
  CYCLE ||--o{ DAMAGE_EVENT : documents
```

## 8 · Decisions and ledger

```mermaid
flowchart LR
  Manual[Entered quantities and costs] --> Scenario[What-if inputs]
  Archive[Dated market reference] --> Scenario
  Ledger[(Owned inventory and costs)] --> Scenario
  Scenario --> Allocation[Capacity and transport constraints]
  Scenario --> Profit[Budget and profit comparison]
  Allocation --> Review[Unsaved result and assumptions]
  Profit --> Review
  Explicit[Separate confirmed sale] --> Ledger
```

## 9 · Actual local deployment

```mermaid
flowchart TD
  Browser[Host loopback] --> Tunnel[Temporary local verification tunnel]
  subgraph Docker[Internal Linux network and shared namespace]
    Gateway[Non-root NGINX 18443] --> Backend[CPU API 18130]
    Backend --> PG[PostgreSQL 55439]
    PG --> Volume[(Disposable labelled volume)]
    Package[Read-only release volume] --> Backend
    Static[RC1 assets] --> Gateway
  end
  Tunnel --> Gateway
```

## 10 · Local disaster recovery

```mermaid
flowchart LR
  DB[(Isolated primary)] --> Dump[Logical dump]
  Package[Sealed package] --> Archive[Encrypted local archive]
  Dump --> Archive
  Archive --> Verify{Authenticate and check hashes}
  Verify -->|Fail| Stop[Reject]
  Verify -->|Pass| New[(Fresh cluster and roles)]
  DB --> Before[39 table fingerprints]
  New --> Compare[Compare before login]
  Before --> Compare
  Compare --> Login[Synthetic account verification]
```

