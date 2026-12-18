# PlanGate

> "No approval, no code." — A gate-driven workflow for AI coding agents.  
> 日本語: AI コーディングエージェントのための軽量ガバナンスハーネス。

[![GitHub release](https://img.shields.io/github/v/release/s977043/plangate)](https://github.com/s977043/plangate/releases)
[![CI](https://github.com/s977043/plangate/actions/workflows/ci.yml/badge.svg)](https://github.com/s977043/plangate/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/s977043/plangate/badge)](https://securityscorecards.dev/viewer/?uri=github.com/s977043/plangate)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/13340/badge)](https://www.bestpractices.dev/projects/13340)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![日本語](https://img.shields.io/badge/lang-%E6%97%A5%E6%9C%AC%E8%AA%9E-blue)](README.md)

> PlanGate has earned the OpenSSF Best Practices Passing badge. This indicates that the project follows a baseline set of open source best practices for documentation, licensing, contribution process, quality, and security reporting. It is not a security guarantee or proof of being vulnerability-free.

PlanGate is a governance-first workflow harness that helps AI coding agents create and check their own plans and task lists.
It keeps work state and decision rationale outside the conversation so work can continue across sessions and agents.
In the gated, plan-first flow, agents prepare a plan, task list, and acceptance tests before implementation and do not write production code until the required approval is in place.
The plan is where quality is shaped first; the approval gates and verification then carry that quality through to the implementation without leaks — quality originates in the plan and is preserved downstream.

Unlike agent frameworks that focus on autonomy, PlanGate focuses on **approval boundaries, auditability, and Scrum-friendly delivery**.

![PlanGate overview](docs/assets/harness-plangate-readme-dark-v2.png)

## Where to Start (First 3 Pages, 15-30 minutes)

New to PlanGate? Read these 3 pages in order:

1. **[PlanGate guide (Japanese)](docs/plangate.md)** — Big picture, 5 phases, problems solved (~5 min)
2. **[Staged Adoption Guide (Phase 0 = canonical first run)](docs/staged-adoption-guide.md#phase-0-体験day-1)** — Start at Level 1 (Day 1). **30-min first run canonical source** (~10 min)
3. **[10-min hands-on (this README, later section)](#10-minute-hands-on-tutorial)** — Minimal hands-on **short version**, pointer to #2 (~10 min)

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
- **Decision-ready work**: [Decision-Ready Continuation Policy (Japanese)](docs/ai/decision-ready-continuation-policy.md) — continue *already authorized* work while preparing a concise, evidence-backed human decision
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

As of **v8.26.0** (Latest), you can try ai-loop v2 as a **non-authoritative preview** in a clone of the upstream repository (`python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py`; steps in `docs/ai/ai-loop-v2/preview-try.md`), and send feedback through the new `ai-loop v2 preview feedback` issue template (#1690 — not distributed through the plugin). In **v8.25.0**, EH-3 lets a session without `PLANGATE_HOOK_TASK` (no-task) **create** an unapproved TASK's `plan.md` for the first time with `Write`, only when every condition holds (#1649 — editing an existing plan.md is still blocked; this applies to the upstream repository with the hooks wired, and the plugin distribution does not ship hooks). The plugin skills also tighten their verification rules: an expected value that the pre-change code already satisfies is no longer evidence of the change (WARN, or FAIL if it cannot be replaced), lint / test run through the command CI actually calls, and the settings task lock in an installed project is recorded as a stop plus a degrade instead of `N/A` (#1631 / #1638). The plugin README now separates install, first success check, and removal by install path, and states that Codex needs `codex plugin add plangate@plangate` after `codex plugin marketplace add` (#1625 / #1628 / #1637). **`bin/plangate` and `schemas/` are unchanged in this release.** **V-1 / handoff verdicts can change — read the [CHANGELOG notice](CHANGELOG.md) before updating.** In v8.24.0, PlanGate added an **opt-in** path for receiving plan-review answers in machine-readable form: `plangate render` builds a self-contained interactive HTML page from an optional `review-questions.json` and exports the answers as JSON bound to the SHA-256 of the plan and the questions (#1527 — **feedback only, not an approval**; output without questions stays byte-identical). The exported JSON is checked by the fail-closed validator `scripts/validate_plan_feedback.py` (#1534). ai-loop V2 moves the Ratchet delta to a deterministic scope observer that reads the repository's actual diff (#1516). The plugin's guidance text (13 Markdown files across rules / agents / commands / skills) now follows the project-root precedence introduced in #1497 (#1512 and others — **wording only, no behavior change**, but **without a version bump `/plugin update` would not deliver it**, so this release bumps the version). The opt-in pre-push guard now judges a new push to an already-merged branch name by the **destination ref** instead of the checked-out HEAD (#1552). **`bin/plangate` and `schemas/` are unchanged in this release.** In v8.23.0, PlanGate moved context handoff **from carrying the conversation over to referencing canonical artifacts**: the **Intent Context Package v1** contract (#1396, new schema `intent-context-package.schema.json`), references to it from the Dynamic Context Engine (#1404), and the **Context Lifecycle fresh-context policy** (#1411 — when switching worker / model / runtime or starting an independent review, checkpoint the canonical state and resume from a fresh context instead of carrying the conversation; mandatory at standard mode and above). ai-loop V2 ships its first vertical slices, the **Delivery runtime, the verification-skipped Ratchet, and Runtime Evidence** (#1402 / #1409 / #1466). **`bin/plangate` now shares one C-3 evaluation across status / validate / exec, and stops fail-closed on a broken approval record or an unexpected dispatch return code** (#1481 / #1492). **`bin/plangate` now targets the cwd git root by default instead of the repository the CLI lives in** (#1497; precedence is `--project-root` > `PLANGATE_PROJECT_ROOT` > cwd git root > CLI root; pass `--project-root <clone>` to keep the previous behavior). `schemas/` changes are additions of new files plus optional fields and enum values only (0 deleted lines), and **`validate-schemas` now validates `intent-context.json` / `plan-contract.json` / `plan-deliberation.json`, which it previously SKIPped**. **The operating rules of the plugin's `working-context` skill change too — read the [CHANGELOG notice](CHANGELOG.md) before updating.** In v8.22.0, PlanGate rebuilt its approval-boundary guards from **string approximation to token-level judgement**: the **EH-3 hole that let Hardening Override files pass through inside linked worktrees** is closed (#1277 — this repository has 60+ linked worktrees, so the boundary was off on the path that gets used the most), and the **EH-12 false positives that blocked non-destructive git commands** are fixed (#1326 — it picked up `--force` / `+` that did not belong to the `git push` token run, firing even on **text that is never executed**, such as an `echo` argument or a commit message. Across 44 cases measured against the real hook, **all 32 genuinely destructive commands stay BLOCK before and after**, while the 12 non-destructive ones go from 6 false blocks to 0). It also **makes the approval precedence explicit** (#1318 — five levels that order the existing layers without weakening any of them) and **wires the version-bump gate into release time** (#1257 — without a bump, `/plugin update` is a no-op and consumers receive nothing). ai-loop V2 **completed Phase 0.1** (#1275 — the Independence Level required of the canon docs themselves is kept at I1 as an explicit exception, with **expiry conditions defined as commands plus a baseline**). **`bin/plangate` is unchanged in this release**; `schemas/` changes one description line. **If you wire `scripts/hooks/` or `scripts/check-git-destructive.sh` into your settings, blocking behavior changes (plugin-based installs are unaffected) — read the [CHANGELOG notice](CHANGELOG.md) before updating.** As of v8.21.0, PlanGate closes the structures where a reference exists but never resolves, and a guard exists but can be bypassed: the skill reference-resolution order no longer carries the **plugin root step that could never match** (#954 — 41 files in the final PR #1158 alone; `docs/**` is outside the plugin's sync scope by design, so that step always missed), references to removed rules are re-pointed at the current canonical files and canonical declarations are unified across all four roots (#1123/#1125/#1126/#1127), a class-A resolution ladder is added to four skills so plugin-based installs can reach the canonical rule files (#1159), the **EH-3 Hardening Override bypass is fixed** (#1089 — with `PLANGATE_HOOK_TASK` set, none of the 9 HO categories were blocked), **two bypass classes in the EH-13 approval-token guard are closed** (#1115/#1110 — 21 commands were measured passing through), and the C-1 self-review item count is corrected to the actual 25 items (#960). It also closes a path where launching a Python script with the wrong interpreter (`sh some_script.py`) actually executed `gh pr merge` / `gh pr review --approve` — a NO MERGE BY AI bypass (#1169; in an isolated stub sandbox the pre-fix run fired `gh` 12 times and `git` 3 times, and 0 times after the fix). A polyglot guard now covers the 27 scripts directly under `scripts/`, the 30 under `scripts/ai-loop/`, and the 30 in the distributed mirror, stopping `sh` / `bash` / `zsh` invocations with `exit 2`; **this part ships in the plugin distribution as well**. Distribution allowlist checks are now reconciled against the real files, fixing two files that were silently left out (`discovery.py` / `test_discovery.py`, #1173). **If you wire `scripts/hooks/` into `.claude/settings.json`, blocking behavior gets stricter (plugin-based installs are unaffected by that part), and the `sh`-misinvocation guard affects plugin-based installs too — read the [CHANGELOG notice](CHANGELOG.md) before updating.** `schemas/*.json` and `bin/plangate` are unchanged in this release. In v8.20.0, PlanGate fixed the places where a green check was measuring something other than reality: the Codex plugin `registered: YES` false green is gone (#1085/#1090 — the check now looks at whether the plugin is actually installed, not at the mere presence of a marketplace cache directory), a Codex-side plugin manifest (`plugin/plangate/.codex-plugin/plugin.json`) is added with machine-checked parity against the Claude-side manifest, corrupted SKILL.md frontmatter is repaired across all four roots (#1084 — skills were silently unreadable for installs), and the Codex CLI parity section is re-corrected to the measured value of **0 / 11** enforced hooks (#1078). `schemas/*.json`, `bin/plangate`, and `scripts/hooks/*.sh` are unchanged in this release (**the EH-3 Hardening Override bypass #1089 shipped unresolved in the v8.20.0 tag; it is fixed in v8.21.0**). In v8.19.0, PlanGate hardens the paths that used to fail silently: the EH-13 approval-token write guard is now fail-closed (**this makes `jq` an effective requirement — read the [CHANGELOG notice](CHANGELOG.md) before updating**), EH-12 blocks destructive git operations on protected branches, a shared exit contract closes silently-passing extras tests, and plugin skills now resolve their canonical rules through a three-step fallback (previously unresolvable for Codex-based installs). In v8.18.0, PlanGate closed the loop from PR creation to real-PR convergence (`MERGE_READY`): a deterministic delivery decision engine (#873/#905), GitHub Collector / Action Executor / Reconciler with an execution-boundary inspector and an allowlist-based gh/git execution wrapper (NO MERGE BY AI, verified by source scan and a live spawn ledger; #917/#941 with a real-PR round-trip evidence trail), Plan-first C-3' binding (#872), rollout-policy §2 extension with a decision-infrastructure carve-out (#907/#912), and fail-closed mass-delete guards (#877/#915). In v8.16.0, PlanGate completed the first production cycles of ai-loop (formerly Arbiter) as dogfooding applied to ai-loop's own development process (the standard PlanGate flow WF-00-07 remains unchanged; ai-loop stays a PoC), establishing a friction-remediation closed loop across Run-001-021, bundling the `ai-loop-cycle` skill into the plangate plugin, advancing Hook Enforcement physical wiring to 11/12, and adding a canonical sub-agent delegation protocol. v8.15.0 shipped Review Gate mechanization, EH-3 doc-light, approve hardening, complete CLI test coverage, and OpenSSF Scorecard support. v8.14.0 added C-3 review HTML output (`plangate render`) and one-action human C-3 approval (`plangate approve`). v8.13.0 delivered a repository-wide health release: audit-driven documentation freshness, test isolation (no more tracked-file pollution), agent/skill slimming, agent model tiers (Claude: sonnet/inherit, Codex: low/medium effort), and Hook enforcement reality alignment. v8.12.0 added parallel reviewer execution, plugin sync quality guards, an adoption landing page (Why PlanGate), and operations guards. v8.11.0 added official Claude Code / Codex Plugin distribution, and through v8.10.0 PlanGate combined Hook enforcement, Metrics v1, and Harness Improvement Governance with **Reporting & Retrospective v1**, deriving sprint retrospectives deterministically from events.ndjson. With this, the [EPIC #193 Harness Improvement Roadmap](https://github.com/s977043/plangate/issues/193) is **complete (CLOSED / COMPLETED)**.

v8.7.0 through v8.9.0 have all shipped, addressing the external OSS user's "where do I start, where do I stop" problem via OSS adoption foundations (staged adoption guide, plugin maturity, versioning stability policy) and the self-evaluation, context separation, model-profile, and reporting bases delivered in sequence.

| Item             | Status                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Latest release   | **v8.26.0** (Latest) — **ai-loop v2 preview you can try in an upstream clone, plus a feedback issue template** (#1690; non-authoritative, not in the plugin) + pre-dispatch preflight check (#1674) + CLI tests split into 2 shards (#1685 / #1694). **No changes to `plugin/`, `bin/plangate`, `schemas/`, or `scripts/hooks/`** / **v8.25.0** (2026-11-26) — **EH-3 allows first-time plan.md creation in no-task sessions** (#1649; hook-wired installs only) + **stricter verification rules in plugin skills** (#1631 / #1638; pre-change-satisfied expectations rejected, commands run through the CI path) + plugin README install / success check / removal steps (#1625 / #1628 / #1637) + fail-open fixes in the plugin sync script (#1582 / #1584 / #1610) + `release-prep.sh --check` no longer writes to the working tree (#1580). **`bin/plangate` / `schemas/` unchanged** — see the [CHANGELOG notice](CHANGELOG.md) / **v8.24.0** (2026-10-12) — **interactive plan-review feedback HTML and a fail-closed validator** (#1527 / #1534; opt-in, not an approval) + **deterministic scope observer for the ai-loop V2 Ratchet** (#1516) + plugin guidance aligned with the project-root precedence (#1512 and others; wording only) + **pre-push guard judges the destination ref** (#1552) + ta-61 parallelized in the CI Test job (#1555; kill-switch `PG_T61_PARALLEL=1`). **`bin/plangate` / `schemas/` unchanged** — see the [CHANGELOG notice](CHANGELOG.md) / **v8.23.0** (2026-10-07) — **Intent Context Package v1** (#1396) + **Context Lifecycle fresh-context policy** (#1411; ships in the plugin) + **ai-loop V2 Delivery runtime / Ratchet / Runtime Evidence** (#1402 / #1409 / #1466) + deterministic external-review normalization boundary (#1413) + **shared C-3 evaluation in `bin/plangate`** (#1481 / #1492) + **wider `validate-schemas` coverage** + **`bin/plangate` targets the cwd git root by default** (#1497). **The plugin's `working-context` skill rules change, and `validate-schemas` / C-3 evaluation / target-repository behavior changes** — see the [CHANGELOG notice](CHANGELOG.md) / **v8.22.0** (2026-09-23) — **EH-3 linked-worktree pass-through closed** (#1277) + **EH-12 false positives fixed** (#1326; blocking scope unchanged — 32/32 still BLOCK) + **approval precedence made explicit** (#1318) + **version-bump gate wired into release time** (#1257) + **ai-loop V2 Phase 0.1 complete** (#1275). **Blocking behavior changes for hook-wired installs** — see the [CHANGELOG notice](CHANGELOG.md) / **v8.21.0** (2026-08-19) — never-matching plugin root step removed from skill reference resolution (#954) + **EH-3 Hardening Override bypass fixed** (#1089) + **two EH-13 approval-token guard bypasses closed** (#1115/#1110) + C-1 item count corrected to 25 (#960) + **`sh`-misinvocation path to `gh pr merge` closed** (#1169; ships in the plugin distribution). **Blocking behavior gets stricter for hook-wired installs, and `sh`-launching the affected `.py` files now exits 2 for plugin installs too** — see the [CHANGELOG notice](CHANGELOG.md) / **v8.20.0** (2026-08-14) — distribution-path false greens fixed (Codex plugin `registered` detection / SKILL.md frontmatter across 4 roots) + Codex plugin manifest with machine-checked parity + Codex CLI parity re-measured (0 / 11 enforced). **EH-3 Hardening Override bypass (#1089) unresolved in the tag; fixed in v8.21.0** / **v8.19.0** (2026-08-13) — EH-13 approval-token guard made fail-closed (**`jq` is now effectively required — see the [CHANGELOG notice](CHANGELOG.md)**) + EH-12 destructive-git guard on protected branches + silently-passing test failures closed + plugin skill reference resolution fixed                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| Shipped          | **v8.7.0** OSS adoption foundations + Run Outcome Review v1 (#228) + Trace Timeline v1 (Experimental, #229) / **v8.8.0** Keep Rate v1, Dynamic Context Engine v1, Model Profile v2, Gate Event Normalization, Dogfooding Eval v1 / **v8.9.0** Reporting & Retrospective v1 / **v8.10.0** Codex CLI parity, Hook/Guard expansion, Skill maintenance / **v8.11.0** official Claude Code / Codex Plugin distribution / **v8.12.0** parallel reviewer execution + plugin sync quality guards / **v8.13.0** repository-wide health release (documentation freshness, test isolation, slimming) + agent model tiers / **v8.14.0** C-3 review HTML output + one-action human approve / **v8.15.0** Review Gate mechanization + EH-3 doc-light + approve hardening + complete CLI test coverage + OpenSSF Scorecard support / **v8.16.0** ai-loop first production use (Run-001-021) + plugin bundling + canonical sub-agent delegation protocol / **v8.17.0-v8.17.1** ai-loop Phase 1 transition + fail-closed / allowed_paths machine-layer wiring + metrics on real data + LoopSpec cost_cap + HOTL boundary canonicalization / **v8.18.0** end-to-end real-PR convergence (MERGE_READY) — deterministic delivery decision engine + GitHub Collector / Action Executor / Reconciler + execution-boundary inspector + Plan-first C-3' binding / **v8.19.0** approval-boundary guard made fail-closed (EH-13) + destructive-git guard on protected branches (EH-12) + shared exit contract for tests/extras / **v8.20.0** distribution-path false greens fixed (Codex plugin `registered` detection / SKILL.md frontmatter across 4 roots) + Codex plugin manifest with machine-checked parity |
| Roadmap          | **EPIC #193 complete (CLOSED / COMPLETED)** — Phases 0-6 + Governance + Lightweight Plan Quality Checks all Done, child PBIs 12/12 CLOSED                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| Hook enforcement | **12/12 hooks implemented** (EH-1 to EH-9 + EHS-1 to EHS-3; physical wiring is 11/12 — only EH-7 remains, planned in [#500](https://github.com/s977043/plangate/issues/500), see [`docs/ai/hook-enforcement.md`](docs/ai/hook-enforcement.md))                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| Metrics v1       | Workflow event collection and reporting via `bin/plangate metrics` (introduced in v8.6.0)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| Reporting v1     | Sprint retrospective derived from events.ndjson (v8.9.0)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| Baseline         | v8.5.0 baseline fixed under `docs/ai/eval-baselines/` (introduced in v8.6.0)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| Governance       | Issue / Label / Milestone Governance + Metrics Privacy Policy (introduced in v8.6.0)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| CLI tests        | `sh tests/run-tests.sh` (verified in CI on every PR; the run result is canonical)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| Hook tests       | `sh tests/hooks/run-tests.sh` (same as above)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| Eval             | 8-observation evaluation and release blocker detection via `bin/plangate eval`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| Schema           | JSON artifact validation via `validate-schemas` + CI                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |

PlanGate can check these invariants through hooks and CLI:

- Detect production code edits without `plan.md`
- Block execution without C-3 approval
- Detect post-approval `plan.md` tampering through `plan_hash`
- Detect V-1 execution without `test-cases.md`
- Detect PR creation without verification evidence
- Detect out-of-scope file edits through `forbidden_files`
- Detect merges without both C-3 and C-4 approvals
- Require V-3 external review for standard / high-risk / critical modes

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

### Option A: One command via Marketplace (recommended)

**Claude Code (slash command in session):**

```text
/plugin marketplace add s977043/PlanGate
```

Then in session:

```text
/plugin install plangate
```

**Via CLI:**

```bash
# Claude Code
claude plugin marketplace add s977043/PlanGate
claude plugin install plangate

# Codex (register marketplace)
codex plugin marketplace add s977043/PlanGate
```

> Codex has no `plugin install` subcommand. Register the marketplace with `marketplace add`. To expand skills directly into `.codex/skills/`, use **Option B** (clone + `install.sh --codex`).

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

> **Post-install**: Run `~/plangate/bin/plangate doctor --fix` to wire up hook enforcement.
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
