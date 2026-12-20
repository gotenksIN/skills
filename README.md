# Skills

Reusable agent skills for software engineering and coding workflows.
Skills under `skills/engineering/`, `skills/workflow/`, and `skills/tools/` are harness-agnostic.
Skills under `skills/opencode/` depend on OpenCode tools or plugins (`git-commit` and `agent-ipc`).

## Installation

### With GitHub CLI

Install all skills for OpenCode, or install a single harness-agnostic skill for another agent (such as `claude-code`, `codex`, or `cursor`):

```sh
# All skills for OpenCode
gh skill install gotenksIN/skills --all --agent opencode --scope user --force

# Single skill for another agent
gh skill install gotenksIN/skills engineering/codebase-design --agent claude-code --scope user

# List available skills or update installed skills
gh skill install gotenksIN/skills
gh skill update --all
```

### With skills CLI

Install interactively, target a single skill, or update installed skills with [`skills`](https://skills.sh) (pass `-g` for user-wide installs):

```sh
# Interactive install
npx skills add gotenksIN/skills

# Single skill for a specific agent (user-wide)
npx skills add gotenksIN/skills --skill codebase-design -a claude-code -g

# All skills for OpenCode (user-wide)
npx skills add gotenksIN/skills --all -a opencode -g -y

# Update installed skills
npx skills update
```

OpenCode reloads installed skills automatically.
Run `/reload` or start a new session if a skill does not appear.

Multi-step workflows reference generic agent roles (fast read-only discovery, strong reasoning, implementation, and independent review) and fall back to inline execution when a harness has no subagents.
Map those roles to your custom subagents in your agent instructions if you use specialized models.

## Available skills

`model` skills trigger automatically when relevant.
`user` skills run only when you invoke them explicitly (for example, `@modularity-audit` in OpenCode or `/modularity-audit` in Claude Code).

| Skill ID | Category | Invocation | Purpose |
| --- | --- | --- | --- |
| `codebase-design` | `engineering` | `model` | Design deep modules with low coupling, high cohesion, and clear seams. |
| `contract-testing` | `engineering` | `model` | Derive and write public-seam contract, boundary, and characterization tests. |
| `diagnosing-bugs` | `engineering` | `model` | Diagnose root causes through falsifiable hypotheses or static trace analysis. |
| `modularity-audit` | `engineering` | `user` | Audit repositories for churn hotspots, coupling smells, and refactor candidates. |
| `quality-audit` | `engineering` | `user` | Audit operational readiness across reliability, security, efficiency, and portability. |
| `reengineer` | `engineering` | `user` | Reverse-engineer legacy circuits, analyze blast radius, and slice safe refactors. |
| `domain-modeling` | `workflow` | `model` | Maintain canonical domain glossaries and high-signal architectural decision records. |
| `grill` | `workflow` | `model` | Stress-test plans, specs, and decisions through structured frontier questions. |
| `spec` | `workflow` | `user` | Synthesize or audit verifiable IEEE 830 specifications and use-case flows. |
| `review-branch` | `workflow` | `user` | Run parallel code-standards and spec-traceability reviews on a diff. |
| `repo-prune` | `workflow` | `user` | Prune redundant docs, agent instructions, and low-value tests in two phases. |
| `antigravity-cli` | `tools` | `model` | Run Antigravity CLI (`agy`) headless, streaming, MCP, plugin, and conversation commands. |
| `git-commit` | `opencode` | `model` | Enforce Git commit baselines, guard rules, and message formatting. |
| `agent-ipc` | `opencode` | `model` | Exchange mid-run status, blockers, and decisions across OpenCode sessions. |

## Validation

Run the validator and Python checks after editing any skill or script:

```sh
uv run python scripts/validate_skills.py
uvx ruff check .
uvx ruff format --check .
uvx ty check .
```
