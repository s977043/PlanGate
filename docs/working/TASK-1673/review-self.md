---
task_id: TASK-1673
artifact_type: review-self
schema_version: 1
status: final
verdict: WARN
created_by: orchestrator
---

# TASK-1673 セルフレビュー結果（C-1）

> レビュー日: 2026-11-30
> 判定: **WARN** — critical=0, major=0, minor=2（FAIL 0）
> 実施: 初回 C-1（plan 生成直後）→ C-2 反映後に簡易 C-1 再実行（本表は再実行後の結果）

## サマリー

| result | 件数 |
|--------|-----:|
| PASS | 22 |
| WARN | 2 |
| FAIL | 0 |
| N/A | 1 |

## 結果

| check_id | result | finding |
|----------|--------|---------|
| C1-PLAN-01 | PASS | AC-1〜AC-6 すべてに TC（TC-01〜TC-22）と変異注入 M1〜M10 が対応（test-cases.md マッピング表） |
| C1-PLAN-02 | WARN | Unknowns は Q-001〜Q-006 として明文化済み。ただし Q-005（コマンドパス）・Q-006（C-2 未収束）は exec の挙動を変えるため C-3 での回答が必要 |
| C1-PLAN-03 | PASS | hook 配線・HO パス・派遣自動化に踏み込まない。R-010（`~/` 既定検査＝AC 拡張）は R-025 で撤回 |
| C1-PLAN-04 | PASS | Unit（TA-120）/ Integration（`sh tests/run-tests.sh`）/ E2E（実 gh 1 周）/ 境界 TC |
| C1-PLAN-05 | PASS | 各 Step に Output（ファイル・evidence パス）あり |
| C1-PLAN-06 | PASS | 新規ファイル中心・追記のみ。移行不要。rollback は todo に記載 |
| C1-PLAN-07 | PASS | 変異注入・実環境 1 周・fake gh の引数 assert |
| C1-PLAN-08-AEE | PASS | Stop Condition 記入あり |
| C1-PLAN-09-AEE | PASS | Replan Triggers に機械値（60 秒・5 種・新クラス 2 件）あり |
| C1-SUP-PLAN-01 | PASS | TBD・「適切に」等の未解決表現なし。抽出規則・rc 規則は具体化済み |
| C1-SUP-PLAN-02 | PASS | Task ごとに対象 TC・検証コマンド・完了条件あり |
| C1-TODO-08 | PASS | TC 群単位・関数単位の粒度 |
| C1-TODO-09 | PASS | 全タスクに depends_on |
| C1-TODO-10 | PASS | 全タスクに 🚩 |
| C1-TODO-11 | PASS | exec は C-3 APPROVED 後。c3.json は Human |
| C1-TODO-12 | PASS | 全タスクに完了条件 |
| C1-TODO-RB | PASS | 実装タスクに rollback 記載（high-risk 必須） |
| C1-TEST-13 | PASS | 全 AC に TC |
| C1-TEST-14 | PASS | 偽陰性側（字句すり抜け・抽出漏れ）と偽陽性側（URL・untracked・TASK 境界）の両方 |
| C1-TEST-15 | PASS | 全 TC 自動化（TA-120） |
| C1-B1B2-16 | WARN | Issue の曖昧点は Q として Human に回したが、B-1 の確認質問は本セッションでは未回答（C-3 で回答予定） |
| C1-B1B2-17 | PASS | 案 A/B/C を比較し採用理由を明記 |
| C1-SEC-01 | PASS | 秘密情報に触れない。テストは mktemp と fake gh で実 GitHub に触れない |
| C1-SCOPE-DISC-01 | PASS | スコープ外の発見は handoff の V2 / 既知課題へ分離すると Constraints に明記 |
| C1-UI-01 | N/A | UI 変更なし |

## 自動修正ログ

| check_id | 修正内容 | 修正先ファイル |
|----------|---------|--------------|
| C1-SCOPE-DISC-01 | 発見事項の分離方針を Constraints に追記 | plan.md |
| C1-PLAN-01 | C-2 反映で TC を 17 → 22 件、変異を 6 → 10 件に拡張し、マッピングを更新 | test-cases.md / todo.md |

## 簡易 C-1 再実行（Human 回答 Q-001〜Q-006 + C-2 R3 反映後 / 2026-11-30）

> 判定: **WARN** — critical=0, major=0, minor=2（FAIL 0）。対象は R3 反映で変わった項目のみ。それ以外は上表のまま

| check_id | result | finding |
|----------|--------|---------|
| C1-PLAN-01 | PASS | AC-3 に TC-23・TC-24 を追加しマッピング更新。変異 M11/M12 が TC-23(b) に対応 |
| C1-PLAN-02 | WARN | Q-001〜Q-006 は回答済み。Q-007〜Q-009 が未回答（現行 plan は各推奨で実装可能なため exec はブロックしないが、C-3 で回答が要る） |
| C1-PLAN-03 | PASS | コマンドパス除外は Human 決定（Q-005）の範囲内。`/usr/lib` 等の非実行ファイルパスや `/usr/local/bin` は除外せず、AC-3 の拡張・縮小をしていない |
| C1-PLAN-08-AEE | PASS | 残存脅威モデル（守るもの / 守らないもの / 保証の主体）を plan に記載 |
| C1-PLAN-09-AEE | PASS | Replan の「除外規則 5 種」の数え方を定義（R-031）。現行設計はスキーム以外で 3 種 |
| C1-SUP-PLAN-01 | PASS | 判定順序・除外の一致規則（完全一致 / 正規表現 / 直下 1 セグメント）を具体化。曖昧表現なし |
| C1-TODO-12 | PASS | T-07・T-12・T-17 の完了条件に TC-23・TC-24・M11・M12 を反映 |
| C1-TEST-14 | PASS | 除外側と違反側を同じ入力軸の対照として TC-23(a)(b) に配置 |
| C1-B1B2-16 | WARN | §7-quater 収束条件を満たしていない（R3 で新クラス 2 件）。Q-009 で Human 判断 |

| result | 件数（再実行対象 9 項目） |
|--------|-----:|
| PASS | 7 |
| WARN | 2 |
| FAIL | 0 |
