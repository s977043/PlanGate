# C-1 セルフレビュー: TASK-1733

> 対象: `plan.md` / `todo.md` / `test-cases.md`（`pbi-input.md` を入力として照合）。C-2 の反映後に確認
> テンプレート: `docs/working/templates/review-self.md`

**総合判定: WARN**（FAIL なし。WARN 4 件）

| check_id | 判定 | 根拠 |
|----------|------|------|
| C1-PLAN-01 受入基準網羅性 | PASS | AC-1〜3 は PR-1、AC-4・5・7 は PR-2、AC-6 は PR-3、AC-8 は各 PR に対応 |
| C1-PLAN-02 Unknowns 処理 | **WARN** | Q-1 の (3) は Human が決定済み（PR-3 を含める）。Q-1 の (1)(2)、Q-2、Q-3 は判断待ちで、推奨と代案を記載 |
| C1-PLAN-03 スコープ制御 | PASS | 提案 D・HO パス・`schemas/`・V2 runtime は対象外と明記 |
| C1-PLAN-04 テスト戦略 | **WARN** | PR-3 の設計は 3 ラウンドのレビューで収束していない。Human の決定で PR-3 は含める（2026-12-22）。実装時の敵対レビューで収束を確かめる。unit・static・CI 同等に分け、実行できないときの扱いも記載 |
| C1-PLAN-05 Work Breakdown Output | PASS | 各 Step に Output あり |
| C1-PLAN-06 依存関係 | PASS | PR-2 は PR-1、PR-3 は PR-2 の merge 後。todo の H-2 → T-7、H-3 → T-12 と一致 |
| C1-PLAN-07 動作検証自動化 | **WARN** | TC-01〜03 は手動照合。PR 作成前にチェックを実行したかは、hook を配布しないため強制できない |
| C1-PLAN-08-AEE Stop Condition | PASS | 記入あり |
| C1-PLAN-09-AEE Replan Triggers 機械値 | PASS | 「1 件でも」「1 つでも」「3 ラウンド目でも」 |
| C1-SUP-PLAN-01 No Placeholders | PASS | TA の番号だけ exec 時に採番と明記 |
| C1-SUP-PLAN-02 Task Sizing | PASS | 3 つの PR に分け、T ごとに確認方法あり |
| C1-TODO-08 タスク粒度 | **WARN** | T-8・T-10・T-12・T-14 は 2〜5 分では終わらない。確認方法が 1 つの単位なので分けない |
| C1-TODO-09〜12 / RB | PASS | depends_on・🚩・rollback あり |
| C1-TEST-13 AC→TC 網羅 | PASS | 全 AC に TC あり |
| C1-TEST-14 具体性 | PASS | 各 TC に変更前の結果を記載。変異確認あり |
| C1-TEST-15 エッジケース | PASS | 不正な型・空の差分・リポジトリ外のパス・もう 1 つの承認経路 |
| C1-B1B2-16 確認質問 | PASS | 判断が要る点は Q-1〜Q-3 に集約 |
| C1-B1B2-17 アプローチ比較 | PASS | Issue の提案と変える点・理由を表にし、Q ごとに代案を記載 |
| C1-SEC-01 秘密情報非接触 | PASS | 社外非公開の名前を各 commit の前に確認 |
| C1-SCOPE-DISC-01 発見事項の分離 | PASS | `c3-prime-contract.md` の例示は直さず、PR で伝える |
| C1-UI-01 | N/A | UI 変更なし |
