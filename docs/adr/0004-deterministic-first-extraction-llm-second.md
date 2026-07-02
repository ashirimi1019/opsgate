# ADR 0004: Deterministic-First Extraction

## Status

Accepted.

## Context

LLM extraction can confuse line items with final totals. Business workflows need predictable validation before a human sees a proposal.

## Decision

Extraction output is paired with a deterministic labeled-total validator. When the model amount disagrees with the document total by more than one percent, the document total wins and confidence is lowered.

## Consequences

- Common amount errors are caught without prompt tuning.
- The validator is cheap to test with golden cases.
- Ambiguous documents still route to human review.
