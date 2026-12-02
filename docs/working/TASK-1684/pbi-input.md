---
task_id: TASK-1684
artifact_type: pbi-input
schema_version: 1
status: draft
related_issue: https://github.com/s977043/plangate/issues/1684
created_by: AI（Issue #1684 本文から転記・構造化）
---

# TASK-1684 PBI INPUT PACKAGE — CI の plangate CLI tests を 2 job に分割する

> provenance: Issue #1684 本文（2026-12-02 取得）。実測値は Issue 記載の run `46832434227`（`d27ed49f`）由来で、本 PBI では再測定していない。

## Context / Why

`Test / plangate CLI tests` は `timeout-minutes: 10` に対し、main の直近実行が 7分06秒〜9分24秒で揺れ、9分54秒・9分59秒・timeout cancel も出ている（#1666 / #1674）。遅い回に当たるだけで PR の CI が落ちる。

run `46832434227` の内訳（Issue 記載）:

- job 9分20秒のほぼ全部が `sh tests/run-tests.sh`
- `tests/extras/` 117 files の wall 551 秒
- `ta-61-extra-contract.sh` が 215 秒（39%）。nested full-suite と per-file 実行を回すため、テストが増えるほど伸びる
- 次点は `ta-25-approval-token-guard.sh` 67 秒、`ta-119-eh3-plan-create.sh` 52 秒

main の必須チェックは ruleset の `Markdown lint` のみ（branch protection なし）。job 分割は必須チェックに影響しない。

## What（Scope）

### In scope

- `tests/run-tests.sh` に、source する extras を選ぶ環境変数を追加する。**未指定なら現行どおり全件**
- 選択の仕組みのテスト（未指定で全件・指定で対象のみ・該当ゼロの扱い）
- `.github/workflows/test.yml` を matrix で 2 job（`ta-61` 以外 / `ta-61` のみ）に分ける**変更案**を用意する（HO パスのため適用は Human）

### Out of scope

- 各テストの中身の高速化（`ta-61` の `PG_T61_PARALLEL` 既定値の変更を含む）
- 必須チェック・ruleset の変更
- timeout 値そのものの調整
- テストの削除・スキップ

## 受入基準（Issue 原文）

- AC-1: 環境変数を指定しない `sh tests/run-tests.sh` の pass / fail 件数が変更前と一致する
- AC-2: 環境変数で対象を絞ると、指定した extras だけが source される（テストで確認）
- AC-3: 2 つの shard の pass 件数の合計から、両 shard で重複して走る基本テスト（extras より前の部分）の pass 件数を 1 回分引いた値が、全件実行の pass 件数と一致する（Q-1 案 A、Human 決定 2026-12-03。Issue #1684 も同文に更新済み）
- AC-4: `test.yml` の matrix 化の差分が用意されている（適用は Human）
- AC-5: 適用後の main で、2 job のうち遅い方の所要時間を実測して記録する

## Notes from Refinement

- AC-3 は字義どおりだと成立しない構造がある: `run-tests.sh` の base テスト（extras ループ前の CLI テスト）は shard ごとに毎回走るため、単純合計は「全件 + base pass 件数」になる。解釈は plan.md Q-1 で Human 判断に上げ、案 A（基本テストの pass を 1 回分差し引いて照合）に決定した（2026-12-03）。
- AC-5 は Human が test.yml を適用して main に入った後でしか測れない。本 PBI の exec 範囲では未完了で残る（handoff の既知課題に載せる）。

## Estimation Evidence

### Risks

- 選択 env が `ta-61` の nested `run-tests.sh` 呼び出し（standalone 時の TC-14 / TC-15）へ漏れ、nested suite が部分集合になる
- runner の unset 集合に新 env を足すと `ta-26` TC-33（standalone unset が runner の unset 集合を包含する静的検査）が全 extras で落ちる
- 該当ゼロの shard が「0 件 source・0 failed」で緑になる（素通り）

### Unknowns

- sandbox 複製した runner で選択テストを回す際の base テストの扱い（plan.md U-1）

### Assumptions

- `ta-61` 単独 shard でも、`ta-61` が自前で全 `ta-*.sh` を列挙して per-file standalone 実行するため、shard 1 で source しない extras の契約検査は失われない（plan.md 前提表 P-4 で実測）
