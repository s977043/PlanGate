# PlanGate

**Build quality into AI-assisted development from the planning stage.**

[![GitHub release](https://img.shields.io/github/v/release/s977043/plangate)](https://github.com/s977043/plangate/releases)
[![CI](https://github.com/s977043/plangate/actions/workflows/ci.yml/badge.svg)](https://github.com/s977043/plangate/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/s977043/plangate/badge)](https://securityscorecards.dev/viewer/?uri=github.com/s977043/plangate)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/13340/badge)](https://www.bestpractices.dev/projects/13340)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![日本語](https://img.shields.io/badge/lang-%E6%97%A5%E6%9C%AC%E8%AA%9E-blue)](README.md)

PlanGate is an open-source workflow for Claude Code and Codex. You and the agent agree on what to change, what to leave untouched, and how to verify the result. After implementation, you check the evidence against those criteria. Files capture progress and the reasons behind decisions, so you can resume work across sessions or switch agents.

In the standard gated workflow, the agent waits for the required approval before writing production code.

[Set up PlanGate (Japanese)](https://s977043.github.io/PlanGate/pages/guides/getting-started.html) · [Create your first plan (Japanese)](https://s977043.github.io/PlanGate/pages/guides/first-plan.html) · [Hook coverage by installation method (Japanese)](https://s977043.github.io/PlanGate/pages/reference/hook-coverage.html)

![PlanGate overview](docs/assets/harness-plangate-readme-dark-v2.png)

## The Problem It Solves

Suppose you hand an agent the request "the same notification arrives twice." Should notifications with the same ID be merged only when they appear in one processing run, or across separate runs too? The expected result depends on the answer.

PlanGate has you write down forks like this as acceptance criteria before implementation, where a person can check them. For example ([try this example, in Japanese](docs/pages/guides/first-plan.md)):

- Passing `A, A` in one call delivers only `A`
- Passing `A` in separate calls delivers `A` every time

It also fits if any of these sound familiar (more in [Why PlanGate, Japanese](docs/pages/explanation/product/why-plangate.md)):

- The agent runs ahead of the scope and quickly builds the wrong thing
- Watching every step is too much work, but full autonomy feels risky
- The history of the work lives only in chat logs, so you cannot explain it later

It is not a fit for everything, such as one-off throwaway scripts ([When NOT to use, Japanese](docs/pages/explanation/product/when-not-to-use.md)).

## How It Works in 30 Seconds

```text
Human writes PBI → AI generates plan → [C-3: Human approves]
→ AI implements (TDD) → Auto-verify (L-0, V-1…V-4)
→ PR created → [C-4: Human reviews on GitHub] → Merge
```

| Gate    | When                                     | Decision                       |
| ------- | ---------------------------------------- | ------------------------------ |
| **C-3** | After plan review, before implementation | APPROVE / CONDITIONAL / REJECT |
| **C-4** | After AI implements, on GitHub PR        | APPROVE / REQUEST CHANGES      |

This is the baseline flow through Human C-3. AI handles most workflow steps and verification; the applicable steps and human decision points follow the existing modes and approval routes. C-4/merge remains Human-owned. For abbreviations, see the [glossary (Japanese)](docs/pages/reference/glossary.md).

Planning first is where quality comes from. Gates and verification keep that quality from leaking away on the way to the implementation.

**Who approves?** When human approval before implementation (Human C-3) is required, the developer responsible for the task normally makes the decision if authorized. PlanGate does not assume that a tech lead approves every task. If the developer lacks authority or additional approval is required, the designated approver makes the decision. Modes, delegation conditions, and approval routes follow the existing contracts, including the [PlanGate guide](docs/plangate.md) and [Core Contract](docs/ai/core-contract.md). Stating approval in a conversation does not create an approval record ([settings contract](docs/ai/settings-wiring-contract.md)) and does not remove the need for the required one.

## What It Does and Does Not Do

PlanGate distributes **"a safe pattern for AI-driven development"**, not a framework that lets AI do everything autonomously.

| What PlanGate **does** | What PlanGate **does not do** |
| --- | --- |
| Provides a pattern: plan → approve → implement → verify → handoff | Let AI rewrite skills or prompts on its own |
| Defines the C-3 / C-3' / C-4 approval boundaries and V-1 to V-4 verification | Allow unbounded autonomy across approval boundaries |
| Makes failures and successes explainable after the fact (observation and reproduction foundation) | Become a fully reproducible durable execution engine |
| Provides staged adoption levels | Force all features from day one |
| Stays Markdown-first to keep cognitive load low | Require SaaS or external stores |

C-3 (Human) and C-4/merge (Human) are the human decision points. C-3' is AI arbitration limited to eligible runs within the Human-defined [rollout scope](docs/workflows/ai-loop/rollout-policy.md); out-of-scope or undeterminable runs, HO contact, and severe W-check disagreement, among others, escalate to Human C-3.

The artifacts serve these purposes:

- **A checklist for the AI itself**: The agent uses `plan.md` to check the goal, scope, and steps, `todo.md` to track order and progress, and `test-cases.md` to check acceptance conditions. The AI creates and updates these and shares them with you. ToDo checkmarks only track progress; pass or fail is decided by acceptance criteria and fresh evidence.
- **Recovery and handoff**: After an interruption, the agent can find its position and remaining work from up-to-date `INDEX.md` / `current-state.md` and the relevant plan, ToDo, and evidence. This also works between Claude Code and Codex CLI. Before resuming, the agent rechecks the required approval and plan binding ([Context Lifecycle](docs/ai/context-lifecycle.md)).
- **Reusable decision history**: The plan, changes, decision rationale (for example, `decision-log.jsonl`), reviews, and verification evidence stay on file, so you can inspect what happened later and reuse it for similar tasks.

## Try It

### Try the plugin

From the root of a test Git project, choose one CLI. The Marketplace plugin does not include enforcement hooks.

#### Claude Code

```bash
claude plugin marketplace add s977043/PlanGate
claude plugin install plangate@plangate --scope local
claude plugin list
```

#### Codex

```bash
codex plugin marketplace add s977043/PlanGate
codex plugin add plangate@plangate
codex plugin list --json
```

Look for `plangate@plangate` with local scope and enabled status in Claude Code, or both installed and enabled set to true in Codex.

#### Optional uninstall

Run only the line for the tool you installed.

```bash
claude plugin uninstall plangate@plangate --scope local --keep-data
codex plugin remove plangate@plangate
```

### Quick Start

These are slash commands you type inside a Claude Code session. For Codex, see [Create your first plan (Japanese)](docs/pages/guides/first-plan.md).

```bash
# 1. Create working context
/working-context TASK-XXXX

# 2. Generate plan + todo + test cases + self-review
/ai-dev-workflow TASK-XXXX plan

# 3. [C-3 Gate] Human reviews plan, then execute
/ai-dev-workflow TASK-XXXX exec
```

Steps and examples: [Create your first plan (Japanese)](docs/pages/guides/first-plan.md) · [PlanGate guide (Japanese)](docs/plangate.md) · [minimal-node](examples/minimal-node/README.md) · [worked artifact example](examples/sample-task/plan.md)

### 10-Minute Tutorial

This example uses the approval route that requires Human C-3. The [workflow walkthrough in the PlanGate guide (Japanese)](docs/plangate.md#運用の流れ実際の手順) has the details.

1. **Create the working context**: `/working-context TASK-0001` creates `docs/working/TASK-0001/pbi-input.md` and related files.
2. **Write the PBI (human)**: In `pbi-input.md`, describe why, what is in and out of scope, and acceptance criteria you can verify.
3. **Generate the plan**: `/ai-dev-workflow TASK-0001 plan` produces `plan.md`, `todo.md`, `test-cases.md`, and `review-self.md`.
4. **Decide at C-3 (human)**: Review the plan and the review results.
   - APPROVE: issue the required approval record
   - CONDITIONAL: apply the required fixes, rerun the abbreviated C-1 check, and issue an APPROVED record for the finalized plan
   - REJECT: revise the PBI and regenerate the plan
5. **Execute**: Once the approval record is `APPROVED`, run `/ai-dev-workflow TASK-0001 exec`. The AI implements with TDD, runs L-0, V-1, and V-3, and opens a PR.
6. **Review the PR at C-4 (human)**: Review on GitHub and merge.

For how to issue the approval record, see the [C-3 approval command (Japanese)](docs/c3-approval-command.md). For re-issuing a record, and for environments that only have the plugin installed, see the workflow section of the [PlanGate guide (Japanese)](docs/plangate.md).

### Install (other methods)

- **Option A: From the Marketplace (recommended)** — the steps in [Try the plugin](#try-the-plugin) above.
- **Option B: Clone and run `install.sh`** — installs into `.claude/` and `.codex/`.
- **Option C: Copy `.claude/` directly**

For Option B / C steps and options, see the [Plugin README](plugin/plangate/README.md) and the [plugin migration guide](docs/plangate-plugin-migration.md) (both mostly Japanese). Reserve direct copying for offline use or custom setups. Back up existing files first because uninstall can delete them ([#1636](https://github.com/s977043/PlanGate/issues/1636)).

> **Prerequisites**: `python3` is required for `install.sh` manifest generation and uninstall (it stops with an error if missing).
>
> If you wire the hooks, EH-13 (approval-token write guard) also requires **`jq` and `sed`** on PATH (fail-closed since v8.19.0). Without either, Edit / Write and Bash are blocked with `exit 2`. Not required if you only install the plugin (it ships no hooks). See [staged adoption guide §1](docs/staged-adoption-guide.md) and [CHANGELOG](CHANGELOG.md).

### Plugin vs `.claude/`

For a new installation, choose one method. The plugin suits a base layer shared by multiple projects, and you update it by re-cloning and re-registering. A `.claude/` copy suits a single project or full customization, and you update it with a manual `git pull`. During migration or advanced customization, you may keep project-specific overrides in `.claude/` on top of the plugin. Watch the resolution order of same-named commands and skills, and use `plangate:<skill-or-agent>` to invoke the plugin side explicitly ([plugin migration guide](docs/plangate-plugin-migration.md)).

### `/plangate-setup`

To detect, present, and re-verify missing setup items interactively, use `/plangate-setup` in Claude Code or the `setup_coordinator` agent in Codex CLI. The AI only presents the steps; it does not run Human-owned operations such as applying settings. `bin/plangate doctor --json` is the verification source ([skill definition](.agents/skills/plangate-setup/SKILL.md)).

## What Is Enforced and What Is Convention

- **The Marketplace plugin ships no hooks.** The plugin alone cannot forcibly stop an edit.
- **With hooks wired**: hooks and the CLI check plan / approval / evidence / scope / review invariants. Whether a hook blocks or only warns depends on the hook ([default behavior and wiring status](docs/ai/hook-enforcement.md)).
- **CLI**: `bin/plangate exec` blocks execution unless the C-3 gate is `APPROVED`.
- For what gets stopped under each installation method, see [Hook Coverage (Japanese)](docs/pages/reference/hook-coverage.md).

Running `bin/plangate doctor --fix --dry-run` at the root of the PlanGate repository previews the settings for that repository. It does not repair a separate project. If approval must be mandatory, check each project's wiring and confirm in an isolated environment that approved edits pass and unapproved edits are stopped.

`bin/plangate` is the CLI in the PlanGate repository (the plugin does not include it).

```bash
bin/plangate init TASK-XXXX
bin/plangate status TASK-XXXX
bin/plangate validate TASK-XXXX --mode high-risk
bin/plangate exec TASK-XXXX --mode standard
```

For the other subcommands, see the [reference (Japanese)](docs/pages/reference/architecture-reference.md#cli-の入口); for evaluation, the [`bin/plangate eval` spec](docs/ai/eval-runner.md); for measurement, the [Metrics v1 guide](docs/ai/metrics.md) and its [privacy policy](docs/ai/metrics-privacy.md).

## Staged Adoption Levels

You **don't need to use all features from the start**. Adopt only what you need across 5 levels.

| Level       | Scope                      | When to use                                                                          |
| ----------- | -------------------------- | ------------------------------------------------------------------------------------ |
| **Level 1** | Plan approval only         | You want a human gate before AI implements anything                                  |
| **Level 2** | + handoff                  | You want to standardize the wrap-up of each run                                      |
| **Level 3** | + hooks / validate         | You want hooks to enforce scope / approval / evidence invariants                     |
| **Level 4** | + metrics / outcome review | You want measurement-driven improvement (**self-evolution effectively starts here**) |
| **Level 5** | + eval / timeline          | Advanced features: dogfooding eval, experimental timeline                            |

New users should **start at Level 1**. Consider Level 4+ only after gaining operational experience.
Detailed guide: [Staged adoption guide](docs/staged-adoption-guide.md).

## Provider Support

PlanGate's governance workflow is designed to be provider-agnostic.
The gate mechanism, artifact schemas, and `run.ndjson` log format work independently of the AI tool used.

| Provider    | Role                                                                                     | Status                                                                                                        |
| ----------- | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| Claude Code | Plan generation, exec orchestration                                                      | Fully supported                                                                                               |
| Codex CLI   | External review (default, C-2 / V-3), exec implementation agent (default), parallel exec | Supported, but Codex-side hooks [are not registered and do not fire](docs/ai/settings-wiring-contract.md) (measured 2026-08-13) |
| Gemini CLI  | External review                                                                          | Supported — `PLANGATE_EXTERNAL_REVIEWER=gemini plangate review`                                               |
| OpenCode    | Implementation agent                                                                     | Supported — `PLANGATE_IMPL_AGENT=opencode plangate exec`                                                      |
| Cursor      | Implementation agent                                                                     | Partial — [RFC](docs/rfc/provider-cursor.md) / [quickstart](docs/cursor/quickstart.md) / `.cursor/hooks.json` |

When you use Claude Code and Codex CLI together, shared rules live in [project-rules](docs/ai/project-rules.md) and the entry files [CLAUDE.md](CLAUDE.md) / [AGENTS.md](AGENTS.md) are kept thin ([role details](docs/ai/tool-roles.md)). To add a provider, see [CONTRIBUTING.md](CONTRIBUTING.md#adding-a-new-provider).

## Requirements

| Type            | Tool                                                      | Purpose                                                                                                    |
| --------------- | --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| **Required**    | git / POSIX sh (bash/zsh) / python3                       | `bin/plangate` CLI and hook foundation                                                                     |
| **Recommended** | [Claude Code](https://docs.claude.com/claude-code)        | Main path for plan generation and exec (via slash commands)                                                |
| **Optional**    | [gh CLI](https://cli.github.com/)                         | PR/issue operations (C-4 gate via GitHub)                                                                  |
| **Optional**    | [Codex CLI](https://github.com/openai/codex)              | exec implementation agent (default) / C-2 / V-3 external review (guarded execution via `scripts/codex-guarded.sh` recommended) |
| **Optional**    | [Gemini CLI](https://github.com/google-gemini/gemini-cli) | Parallel external review                                                                                   |
| **Optional**    | [Cursor](https://cursor.com/)                             | `PLANGATE_IMPL_AGENT=cursor` (partial support, [docs/rfc/provider-cursor.md](docs/rfc/provider-cursor.md)) |

OS: macOS / Linux (POSIX shell required). Use WSL on Windows. Without Claude Code, `bin/plangate` CLI still works for PBI document management and gate verification, but plan generation becomes manual.

## Current Status

As of **v8.26.0** (Latest), see the [CHANGELOG](CHANGELOG.md) for release history and changes to verification verdicts before upgrading.

## Read Next

Many of these documents are currently in Japanese.

### Evaluating PlanGate

- [Why PlanGate](docs/pages/explanation/product/why-plangate.md) — decide whether you need it
- [When NOT to use](docs/pages/explanation/product/when-not-to-use.md) — cases where you should not adopt it
- [Philosophy](docs/pages/explanation/product/philosophy.md) — design center: evaluation → learning → governance
- [Product FAQ](docs/pages/reference/product-faq.md) — common adoption questions

### Using PlanGate

- [Getting Started](docs/pages/guides/getting-started.md) — installation and the Phase 0 trial
- [Staged Adoption Guide](docs/staged-adoption-guide.md#phase-0-体験day-1) — the canonical 30-minute first run
- [PlanGate guide](docs/plangate.md) — big picture, phases, and operating steps
- [Troubleshooting](TROUBLESHOOTING.md) — common setup problems

### Contributing

- [Contributing](CONTRIBUTING.md) — contribution flow and development setup
- [Project rules](docs/ai/project-rules.md) — repository layout and development rules
- [Architecture](docs/pages/explanation/product/architecture.md) — governance and execution layers
- [Documentation index](docs/index.md) — entry point to all documentation

## Contributing, Security, and License

See [CONTRIBUTING.md](CONTRIBUTING.md) to contribute and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community standards. Run the CLI and hook tests with the commands below. CI runs them on every PR through `.github/workflows/test.yml`.

```bash
sh tests/run-tests.sh
sh tests/hooks/run-tests.sh
```

The development process itself is not treated as finished; we improve it based on observations and evidence ([Practice Evolution Policy](docs/ai/practice-evolution-policy.md) / [Decision-Ready Continuation Policy](docs/ai/decision-ready-continuation-policy.md) / [Issue Governance](docs/ai/issue-governance.md)). This does not ship anything to plugin users automatically or change how gates behave, and approval boundaries follow the [Core Contract](docs/ai/core-contract.md) and the existing authoritative policies.

To report a vulnerability, follow [SECURITY.md](SECURITY.md).

> PlanGate has earned the OpenSSF Best Practices Passing badge. This indicates that the project follows a baseline set of open source best practices for documentation, licensing, contribution process, quality, and security reporting. It is not a security guarantee or proof of being vulnerability-free.

Licensed under MIT — see [LICENSE](LICENSE).
