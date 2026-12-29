# TASK-1733 INDEX

> 最終更新: 2026-12-25
> 更新契約: `.claude/rules/working-context.md`「INDEX.md（L0 索引）の鮮度契約」

## チケット概要（1-2文）

ai-loop（V1）で、必須手順の飛ばし・根拠の無い申告・maker の要約に頼った W チェックを減らす（#1733 の提案 A・B・C・E）。AI によるマージ（提案 D）は対象外。

## 現在のフェーズ

PR 作成済（PR-3 は #1785 で、CI の失敗〔R-117〕を是正中。PR-1 は #1775、PR-2 は #1783 で merge 済み。`handoff.md` は `94dc308c` の時点で発行し、総合は 7/8 基準 PASS、1 件 WARN〔CI 待ち〕。C-3 は 2026-12-24 に APPROVED、`approvals/c3.json` の `plan_hash` は `plan.md` と一致）

> C-1 総合判定: WARN（`review-self.md` の判定語をそのまま転記）

## 次のアクション

PR-3 の CI（T-14）→ PR-3 の C-4 と merge（Human）

## ファイルマップ（読み込み優先度）

| ファイル | フェーズ依存 | 説明 |
|---------|------------|------|
| pbi-input.md | plan, review | 要件・受入基準 |
| plan.md | exec, review | 実行計画 |
| todo.md | exec | タスク一覧・進捗 |
| test-cases.md | exec, review | テストケース定義 |
| review-self.md | C-3, review | C-1 結果 |
| review-external.md | C-3, review | C-2 の指摘と採否 |
| status.md | exec | フェーズ履歴・計画からの変更点 |
| handoff.md | review | 完了時の引き継ぎ |
| evidence/verification/ | review | PR ごとの検証記録 |

## 変更ファイル一覧（概要）

PR-1: SKILL.md 2 部・`execution-runbook.md`・`phase0-migration.md`。PR-2: `arbiter.py` とテスト・裁定の文書。PR-3: 新規 `pre_pr_check.py` とテスト・同期スクリプト。ほかに生成物（`.codex/skills/`・`plugin/plangate/`）
