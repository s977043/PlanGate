# PlanGate

**Build quality into AI-assisted development from the planning stage.**

[![GitHub release](https://img.shields.io/github/v/release/s977043/plangate)](https://github.com/s977043/plangate/releases)
[![CI](https://github.com/s977043/plangate/actions/workflows/ci.yml/badge.svg)](https://github.com/s977043/plangate/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/s977043/plangate/badge)](https://securityscorecards.dev/viewer/?uri=github.com/s977043/plangate)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/13340/badge)](https://www.bestpractices.dev/projects/13340)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![日本語](https://img.shields.io/badge/lang-%E6%97%A5%E6%9C%AC%E8%AA%9E-blue)](README.md)

PlanGate is an open-source workflow for Claude Code and Codex. You and the agent agree on what to change, what to leave untouched, and how to verify the result. After implementation, check the evidence against those criteria. Files capture progress and the reasons behind decisions so you can resume work across sessions or switch agents.

In the standard gated workflow, the agent waits for the required approval before writing production code.

[Set up PlanGate (Japanese)](https://s977043.github.io/PlanGate/pages/guides/getting-started.html) · [Create your first plan (Japanese)](https://s977043.github.io/PlanGate/pages/guides/first-plan.html) · [Hook coverage by installation method (Japanese)](https://s977043.github.io/PlanGate/pages/reference/hook-coverage.html)

## Try the plugin

From the root of a test Git project, choose one CLI. The Marketplace plugin does not include enforcement hooks.

### Claude Code

```bash
claude plugin marketplace add s977043/PlanGate
claude plugin install plangate@plangate --scope local
claude plugin list
```

### Codex

```bash
codex plugin marketplace add s977043/PlanGate
codex plugin add plangate@plangate
codex plugin list --json
```

Look for `plangate@plangate` with local scope and enabled status in Claude Code, or both installed and enabled set to true in Codex.

### Optional uninstall

Run only the line for the tool you installed.

```bash
claude plugin uninstall plangate@plangate --scope local --keep-data
codex plugin remove plangate@plangate
```

[Getting Started](docs/pages/guides/getting-started.md) · [Quickstart (日本語)](docs/pages/guides/first-plan.md) · [Architecture](docs/pages/explanation/product/architecture.md) · [Reference](docs/pages/reference/architecture-reference.md) · [minimal-node](examples/minimal-node/README.md) · [sample-task](examples/sample-task/plan.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Plugin README](plugin/plangate/README.md)

> PlanGate has earned the OpenSSF Best Practices Passing badge. This indicates that the project follows a baseline set of open source best practices for documentation, licensing, contribution process, quality, and security reporting. It is not a security guarantee or proof of being vulnerability-free.

![PlanGate overview](docs/assets/harness-plangate-readme-dark-v2.png)

## Where to Start (First 3 Pages, 15-30 minutes)

New to PlanGate? Read these 3 pages in order:

1. **[PlanGate guide (Japanese)](docs/plangate.md)** — Big picture, 5 phases, problems solved (~5 min)
2. **[Staged Adoption Guide (Phase 0 = canonical first run)](docs/staged-adoption-guide.md#phase-0-体験day-1)** — Start at Level 1 (Day 1). **30-min first run canonical source** (~10 min)
3. **[10-min hands-on (this README, later section)](#10-minute-tutorial)** — Minimal hands-on **short version**, pointer to #2 (~10 min)

To decide "is PlanGate right for our team", see [Philosophy (Japanese)](./docs/pages/explanation/product/philosophy.md) and [When NOT to use](docs/pages/explanation/product/when-not-to-use.md). For abbreviations (EH-X / WF-XX / V-X / C-X), see [Glossary](docs/pages/reference/glossary.md).

## What PlanGate Distributes

PlanGate distributes **"a safe pattern for AI-driven development"** — not a framework that lets AI do everything autonomously.

- **A checklist for the AI itself**: The agent uses `plan.md` to check the goal, scope, and steps; `todo.md` to track work and progress; and `test-cases.md` to check acceptance conditions. These are shared working artifacts that the AI creates and updates, not a list of steps that a human must perform in full. ToDo checkmarks track progress; verification outcomes are determined by acceptance criteria and fresh evidence.
- **Recovery and handoff**: After context compaction or an interruption, the agent can recover its current position and remaining work from up-to-date `INDEX.md` / `current-state.md` and the relevant plan, ToDo, and evidence. Shared artifacts also support handoff between Claude Code and Codex CLI. Before resuming execution, the agent rechecks the required approval and plan binding ([Context Lifecycle](docs/ai/context-lifecycle.md)).
- **Reusable decision history**: Keeping the plan, changes, decision rationale (for example, `decision-log.jsonl`), reviews, and verification evidence in the working context allows humans and other agents to inspect what happened and reuse the knowledge for similar tasks.

**Who approves?** When human approval before implementation (Human C-3) is required, the developer responsible for the task normally makes the decision if authorized. PlanGate does not assume that a tech lead approves every task. If the developer lacks authority or additional approval is required, the designated approver makes the decision. Modes, delegation conditions, and approval routes follow the existing contracts, including the [PlanGate guide](docs/plangate.md) and [Core Contract](docs/ai/core-contract.md). Neither CLI nor conversation-based approval ([settings contract](docs/ai/settings-wiring-contract.md)) removes the need for the required approval record.

| What PlanGate **does**                                                                             | What PlanGate **does not do**                        |
| -------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| Provides a pattern: plan → approve → implement → verify → handoff                                  | Let AI rewrite skills or prompts on its own          |
| Defines the approval boundaries of C-3 (Human), C-3' (AI arbitration limited to eligible runs within the Human-defined [rollout scope](docs/workflows/ai-loop/rollout-policy.md); out-of-scope or undeterminable runs, HO contact, and severe W-check disagreement, among others, escalate to Human C-3), and C-4/merge (Human), plus V-1 to V-4 verification | Allow unbounded autonomy across approval boundaries  |
| Makes failures and successes explainable after the fact (observation / reproducibility foundation) | Become a fully reproducible durable execution engine |
| Provides staged adoption levels (Level 1 to 5)                                                     | Force all features from day one                      |
| Stays Markdown-first to keep cognitive load low                                                    | Require SaaS or external stores                      |

> **Design center**: Not the Steering Loop (observation), but **evaluation → learning → governance**.
> The Steering Loop here means "the observation loop that records every control point into events.ndjson so the run can be replayed later." It is the _foundation_ of self-evolution, not its center.
> See [docs/philosophy.md (Japanese)](./docs/pages/explanation/product/philosophy.md#自己進化フレームの設計判断) and [`docs/working/discussions/`](docs/working/discussions/) for the 5-round Claude × Codex × Gemini strategy discussions.

## Evolving Our Open Source Practices

PlanGate provides approval and verification boundaries, but **the development process itself remains open to evidence-led improvement**. We compare observations from our own work with external research and practices, start with small reversible experiments, detect failures early, and adapt or remove practices that do not help. A proposal or pilot is not proof of effectiveness.

- **Values and continuous improvement**: [Practice Evolution Policy (Japanese)](docs/ai/practice-evolution-policy.md) — Adopt / Adapt / Transform / Defer and Fast Feedback, not a new execution contract
- **Decision-ready work**: [Decision-Ready Continuation Policy (Japanese)](docs/ai/decision-ready-continuation-policy.md) — continue _already authorized_ work while preparing a concise, evidence-backed human decision
- **Contributing and issue governance**: [CONTRIBUTING](CONTRIBUTING.md) / [Issue Governance](docs/ai/issue-governance.md) — the existing project rules; the issue-triage improvement history is tracked in the [Issue Triage Playbook (Japanese)](docs/ai/issue-triage-playbook.md)

**Scope**: These documents guide the PlanGate OSS project's practices. They do not automatically ship as plugin-enforced policy, grant new agent permissions, or relax C-3/C-3', human-owned C-4/merge, or Hardening Override boundaries. The [Core Contract](docs/ai/core-contract.md) and existing authoritative policies remain in force.

## Staged Adoption Levels

You **don't need to use all features from the start**. Adopt only what you need across 5 levels (Level 1 to 5).

| Level       | Scope                      | When to use                                                                          |
| ----------- | -------------------------- | ------------------------------------------------------------------------------------ |
| **Level 1** | Plan approval only         | You want a human gate before AI implements anything                                  |
| **Level 2** | + handoff                  | You want to standardize the wrap-up of each run                                      |
| **Level 3** | + hooks / validate         | You want hooks to enforce scope / approval / evidence invariants                     |
| **Level 4** | + metrics / outcome review | You want measurement-driven improvement (**self-evolution effectively starts here**) |
| **Level 5** | + eval / timeline          | Advanced features: dogfooding eval, experimental timeline                            |

New users should **start at Level 1**. Consider Level 4+ only after gaining operational experience.
Detailed guide: [Staged adoption guide](docs/staged-adoption-guide.md) (shipped in v8.7.0).

```mermaid
flowchart LR
    L1["Level 1<br/>plan approval"] --> L2["Level 2<br/>+ handoff"]
    L2 --> L3["Level 3<br/>+ hooks/validate"]
    L3 --> L4["Level 4<br/>+ metrics/outcome review<br/><b>self-evolution starts here</b>"]
    L4 --> L5["Level 5<br/>+ eval/timeline<br/><i>experimental</i>"]
    style L1 fill:#e1f5e1
    style L2 fill:#d4edda
    style L3 fill:#c3e6cb
    style L4 fill:#ffeaa7
    style L5 fill:#ffd6a5
```

> **About image updates**: The existing [`docs/assets/harness-plangate-readme-dark-v2.png`](docs/assets/harness-plangate-readme-dark-v2.png) is a v7-v8.6-era overview and remains valid. A new image reflecting the staged adoption levels and self-evolution frame shipped in v8.7.0 will be considered separately as a design task (outside this implementation phase).

## Current Status

As of **v8.26.0** (Latest), see the [CHANGELOG](CHANGELOG.md) for release history and changes to verification verdicts before upgrading.

## Requirements

| Type            | Tool                                                      | Purpose                                                                                                    |
| --------------- | --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| **Required**    | git / POSIX sh (bash/zsh) / python3                       | `bin/plangate` CLI and hook foundation                                                                     |
| **Recommended** | [Claude Code](https://docs.claude.com/claude-code)        | Main path for plan generation and exec (via slash commands)                                                |
| **Optional**    | [gh CLI](https://cli.github.com/)                         | PR/issue operations (C-4 gate via GitHub)                                                                  |
| **Optional**    | [Codex CLI](https://github.com/openai/codex)              | exec implementation agent (default) / C-2 / V-3 external review                                            |
| **Optional**    | [Gemini CLI](https://github.com/google-gemini/gemini-cli) | Parallel external review                                                                                   |
| **Optional**    | [Cursor](https://cursor.com/)                             | `PLANGATE_IMPL_AGENT=cursor` (partial support, [docs/rfc/provider-cursor.md](docs/rfc/provider-cursor.md)) |

OS: macOS / Linux (POSIX shell required). Use WSL on Windows. Without Claude Code, `bin/plangate` CLI still works for PBI document management and gate verification, but plan generation becomes manual.

## Install

### Option A: Marketplace (recommended)

See [Try the plugin](#try-the-plugin). Add the plugin after registering the marketplace.

Reserve direct copying for offline use or custom setups. Back up existing files first because uninstall can delete them ([#1636](https://github.com/s977043/PlanGate/issues/1636)).

### Option B: Clone and install script

```bash
git clone https://github.com/s977043/plangate.git ~/plangate
cd path/to/your-project
sh ~/plangate/install.sh       # auto-detects .claude/ and .codex/
```

Options:

```bash
sh ~/plangate/install.sh --claude    # Claude Code only
sh ~/plangate/install.sh --codex     # Codex only
sh ~/plangate/install.sh --dry-run   # preview changes without applying
```

> Hook registration is project-specific. In the PlanGate repository, preview changes with `bin/plangate doctor --fix --dry-run`. This does not repair a separate project. Test both allowed and blocked edits in a disposable project before relying on enforcement.
>
> **Prerequisites**: EH-13 (approval-token write guard) requires **`jq` and `sed`** on PATH (fail-closed since v8.19.0). Without either, Edit / Write and Bash are blocked with `exit 2`. Not required if you only install the plugin (it ships no hooks). See [staged adoption guide §1](docs/staged-adoption-guide.md) and [CHANGELOG](CHANGELOG.md).

### Option C: Copy `.claude/` directly

```bash
git clone https://github.com/s977043/plangate.git ~/plangate
cp -r ~/plangate/.claude/ path/to/your-project/.claude/
```

> [!NOTE]
> **New users should use Option A (Marketplace) or Option B (install script).**
> For existing users or staged migrations, dual-running the plugin alongside `.claude/` is technically supported, but be aware that same-named Skills / commands may resolve in non-obvious order.
> To explicitly invoke the plugin side, use the `plangate:<skill-or-agent>` prefix. See [plugin migration guide](docs/plangate-plugin-migration.md) for details.

## How It Works

The following is the baseline flow through Human C-3. AI handles most workflow steps and verification; the applicable steps and human decision points follow the existing modes and approval routes. C-4/merge remains Human-owned.

| Gate    | When                                     | Decision                       |
| ------- | ---------------------------------------- | ------------------------------ |
| **C-3** | After plan review, before implementation | APPROVE / CONDITIONAL / REJECT |
| **C-4** | After AI implements, on GitHub PR        | APPROVE / REQUEST CHANGES      |

```text
Human writes PBI → AI generates plan → [C-3: Human approves]
→ AI implements (TDD) → Auto-verify (L-0, V-1…V-4)
→ PR created → [C-4: Human reviews on GitHub] → Merge
```

Plan-first is the starting point; gate control, hook enforcement, and built-in verification preserve that plan's quality all the way to the implementation. The rows are not equal weights — the plan is the source of quality, and the rest safeguard it.

| Concept                   | Description                                                                              |
| ------------------------- | ---------------------------------------------------------------------------------------- |
| Plan-first                | PBI → plan / todo / test-cases before any code                                           |
| Gate control              | C-3 plan approval and C-4 PR review fix human decision points                            |
| Hook enforcement          | v8.5 checks plan / approval / evidence / scope / review invariants through hooks and CLI |
| Built-in verification     | L-0 lint fix, V-1 acceptance check, V-3 external review                                  |
| Persistent artifacts      | `docs/working/TASK-XXXX/` keeps plan, review, tests, handoff                             |
| Separated execution layer | v7: Workflow / Skill / Agent separated for reusability                                   |
| Control OS                | v7.2+: Intent / Mode / GatePolicy / Evidence Ledger / Completion Gate                    |

## Quick Start

```bash
# 1. Create working context
/working-context TASK-XXXX

# 2. Generate plan + todo + test cases + self-review
/ai-dev-workflow TASK-XXXX plan

# 3. [C-3 Gate] Human reviews plan, then execute
/ai-dev-workflow TASK-XXXX exec
```

Details: [docs/plangate.md](docs/plangate.md)

## 10-Minute Tutorial

This example uses an approval route that requires Human C-3. The gates for your task depend on its mode and approval route. See the [PlanGate guide](docs/plangate.md).

### Step 1: Create working context

```bash
/working-context TASK-0001
```

Creates `docs/working/TASK-0001/pbi-input.md` and related artifact files.

### Step 2: Fill in PBI INPUT PACKAGE (human)

Edit `docs/working/TASK-0001/pbi-input.md`:

- **Why** — business context, problem being solved
- **What** — scope in / out
- **Acceptance criteria** — verifiable, testable conditions

### Step 3: Generate plan

```bash
/ai-dev-workflow TASK-0001 plan
```

AI produces: `plan.md`, `todo.md`, `test-cases.md`, `review-self.md`

### Step 4: C-3 Gate — Human reviews and approves (human)

The authorized developer responsible for the task (or the designated approver) reviews `plan.md`, `todo.md`, `test-cases.md`, and the review results, then decides:

- **APPROVE** → issue the required approval record and proceed to exec
- **CONDITIONAL** → apply the required fixes, rerun the abbreviated C-1 check, and issue an APPROVED record for the finalized plan before proceeding to exec
- **REJECT** → revise PBI and regenerate plan

The approver follows the [C-3 approval mode contract](docs/ai/settings-wiring-contract.md#c-3-approval-mode-設定eh-3-conversation-経路-task-0144) for the default CLI mode or the configured conversation mode. Proceed to Step 5 once the approval record is `APPROVED`.

### Step 5: Execute

```bash
/ai-dev-workflow TASK-0001 exec
```

AI implements with TDD, runs lint fix (L-0), acceptance check (V-1), external review (V-3), and creates a PR.

### Step 6: C-4 Gate — PR review on GitHub (human)

Review the PR on GitHub and merge when ready. Done.

See `examples/sample-task/` for a complete worked example of all artifact files.

## Plugin vs `.claude/` — Which to use?

|                   | Plugin (via plugin registration)                                                | `.claude/` copy                      |
| ----------------- | ------------------------------------------------------------------------------- | ------------------------------------ |
| **Use case**      | Base layer for multiple projects                                                | Single project or full customization |
| **Update**        | Re-clone and re-register                                                        | Manual `git pull`                    |
| **Customization** | Project `.claude/` overrides plugin                                             | Edit directly                        |
| **Conflict risk** | Low through namespacing, but duplicate command / skill resolution still matters | None                                 |

For a new installation, choose one method. During migration or advanced customization, you may run the plugin as a base layer and keep project-specific overrides in `.claude/`.
See [plugin/plangate/README.md](plugin/plangate/README.md) for plugin registration instructions.

## Repository Layout

```text
/bin                     — plangate CLI (init / doctor / status / validate / validate-schemas / review / exec / eval / abort / timeline / resume)
/docs                    — Knowledge and workflow documentation
  /ai                    — Shared rules, role definitions, execution contract, Model Profile, Prompt Assembly, Eval framework (v8.3+)
    /contracts           — Phase-specific contracts × 7 (plan / classify / approve-wait / execute / review / verify / handoff)
    /adapters            — Profile-specific adapters × 4 (outcome_first / outcome_first_strict / explicit_short / legacy_or_unknown)
    /eval-cases          — Model migration eval observation points × 8 (v8.3+)
  /workflows             — v7 Workflow definitions (WF-01 to WF-05 + Orchestrator)
  /working               — Per-ticket working context (TASK-XXXX/, PBI-XXX/)
/schemas                 — JSON Schemas (plan / handoff / status / approval / model-profile / Structured Outputs / eval-result etc.)
/workflows               — v8 Workflow DSL (5-mode YAML: ultra-light / light / standard / high-risk / critical)
/.claude                 — Claude Code configuration
/.codex                  — Codex CLI configuration
/plugin/plangate         — Claude Code plugin package
/scripts                 — Helper scripts, hooks, parsers, CI helpers
/examples                — Worked examples of PlanGate artifacts
/tests                   — CLI / hook test suite (fixtures + hooks + extras + run-tests.sh)
```

## Claude Code + Codex CLI

PlanGate is designed for use with both Claude Code and Codex CLI. Shared rules are centralized in [docs/ai/project-rules.md](docs/ai/project-rules.md); tool-specific entry files are kept thin.

| Tool        | Entry file                                           | Config              |
| ----------- | ---------------------------------------------------- | ------------------- |
| Claude Code | [CLAUDE.md](CLAUDE.md)                               | `.claude/`          |
| Codex CLI   | [AGENTS.md](AGENTS.md)                               | `.codex/`           |
| Shared      | [docs/ai/project-rules.md](docs/ai/project-rules.md) | `docs/`, `scripts/` |

Role details: [docs/ai/tool-roles.md](docs/ai/tool-roles.md)

## CLI

`bin/plangate` is a POSIX sh CLI for local PlanGate task contexts.

```bash
bin/plangate init TASK-XXXX
bin/plangate status TASK-XXXX
bin/plangate validate TASK-XXXX --mode high-risk
bin/plangate validate-schemas TASK-XXXX
bin/plangate eval TASK-XXXX --no-write
PLANGATE_EXTERNAL_REVIEWER=gemini bin/plangate review TASK-XXXX --phase c2
PLANGATE_IMPL_AGENT=opencode bin/plangate exec TASK-XXXX --mode standard
```

- `validate --mode <mode>` reads `gate_enforcement.c3.required_artifacts` from `workflows/<mode>.yaml`.
- `validate-schemas` validates task artifacts against JSON Schemas.
- `eval` generates `eval-result.{md,json}` with 8-observation evaluation and release blocker detection.
- `review` dispatches an external reviewer provider and writes `review-external.md`.
- `exec` blocks execution unless the C-3 gate is `APPROVED`.

## Testing

Run the CLI / hook test suites locally:

```bash
sh tests/run-tests.sh
sh tests/hooks/run-tests.sh
```

Test status (latest):

| Suite                      |                  Count | Main coverage                                                                                          |
| -------------------------- | ---------------------: | ------------------------------------------------------------------------------------------------------ |
| `tests/run-tests.sh`       | all PASS (CI-verified) | CLI, Workflow DSL, schema validate, eval, metrics v1, reporting, provider dispatch, fixture validation |
| `tests/hooks/run-tests.sh` | all PASS (CI-verified) | EH-1 to EH-9 / EHS-1 to EHS-3, default / strict / bypass mode behavior                                 |

Main coverage:

- `plangate validate --dir` — complete-task / missing-approval / stale-plan-hash / broken-pbi fixtures
- `plangate validate --mode <mode>` — artifact list determined dynamically from Workflow DSL
- `plangate validate-schemas` — JSON Schema compliance for task artifacts
- `plangate eval` — 8-observation evaluation, baseline comparison, release blocker detection
- `plangate metrics` — workflow event collection / reporting (introduced in v8.6.0)
- `plangate review` — external reviewer provider dispatch
- `plangate exec` — blocked execution when the C-3 gate has not cleared
- hook enforcement — plan / approval / hash / test-cases / evidence / forbidden_files / merge approvals / V-3 review checks

CI runs the same CLI / hook suites on every PR via `.github/workflows/test.yml`.

## Metrics v1 — 5-minute quickstart (introduced in v8.6.0)

PlanGate introduces structured workflow event collection and aggregation since v8.6.0 (Reporting & Retrospective v1 added in v8.9.0).
It is opt-in: existing workflows are unaffected.

```bash
# 1. After a TASK completes, collect events (append-only NDJSON)
bin/plangate metrics TASK-XXXX --collect

# 2. Show summary for that TASK
bin/plangate metrics TASK-XXXX --report

# 3. Aggregate across all TASKs (hook violations / C-3 / V-1 / C-4 / by mode)
bin/plangate metrics --report --aggregate

# 4. Emit JSON (for baseline comparison or CI pipelines)
bin/plangate metrics TASK-XXXX --report --json
```

Sample artifacts:

- [`examples/sample-task/metrics-events.ndjson`](examples/sample-task/metrics-events.ndjson) — minimal 8-event example
- [`examples/sample-task/metrics-summary.md`](examples/sample-task/metrics-summary.md) — sample `--report` output

| Item                | Location / Spec                                                                                                                                                    |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Event schema        | [`schemas/plangate-event.schema.json`](schemas/plangate-event.schema.json) — 11 events, `additionalProperties: false`                                              |
| Event log           | `docs/working/_metrics/events.ndjson` — **excluded by `.gitignore`, never committed**                                                                              |
| Privacy policy      | [`docs/ai/metrics-privacy.md`](docs/ai/metrics-privacy.md) — only §3 Allowed fields are emitted; §4 Forbidden is blocked at the schema level                       |
| Privacy enforcement | Hook EH-8 (`scripts/hooks/check-metrics-privacy.sh`) — checks staging for events.ndjson / Forbidden fields                                                         |
| Baseline            | [`docs/ai/eval-baselines/2026-05-04-baseline.{md,json}`](docs/ai/eval-baselines/) — fixed snapshot just after v8.5.0, the comparison anchor for later improvements |
| Operational guide   | [`docs/ai/metrics.md`](docs/ai/metrics.md) — 9-chapter guide                                                                                                       |

> [!NOTE]
> **`docs/working/_metrics/events.ndjson` is never committed to the public repo.** Privacy is enforced by three layers: `.gitignore` + Hook EH-8 + schema `additionalProperties: false`.

## Provider Support

PlanGate's governance workflow is designed to be provider-agnostic.
The gate mechanism, artifact schemas, and `run.ndjson` log format work independently of the AI tool used.

| Provider    | Role                                                                                     | Status                                                                                                        |
| ----------- | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| Claude Code | Plan generation, exec orchestration                                                      | Fully supported                                                                                               |
| Codex CLI   | External review (default, C-2 / V-3), exec implementation agent (default), parallel exec | Fully supported                                                                                               |
| Gemini CLI  | External review                                                                          | Supported — `PLANGATE_EXTERNAL_REVIEWER=gemini plangate review`                                               |
| OpenCode    | Implementation agent                                                                     | Supported — `PLANGATE_IMPL_AGENT=opencode plangate exec`                                                      |
| Cursor      | Implementation agent                                                                     | Partial — [RFC](docs/rfc/provider-cursor.md) / [quickstart](docs/cursor/quickstart.md) / `.cursor/hooks.json` |

To contribute support for a new provider, see [CONTRIBUTING.md](CONTRIBUTING.md#adding-a-new-provider).

## Read Next

| Document                                                                                           | Description                                                                                 |
| -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| [docs/pages/explanation/product/philosophy.md](./docs/pages/explanation/product/philosophy.md)     | Philosophy, problem framing, harness engineering positioning                                |
| [docs/index.md](docs/index.md)                                                                     | GitHub Pages documentation entry point                                                      |
| [docs/plangate.md](docs/plangate.md)                                                               | PlanGate guide, operating procedures, phase descriptions                                    |
| [docs/plangate-v7-hybrid.md](docs/plangate-v7-hybrid.md)                                           | v7 hybrid architecture                                                                      |
| [docs/orchestrator-mode.md](docs/orchestrator-mode.md)                                             | Parent-Child PBI Orchestrator Mode specification                                            |
| [docs/workflows/README.md](docs/workflows/README.md)                                               | WF-01 to WF-05 Workflow definitions                                                         |
| [docs/ai/core-contract.md](docs/ai/core-contract.md)                                               | Execution contract canonical (Iron Law / Stop rules / Output discipline)                    |
| [docs/ai/model-profiles.yaml](docs/ai/model-profiles.yaml)                                         | Per-execution-model 4 profiles (v8.3)                                                       |
| [docs/ai/prompt-assembly.md](docs/ai/prompt-assembly.md)                                           | 4-layer prompt assembly (v8.3)                                                              |
| [docs/ai/structured-outputs.md](docs/ai/structured-outputs.md)                                     | Structured Outputs / JSON Schema policy (v8.3+)                                             |
| [docs/ai/eval-plan.md](docs/ai/eval-plan.md)                                                       | Model migration eval framework (8 observations)                                             |
| [docs/ai/eval-runner.md](docs/ai/eval-runner.md)                                                   | Machine evaluation CLI spec for `bin/plangate eval`                                         |
| [docs/ai/responsibility-boundary.md](docs/ai/responsibility-boundary.md)                           | CLAUDE.md / Skill / Hook responsibility boundary                                            |
| [docs/ai/tool-policy.md](docs/ai/tool-policy.md)                                                   | Phase-specific allowed_tools definition                                                     |
| [docs/ai/hook-enforcement.md](docs/ai/hook-enforcement.md)                                         | v8.5 Hook enforcement 10/10 implementation status                                           |
| [docs/cursor/quickstart.md](docs/cursor/quickstart.md)                                             | Cursor setup (Level 1–3)                                                                    |
| [docs/rfc/provider-cursor.md](docs/rfc/provider-cursor.md)                                         | Cursor Provider RFC                                                                         |
| [docs/plangate-plugin-migration.md](docs/plangate-plugin-migration.md)                             | Using and migrating to Claude Code plugin                                                   |
| [docs/pages/guides/governance/oss-governance.md](./docs/pages/guides/governance/oss-governance.md) | OSS publication settings and operational decisions                                          |
| [CHANGELOG.md](CHANGELOG.md)                                                                       | Major release history                                                                       |
| [docs/working/discussions/](docs/working/discussions/)                                             | Claude × Codex × Gemini strategy discussion logs (5 rounds, rationale for v8.7.0 main axis) |

## Japanese README

[日本語版 README はこちら → README.md](README.md)

## License

MIT — see [LICENSE](LICENSE)
