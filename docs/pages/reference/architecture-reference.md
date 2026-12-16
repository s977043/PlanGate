# PlanGate 日本語リファレンス

> **Status**: Draft
> **Review cadence**: On change
> **Owner**: Engineering / Maintainer
> **Source revision**: [e8d977f](https://github.com/s977043/PlanGate/commit/e8d977fd5a496134af6a79d20ec76544f791c8fd)（2026-12-07 JST 確認）

[アーキテクチャ解説](../explanation/product/architecture.md) から、実際の定義を調べるための索引です。運用時にはインストールした版の正本を使用してください。ここでの一覧は参照時点のスナップショットであり、新しい規範ではありません。

[導入経路別の承認ゲートと Hook の保護範囲](./hook-coverage.md) では、導入後に何を確認すればよいかを説明します。

## Workflow

| ID | 名称 | 役割 |
| --- | --- | --- |
| WF-00 | Intent Intake | Intent / Mode / GatePolicy の整理（advisory） |
| WF-01 | Context Bootstrap | 前提・制約・品質基準 |
| WF-02 | Requirement Expansion | 要求の具体化 |
| WF-03 | Solution Design | 仕様から実装可能な構造へ |
| WF-04 | Build & Refine | 設計に従う実装 |
| WF-05 | Verify & Handoff | 検証と引き継ぎ |
| WF-06 | Retro | 振り返り（opt-in、既定 OFF） |
| WF-07 | Exploratory Debug | 探索的デバッグ（opt-in、既定 OFF） |

名称は [Workflow 定義](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/workflows/README.md) の実行層表記を採用しています。旧 ABCD との対応は [Glossary](./glossary.md) の正本を参照してください（WF-01 の Brainstorm 表記はそちらの対応表）。

## Gate と検証

| ID | 意味 |
| --- | --- |
| C-1 | 計画のセルフレビュー（テンプレート全 25 項目） |
| C-2 | 外部 AI レビュー（適用条件あり） |
| C-3 | 人間の計画承認 |
| C-3' | ai-loop の eligible run に限る AI 裁定 |
| C-4 | 人間による PR 最終レビュー・マージ判断 |
| L-0 | リンター修正ループ |
| V-1 | 受入基準と検証結果の突合 |
| V-2 | 動作を変えない最適化（high-risk / critical） |
| V-3 | 外部モデルレビュー（standard 以上） |
| V-4 | リリース前チェック（critical） |

正本: [Core Contract](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/core-contract.md)、[PlanGate ガイド](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/plangate.md)、[Rollout policy](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/workflows/ai-loop/rollout-policy.md)。Mode・GatePolicy による適用の違いを確認してください。

## Hook / Guard

下表は主要な識別子の意図です。実装数、物理配線、対象 runtime の実効性は別々に確認します。予約・提案識別子を実装済みとして扱いません。

| ID | 役割 |
| --- | --- |
| EH-1 | plan の存在 |
| EH-2 | C-3 承認 |
| EH-3 | plan hash・HO 境界 |
| EH-4 | test-cases の存在 |
| EH-5 | 検証証拠 |
| EH-6 | スコープ外編集 |
| EH-7 | 二段階承認の確認（推奨経路） |
| EH-8 | metrics privacy |
| EH-9 | 委譲時の commit 境界 |
| EH-12 | protected branch への破壊的 Git 操作 |
| EH-13 | 承認トークン直書き |
| EHS-1〜3 | strict 時の外部レビュー、handoff、fix loop 上限 |

[Hook Enforcement](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/hook-enforcement.md)、[Settings Wiring Contract](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/settings-wiring-contract.md)、[Hook ソース](https://github.com/s977043/PlanGate/tree/e8d977fd5a496134af6a79d20ec76544f791c8fd/scripts/hooks) を参照。EH-12・EH-13 の本体はそれぞれ [check-git-destructive.sh](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/scripts/check-git-destructive.sh)、[check-approval-token-write.sh](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/scripts/check-approval-token-write.sh) です。Plugin 導入だけでは Hook 強制は有効になりません。

## CLI の入口

上流リポジトリの `bin/plangate` の usage で確認した抜粋です。ここでは CLI を実行していません。導入先の project root、認可状態、適用モードに注意し、[Plugin README](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/README.md) と [CLI ソース](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/bin/plangate) を参照してください。

| コマンド例 | 役割 |
| --- | --- |
| `bin/plangate status TASK-XXXX` | 現在の状態 |
| `bin/plangate validate TASK-XXXX` | 成果物の検証 |
| `bin/plangate validate-schemas TASK-XXXX` | Schema 適合確認 |
| `bin/plangate doctor --check-settings` | 設定の契約適合確認 |
| `bin/plangate metrics TASK-XXXX` | 計測イベントを `docs/working/_metrics/events.ndjson` に追記（集計表示は `--report`） |
| `bin/plangate review TASK-XXXX --phase c2` | 計画の外部レビュー結果を生成 |
| `bin/plangate render TASK-XXXX --html` | 計画レビューの HTML を生成 |

設定検証、レビュー、表示は承認の代替ではありません。書き込みや承認に関わるコマンドは各契約と権限に従います。

## 配布資産のスナップショット

Git tree（recursive、truncated=false）の blob パスを集計しました。以下は配布ディレクトリまたは上流 schema ディレクトリに存在する定義の索引です。登録、発火、実走、有効化、各定義の内容の全件レビューを保証するものではありません。

| 種別 | 件数 | 数え方 |
| --- | --- | --- |
| Plugin Skill | 42 | `plugin/plangate/skills/*/SKILL.md` |
| Plugin Agent | 17 | `plugin/plangate/agents/*.md`、README 除外 |
| 上流 Schema | 31 | `schemas/*.schema.json` |

`.agents/`、`.claude/`、`.codex/` などの正本・ミラー・別 runtime 用定義を合算していません。Schema は上流のファイル数であり Plugin 配布数とは別です。次回の更新では最新の Git tree と突合してください。再現する場合は対象 revision に対して `git ls-tree -r --name-only` を使い、上記パスの階層と名前を厳密に絞り込みます。

### Skills

主要な目的から探すには [Skill 一覧・使い分け](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/README.md) と [Skill × Phase マッピング](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/workflows/skill-mapping.md) が便利です。下表は配布ファイル名の全件索引で、詳細な動作契約はリンク先に委ねます。

| 索引 | 索引 | 索引 |
| --- | --- | --- |
| [acceptance-criteria-build](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/acceptance-criteria-build/SKILL.md) | [acceptance-review](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/acceptance-review/SKILL.md) | [ai-dev-brainstorm](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/ai-dev-brainstorm/SKILL.md) |
| [ai-dev-exec](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/ai-dev-exec/SKILL.md) | [ai-dev-plan](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/ai-dev-plan/SKILL.md) | [ai-dev-verify](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/ai-dev-verify/SKILL.md) |
| [ai-loop-cycle](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/ai-loop-cycle/SKILL.md) | [architecture-sketch](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/architecture-sketch/SKILL.md) | [brainstorming](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/brainstorming/SKILL.md) |
| [breakdown-gate](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/breakdown-gate/SKILL.md) | [codex-multi-agent](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/codex-multi-agent/SKILL.md) | [codex-mvp-split](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/codex-mvp-split/SKILL.md) |
| [context-load](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/context-load/SKILL.md) | [context-packager](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/context-packager/SKILL.md) | [design-gate](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/design-gate/SKILL.md) |
| [diff-audit](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/diff-audit/SKILL.md) | [edgecase-enumeration](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/edgecase-enumeration/SKILL.md) | [evidence-ledger](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/evidence-ledger/SKILL.md) |
| [feature-implement](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/feature-implement/SKILL.md) | [ho-apply-script](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/ho-apply-script/SKILL.md) | [instruction-debt-audit](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/instruction-debt-audit/SKILL.md) |
| [intent-classifier](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/intent-classifier/SKILL.md) | [known-issues-log](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/known-issues-log/SKILL.md) | [local-exec-handoff](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/local-exec-handoff/SKILL.md) |
| [manual-cloud-task](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/manual-cloud-task/SKILL.md) | [nonfunctional-check](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/nonfunctional-check/SKILL.md) | [plan-normalization](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/plan-normalization/SKILL.md) |
| [plan-review-gate](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/plan-review-gate/SKILL.md) | [plangate-setup](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/plangate-setup/SKILL.md) | [pr-decision](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/pr-decision/SKILL.md) |
| [ref-integrity-scan](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/ref-integrity-scan/SKILL.md) | [requirement-gap-scan](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/requirement-gap-scan/SKILL.md) | [review-gate](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/review-gate/SKILL.md) |
| [risk-assessment](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/risk-assessment/SKILL.md) | [skill-creator](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/skill-creator/SKILL.md) | [skill-policy-router](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/skill-policy-router/SKILL.md) |
| [subagent-delegation-brief](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/subagent-delegation-brief/SKILL.md) | [subagent-dispatch](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/subagent-dispatch/SKILL.md) | [subagent-driven-development](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/subagent-driven-development/SKILL.md) |
| [subagent-team-design](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/subagent-team-design/SKILL.md) | [systematic-debugging](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/systematic-debugging/SKILL.md) | [working-context](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/skills/working-context/SKILL.md) |

### Agents

コアと支援の責務は [Agent 定義一覧](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/README.md) を参照してください。Codex 用の定義や実行可能なトポロジは別途確認が必要です。

| 索引 | 索引 | 索引 |
| --- | --- | --- |
| [acceptance-tester.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/acceptance-tester.md) | [code-optimizer.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/code-optimizer.md) | [documentation-writer.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/documentation-writer.md) |
| [explorer-agent.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/explorer-agent.md) | [implementation-agent.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/implementation-agent.md) | [implementer.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/implementer.md) |
| [linter-fixer.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/linter-fixer.md) | [orchestrator.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/orchestrator.md) | [project-planner.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/project-planner.md) |
| [qa-reviewer.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/qa-reviewer.md) | [requirements-analyst.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/requirements-analyst.md) | [retrospective-analyst.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/retrospective-analyst.md) |
| [setup-coordinator.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/setup-coordinator.md) | [skill-designer.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/skill-designer.md) | [solution-architect.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/solution-architect.md) |
| [spec-writer.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/spec-writer.md) | [workflow-conductor.md](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/agents/workflow-conductor.md) | — |

### Schemas

[Structured Outputs 方針](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/structured-outputs.md) にある構造化成果物と、以下の定義を併せて参照してください。形式適合性は、その値が真実であることや承認の有効性を保証しません。

| 索引 | 索引 | 索引 |
| --- | --- | --- |
| [acceptance-result.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/acceptance-result.schema.json) | [c3-approval.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/c3-approval.schema.json) | [c3-prime.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/c3-prime.schema.json) |
| [c4-approval.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/c4-approval.schema.json) | [context-manifest.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/context-manifest.schema.json) | [eval-baseline.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/eval-baseline.schema.json) |
| [eval-comparison.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/eval-comparison.schema.json) | [eval-result.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/eval-result.schema.json) | [handoff-summary.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/handoff-summary.schema.json) |
| [handoff.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/handoff.schema.json) | [intent-context-package.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/intent-context-package.schema.json) | [keep-rate-result.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/keep-rate-result.schema.json) |
| [maintenance.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/maintenance.schema.json) | [mode-classification.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/mode-classification.schema.json) | [model-profile.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/model-profile.schema.json) |
| [pbi-input.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/pbi-input.schema.json) | [plan-contract.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/plan-contract.schema.json) | [plan-deliberation.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/plan-deliberation.schema.json) |
| [plan-quality-check.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/plan-quality-check.schema.json) | [plan.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/plan.schema.json) | [plangate-config.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/plangate-config.schema.json) |
| [plangate-event.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/plangate-event.schema.json) | [plangate-pollution-patterns.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/plangate-pollution-patterns.schema.json) | [plangate-reviewers.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/plangate-reviewers.schema.json) |
| [review-external.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/review-external.schema.json) | [review-result.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/review-result.schema.json) | [review-self.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/review-self.schema.json) |
| [run-event.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/run-event.schema.json) | [status.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/status.schema.json) | [test-cases.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/test-cases.schema.json) |
| [todo.schema.json](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/schemas/todo.schema.json) | — | — |

## 設計・運用の正本

| 目的 | 参照先 |
| --- | --- |
| 実行契約・停止条件 | [Core Contract](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/core-contract.md) |
| モデル特性と指示 | [Model Profiles](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/model-profiles.md) / [Prompt Assembly](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/prompt-assembly.md) |
| コンテキスト | [Context Lifecycle](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/context-lifecycle.md) / [Dynamic Context Engine](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/context-engine.md) |
| 委譲 | [Subagent Delegation](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/subagent-delegation/README.md) |
| 指標 | [Metrics](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/metrics.md) / [Metrics Privacy](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/metrics-privacy.md) |
| 自律性 | [ai-loop 概念](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/workflows/ai-loop/00_concept.md) / [rollout policy](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/workflows/ai-loop/rollout-policy.md) |

更新方針は [Documentation Management](../guides/governance/documentation-management.md) に従います。挙動を規定する正本の変更時に説明・リンク・件数を照合し、旧版のスナップショットを現行保証として扱わないようにします。
