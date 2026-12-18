# TASK-1732 INDEX

> 最終更新: 2026-12-18 14:40
> 更新契約: `.claude/rules/working-context.md`「INDEX.md（L0 索引）の鮮度契約」に従い、
> plan 完了時に生成し、**以降はフェーズ遷移のたびに更新する**
> （C-3 承認 / plan 確定反映・再編集 / exec 完了 / V-1 判定確定 / WF-05 発行 / BLOCKED 化・解除）。

## チケット概要（1-2文）

ai-loop v2 preview を自分の実タスクに当てはめたい利用者向けに、`preview-try.md` へ「自分のタスクで試す」節（手で真似ること・Verifier 表テンプレート・fixture の書き方）を追加し、Legacy README から v2 への入口を 1 行足す（#1732）。runtime・fixture・テストは変えない。

## 現在のフェーズ

C-3 待ち

> 値域は `status.md` と共通（正本: `.claude/rules/working-context.md`）。
> C-1 総合判定: WARN（`review-self.md` の判定語をそのまま転記。WARN 2 件は C1-PLAN-07 / C1-SCOPE-DISC-01）。
> 判定の正本は `handoff.md` §1 > `status.md` > 本ファイル。矛盾時に是正するのは本ファイル側。

## 次のアクション

Human が plan.md・review-self.md（Q-1〜Q-3 の判断を含む）を確認し、`bin/plangate approve TASK-1732` で `approvals/c3.json` を発行 → 承認後 exec（todo.md T-1 で c3.json と plan_hash を確認してから着手）

## ファイルマップ（読み込み優先度）

| ファイル | フェーズ依存 | 説明 |
|---------|------------|------|
| pbi-input.md | plan, review | 要件・受入基準 |
| plan.md | exec, review | 実行計画（C-3 承認待ち） |
| todo.md | exec | タスク一覧・進捗 |
| test-cases.md | exec, review | テストケース定義 |
| review-self.md | C-3, review | C-1 結果（WARN） |
| approvals/c3.json | exec | 未発行（Human が発行） |

## 変更ファイル一覧（概要）

`docs/ai/ai-loop-v2/preview-try.md`（節追加）/ `docs/ai/ai-loop/README.md`（1 行追加）/ 同期生成の `plugin/plangate/skills/ai-loop-cycle/references/README.md`
