---
name: spec
description: Synthesize or audit verifiable IEEE 830 specifications with Jacobson use-case flows, test seams, and non-goals.
disable-model-invocation: true
---

# Specification Synthesis & Audit

Operate in one of two modes based on user input:

- **`synthesize`**: turn conversation notes, goals, or rough drafts into a verifiable specification.
- **`audit`**: inspect an existing PRD, issue, or Markdown spec and report every ambiguity, missing flow, or untestable requirement with concrete rewrites.

## Workflow

1. **Gather context without guessing**:
   - Use a fast, lightweight read-only discovery agent (or direct read-only search) for existing codebase contracts, schemas, `GLOSSARY.md`, and ADRs instead of asking the user for discoverable repo facts.
   - Resolve genuine product frontiers (behavior choices, thresholds, scope cuts) via your interactive user-question tool when available (or concise multiple-choice prompts otherwise)—one frontier per question entry, recommended option first with `(Recommended)`.

2. **Enforce IEEE 830 verifiability** (apply to every requirement):
   - **Unambiguous & quantified**: replace fuzzy qualifiers ("fast", "graceful", "scalable", "reasonable", "appropriate") with measurable thresholds, concrete error states, and exact boundary values.
   - **Canonical glossary**: define every domain term once with zero aliases; align with `GLOSSARY.md` if present.
   - **Ranked by importance and volatility**: tag each requirement with priority (`P0`/`P1`/`P2`) and volatility (`stable`/`evolving`) so architecture isolates volatile rules.
   - **Verifiable**: every requirement states an observable assertion a test can check.
   - **No restatement or prose rules**: omit discoverable repo facts (directory trees, package/build scripts, existing type definitions, default agent/tool behavior); specify enforceable rules as linter, type, or structural checks rather than prose.

3. **Specify Jacobson use-case flows** for each core capability:
   - **Preconditions**: required system state, auth, and invariants before entry.
   - **Trigger & Validation**: exact input contract and parse/validation rules at the boundary.
   - **Basic Flow**: numbered happy-path steps with actor/system responsibilities.
   - **Alternative, Exception, Timeout & Retry Flows**: explicit branching for invalid input, partial failure, idempotency, retries, and rollbacks.
   - **Postconditions**: guaranteed state changes, emitted events, and return contracts.

4. **Define test seams, non-goals, and optional execution DAG**:
   - **Highest test seams**: name the public boundaries (HTTP/CLI/service entry points) where behavior will be verified.
   - **Explicit YAGNI Non-Goals**: list adjacent features, config knobs, and abstractions intentionally excluded.
   - **Task DAG (optional)**: when requested or when work spans multiple slices, include a vertical tracer-bullet or expand-contract task DAG with clear slice completion criteria.

5. **Deliver tracker-agnostically**:
   - Output inline Markdown by default.
   - Write to a local `.md` path only when the user provides or requests one.
   - Interact with GitHub issues via `gh` only when explicitly asked.

## Completion Criteria

- **Synthesize**: every requirement is quantified, ranked (`priority` + `volatility`), mapped to a Jacobson flow and test seam, uses canonical glossary terms, and includes explicit Non-Goals.
- **Audit**: every finding cites the exact spec clause, classifies the IEEE 830 defect (ambiguity, missing flow, alias drift, untestable claim), and provides a drop-in verifiable replacement.
