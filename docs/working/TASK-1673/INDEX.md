# TASK-1673 INDEX

> 最終更新: 2026-12-01
> 更新契約: `.claude/rules/working-context.md`「INDEX.md（L0 索引）の鮮度契約」に従い、
> plan 完了時に生成し、**以降はフェーズ遷移のたびに更新する**
> （C-3 承認 / plan 確定反映・再編集 / exec 完了 / V-1 判定確定 / WF-05 発行 / BLOCKED 化・解除）。

## チケット概要（1-2文）

ターミナル派遣の直前に、派遣先 worktree の状態・同 TASK の並行 open PR・委託文中の作業ディレクトリ外の絶対パスを 1 コマンドで検査する `scripts/check-dispatch-preflight.sh` を新設する（Issue #1673）。

## 現在のフェーズ

C-4 待ち

V-1 総合判定: 条件付き PASS（settings タスクロック未検証 = degrade）。handoff 発行時点 SHA `d30227a5`。

## 次のアクション

Human が PR #1674（Draft）をレビュー。settings 適用と `doctor --check-settings` も Human-owned。

## ファイルマップ（読み込み優先度）

| ファイル | フェーズ依存 | 説明 |
|---------|------------|------|
| pbi-input.md | plan, review | 要件・受入基準（Issue #1673 の転記） |
| plan.md | exec, review | 実行計画（C-3 待ち） |
| todo.md | exec | タスク一覧 |
| test-cases.md | exec, review | テストケース定義（TA-120） |
| review-self.md | C-3, review | C-1 結果 |
| review-external.md | C-3, review | C-2 結果（R-NNN 監査表） |
| current-state.md | status, 復旧 | 現在状態スナップショット |
| decision-log.jsonl | 監査, 振返り | 判断履歴（append-only） |
| evidence/ | レビュー根拠 | C-2 根拠・変異注入・実環境 1 周 |
| handoff.md | C-4, 引き継ぎ | WF-05 完了資産 |

## 変更ファイル一覧（概要）

新規 `scripts/check-dispatch-preflight.sh`・新規 `tests/extras/ta-120-dispatch-preflight.sh`・`docs/ai/subagent-delegation/dispatch-template.md`（要素 6 制約表に 2 行追記）。HO 対象パスなし。
