# C-1 セルフレビュー: TASK-1732（改訂 2 への簡易 C-1）

> 対象: 改訂 2 の `plan.md` / `todo.md` / `test-cases.md`（`pbi-input.md` を入力として照合）。テンプレート: `docs/working/templates/review-self.md`
> 改訂前の C-1 は commit 6c9a5b47 を参照。改訂 2 の `plan.md` は、配置前の控えに対して確認した

**総合判定: WARN**（FAIL なし。WARN 1 件は Q-2 の決定で受け入れ済みの保証範囲）

| check_id | 判定 | 根拠 |
|----------|------|------|
| C1-PLAN-01 受入基準網羅性 | PASS | AC-1〜4 が Approach A-1〜A-5 / B と TC-01〜06 に対応 |
| C1-PLAN-02 Unknowns 処理 | PASS | `decision_made` を省いた fixture の受理を実測済み。残る Unknown は 0 件 |
| C1-PLAN-03 スコープ制御 | PASS | 変更対象の 3 ファイルと Q-1〜Q-3 は改訂前と同じ。R-012 は見送り |
| C1-PLAN-04 テスト戦略 | PASS | TC-03 は CI の drift-check と同じ判定。TC-07 は関係する 4 本で、CI より狭いことと理由を明記 |
| C1-PLAN-05 Work Breakdown Output | PASS | 各 Step に Output あり |
| C1-PLAN-06 依存関係 | PASS | 実装 → commit → TC → V-3 → RR QA の順。plan の Step 0〜8 と todo の T-1b〜T-8 が対応 |
| C1-PLAN-07 動作検証自動化 | **WARN** | 節の例の実行照合（TC-05）は exec のときだけで、CI では守られない（Q-2） |
| C1-PLAN-08-AEE Stop Condition | PASS | 記入あり |
| C1-PLAN-09-AEE Replan Triggers 機械値 | PASS | 「実測表と 1 件でも違う」「plugin 差分が 1 ファイルを超える」「変更ファイルが 3 を超える」「同じ指摘が 2 回続く」「`accepted: false`」 |
| C1-TODO-08〜12 / RB | PASS | 粒度・depends_on・🚩・rollback あり。T-5 の rollback は 1 ファイルに限定 |
| C1-TEST-13 AC→TC 網羅 | PASS | 全 AC に TC。TC-07 は回帰として AC に対応させない |
| C1-TEST-14 具体性 | PASS | TC-01〜06 は変更前にすべて FAIL、下書きを当てた clone ですべて PASS。説明を逆にする・区切り行を壊す・出力例を変えると FAIL になることも確認 |
| C1-TEST-15 エッジケース | PASS | TA-123 マーカー・コードブロック内の見出し・リンク変換・未追跡 skill |
| C1-SEC-01 秘密情報非接触 | PASS | 実測ログの絶対パスを置き換える。RR QA の出力は repo の外 |
| C1-UI-01 | N/A | UI 変更なし |

## 改訂前からの持ち越し

- C1-PLAN-00 / C1-SCOPE-DISC-01: 主 checkout の EH-3 に `PLAN_CREATE_ALLOW`（#1649）が無く、`plan.md` をこのセッションから書けない。改訂 2 の配置は、`PLANGATE_HOOK_TASK` を付けたワーカーが行う
