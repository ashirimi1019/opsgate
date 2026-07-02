# Architecture

OpsGate separates the control plane, worker, data layer, and UI so AI output cannot directly mutate business state.

## Components

- React UI: shows approval queue, card details, receipt state, and chat tool runs.
- FastAPI control plane: owns routing, approvals, queue transitions, and API responses.
- Postgres/pgvector: stores entities, jobs, approval cards, receipts, audit rows, and retrieval data.
- Worker: claims queued jobs and posts schema-shaped results back to the control plane.
- Tool registry: finite catalog of allowed capabilities with risk classes.

## Data Flow

```mermaid
sequenceDiagram
    participant Operator
    participant UI
    participant API
    participant DB
    participant Worker

    Operator->>UI: Ask or review card
    UI->>API: POST /assistant/ask or /approvals/:id/approve
    API->>DB: Read registered state
    API->>DB: Write approval decision or receipt
    Worker->>API: Claim queued job
    Worker->>API: Post validated result
    API->>DB: Store result on assistant job
```

## Control Boundaries

- Unknown tools fail closed.
- Draft tools produce watermarked output and do not send or mutate.
- Proposed actions become approval cards.
- Approved actions write immutable receipts.
- Transaction status changes require fresh decision evidence in Postgres.
- Receipts and audit rows reject update/delete at the database layer.

## Worker Boundary

The worker is outbound-only. It does not import tool execution modules, does not call registered tools, and does not write business tables. Its allowed operations are claim job, build result, and complete job.

## Degraded Mode

The UI and assistant routes keep deterministic fallback behavior so the system remains inspectable without API keys or a local model.
