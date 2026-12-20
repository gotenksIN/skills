---
name: modularity-audit
description: Audit a repository or subsystem for churn hotspots, temporal co-change, coupling smells, and ranked refactor candidates.
disable-model-invocation: true
---

# Modularity Audit

Run a read-only structural audit of a repository or subsystem to surface high-leverage modularity refactors.

## Workflow

1. **Load design vocabulary and domain context**:
   - Load the `codebase-design` skill.
   - Read `GLOSSARY.md` and any ADRs (`docs/adr/`, `adr/`) if present in the target repository.

2. **Collect empirical and structural evidence** (run in parallel):
   - Execute [scripts/git_hotspots.py](scripts/git_hotspots.py) against the target path (`uv run python <skill_dir>/scripts/git_hotspots.py --path <target> --limit 15`) to measure file churn and temporal co-change pairs (empirical connascence).
   - Use a fast, lightweight read-only discovery agent (or direct read-only search) to scan the target scope for:
     - High fan-in / fan-out hubs and cyclic imports.
     - Shallow pass-through wrappers and coincidental `utils`/`helpers` grab-bags.
     - Control coupling (mode enums or boolean flags steering callee branching).
     - Common/Content coupling (shared mutable globals, singletons, ambient stores, direct internal mutation).

3. **Triage with a strong reasoning agent**:
   - Pass the hotspot output and discovery findings to a strong reasoning agent (or run a dedicated read-only analysis pass) to apply the `codebase-design` rubric:
     - **Deletion Test**: flag shallow wrappers whose removal simplifies callers.
     - **Balanced Coupling (`Strength x Distance x Volatility`)**: distinguish tightly co-changing files that should be merged from distant volatile dependencies that need a narrower seam.
     - **Cohesion & Role Separation**: identify mixed Domain/Application/Adapter responsibilities.
   - Rank candidates by `Leverage x Churn` and discard low-impact or speculative splits.

4. **Deliver the audit report**:
   - Output concise Markdown by default:
     - **Summary**: scope analyzed, commit window, and top structural risks.
     - **Dependency & Hotspot Map**: a Mermaid diagram (`graph TD`) showing the worst coupling hubs or co-change clusters.
     - **Ranked Refactor Candidates**: for each candidate, state the files involved, evidence (churn/co-change/coupling smell), target shape (merge, deepen, or extract seam), and expected leverage.
   - Generate a self-contained HTML report in a temporary directory (`modularity-audit-<repo>.html`) only when the user explicitly requests HTML or visual output.

5. **Optional handoff**:
   - Stop after presenting the report unless the user selects a candidate.
   - For a legacy or high-risk refactor, recommend that the user invoke the `reengineer` skill and stop pending that invocation; for a localized structural cleanup, delegate to an implementation agent (or execute directly) once the user confirms.

## Completion Criteria

- Every ranked candidate cites concrete file paths, hotspot metrics or code evidence, and a specific `codebase-design` violation.
- Report stays strictly read-only until the user selects a refactor to execute.
