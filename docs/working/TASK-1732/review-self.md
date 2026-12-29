# C-1 セルフレビュー: TASK-1732（改訂 3）

> 対象: 改訂 3 の `plan.md` / `todo.md` / `test-cases.md`（`pbi-input.md` と main の `preview-try.md` を入力として照合）。テンプレート: `docs/working/templates/review-self.md`
> 改訂 2 の C-1（WARN）は commit 4b00ab1a を参照

**総合判定: PASS**（Mode light。改訂 2 の WARN（C1-PLAN-07、節のコード例が CI で守られない）は、新しいコード例を足さないため本改訂では該当しない）

| check_id | 判定 | 根拠 |
|----------|------|------|
| C1-PLAN-01 受入基準網羅性 | PASS | AC-1〜3 は main の該当見出し・行を根拠に充足と記録。AC-4 の残り（書き換えの決まり）を Approach の箇条書きと TC-01 / TC-02 に対応 |
| C1-PLAN-02 Unknowns 処理 | PASS | Q-1〜Q-3 は決着済み（Q-2/Q-3 は対象外）。記述の各主張は実測表の 12 区分で確認済み（`verifier_id` / `kind` / `required_verifiers` は改訂 2 の実測による） |
| C1-PLAN-03 スコープ制御 | PASS | 変更対象は 1 ファイル・追加のみ。README・plugin 同期は対象外と明記。TC-03 で機械的に確かめる |
| C1-PLAN-04 テスト戦略 | PASS | TC-01 は範囲を限った語句検索、TC-02 は runtime 実測、TC-03 はスコープ、TC-04 は ta-123 回帰（CI より狭いことを明記） |
| C1-PLAN-05 Work Breakdown Output | PASS | 各 Step に Output あり |
| C1-PLAN-06 依存関係 | PASS | plan Step 0〜7 と todo T-1b〜T-8 が対応 |
| C1-PLAN-07 動作検証自動化 | PASS | TC-01〜03 はスクリプト化。変更前の版で TC-01 / TC-03 FAIL、下書きを当てた使い捨て clone で 3 件 PASS を確認 |
| C1-PLAN-08-AEE Stop Condition | PASS | 記入あり |
| C1-PLAN-09-AEE Replan Triggers 機械値 | PASS | 「実測表と 1 件でも違う」「変更ファイルが 1 を超える・既存行の変更」「同じ指摘が 2 回続く」「`accepted: false`」 |
| C1-TODO-08〜12 / RB | PASS | 粒度・depends_on・🚩・rollback あり |
| C1-TEST-13 AC→TC 網羅 | PASS | AC-4 → TC-01 / TC-02。TC-03 / TC-04 は AC に対応させない |
| C1-TEST-14 具体性 | PASS | 範囲の境界・語句・期待 rc を明記 |
| C1-TEST-15 エッジケース | PASS | アンカーの重複・追加位置の誤り・TA-123 ブロック |
| C1-SEC-01 秘密情報非接触 | PASS | 実測要約にローカルの絶対パスを含めない（`<scratchpad>` 表記） |
| C1-UI-01 | N/A | UI 変更なし |

補足: TC-02 は変更前でも PASS する（runtime の事実確認）ため AC-4 には対応させない。AC-4 は TC-01（plan の文面との完全一致）で判別し、逆記述 3 版で FAIL することを陰性対照で確認した。

## 計画レビュー反映後の再確認（2026-12-22）

R-025〜R-039 の反映後、上表の判定は変わらない（PASS）。C1-TEST-14 は陰性対照 3 版を追加。C1-PLAN-09 に「文面を変える必要が出たら再承認」を追加。
