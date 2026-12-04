# TASK-1684 セルフレビュー結果（C-1）

> 実施: 2026-12-02 / 対象: pbi-input.md・plan.md・todo.md・test-cases.md（初版）

## サマリー

**判定: WARN**（FAIL 0 / WARN 2 / PASS 他）。WARN はいずれも Human 判断待ちの事項で、plan 内で Questions に上げて exec の前提条件にしている。

## Plan チェック

| ID | 項目 | 判定 | 根拠 |
|---|---|---|---|
| C1-PLAN-01 | 受入基準網羅性 | **WARN** | AC-1〜AC-4 は TC に紐付く。AC-3 は字義どおりでは成立しない（base 二重計上）ため Q-1 で Human 判断に上げた。AC-5 は Human 適用後で exec 外 |
| C1-PLAN-02 | Unknowns 処理 | PASS | Q-1 / U-1 / U-2 を明記、各々の決め方と時点を記載 |
| C1-PLAN-03 | スコープ制御 | PASS | HO の test.yml は patch 案のみ。ta-61 変更 2 行は漏れ止め（RK-1）として理由付きで In Scope |
| C1-PLAN-04 | テスト戦略 | PASS | sandbox unit / 実 runner 実測 / 既存契約回帰 / 変異注入 |
| C1-PLAN-05 | Work Breakdown Output | PASS | S-0〜S-7 に Output と 🚩 |
| C1-PLAN-06 | 依存関係 | PASS | H-4 ← H-3 の順序（runner が先に main に入る必要）を明記 |
| C1-PLAN-07 | 動作検証自動化 | PASS | ta-121 + `compare.sh` + `git apply --check` |
| C1-PLAN-08-AEE | Stop Condition | PASS | 記載あり |
| C1-PLAN-09-AEE | Replan Triggers 機械値 | PASS | 30 秒 / +60 秒 / 2 回不一致 等 |

## ToDo チェック

| 項目 | 判定 | 根拠 |
|---|---|---|
| タスク粒度 | PASS | T-01〜T-14 |
| depends_on | PASS | 全タスクに記載 |
| チェックポイント | PASS | 🚩 を RED / GREEN / 照合に配置 |
| Iron Law（C-3 前に exec しない） | PASS | T-01 ← H-2 |
| rollback（high-risk 必須） | PASS | 実装タスク全件に記載 |

## TestCases チェック

| 項目 | 判定 | 根拠 |
|---|---|---|
| 受入基準との紐付き | PASS | マッピング表 |
| Edge case 網羅 | **WARN** | 選択 env と `PG_T61_EXEC_ONLY_PROBES` 等 ta-61 knob の併用は未列挙（shard 設計上は併用しないが明記なし）→ C-2 で確認 |
| 自動化可否 | PASS | 明記 |

## 指摘事項

- S-1: AC-3 の解釈（Q-1）。Human 判断待ち
- S-2: ta-61 knob 併用ケース。C-2 R1 に送る

## 簡易 C-1 再実行（C-2 R1〜R5 反映後 / 2026-12-02）

| 項目 | 判定 | 根拠 |
|---|---|---|
| C1-PLAN-01 受入基準網羅性 | **WARN**（据え置き） | AC-3 の Q-1 は Human 判断待ち。AC-1 照合は 2 段化（TC-I1a/I1b） |
| C1-PLAN-02 Unknowns | PASS | U-1 は close、Q-1 / U-2 残 |
| C1-PLAN-03 スコープ | PASS | ta-61 の変更は 4 箇所の前置に拡大（理由: R-014）。HO パス編集なし |
| C1-PLAN-04 テスト戦略 | PASS | 契約 TC-C1〜C6・回帰 TC-R3・変異 7 種を追加 |
| C1-PLAN-07 動作検証自動化 | PASS | |
| 節間整合 | PASS | 処理順を D-6 に集約し、D-2 / D-3 の記述を D-6 に合わせた |
| TestCases Edge case（前回 WARN S-2） | PASS | ta-61 knob 併用は TC-09 の静的検査と D-4 層 2 で扱う（shard は ta-61 knob を設定しない） |

**判定: WARN**（FAIL 0。WARN は Q-1 の Human 判断待ち 1 件のみ）

## 簡易 C-1 再実行（C-2 R6 反映後 / 2026-12-02）

| 項目 | 判定 | 根拠 |
|---|---|---|
| C1-PLAN-01 受入基準網羅性 | **WARN**（据え置き） | Q-1（AC-3 の数え方）は Human 未決定のまま残している |
| C1-PLAN-03 スコープ | PASS | 変更予定ファイルに増減なし。HO パス編集なし |
| C1-PLAN-04 テスト戦略 | PASS | TC-E4〜E6 と変異 3 種を追加（展開・表示・候補集合） |
| C1-PLAN-05 Work Breakdown | PASS | Approach / S-2 / S-3 / T-05 を D-6 と D-4 層 2（4 箇所）に揃えた |
| 節間整合 | PASS | D-6 は「順序の正本」に限定。`fail` 加算を D-6 手順 5・8 に明記し D-2 と一致。D-3 の条件を退避変数に統一 |
| C1-PLAN-08/09 Stop / Replan | PASS | 変更なし |

**判定: WARN**（FAIL 0。WARN は Q-1 の Human 判断待ち 1 件のみ）

## 簡易 C-1 再実行（C-2 R7 反映後 / 2026-12-02）

