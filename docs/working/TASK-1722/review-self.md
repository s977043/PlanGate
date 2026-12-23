# TASK-1722 セルフレビュー結果（C-1）

> 実施: 2026-12-16 / 対象: pbi-input.md・plan.md・todo.md・test-cases.md（C-2 R1〜R3 反映後）
> 簡易 C-1 再実行: 2026-12-16 18:10（Human 決定 Q-1 案 A / Q-2 案 A / Q-3 案 S の確定反映後）

## 簡易 C-1 再実行（Human 決定反映後）

**判定: PASS（軽微 WARN 1）**。C1-PLAN-02 は Q-1〜Q-3 が決定済みになり PASS。

| 観点 | 判定 | 根拠 |
|---|---|---|
| 決定の反映漏れ | PASS | plan D-3（対応表・`KNOWN_GAPS`）/ In Scope（ta-125・ta-30・README を条件なしに）/ Questions（決定済み）/ todo H-1・T-03・T-05・T-08b / test-cases TC-09・TC-10・TC-18・TC-19・TC-20 / pbi-input AC-4 に反映。`grep` で「Q-2 案 A のときのみ」「例外表」の残存なし |
| AC 網羅 | PASS | AC-4 に TC-20（実ファイルでの RED）を追加。TC-10 を対応表モデルの (a)〜(h) に再定義 |
| スコープ | PASS | 変更ファイル 5 + sync 生成物。HO パスは読むだけ |
| Replan 機械値 | PASS | 対応表・`KNOWN_GAPS` の C-3 承認内容からの変更を停止条件に追加 |
| 残存脅威 | **WARN** | K-4（代表パスの網羅性は自動検査しない）を Human レビューに置いた。Human 決定で受け入れたトレードオフとして記録 |

以下は初回 C-1 の記録（追記前のまま残す）。

## サマリー（初回）

**判定: WARN**（FAIL 0 / WARN 2 / PASS 他）。WARN はいずれも Human 判断待ち（Q-1〜Q-3）で、exec の前提条件（todo H-1）にしている。

## Plan チェック

| ID | 項目 | 判定 | 根拠 |
|---|---|---|---|
| C1-PLAN-01 | 受入基準網羅性 | PASS | AC-1〜AC-5 すべてに TC（test-cases.md のマッピング表）。AC-3 の「変更前 FAIL」は TC-13〜15 |
| C1-PLAN-02 | Unknowns 処理 | **WARN** | Q-1〜Q-3 は選択肢と推奨を付けて Human に上げた。Q-3 の結論で AC-4 の実装形と TC-09/10 が変わる |
| C1-PLAN-03 | スコープ制御 | PASS | HO パスは読むだけ。arbiter 本体・collector は Out of Scope。Q-2 案 A の追加ファイルは条件付きで明記 |
| C1-PLAN-04 | テスト戦略 | PASS | unit / CLI / 配布物経路 / 変異注入 / runner 経由 |
| C1-PLAN-05 | Work Breakdown Output | PASS | S-0〜S-6 に Output と 🚩 |
| C1-PLAN-06 | 依存関係 | PASS | T-01 ← H-2（C-3）、T-05 の行数 ← H-1 |
| C1-PLAN-07 | 動作検証自動化 | PASS | 全 TC がコマンドで再実行可能 |
| C1-LOOP-01 | Stop Condition | PASS | 記載あり（AC の TC・RED/変異・V-3 2 ラウンド・drift 0） |
| C1-LOOP-02 | Replan Triggers 機械値 | PASS | 範囲外ファイル 1 件 / arbiter 変更 1 行 / 既存 FAIL 1 件 / 同結果 2 回 / Q-1 範囲外の差 1 件 / +60 秒 |

## ToDo チェック

| 項目 | 判定 | 根拠 |
|---|---|---|
| タスク粒度 | PASS | T-01〜T-10（T-08b/c 含む） |
| depends_on | PASS | 全タスクに記載 |
| チェックポイント | PASS | RED / GREEN / 変異 / drift / runner に 🚩 |
| Iron Law（C-3 前に exec しない） | PASS | T-01 ← H-2 |
| rollback（high-risk 必須） | PASS | 実装タスク全件に記載、読取・実行のみは `不要` を明記 |

## TestCases チェック

| 項目 | 判定 | 根拠 |
|---|---|---|
| 受入基準との紐付き | PASS | マッピング表 |
| Edge case 網羅 | **WARN** | 大文字小文字（K-2）は arbiter 変更が要るためテストを追加しない。残存脅威として plan に明記 |
| 自動化可否 | PASS | 明記 |

## review-principles.md §7-quater

- ラウンド下限 2 を plan に記載（C-2・V-3 とも）。C-2 は R1〜R3 実施、未収束（review-external.md）
- 残存脅威モデルを plan（K-1〜K-3）に記載し、exec で ho-paths.md 側にも書く計画（T-08c）
