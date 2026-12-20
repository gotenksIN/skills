---
name: review-branch
description: Run parallel code-standards and spec-traceability reviews on a branch, PR, commit range, or working tree.
disable-model-invocation: true
---

# Review Branch

Perform a standalone, read-only two-axis review of a diff without editing files or running destructive commands.

## Step 1 — Resolve Diff Target & Spec Context

1. **Diff target**:
   - Use the explicit commit range, branch, PR number, or `working-tree` target supplied by the user.
   - If omitted and uncommitted changes exist, review the working tree + index; otherwise review `<default-branch>...HEAD` (via `git merge-base`).
   - Record the exact repository path, base ref, target ref, changed files, and untracked files in scope.
2. **Spec / issue context** (resolve automatically in order):
   - User-supplied spec file, issue URL, or requirement text.
   - Linked PR/issue body via `gh pr view` / `gh issue view` if available.
   - Local spec or ADR referenced in the branch/commits.
   - If none exist, mark Axis 2 as `no-spec mode` (evaluate commit/PR intent and scope discipline only).

## Step 2 — Run Both Axes in Parallel

Run two independent read-only review passes in parallel (via dedicated subagents when available, or separate read-only passes otherwise) with the exact repo path, diff target, file list, and strict read-only scope:

- **Axis 1 — Standards & Engineering Risk (independent read-only review agent)**:
  - Correctness, edge cases, and regressions.
  - Project standards, coupling/connascence smells, and unaccounted ripple effects.
  - ISO 9126 reliability and security risks (error handling, resource leaks, auth, injection).
  - Test-assertion weakening or deleted safety checks.
  - Preventive hygiene violations:
    - Newly added prose restating code, types, directory trees, or build scripts.
    - Enforceable rules written only as prose instead of linter, type, or structural checks.
    - Newly added tests of private internals, static types, framework defaults, or mock call sequences/internal state.

- **Axis 2 — Spec Traceability & Scope (strong reasoning agent)**:
  - Requirement-by-requirement traceability against the resolved spec/issue.
  - Missing alternative, exception, timeout, or retry flows.
  - Scope creep, unrequested abstractions, or unmet acceptance criteria.
  - In `no-spec mode`, check internal consistency between commit/PR claims and the actual diff.

## Step 3 — Report Side-by-Side

Present Axis 1 and Axis 2 in separate, unmerged sections so each verdict remains transparent:

- Include diff scope, spec source (or `no-spec mode`), and exact file:line citations for every finding.
- Tag each finding by severity (`P0` blocker / `P1` required fix / `P2` non-blocking).
- State `"No actionable findings."` for any axis that passes cleanly.

## Completion Criteria

- Both review axes complete on the exact same diff target with zero repository mutations.
- Findings from Axis 1 and Axis 2 are reported side-by-side without merging or dropping either axis's verdict.
