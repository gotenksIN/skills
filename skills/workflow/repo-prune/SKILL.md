---
name: repo-prune
description: Prune bloated docs, agent instructions, and low-value tests in two sequential phases (docs first, then tests).
disable-model-invocation: true
---

# Repo Prune

Trim stale documentation, redundant agent instructions, and low-value tests without losing real contracts or safety nets.

## Modes

- `all` (default): run **Phase 1** first; if Phase 1 produces changes, commit them **before** starting **Phase 2** so checks added when automating doc rules are preserved during test pruning. If Phase 1 finds no redundant docs or automatable rules, mark Phase 1 complete with zero changes and proceed directly to Phase 2.
- `docs`: run **Phase 1** only.
- `tests`: run **Phase 2** only.

## Phase 1 — Trim Documentation & Agent Instructions

1. **Inventory & Prune Plan (strong reasoning + fast discovery)**:
   - Use a fast, lightweight read-only discovery agent (or direct read-only search) to inventory every doc and rule file (`AGENTS.md`, `CLAUDE.md`, `.cursor/`, `.agents/`, `docs/`, `README.md`, `GLOSSARY.md`, specs, ADRs) with byte sizes, then have a strong reasoning agent classify every file and section into three actions:
     - **Delete**: prose restating code, types, `package.json`/build scripts, directory trees, or default agent/tool behavior.
     - **Automate then delete**: rules enforceable via the repo's linter, typechecker, structural boundary checks, or a contract check.
     - **Keep (minimal)**: non-discoverable commands, architectural invariants, genuine gotchas, one-line pointers, and essential human `README.md` setup/usage. Delete stale `GLOSSARY.md`, ADRs, and agent docs when code and types already make them obvious.
2. **Execute & Commit (implementation + review)**:
   - If the prune plan has actionable items, delegate to an implementation agent (or execute directly): convert enforceable rules into automated checks where practical, delete or shrink flagged prose, run full lint/typecheck/tests, run an independent read-only review pass, and land the Phase 1 commit(s) before proceeding.
   - If the documentation is already minimal and clean, skip implementation and proceed with zero Phase 1 changes.

**Phase 1 completion criterion**: Either all planned doc edits and automated checks are verified, reviewed, and committed with a net reduction in redundant prose, or the reasoning pass confirms zero doc/rule bloat remains.

## Phase 2 — Trim Tests (After Phase 1 Commits)

1. **Test-Trim Plan (strong reasoning + fast discovery)**:
   - Use a fast, lightweight read-only discovery agent (or direct read-only search) and a strong reasoning agent to audit the test suite and flag:
     - Tests of internals, private helpers, static types, or framework defaults instead of public contracts.
     - Fragile tests asserting mock call sequences or internal state rather than observable outcomes.
     - Duplicate tests covering the same public code path (delete or collapse into parameterized cases).
     - Dead fixtures, mocks, and helpers left behind after pruning.
   - Explicitly preserve public-contract tests, integration tests, real edge cases, and regression tests (including any contract/structural checks added in Phase 1).
2. **Execute & Commit (implementation + review)**:
   - Delegate the test-trim plan to an implementation agent (or execute directly): delete or consolidate flagged tests and dead helpers, run the full test suite/typecheck/lint, run an independent read-only review pass, and land the Phase 2 commit(s).

**Phase 2 completion criterion**: All flagged low-value tests and dead helpers are removed, every preserved public-contract and Phase 1 check passes, and Phase 2 is reviewed and committed.
