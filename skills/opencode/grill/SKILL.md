---
name: grill
description: 'Use whenever the user says "grill me", "resume grilling", "keep grilling", or asks to interview them or pressure-test a plan, spec, architecture, or decision.'
---

# Grill

Walk down every unresolved branch of a plan, spec, or decision until shared understanding is reached and zero hidden assumptions remain.

## Rules

1. **Resolve environment facts yourself**: dispatch `explore` to read code, configs, schemas, `GLOSSARY.md`, and ADRs instead of asking the user for discoverable facts.
2. **Use OpenCode's `question` tool for decision frontiers**:
   - Place each independent frontier question in its own `questions[]` entry (batch 1–4 tightly related frontiers per round).
   - Provide structured options with the recommended choice first, labeled `(Recommended)`.
   - Skip trivia and ask only decisions that materially change behavior, architecture, or scope.
3. **Trace dependencies down the tree**: when an answer exposes new edge cases, failure modes, or trade-offs, grill the next frontier until every branch terminates in a concrete decision or an explicit Non-Goal.
4. **Capture crystallized terms inline**: when a domain term or irreversible trade-off solidifies during grilling, load `domain-modeling` and offer a minimal `GLOSSARY.md` or ADR update (only if code and types do not already make it obvious).

## Completion Criteria

- Every high-impact branch, edge case, and scope boundary is resolved via concrete user choices or verified codebase facts.
- Finish with a crisp decision summary: agreed choices, explicit Non-Goals, and any follow-up `GLOSSARY.md`/ADR updates.
