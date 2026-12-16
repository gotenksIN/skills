---
name: diagnosing-bugs
description: Diagnose bugs, failures, or performance regressions by proving the fault-to-failure chain through tight reproduction or read-only static root-cause analysis.
---

# Diagnosing Bugs

Prove the causal chain before proposing or writing any fix:

**`Error -> Latent Fault -> Trigger Condition -> Activated Failure`**

Treat symptom-masking patches (broad catches, retries without fixing state corruption, ad-hoc guards) as invalid. Fix the latent fault or its violated contract.

Choose the branch matching your environment:

## Interactive / Mutable Branch

1. **Build a tight, red reproduction**:
   - Create a single deterministic command that reproduces the failure on demand.
   - Place scratch harnesses, fixture dumps, or repro scripts in a temporary scratch directory (such as `/tmp`) outside the repository tree.
   - Confirm the command goes **red** with the reported symptom before editing code.
2. **Minimize the repro**:
   - Strip unrelated inputs, mocks, and layers until removing any remaining piece stops the failure.
3. **Form and test 3–5 falsifiable hypotheses**:
   - State each hypothesis with the exact observation that will confirm or refute it.
   - Apply the fitting isolation strategy:
     - **Layer cause elimination**: bisect across boundaries (client -> API -> service -> DB) to locate the first divergent state.
     - **Input / condition permutation**: vary one input, flag, or timing condition at a time.
     - **Top-down call & data tracing**: trace values through state transitions from entry to fault site.
     - **Resource / memory profiling**: measure allocations, open handles, locks, or latency histograms for regressions.
   - Tag every temporary log or probe with `[DEBUG-<hex>]` and remove all probes before finishing.
4. **Verify ripple effects and sibling variants**:
   - Search the codebase for sibling call sites, duplicated logic, or callers sharing the same flawed assumption.
5. **Pin and fix**:
   - When new tests are requested or authorized by task/repo policy, load `contract-testing` and add a **red** regression test at the public seam before fixing the latent fault.
   - Apply the minimal root-cause fix and confirm the red repro command, any new regression test, and existing affected checks pass.

## Read-Only / Post-Mortem Branch

Use this branch when live execution is unavailable or the task is read-only analysis:

1. **Reconstruct from primary artifacts**: align stack traces, logs, metrics, and exact source lines into a linear state-transition timeline.
2. **Map the causal chain**: identify the exact `Latent Fault` (file:line), `Trigger Condition`, and `Activated Failure` from code evidence.
3. **Label inferences explicitly**: mark every step verified by code/logs as `Confirmed` and any unexecuted runtime assumption as `Inferred (unexecuted)` with the exact probe or test needed to confirm it.
4. **Check sibling variants**: list any other sites sharing the same latent fault.

## Completion Criteria

- Root cause is stated as `Error -> Latent Fault (file:line) -> Trigger Condition -> Activated Failure` with direct evidence.
- In mutable mode: zero `[DEBUG-<hex>]` probes remain, sibling variants are checked, and the repro command, existing checks, and any authorized regression test pass after the fix.
- In read-only mode: every unexecuted inference is explicitly labeled alongside the verification step to confirm it.
