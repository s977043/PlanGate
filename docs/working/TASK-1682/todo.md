# TASK-1682 EXECUTION TODO

## Mode

standard（plan.md「Mode判定」）。2026-12-07 に D-006 / D-007 で範囲改訂。旧 T-1〜T-13 / H-1〜H-5 は廃止（旧範囲は P2 の入力として review-external.md に残す）。C-2 R4 の指摘（R-032〜R-041）を反映済み。

## 🤖 Agent タスク

### 準備

- [ ] T-1: 既存 runtime（`delivery_runtime.run_spec_fixture`）を一時 root・`python3 -I -B` で直接呼び、2 シナリオのイベント列と投影を evidence に保存（新設 CLI には依存しない。R-033） / depends_on: C-3 / rollback: 不要（読取のみ） / 🚩 plan「期待出力」のイベント行と `=>` 行に一致（バナー・RESULT・FEEDBACK は CLI の責務なので対象外。R-046）

### 実装（TDD）

- [ ] T-2: `tests/extras/ta-123-ai-loop-v2-preview-try.sh` を作成（RED）。TA-87 と同じ bootstrap・guarded env の unset・finalize。検査: rc=0・両シナリオのイベント全行（番号・種別・順序）・`=>` 行・`RESULT` 行・`FEEDBACK` URL・非正式表示（1 行目と最終行）・clone 全体の `git status --porcelain --ignored` が実行前と同一 / depends_on: T-1 / rollback: ファイル削除 / 🚩 try_delivery.py 不在で FAIL を記録
- [ ] T-2b: TA-123 に test-cases.md の TC-E02〜E06 を追加。期待する非ゼロは `if` で捕捉してから診断と生成物を確認（R-047） / depends_on: T-2 / rollback: 該当ブロック削除 / 🚩 偽実装 2 種（fixture の値を表示するだけ / 正常系の固定出力を返すだけ）で FAIL することを一時的に確認して記録（R-035 / R-045）
- [ ] T-3: `scripts/ai-loop-v2-preview/try_delivery.py` を作成（GREEN）。PG-SH-GUARD 付き、plan「試用スクリプトの契約」に従う / depends_on: T-2b / rollback: ファイル削除 / 🚩 TA-123 の CLI 挙動の TC（TC-01・02・04・E01〜E06）が PASS。手順書・テンプレートを要する TC-03・05 は T-6 で判定（R-046）
- [ ] T-4: `docs/ai/ai-loop-v2/preview-try.md` と README の 1 行リンク / depends_on: T-3 / rollback: 新規削除 + 1 行 revert / 🚩 手順書の期待出力ブロック・FEEDBACK URL が TA-123 の照合文字列と一致
- [ ] T-5: `.github/ISSUE_TEMPLATE/ai-loop-v2-preview-feedback.yml`（タイトル既定値・3 設問・手順外確認の自由記述を必須。R-041） / depends_on: なし / rollback: ファイル削除 / 🚩 `gh label list` で feedback・ai-loop が実在、テンプレートのファイル名が CLI と手順書の URL と一致

### 検証

- [ ] T-6: `tests/run-tests.sh` 経由と `sh tests/extras/ta-123-ai-loop-v2-preview-try.sh </dev/null` の両方で TA-123 PASS。既存 TA-87 / TA-93 も PASS（R-039） / depends_on: T-3〜T-5 / rollback: 不要
- [ ] T-7: scratch に新規 clone し、PR の head SHA を checkout してから手順書どおり 1 周（実環境）。出力・rc・`git status --porcelain --ignored` を `evidence/verification/` に保存（R-033） / depends_on: T-6 / rollback: 不要

### 完了

- [ ] T-8: handoff.md（6 要素） / depends_on: T-7
- [ ] T-9: PR を C-4 に渡す直前に、origin/main と open PR に `tests/extras/ta-123-*` が無いことを再照合（`git ls-tree` と `gh pr list` + `gh pr diff --name-only`）。衝突時は改番して TA-123 参照を全置換（R-049） / depends_on: T-8 / rollback: 不要

## 👤 Human タスク

- [ ] H-1: C-3（plan 承認）/ Q-8 の回答
- [ ] H-2: C-4（PR レビュー・merge）
- [ ] H-3: merge 後、フォームが開き、送信した issue に feedback・ai-loop ラベルとタイトル接頭辞が付き、plan の集計クエリで拾えることを確認してから告知（R-024 / R-041）

## ⚠️ 依存関係

- T-2 以降は C-3 APPROVED 後
- #1395 が exec 中に merge されたら停止して Replan（plan「Replan Triggers」）
- H-3 は H-2 の後
