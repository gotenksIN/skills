---
name: domain-modeling
description: Maintain canonical domain terminology in GLOSSARY.md or write and prune Architectural Decision Records (ADRs) when discussing domain language or irreversible trade-offs.
---

# Domain Modeling

Keep domain language unambiguous and preserve only high-signal architectural rationale.

## GLOSSARY.md Rules

- **Implementation-free**: define domain concepts, boundaries, and invariants—never class names, database tables, or file paths.
- **Canonical terms, zero aliases**: assign one authoritative term per concept; list retired synonyms only under "Avoid" if active drift exists.
- **Obviousness gate**: add or keep a glossary term **only** when code and types do not already make its meaning or boundary obvious. Prune any entry once code and types encode it directly.

## Three-Gate ADR Filter

Write or keep an ADR only when a decision passes **all three gates**:

1. **Hard to reverse**: changing it later requires a migration, wire-format break, or broad refactor.
2. **Surprising without context**: a competent reader inspecting the code would wonder why this choice exists.
3. **Real trade-off**: at least one viable alternative was seriously considered and rejected for concrete reasons.

Skip ADRs for defaults, style preferences, or decisions already self-evident from types and code. Prune or mark superseded ADRs once code and types make the rationale obvious or obsolete.

## ADR Format

Keep each ADR short (one page max):
- **Status**: `Accepted` / `Superseded by ADR-NNN`
- **Context**: concrete constraints and forces driving the decision.
- **Decision**: the chosen approach in active voice.
- **Alternatives Considered**: rejected options and why they lost.
- **Consequences**: accepted trade-offs and operational impact.

## Completion Criteria

- Every added or retained `GLOSSARY.md` entry is implementation-free, alias-free, and non-obvious from code/types.
- Every added or retained ADR passes all three gates and documents concrete rejected alternatives; stale entries encoded directly in code/types are pruned.
