# ADR 0003: Evidence Before Mutation in Postgres

## Status

Accepted.

## Context

Application-only guardrails are easy to bypass through scripts, future tools, or direct SQL.

## Decision

Transaction status changes require fresh decision evidence enforced by a Postgres trigger. Receipts and audit rows reject update and delete operations in the database.

## Consequences

- Guardrails survive caller mistakes.
- Tests must run against real Postgres, not only mocked code.
- Data repair requires deliberate procedures instead of casual edits.
