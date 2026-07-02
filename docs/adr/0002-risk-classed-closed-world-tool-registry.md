# ADR 0002: Risk-Classed Closed-World Tool Registry

## Status

Accepted.

## Context

Prompt instructions are not a reliable authorization layer. The system needs a finite, reviewable list of capabilities.

## Decision

Every assistant capability lives in a code-owned registry with one of four risk classes: `READ`, `DRAFT`, `PROPOSE`, or `EXECUTE_APPROVED`. Unknown tools raise instead of falling back to permissive behavior.

## Consequences

- Forbidden actions are unrepresentable.
- New capabilities require explicit code review and tests.
- The review surface is finite and greppable.
