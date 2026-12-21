# TASK-1732 INDEX

> 最終更新: 2026-12-22
> 更新契約: `.claude/rules/working-context.md`「INDEX.md（L0 索引）の鮮度契約」に従い、
> plan 完了時に生成し、**以降はフェーズ遷移のたびに更新する**
> （C-3 承認 / plan 確定反映・再編集 / exec 完了 / V-1 判定確定 / WF-05 発行 / BLOCKED 化・解除）。

## チケット概要（1-2文）

#1734 で AC-1〜3 が main に入った。改訂 3 では残る AC-4 の「fixture の書き換えの決まり」だけを、`preview-try.md` の「変種を試す」に箇条書きで足す（#1732）。runtime・fixture・テストは変えない。

## 現在のフェーズ

C-3 待ち

> 値域は `status.md` と共通（正本: `.claude/rules/working-context.md`）。
> C-1 総合判定: PASS（`review-self.md` の判定語をそのまま転記）。
> 判定の正本は `handoff.md` §1 > `status.md` > 本ファイル。矛盾時に是正するのは本ファイル側。

## 次のアクション

Human が改訂 3 を確認し（AC-1 / AC-3 を #1734 の実物で充足とみなすかも判断）、`bin/plangate approve TASK-1732 --force` で承認し直す → exec（todo.md T-1 から）

## ファイルマップ（読み込み優先度）

| ファイル | フェーズ依存 | 説明 |
|---------|------------|------|
| pbi-input.md | plan, review | 要件・受入基準 |
| plan.md | exec, review | 実行計画（改訂 3） |
| todo.md | exec | タスク一覧・進捗 |
| test-cases.md | exec, review | テストケース定義 |
| review-self.md | C-3, review | C-1 結果 |
| review-external.md | C-3, review | RR 計画レビューの指摘と採否 |
| evidence/verification/rev3-step1-measure.txt | review | 改訂 3 の実測（実測表の全行・12 区分） |
| approvals/c3.json | exec | 改訂前の plan に対する承認。改訂 3 では `plan_hash` が一致しないため、再承認が必要 |

## 変更ファイル一覧（概要）

`docs/ai/ai-loop-v2/preview-try.md`（「変種を試す」に箇条書きを追加のみ）
