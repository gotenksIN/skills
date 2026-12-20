---
name: reengineer
description: Reverse-engineer legacy execution circuits, map five-view blast radius, pin behavior with characterization tests, and execute safe incremental refactors.
disable-model-invocation: true
---

# Reengineer

Reverse-engineer legacy or high-risk subsystems before editing, then execute behavior-preserving refactors in verified slices.
Complete each stage's completion criterion before advancing.

## Stage 1 — Reverse-Engineer Circuits & Data Dictionary

Dispatch parallel fast, lightweight read-only discovery shards partitioned by entry point, subsystem, or data boundary (or trace them directly when subagents are unavailable) to map the live implementation:

1. **Local units**: inspect entry points, state owners, I/O adapters, and error/retry paths.
2. **Global linear execution circuits**: stitch each end-to-end flow from trigger to persistence/side effect, noting hidden callbacks, background workers, and ordering assumptions.
3. **Data Dictionary**: record canonical domain entities, every alias across DB/API/UI/config, enforced vs. implicit invariants, and platform, serialization, or FFI quirks. Record only non-obvious contracts and quirks—omit discoverable repo facts (directory trees, build scripts, type definitions, default tool behavior).

**Completion criterion**: Every entry point in scope maps to a traced execution circuit and a single Data Dictionary with file:line citations and zero unverified assumptions.

## Stage 2 — Five-View Blast Radius

Pass the Stage 1 circuits and Data Dictionary to a strong reasoning agent (or run a dedicated read-only analysis pass) to analyze ripple effects across all five views:

1. **Contract**: public APIs, CLI flags, schemas, wire formats, error codes, and downstream consumers.
2. **Module / Data**: internal callers, shared mutable state, migrations, caches, and implicit invariants.
3. **Concurrency / Process**: locks, queues, ordering, idempotency, retries, and crash recovery.
4. **Build / Implementation**: build graph, codegen, feature flags, transitive deps, and test harnesses.
5. **Deployment / Rollback**: rollout order, dual-read/dual-write compatibility, config changes, and safe rollback steps.

Produce a slice plan ordered as **expand-contract** or **strangler** steps so every intermediate commit stays green and deployable.

**Completion criterion**: All five views are accounted for, high-risk invariants are flagged, and the ordered slice plan is approved or confirmed.

## Stage 3 — Pin Behavior at Public Seams

Load `contract-testing` and pin existing observable behavior before altering structure:

- Write characterization tests against the highest public seams covering happy paths, edge inputs, error contracts, and implicit quirks from Stage 1.
- Run the characterization suite and confirm every test passes against the unmodified implementation.

**Completion criterion**: Characterization suite is green on the baseline implementation and protects every circuit touched by the slice plan.

## Stage 4 — Incremental Expand-Contract Execution

Execute the slice plan one slice at a time via an implementation agent (or directly when subagents are unavailable):

- Keep each slice small, behavior-preserving (or explicitly contract-versioned), and independently verifiable.
- Prefer encoding discovered invariants in types, linters, or structural checks rather than prose docs.
- Run full affected checks (typecheck, linter, characterization + existing tests) and land one scoped commit per slice before starting the next.
- Remove legacy paths only in the final contract slice after all callers migrate and tests stay green.

**Completion criterion**: Every planned slice is committed and verified with zero regressions in the characterization and existing test suites.