| 項目 | 判定 | 根拠 |
|---|---|---|
| C1-PLAN-01 受入基準網羅性 | **WARN**（据え置き） | Q-1（AC-3 の数え方）は Human 未決定のまま残している |
| C1-PLAN-03 スコープ | PASS | 変更予定ファイルに増減なし。`sh -f` 起動を Out of Scope に明記（既存挙動）。HO パス編集なし |
| C1-PLAN-04 テスト戦略 | PASS | TC-08 を 3 ケースに拡張、TC-E7〜E9 と変異 4 種を追加 |
| 節間整合 | PASS | 「指定あり」の基準を D-1 で定義し、D-3・D-4 層 1・D-6 手順 0〜9 をすべて `_PG_SEL_GIVEN` 参照に統一。層 1 の位置（冒頭）を D-4 と D-6 で一致させた |
| C1-PLAN-08/09 Stop / Replan | PASS | 変更なし |

**判定: WARN**（FAIL 0。WARN は Q-1 の Human 判断待ち 1 件のみ）

## 簡易 C-1 再実行（C-2 R8 反映後 / 2026-12-03）

| 項目 | 判定 | 根拠 |
|---|---|---|
| C1-PLAN-01 受入基準網羅性 | **WARN**（据え置き） | Q-1（AC-3 の数え方）は Human 未決定のまま残している |
| C1-PLAN-03 スコープ | PASS | 変更予定ファイルに増減なし。HO パス編集なし |
| C1-PLAN-04 テスト戦略 | PASS | 境界総点検の未カバー行を TC-E10〜E16 で埋め、TC-08 を 5 ケースに、変異 6 種を追加 |
| C1-PLAN-05 Work Breakdown | PASS | S-1 のテスト一覧を todo T-03 参照に揃えた |
| 節間整合 | PASS | D-6 手順 3〜6 の受け渡し方式、手順 0 の初期化、手順 6 の側ごとの扱いを D-6 内で完結させた。D-1 の「指定あり」定義と矛盾なし |
| C1-PLAN-08/09 Stop / Replan | PASS | 変更なし |

**判定: WARN**（FAIL 0。WARN は Q-1 の Human 判断待ち 1 件のみ）

## 簡易 C-1 再実行（C-2 R9 反映後 / 2026-12-03）

| 項目 | 判定 | 根拠 |
|---|---|---|
| C1-PLAN-01 受入基準網羅性 | **WARN**（据え置き） | Q-1（AC-3 の数え方）は Human 未決定のまま残している |
| C1-PLAN-03 スコープ | PASS | 変更予定ファイルに増減なし。HO パス編集なし |
| C1-PLAN-04 テスト戦略 | PASS | 親子間プロトコルの mutant（TC-E17）、改行を含む候補（TC-E18）、位置パラメータ（TC-E19）と変異 5 種を追加 |
| 節間整合 | PASS | D-1 の source 対象を D-6 手順 6 に合わせた（R-053）。行形式と状態変数の対応を明記（R-054）。手順 8 の条件にプロトコル検証の FAIL を含めた |
| C1-PLAN-08/09 Stop / Replan | PASS | 変更なし |

**判定: WARN**（FAIL 0。WARN は Q-1 の Human 判断待ち 1 件のみ）

## 簡易 C-1 再実行（Q-1 決定の反映後 / 2026-12-03）

| 項目 | 判定 | 根拠 |
|---|---|---|
| C1-PLAN-01 受入基準網羅性 | PASS | AC-3 を Issue #1684 の更新後の文言（案 A）に揃え、TC-I2 の照合式を 1 本に確定。AC-1〜AC-5 すべてに TC が対応（AC-5 は Human 適用後の TC-H1） |
| C1-PLAN-02 Unknowns | PASS | Q-1 解決済み、U-1 は close、U-2（CI 上の実時間）は AC-5 で実測 |
| C1-PLAN-03 スコープ | PASS | 旧案 B（base スキップ env）を採らないことを明記。変更予定ファイルに増減なし |
| 節間整合 | PASS | pbi-input / plan（Q-1・S-2・Stop Condition）/ test-cases（マッピング・TC-I2）/ todo（T-01・T-05・H-2・H-5）を同じ決定に揃えた。`pass(base)` の出所は D-3 の `[base]` 行（stdout のみ）で一致 |
| C1-PLAN-08/09 Stop / Replan | PASS | Stop Condition の AC-3 を決定式に更新 |

**判定: PASS**（FAIL 0 / WARN 0）。C-2 は R9 時点で未収束（新クラス C16）であり、C-1 の判定とは別に Human の判断事項として残る

## 簡易 C-1 再実行（C-2 打ち切りの反映後 / 2026-12-03）

| 項目 | 判定 | 根拠 |
|---|---|---|
| C1-PLAN-01 受入基準網羅性 | PASS | 変更なし（AC-1〜AC-5 に TC が対応） |
| C1-PLAN-03 スコープ | PASS | 変更予定ファイルに増減なし。HO パス編集なし |
| C1-PLAN-04 テスト戦略 | PASS | exec の最初の工程（ta-121 先行で RED → C11〜C16 のクラス別ケースを bash / dash で実行 → 変異注入）を todo T-03〜T-03c と test-cases「クラス別の実測」に入れた。片方のシェルだけで GREEN としない規定あり |
| 節間整合 | PASS | review-external「C-2 の打ち切り」/ plan「残存脅威モデル」/ todo / test-cases の参照先が一致。T-09 は T-03c の再実行に整理し重複なし |
| C1-PLAN-08/09 Stop / Replan | PASS | Replan Triggers に「bash と dash で結果が分かれる」「D-6 の規定どおりに書けない・動かない」を追加 |
| 打ち切りの記録（§7-quater） | PASS | 完全性を主張しない旨、残存脅威モデル（守るもの / 守らないもの）、多層防御の 1 層であること、保証の主体を plan に記載 |

**判定: PASS**（FAIL 0 / WARN 0）
