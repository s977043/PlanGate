# TASK-1681 EXECUTION TODO

## Mode

**モード**: high-risk

## Agent タスク

- [ ] T-01: 最新 main と関連 PR を再照合しテスト番号確定。
  - Owner: agent
  - depends_on: H-01
  - files: 読取: plan.md 記載の正本・既存 tests
  - rollback: 不要
- [ ] T-02: synthetic fixture の L/P レーンを作成して baseline 取得。
  - Owner: agent
  - depends_on: T-01
  - files: tests/extras/ta-122-plugin-c3-entry.sh（仮番号）
  - rollback: 当該新規テスト差分のみ撤回
- [ ] T-03: R レーンの入口 / 委譲 / 副作用 oracle を実装し RED を記録。
  - Owner: agent
  - depends_on: T-02
  - files: T-02 と同じ、evidence/ の実行記録
  - rollback: 当該追加差分のみ撤回
- [ ] T-04: HO patch 提案、必要最小限の README / skill 修正と適用手順。
  - Owner: agent
  - depends_on: T-03
  - files: patches/、plugin/plangate/README.md、.agents/skills/ai-dev-exec/SKILL.md（必要時のみ）
  - rollback: 提案・変更の該当差分を撤回、HO 本体は Human 判断
  - チェックポイント: H-02 まで HO 本体に触れない
- [ ] T-05: Human 適用後に正規同期、実 CLI / plugin 回帰、mutation、既存検証を実行。
  - Owner: agent
  - depends_on: H-02、T-04
  - files: plan で許可した同期成果物、evidence/
  - rollback: 同期生成分の対象差分のみ戻し Human に報告
- [ ] T-06: 証跡と残課題、status / current-state / INDEX を更新。
  - Owner: agent
  - depends_on: T-05、H-03 の結果
  - files: status.md、current-state.md、INDEX.md、evidence/
  - rollback: 不要（記録のみ）

## Human タスク

- [ ] H-01: 正式 C-1/C-2 後に計画の C-3 判断、承認 record 発行。
  - Owner: human
  - depends_on: plan review
  - files: approvals/c3.json
  - rollback: 不要（判断のみ）
- [ ] H-02: HO patch を確認して適用。
  - Owner: human
  - depends_on: T-04
  - files: .claude/commands/ai-dev-workflow.md、.claude/agents/workflow-conductor.md
  - rollback: Human が適用差分の逆 patch を確認して戻す
- [ ] H-03: macOS / Claude Code 実モデル E2E の環境・費用を確認して実行。
  - Owner: human
  - depends_on: T-05 の deterministic 検証
  - files: 使い捨て repo のみ
  - rollback: 一時 repo を破棄
- [ ] H-04: 実装 PR の C-4 判断。
  - Owner: human
  - depends_on: T-06
  - files: GitHub PR
  - rollback: 不要（判断のみ）

## 依存関係

H-01 → T-01〜04 → H-02 → T-05 → H-03 → T-06 → H-04。plan-only PR は実装開始や C-3 の代替ではない。L-0 / V-1〜V-4 は既存 workflow に委ねる。
