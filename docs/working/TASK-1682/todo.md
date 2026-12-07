# TASK-1682 EXECUTION TODO

## Mode

standard（plan.md「Mode判定」）。2026-12-07 に D-006 / D-007 で範囲改訂。旧 T-1〜T-13 / H-1〜H-5 は廃止（旧範囲は P2 の入力として review-external.md に残す）。

## 🤖 Agent タスク

### 準備

- [ ] T-1: 新規 clone（scratch、`--depth 1`）で `python3 -I -B` 実走を再確認し、期待出力を evidence に保存 / depends_on: C-3 / rollback: 不要（読取のみ） / 🚩 2 シナリオの outcome が plan の値と一致

### 実装（TDD）

- [ ] T-2: `tests/extras/ta-121-ai-loop-v2-preview-try.sh` を作成（RED）。検査: rc=0・最終行・期待イベント行・非正式表示 2 か所・`git status --porcelain -- scripts/ai-loop-v2 scripts/ai-loop-v2-preview` 空・改変 fixture で既定照合が非ゼロ・存在しない `--fixture` で非ゼロ / depends_on: T-1 / rollback: ファイル削除 / 🚩 try_delivery.py 不在で FAIL を記録
- [ ] T-3: `scripts/ai-loop-v2-preview/try_delivery.py` を作成（GREEN）。PG-SH-GUARD 付き / depends_on: T-2 / rollback: ファイル削除 / 🚩 TA-121 PASS
- [ ] T-4: `docs/ai/ai-loop-v2/preview-try.md` と README の 1 行リンク / depends_on: T-3 / rollback: 新規削除 + 1 行 revert / 🚩 手順書の期待出力ブロックが TA-121 の照合文字列と一致
- [ ] T-5: `.github/ISSUE_TEMPLATE/ai-loop-v2-preview-feedback.yml`（指標 3 項目の入力欄） / depends_on: なし / rollback: ファイル削除 / 🚩 `gh label list` で feedback・ai-loop が実在

### 検証

- [ ] T-6: `tests/run-tests.sh` 経由で TA-121 と既存 TA-87 / TA-93 が PASS（CI と同じ経路） / depends_on: T-3〜T-5 / rollback: 不要
- [ ] T-7: 新規 clone で手順書どおり 1 周（実環境）。出力・rc・porcelain を `evidence/verification/` に保存 / depends_on: T-6 / rollback: 不要

### 完了

- [ ] T-8: handoff.md（6 要素） / depends_on: T-7

## 👤 Human タスク

- [ ] H-1: C-3（plan 承認） / Q-8 の回答
- [ ] H-2: C-4（PR レビュー・merge）
- [ ] H-3: merge 後に feedback テンプレートが開くことを確認してから告知（R-024）

## ⚠️ 依存関係

- T-2 以降は C-3 APPROVED 後
- #1395 が exec 中に merge されたら停止して Replan（plan「Replan Triggers」）
- H-3 は H-2 の後
