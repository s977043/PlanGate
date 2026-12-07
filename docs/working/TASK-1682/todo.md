# TASK-1682 EXECUTION TODO

## Mode

standard（plan.md「Mode判定」）。2026-12-07 に D-006 / D-007 で範囲改訂。旧 T-1〜T-13 / H-1〜H-5 は廃止（旧範囲は P2 の入力として review-external.md に残す）。C-2 R4 の指摘（R-032〜R-041）を反映済み。

## 🤖 Agent タスク

### 準備

- [ ] T-1: 既存 runtime（`delivery_runtime.run_spec_fixture`）を一時 root・`python3 -I -B` で直接呼び、2 シナリオのイベント列を evidence に保存（新設 CLI には依存しない。R-033） / depends_on: C-3 / rollback: 不要（読取のみ） / 🚩 plan「期待出力」の全行と一致

### 実装（TDD）

- [ ] T-2: `tests/extras/ta-123-ai-loop-v2-preview-try.sh` を作成（RED）。TA-87 と同じ bootstrap・guarded env の unset・finalize。検査: rc=0・両シナリオのイベント全行（番号・種別・順序）・`=>` 行・`RESULT` 行・`FEEDBACK` URL・非正式表示（1 行目と最終行）・clone 全体の `git status --porcelain --ignored` が実行前と同一 / depends_on: T-1 / rollback: ファイル削除 / 🚩 try_delivery.py 不在で FAIL を記録
- [ ] T-2b: TA-123 に負例を追加。(a) fixture 内の `decision_made` / `expected_projection` を書き換えた一時コピーでも表示は runtime の再計算値（R-035）(b) 隔離コピー（一時ディレクトリに作った最小 checkout）の同梱 fixture を改変し、引数なし実行で outcome 不一致の非ゼロ終了（R-036）(c) `authoritative: true` / `kind` 違い / harness 参照の不一致 / `merge_executed` 混入でそれぞれ `ERROR:` 非ゼロ（R-037）(d) 存在しない `--fixture` で `ERROR:` 1 行・トレース無し (e) 異常終了後も porcelain 不変（R-038） / depends_on: T-2 / rollback: 該当ブロック削除 / 🚩 偽実装（fixture の値を表示するだけ）で FAIL することを一時的に確認して記録
- [ ] T-3: `scripts/ai-loop-v2-preview/try_delivery.py` を作成（GREEN）。PG-SH-GUARD 付き、plan「試用スクリプトの契約」に従う / depends_on: T-2b / rollback: ファイル削除 / 🚩 TA-123 PASS
- [ ] T-4: `docs/ai/ai-loop-v2/preview-try.md` と README の 1 行リンク / depends_on: T-3 / rollback: 新規削除 + 1 行 revert / 🚩 手順書の期待出力ブロック・FEEDBACK URL が TA-123 の照合文字列と一致
- [ ] T-5: `.github/ISSUE_TEMPLATE/ai-loop-v2-preview-feedback.yml`（タイトル既定値・3 設問・手順外確認の自由記述を必須。R-041） / depends_on: なし / rollback: ファイル削除 / 🚩 `gh label list` で feedback・ai-loop が実在、テンプレートのファイル名が CLI と手順書の URL と一致

### 検証

- [ ] T-6: `tests/run-tests.sh` 経由と `sh tests/extras/ta-123-ai-loop-v2-preview-try.sh </dev/null` の両方で TA-123 PASS。既存 TA-87 / TA-93 も PASS（R-039） / depends_on: T-3〜T-5 / rollback: 不要
- [ ] T-7: scratch に新規 clone し、PR の head SHA を checkout してから手順書どおり 1 周（実環境）。出力・rc・`git status --porcelain --ignored` を `evidence/verification/` に保存（R-033） / depends_on: T-6 / rollback: 不要

### 完了

- [ ] T-8: handoff.md（6 要素） / depends_on: T-7

## 👤 Human タスク

- [ ] H-1: C-3（plan 承認）/ Q-8 の回答
- [ ] H-2: C-4（PR レビュー・merge）
- [ ] H-3: merge 後、フォームが開き、送信した issue に feedback・ai-loop ラベルとタイトル接頭辞が付き、plan の集計クエリで拾えることを確認してから告知（R-024 / R-041）

## ⚠️ 依存関係

- T-2 以降は C-3 APPROVED 後
- #1395 が exec 中に merge されたら停止して Replan（plan「Replan Triggers」）
- H-3 は H-2 の後
