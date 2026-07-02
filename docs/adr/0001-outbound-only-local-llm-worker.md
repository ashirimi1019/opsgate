# ADR 0001: Outbound-Only Local Worker

## Status

Accepted.

## Context

The worker may run near sensitive documents or local models. Exposing it as an inbound service increases the blast radius of a deployment mistake.

## Decision

The worker only dials out to the control plane. It claims a queued job, builds a schema-shaped result, and posts completion. It does not import tool execution modules and does not write business tables.

## Consequences

- The control plane remains authoritative.
- The worker can be offline without making the product unusable.
- Queue polling adds latency, but the trust boundary is simpler.
