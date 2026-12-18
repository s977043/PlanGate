# C-1 セルフレビュー: TASK-1732

> 対象: `plan.md` / `todo.md` / `test-cases.md`（`pbi-input.md` を入力として照合）。テンプレート: `docs/working/templates/review-self.md`
> 注: `plan.md` は EH-3 の block で repo 内に未配置（下記 C1-PLAN-00）。レビューは同内容の控えに対して行った

**総合判定: WARN**（FAIL なし。WARN 2 件は C-3 で Human 判断が要る Q とテストの保証範囲）

| check_id | 判定 | 根拠 |
|----------|------|------|
| C1-PLAN-01 受入基準網羅性 | PASS | AC-1〜4 が Approach A-1〜A-4 / B と 1 対 1 で対応 |
| C1-PLAN-02 Unknowns 処理 | PASS | `decision_made` 省略の受理可否を Step 1 で実測し、結果ごとの書き方を plan に分岐として定義 |
| C1-PLAN-03 スコープ制御 | PASS | runtime・fixture・TA-123・共通テンプレート・HO パスを Non-goals に明記。変更 3 ファイルを列挙 |
| C1-PLAN-04 テスト戦略 | PASS | Verifier 表（対象範囲・CI と同じか・unavailable 時の扱い）で記述。markdownlint は CI 対象外と実測（`ci.yml` globs） |
| C1-PLAN-05 Work Breakdown Output | PASS | 各 Step に Output あり |
| C1-PLAN-06 依存関係 | PASS | Step 1 → 2、Step 3 内の正本 → 同期の順を明記 |
| C1-PLAN-07 動作検証自動化 | **WARN** | TC-05 / TC-06（案内したコマンドの実行照合）は exec 時の手動実行のみで、CI では守られない。Q-2 で Human 判断 |
| C1-PLAN-08-AEE Stop Condition | PASS | 記入あり |
| C1-PLAN-09-AEE Replan Triggers 機械値 | PASS | 「plugin 差分が 1 ファイルを超える」「変更ファイルが 3 を超える」「TA-123 FAIL」「(i) が BLOCKED にならない」 |
| C1-SUP-PLAN-01 No Placeholders | PASS | 節の構成・リンク文言・表の列を具体化済み |
| C1-SUP-PLAN-02 Task Sizing | PASS | 1 タスク 1 ファイル相当 |
| C1-TODO-08〜12 | PASS | 粒度・depends_on・🚩・完了条件あり。T-1 で c3.json と plan_hash を確認（Iron Law: C-3 前に exec しない） |
| C1-TODO-RB rollback | PASS | 実装タスクに `git checkout --` の戻し手順 |
| C1-TEST-13 AC→TC 網羅 | PASS | 全 AC に TC、回帰 TC-07 |
| C1-TEST-14 具体性 | PASS | コマンド・期待値を記載。TC-07 は CI と同じ `tests/run-tests.sh` 経路を含む |
| C1-TEST-15 エッジケース | PASS | TA-123 マーカー衝突・アンカー・リンク変換 |
| C1-B1B2-16 確認質問 | PASS | Q-1〜Q-3 |
| C1-B1B2-17 アプローチ比較 | PASS | テンプレート置き場（Q-1）、CI 保護の有無（Q-2）で代案と推奨を併記 |
| C1-SEC-01 秘密情報非接触 | PASS | 社外非公開の利用者リポジトリ名・PR を書かない旨を Constraints に明記 |
| C1-SCOPE-DISC-01 発見事項の分離 | **WARN** | 発見: 主 checkout（`CLAUDE_PROJECT_DIR`）の EH-3 が 2026-09-29 版で `PLAN_CREATE_ALLOW`（#1649）を持たず、no-task の plan.md 初回作成が止まる。本 TASK のスコープ外として報告のみ（下記） |
| C1-UI-01 | N/A | UI 変更なし |

## 指摘

| ID | 内容 | 対応 |
|----|------|------|
| C1-PLAN-00 | plan.md を Write すると EH-3 が `plan.md edited without TASK context` で block。原因: hook は `${CLAUDE_PROJECT_DIR}/scripts/hooks/check-plan-hash.sh`＝主 checkout（main が 1b4d697 / 2026-09-29）を実行しており、#1649 の `PLAN_CREATE_ALLOW` が無い（`grep -c PLAN_CREATE_ALLOW` = 0）。迂回せず、控えを共有ノートに置いた | Human 判断待ち（主 checkout の更新、または `PLANGATE_HOOK_TASK=TASK-1732` での再起動） |
| C1-PLAN-07 | 上表 | Q-2 |
| C1-SCOPE-DISC-01 | 上表 | 別 TASK 化の要否は Human 判断 |
