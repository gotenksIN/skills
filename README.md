# Skills

Reusable agent skills for software engineering and OpenCode workflows.
Skills under `skills/engineering/`, `skills/workflow/`, and `skills/tools/` are harness-agnostic.
Skills under `skills/opencode/` depend on OpenCode tools, plugins, or subagent wiring.

## Installation

Install all skills for OpenCode, or install a single harness-agnostic skill for another agent (such as `claude-code`, `codex`, or `cursor`):

```sh
# All skills for OpenCode
gh skill install gotenksIN/skills --all --agent opencode --scope user --force

# Single skill for another agent
gh skill install gotenksIN/skills engineering/codebase-design --agent claude-code --scope user
```

List available skills or update installed skills:

```sh
gh skill install gotenksIN/skills
gh skill update --all
```

OpenCode reloads installed skills automatically.
Run `/reload` or start a new session if a skill does not appear.

Several `skills/opencode/` workflows delegate to custom OpenCode subagents (`reasoner`, `coder`, and `code-reviewer`) alongside the built-in `explore` subagent.
Configure those subagents and allow subagent delegation in your OpenCode setup to run those workflows end to end.

## Available skills

`model` skills trigger automatically when relevant.
`@user` skills run only when you invoke them explicitly with `@<skill-id>` (for example, `@modularity-audit`).

| Skill ID | Category | Invocation | Purpose |
| --- | --- | --- | --- |
| `codebase-design` | `engineering` | `model` | Design deep modules with low coupling, high cohesion, and clear seams. |
| `contract-testing` | `engineering` | `model` | Derive and write public-seam contract, boundary, and characterization tests. |
| `diagnosing-bugs` | `engineering` | `model` | Diagnose root causes through falsifiable hypotheses or static trace analysis. |
| `domain-modeling` | `workflow` | `model` | Maintain canonical domain glossaries and high-signal architectural decision records. |
| `antigravity-cli` | `tools` | `model` | Run Antigravity CLI (`agy`) headless, streaming, MCP, plugin, and conversation commands. |
| `git-commit` | `opencode` | `model` | Enforce Git commit baselines, guard rules, and message formatting. |
| `agent-ipc` | `opencode` | `model` | Exchange mid-run status, blockers, and decisions across OpenCode sessions. |
| `grill` | `opencode` | `model` | Stress-test plans, specs, and decisions through structured frontier questions. |
| `modularity-audit` | `opencode` | `@user` | Audit repositories for churn hotspots, coupling smells, and refactor candidates. |
| `reengineer` | `opencode` | `@user` | Reverse-engineer legacy circuits, analyze blast radius, and slice safe refactors. |
| `spec` | `opencode` | `@user` | Synthesize or audit verifiable IEEE 830 specifications and use-case flows. |
| `review-branch` | `opencode` | `@user` | Run parallel code-standards and spec-traceability reviews on a diff. |
| `quality-audit` | `opencode` | `@user` | Audit operational readiness across reliability, security, efficiency, and portability. |
| `repo-prune` | `opencode` | `@user` | Prune redundant docs, agent instructions, and low-value tests in two phases. |

## Validation

Run the validator and Python checks after editing any skill or script:

```sh
uv run python scripts/validate_skills.py
uvx ruff check .
uvx ruff format --check .
uvx ty check .
```
