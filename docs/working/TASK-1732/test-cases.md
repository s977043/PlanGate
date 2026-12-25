# TEST CASES: TASK-1732（改訂 3）

> TC-01〜03 は repo の外の `<scratchpad>/v1732/rev3/tc.py`（TC-02 は同じ場所の `measure.py` を呼ぶ）で実行する。repo には入れない。
> 計画時（2026-12-22）の確認: 変更前の版で TC-01 / TC-03 が FAIL・TC-02 が PASS。plan の箇条書きを当てて commit した使い捨て clone で 3 件 PASS。意味を逆にした箇条書き（`draft-negative.md`）の clone で TC-01 が FAIL。
> AC-1〜3 は #1734 で充足済み（plan「AC の充足状況」。AC-1 の節名・AC-3 の形は C-3 で Human が確認）。改訂 2 の TC-01〜07 は廃止。

## AC → TC マッピング

| AC | TC |
|----|----|
| AC-4（書き換えの決まり） | TC-01 |
| runtime の事実確認（AC には対応させない。文書を読まない） | TC-02 |
| スコープ（AC には対応させない） | TC-03 |
| 回帰（AC には対応させない） | TC-04 |

## テストケース

「範囲」は `preview-try.md` の `` outcome=BLOCKED stop=['VERIFIER_UNAVAILABLE']` に変わります `` を含む行（1 件だけ）の次の行から、`受け付けない入力` で始まる行の前まで。

| ID | 前提 | 操作 | 期待 | 変更前 |
|----|------|------|------|-------|
| TC-01 | T-3 | 範囲の中の非空行を、plan.md Approach の ```markdown ブロック（「書き換えの決まり:」と 6 項目）の非空行と比べる | 完全一致（行数・順序・文字列）。補助として、ブロック自体が主張 8 組をそろえ、禁止語を含まないことも確かめる（ブロックの誤りの検出用） | FAIL |
| TC-02 | なし | `measure.py` で plan の実測表の全行（12 区分）を実行 | 区分数が 12、各区分の rc が完全一致（`rc=0` / `rc=1`）し、最後の `decision_made` 行または `ERROR` 行が plan の表と一致 | PASS（runtime の事実確認） |
| TC-03 | T-4（commit 後） | `git diff --name-only origin/main...HEAD`（`docs/working/TASK-1732/` を除く）と `git diff -U0 origin/main...HEAD -- docs/ai/ai-loop-v2/preview-try.md` の hunk | 変更ファイルが `preview-try.md` の 1 件。hunk はすべて追加のみ（旧側の行数 0）で、追加行が範囲の中に収まる | FAIL（0 件） |
| TC-04 | T-4 | `env PG_EXTRAS_INCLUDE="ta-123-ai-loop-v2-preview-try.sh" sh tests/run-tests.sh` | rc=0、`0 failed` | PASS（回帰テストのため） |

陰性対照（T-1b）: 次の版を当てた使い捨て clone で TC-01 が FAIL すること。1 つでも PASS ならテストを直す。

- 意味を逆にした箇条書き（`draft-negative.md`）
- 組の語句を残し、後ろで打ち消す文を付けた版
- 正しい 6 項目の後に、矛盾する 7 項目めを足した版

正しい記述の言い換え・折り返しでも TC-01 は FAIL する。文面は plan に固定しているため、これは仕様（変えるときは plan 改訂・再承認）。

人が読んで確かめること（V-3 で見る）: 箇条書きが「受け付けない入力」の列挙と矛盾しない、`MERGE_READY` を合格と読まない旨が伝わる。

## エッジケース

- アンカーの行が 0 件・2 件以上（既存文の書き換え）: TC-01 / TC-03 は FAIL
- 箇条書きを「受け付けない入力」の後や TA-123 の期待出力ブロックの中に置く: TC-03 の hunk 位置で FAIL
- exec の途中で main を取り込む: TC-03 は merge-base 基準（3 ドット）なので、main 側の変更は数えない
- TA-123 の期待出力ブロック: TC-04 でも検出
