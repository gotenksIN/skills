---
name: codebase-design
description: Design deep modules, evaluate coupling and cohesion, place seams, or compare competing interface shapes when structuring or refactoring code.
---

# Codebase Design

Design for **Depth**, **Locality**, and **Balanced Coupling**.
Apply every rule below before writing or splitting module interfaces.

## Vocabulary

- **Module**: a cohesive unit (file, package, or service) owning a single responsibility and its invariants.
- **Interface**: the minimal public contract callers depend on—types, signatures, errors, and guarantees.
- **Implementation**: internal data structures, control flow, and helpers hidden behind the interface.
- **Depth**: ratio of hidden complexity to interface surface. Deep modules hide rich logic behind narrow interfaces; shallow modules leak implementation details through wide or pass-through signatures.
- **Seam**: a boundary where an implementation can be swapped (for testing, I/O, or evolution) without changing callers.
- **Adapter**: a thin translator at a seam that maps external protocols, storage, or third-party APIs into domain types.
- **Leverage**: how much caller code simplifies when a single module absorbs a shared concern.
- **Locality**: keeping co-changing code and its invariants close enough to read and edit together.

## Deep Modules & Seams

- **Deepen interfaces**: collapse pass-through wrappers and fragmented micro-helpers into modules that own complete workflows or invariants.
- **Deletion Test**: ask whether deleting a module and inlining its call sites reduces total complexity. If inlining is simpler, delete the shallow layer or merge it into its caller/callee.
- **Two-Adapter Seam Rule**: introduce an abstract seam only when two concrete implementations exist (for example, production I/O + in-memory fake, or two real backends). Leave single-implementation pure logic concrete.
- **Parse, don't validate**: parse untrusted input at the boundary into narrow, invariant-preserving types so internal functions operate on valid domain values without repeating defensive checks.
- **Compare competing shapes**: when an interface choice is non-trivial or hard to reverse, read [references/design-it-twice.md](references/design-it-twice.md) and run the parallel design tournament before implementing.

## Coupling Hierarchy & Balanced Coupling

Target **Data coupling** (passing only the narrow values or domain structs a callee needs) and retire stronger coupling forms:

- **Control coupling**: replace mode enums or boolean flags that steer callee branching with separate focused functions or explicit strategy parameters.
- **Common coupling**: replace shared mutable globals, singletons, or ambient stores with explicit dependency passing at the seam.
- **Content coupling**: keep module internals private; expose state transitions through behavior methods instead of letting callers mutate fields directly.
- **Connascence**: keep strong connascence (name, type, position, algorithm, execution order, timing) local inside one module; weaken it to explicit typed contracts across module boundaries.

Evaluate splits with **Balanced Coupling (`Strength x Distance x Volatility`)**:

- High-strength, high-volatility code belongs **close** (same module) to preserve Locality.
- Split across a distant boundary only when coupling strength is low (Data coupling) or volatility is low (stable contract). Prematurely splitting co-changing logic creates shotgun surgery.

## Cohesion & Role Separation

Aim for **Functional** (one clear task) or **Sequential** (output of step A feeds step B) cohesion:

- Replace coincidental `utils`/`helpers` grab-bags with domain-owned or capability-scoped modules.
- Separate three distinct roles:
  1. **Domain**: state, value types, and invariants (pure, I/O-free).
  2. **Application**: use-case orchestration coordinating domain logic and seams.
  3. **Adapters & Utilities**: stateless pure helpers and I/O boundary translators.

## Completion Criteria

Before finalizing a design or refactor, verify:
- Every new or modified module passes the Deletion Test and hides real complexity behind a narrow interface.
- Every cross-boundary dependency uses Data coupling with parsed domain types and zero ambient mutable state.
- Every seam satisfies the Two-Adapter Seam Rule and separates Domain, Application, and Adapter roles cleanly.
