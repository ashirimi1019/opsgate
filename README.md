# OpsGate

AI proposes, humans commit - and the database, not the prompt, enforces it.

OpsGate is a sanitized clean-room skeleton of a private production operations system. It demonstrates a human-gated AI control plane with FastAPI, Postgres/pgvector, a closed-world tool registry, approval cards, immutable receipts, deterministic invoice validation, and a small React UI.

## Quickstart

```bash
docker compose up -d db api ui
make seed
make demo
```

On systems without `make`, use:

```bash
docker compose run --rm api python seed/seed.py
python scripts/check_sanitize.py
docker compose ps
```

Open:

- API: `http://localhost:8000/health`
- UI: `http://localhost:3000`

## Architecture

```mermaid
flowchart LR
    UI["React UI"] --> API["FastAPI control plane"]
    API --> DB[("Postgres + pgvector")]
    API --> Registry["Closed-world tool registry"]
    API --> Cards["Approval cards"]
    Cards --> Receipts["Immutable receipts"]
    Worker["Outbound-only worker"] --> API
    Worker --> LocalModel["Local model or deterministic fallback"]
    DB --> Guardrails["Triggers + SECURITY DEFINER proc"]
```

The assistant can read, draft, propose, or execute only after approval. Forbidden actions are not represented as tools. The worker claims jobs and posts schema-shaped results; it never executes tools or writes business tables.

## Repo Tour

- `api/app/routers/assistant.py` - intent routing to exactly one tool or a menu.
- `api/app/tools/registry.py` - finite tool catalog with declared risk classes.
- `api/app/routers/approvals.py` - approve, reject, defer, and receipt writing.
- `api/migrations/` - entities, queue, approvals, immutable receipts, and evidence-before-mutation triggers.
- `api/app/ingest/validate.py` - deterministic labeled-total validator for invoice extraction.
- `api/app/rag/pricing.py` - citation-backed price suggestions with refusal when no source exists.
- `worker/worker.py` - outbound-only single-job loop.
- `ui/` - approval queue, card detail, and chat surface.
- `scripts/check_sanitize.py` - local/CI sanitization gate.

## Real vs Stubbed

Real:

- Postgres guardrail triggers and immutable receipt tests.
- Closed-world registry and fail-closed unknown tools.
- Approval endpoints with receipt IDs.
- Deterministic extraction validation.
- Keyless RAG pricing/refusal helper.
- React UI with API fallback state.

Stubbed:

- The local model path uses deterministic fallback by default.
- Cloud model providers are intentionally absent.
- The UI is the three-page ship slice, not the full production console.

## What Production Adds

The private production system adds more integrations, richer operator workflows, larger source corpora, and deeper monitoring. Those details are intentionally excluded here. This public repo is the clean-room proof of the safety architecture: finite tools, database-enforced guardrails, human approval, and receipts.

## Demo

See `docs/DEMO.md` for the 30-second walkthrough script and recording notes.

![OpsGate seeded demo](docs/assets/opsgate-demo.gif)

## Public Audit

See `docs/PUBLIC_AUDIT.md` before changing repository visibility.

Contributors: run `make hooks` once to install the pre-commit sanitization gate
locally. CI runs the same gate plus the full test suite on every push.
