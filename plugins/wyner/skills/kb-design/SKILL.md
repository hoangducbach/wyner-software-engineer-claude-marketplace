---
name: kb-design
description: Wyner design and architecture knowledge to look up before or while building something larger than a local change. Architecture styles and boundaries, design patterns (GoF and enterprise), cloud design patterns (retry, circuit breaker, outbox, saga, CQRS, strangler fig), the Well-Architected pillars, REST/gRPC/GraphQL API design, database schema, indexing and zero-downtime migrations, and performance work. Use when designing a component, API or data model, writing a design doc or ADR, choosing a pattern, planning a migration, or investigating a slow path. Not for line-level code style (use wyner:kb-code) or picking between already-listed options (use /wyner:qg-decide).
metadata:
  author: wyner
  version: 1.1.0
---

# Design standards (wyner:kb-design)

A lookup, not a procedure. Read only what the decision needs. Files are in
`${CLAUDE_SKILL_DIR}/references/`.

| Question | Read |
|---|---|
| Layers, modules, boundaries, monolith vs services, ADR triggers | `references/architecture.md` |
| Where a status comes from, stale data, fallbacks to another source | `references/architecture.md` ("One source of truth for state") |
| Which GoF or enterprise pattern, and when not to use one | `references/design-patterns.md` |
| Distributed systems: retries, timeouts, circuit breakers, messaging, idempotency, sagas, outbox, migrations off a monolith | `references/cloud-design-patterns.md` |
| Review a design for reliability, security, cost, performance, operations, sustainability | `references/well-architected.md` |
| HTTP, gRPC or GraphQL contracts, errors, pagination, versioning | `references/api-design.md` |
| Schema, indexes, transactions, migrations without downtime | `references/database.md` |
| Measure, profile, fix the top bottleneck | `references/performance.md` |

Templates for the write-up live in `wyner:kb-ops` (`templates/design-doc.md`, `templates/adr.md`).
Security of the design: `threat-modeling.md` and `api-security.md` in `wyner:sec-secure-coding`.
To pick one option from several on a fixed scale, run `/wyner:qg-decide`.
