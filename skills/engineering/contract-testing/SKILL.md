---
name: contract-testing
description: Derive and write public-seam contract, boundary, regression, or characterization tests, or audit test suites for coverage gaps and low-value tests.
---

# Contract Testing

Test observable behavior through the highest public seam.
Match the workflow to the task branch below before writing or auditing tests.

## Task Branches

- **Bugfix**: write a **red** test at the public seam reproducing the failure before editing production code; confirm it fails for the right reason, then fix until green.
- **Refactor / Legacy**: pin current observable behavior with a characterization fixture at the public seam before structural edits; verify green on the unmodified baseline first.
- **Feature**: establish the public interface/seam and write contract assertions covering its specified flows and boundaries.
- **Audit**: produce a read-only gap matrix mapping public seams against the derivation matrix and flagging low-value or fragile tests.

## Seam Selection

- Target the highest public boundary (HTTP handler, CLI command, exported service/module entry point) with real domain logic and minimal fakes only at I/O seams.
- In interactive sessions, confirm an ambiguous seam choice with the user.
- In non-interactive runs, select the highest public seam automatically without blocking.

## Derivation Matrix

Cover every applicable partition for the contract under test:

1. **Positive flow**: nominal happy path and observable postconditions (return value, persisted state, emitted event).
2. **Exact boundaries**: `0`, `1`, empty, `null`/`None`, `N-1`, `N`, `N+1`, and max limits.
3. **Decision branches**: both `true` and `false` outcomes for each contract condition.
4. **Malformed & reserved inputs**: invalid encodings, out-of-range values, missing required fields, and injection/reserved tokens.
5. **Failure & concurrency paths**: I/O timeouts, partial-failure rollback, idempotent retries, and concurrent contention where the contract specifies them.

Apply the **fading-effectiveness rule**: keep one focused case per equivalence partition. Collapse redundant cases covering the same public code path into a single parameterized test table.

## Quality Guardrails

Assert only public contracts and observable outcomes. When writing or editing tests, reject and remove (and in **Audit** mode, report without modifying files):

- Tests of private helpers, unexported internals, static types already enforced by the compiler, or framework defaults.
- Fragile assertions on mock call sequences, call counts, or internal object state instead of externally visible results.
- Tautological assertions and mock-drift tests whose fake behavior diverges from the real seam contract.
- Duplicate tests exercising the same public path (collapse into parameterized cases or delete).
- Orphaned fixtures, mocks, and test helpers left behind after edits.

## Completion Criteria

- **Mutable branches (Bugfix / Refactor / Feature)**:
  - Every new or updated test exercises a public seam and asserts observable contract outcomes.
  - All applicable partitions in the derivation matrix are covered with zero redundant, internal-coupled, or orphaned test code.
  - Full affected test suite passes cleanly (red-then-green verified for bugfixes; baseline-green verified for characterization).
- **Audit branch (read-only)**:
  - Output the gap matrix and guardrail violations with concrete file:line citations and zero repository mutations.
