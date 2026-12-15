# TASK-1636 INDEX

> 最終更新: 2026-12-15
> 更新契約: `.claude/rules/working-context.md`「INDEX.md（L0 索引）の鮮度契約」に従う。

## チケット概要（1-2文）

`install.sh` が導入前のファイルを撤去で削除する #1636 の修正（PR #1639）について、敵対レビューの major 2 件と minor 5 件を是正する。symlink を含む導入先への導入と v1 利用者の更新を、成功に見せかけず動く形にする。

## 現在のフェーズ

done（WF-05 handoff 発行済み、`issued_at_commit: 625a2247`。C-4 待ち）

V-1 総合判定: 条件付き PASS（WARN = TC-20）。C-3 APPROVED 2026-12-11。敵対レビューは R2 で Human 判断により収束扱い（2026-12-15）。settings タスクロックは主 checkout の PASS を根拠とした（Human 判断 2026-12-15、worktree では FAIL）。

C-1 判定: PASS（2026-12-04 の簡易 C-1 再実行後。`review-self.md`。WARN は `C1-B1B2-16` の 1 件）。C-2 判定: WARN（`review-external.md`。R-001〜R-011 を計画へ反映済み。Human が 2026-12-04 に C-2 として十分と判断（Q-3））。

Human 決定（2026-12-04）: Q-1〜Q-6 すべて回答済み（Q-4 で AC 確定、Q-6 で W-A + W-B 採用）。

## 次のアクション

1. Human: PR #1639 の C-4（main 追従の要否・draft 解除・merge）。
2. 差分外の指摘は #1705 / #1707 / #1709 で扱う。

## ファイルマップ（読み込み優先度）

| ファイル | フェーズ依存 | 説明 |
|---------|------------|------|
| pbi-input.md | plan, review | 要件・受入基準（AI の下書き、Human 確認待ち） |
| plan.md | exec, review | 実行計画 |
| todo.md | exec | タスク一覧 |
| test-cases.md | exec, review | テストケース定義 |
| review-self.md | C-3, review | C-1 結果 |
| review-external.md | C-3, review | C-2 結果と R-NNN の監査表 |
| current-state.md | status, 復旧 | 現在状態 |
| installer-ownership-review.md | review | PR #1639 時点のレビュー記録（exec で更新） |
| handoff.md | done, C-4 | WF-05 の引き継ぎパッケージ（判定の正本） |

`status.md` / `decision-log.jsonl` / `evidence/` は exec の T-01 以降に作る。

## 変更ファイル一覧（概要）

`install.sh`、`tests/test_installer_ownership.py`、`docs/plangate-plugin-migration.md`、`docs/working/TASK-1636/installer-ownership-review.md`
