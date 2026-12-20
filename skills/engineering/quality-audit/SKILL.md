---
name: quality-audit
description: Audit a service, CLI, daemon, or library for operational readiness across ISO 9126 reliability, security, efficiency, analyzability, and portability.
disable-model-invocation: true
---

# Quality Audit

Run a read-only operational readiness snapshot of a service, CLI, daemon, or library, reporting only code-evidenced P0–P2 faults.

## Step 1 — Parallel Axis Discovery (Fast Read-Only Discovery)

Dispatch one fast, lightweight read-only discovery shard per applicable ISO 9126 axis across the target scope (or scan each axis directly when subagents are unavailable), returning exact `file:line` citations and code snippets:

1. **Reliability**: missing I/O/network timeouts, unhandled partial failures, non-idempotent retries, unsafe crash recovery, or silent error swallowing.
2. **Security**: broken authN/authZ checks, hardcoded or logged secrets, command/SQL/template injection, unsafe deserialization, and path traversal.
3. **Efficiency**: unbounded caches/queues/buffers, unclosed file handles/sockets/DB connections, N+1 I/O loops, and coarse lock contention.
4. **Analyzability**: swallowed stack/error context, missing structured diagnostics or correlation IDs at failure boundaries, and opaque exit codes.
5. **Portability**: hardcoded OS paths, shell/line-ending assumptions, implicit locale/timezone dependencies, and unguarded platform/arch APIs.

## Step 2 — Fault-Chain Verification (Strong Reasoning)

Pass all shard findings to a strong reasoning agent (or run a dedicated read-only verification pass) to eliminate false positives and map each confirmed defect to:

**`Latent Fault (file:line) -> Activation Trigger -> Failure Impact`**

Assign severity strictly by operational impact:
- **P0 (Critical)**: data loss, security compromise, crash/deadlock on normal or untrusted input.
- **P1 (High)**: resource exhaustion, silent corruption, broken recovery, or degraded availability under load/faults.
- **P2 (Medium)**: weak diagnostics, portability hazards, or bounded operational friction.

Drop speculative advice, style nitpicks, and findings lacking concrete code evidence.

## Step 3 — Deliver Readiness Report

Output a concise Markdown report grouped by severity (`P0`, `P1`, `P2`) with:
- Scope and target artifact type (service / CLI / daemon / library).
- For each fault: axis, `file:line`, `Latent Fault -> Activation Trigger -> Failure Impact`, and minimal remediation direction.
- Summary counts per axis and severity (or `"No actionable P0–P2 faults found."` when clean).

## Completion Criteria

- All five ISO 9126 axes are inspected in parallel and verified through a strong reasoning pass.
- Every reported fault includes a concrete `file:line` citation and a verified `Latent Fault -> Activation Trigger -> Failure Impact` chain.
- Zero repository modifications are performed during the audit.
