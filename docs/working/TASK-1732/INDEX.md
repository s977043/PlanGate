# TASK-1732 INDEX

> 最終更新: 2026-12-24
> 更新契約: `.claude/rules/working-context.md`「INDEX.md（L0 索引）の鮮度契約」に従い、
> plan 完了時に生成し、**以降はフェーズ遷移のたびに更新する**
> （C-3 承認 / plan 確定反映・再編集 / exec 完了 / V-1 判定確定 / WF-05 発行 / BLOCKED 化・解除）。

## チケット概要（1-2文）

#1734 で AC-1〜3 が main に入った。改訂 3 では残る AC-4 の「fixture の書き換えの決まり」だけを、`preview-try.md` の「変種を試す」に箇条書きで足した（#1732）。runtime・fixture・テストは変えていない。

## 現在のフェーズ

done（WF-05 handoff 発行済み、`issued_at_commit: 3908a6f4`。PR は未作成）

> 値域は `status.md` と共通（正本: `.claude/rules/working-context.md`）。
> 総合判定: PASS（`handoff.md` §1 の判定語をそのまま転記）。
> 判定の正本は `handoff.md` §1 > `status.md` > 本ファイル。矛盾時に是正するのは本ファイル側。

## 次のアクション

PR を作成して（本文は `Refs #1732` のみ）CI を確認し、Human に C-4 を依頼する

## ファイルマップ（読み込み優先度）

| ファイル | フェーズ依存 | 説明 |
|---------|------------|------|
| current-state.md | status, 復旧 | 現在状態 |
| handoff.md | done, C-4 | WF-05 の引き継ぎパッケージ（判定の正本） |
| status.md | status | フェーズ履歴・残タスク |
| pbi-input.md | plan, review | 要件・受入基準 |
| plan.md | exec, review | 実行計画（改訂 3） |
| todo.md | exec | タスク一覧・進捗 |
| test-cases.md | exec, review | テストケース定義 |
| review-self.md | C-3, review | C-1 結果 |
| review-external.md | C-3, review | 計画レビューと V-3 の指摘・採否 |
| evidence/verification/ | review | 計画時の実測・exec の検証結果・RR QA の要約 |
| approvals/c3.json | exec | 改訂 3 の承認（APPROVED、`plan_hash` 一致）。Human が発行し、commit していない |

## 変更ファイル一覧（概要）

`docs/ai/ai-loop-v2/preview-try.md`（「変種を試す」に箇条書きを追加のみ）
