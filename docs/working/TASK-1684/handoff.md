---
task_id: TASK-1684
artifact_type: handoff
schema_version: 1
status: final
issued_at: 2026-12-11
issued_at_commit: b76c6430
author: agent
v1_release: ""
---

# TASK-1684 Handoff

```yaml
task: TASK-1684
related_issue: https://github.com/s977043/plangate/issues/1684
issued_at: 2026-12-11
issued_at_commit: b76c6430   # CI の数値は run ごとに SHA を併記。ローカルの数値（§6 の前半）は f1535ef4 時点の測定値
```

## 1. 要件適合確認結果

| 受入基準 | 判定 | 根拠 |
|---|---|---|
| AC-1 未指定で件数一致 | PASS | main の CI で比較: 変更前 run 47722078047（b2f63fa0）1768 passed / 0 failed → 変更後・env 未指定 run 47798669692（5977359b）1838 passed / 0 failed。差の 70 件は ta-121 自身 68 件 + ta-61 の ta-121 分 2 件で、ほかの TA の件数は一致（TC-I1b）。TC-I1a の手順（ta-121 を置かない複製での実行）は行っていない |
| AC-2 指定した extras だけ source | PASS | ta-121 TC-02〜04 / TC-07 / TC-08 PASS（evidence/test-runs/ta-121-green.log） |
| AC-3 shard 合計 − base 1 回分 = 全件 | PASS | 分割後の main run 48090694628（b76c6430 / #1694）: main 1654 + ta-61 198 − base 14 = 1838 = 分割前の全件（run 47798669692）。両 shard とも `[base] pass=14 fail=0`、0 failed |
| AC-4 matrix 差分 | PASS | evidence/test-yml-matrix.patch、`git apply --check` rc=0。適用手順 evidence/test-yml-matrix-apply.md |
| AC-5 適用後の実測 | PASS | run 48090694628: 遅い方は main shard の 6 分 25 秒（ta-61 shard は 3 分 41 秒）。分割前の単一 job は 7 分 47 秒（run 47798669692）。両 job のログに `[extras] selection:` 行あり（117 of 118 / 1 of 118）（TC-H1） |

**総合**: PASS（5/5）。AC-1 / AC-3 / AC-5 は 2026-12-11 に b76c6430 時点の main の CI ログで照合した。

## 2. 既知課題一覧

| 課題 | Severity | 状態 | V2 候補か |
|---|---|---|---|
| ローカル macOS で ta-100 が FAIL し全件実行が rc=2 で中断（変更前から） | minor | open | Yes（別 Issue） |
| ta-61 standalone（TC-R1）を手元で回していない | major | open（CI の ta-61 shard は 0 failed だが、harness 経由の実行で standalone ではない） | No |
| #1685 の CI は単一 job のまま 10 分で cancelled | major | 解消（#1694 で test.yml を分割） | No |
| ta-121 単独の所要がローカルで約 35 秒（Replan Trigger 30 秒を超過） | minor | CI（Linux、run 47798669692）では 5 秒 | No |

## 3. V2 候補

- ta-100 のローカル（macOS の tmp パス）依存の解消

## 4. 妥協点

- 全件・shard の実測をローカルでなく CI に寄せた（ローカル全件が既存の ta-100 で完走しないため。Human 指示 2026-12-06 / 12-07）

## 5. 引き継ぎ

runner に選択 env を追加し、ta-121（68 件）・変異注入・ta-26 / ta-72 単独で確認した。test.yml の分割（H-4）は #1694 で main に入り、AC-1 / AC-3 / AC-5 を CI ログで照合した。未実施で残るのは ta-61 standalone（TC-R1）。

## 6. テスト結果サマリ

| コマンド | rc | 結果 |
|---|---|---|
| `sh tests/extras/ta-121-extras-selection.sh`（変更前 runner） | 1 | 67 FAIL / 4 PASS（RED） |
| `sh tests/extras/ta-121-extras-selection.sh` | 0 | 68 PASS |
| `sh tests/extras/ta-26-plugin-sync.sh` | 0 | TC-33 PASS、FAIL 0 |
| `sh tests/extras/ta-72-extras-progress.sh` | 0 | 9 PASS |
| `git apply --check docs/working/TASK-1684/evidence/test-yml-matrix.patch` | 0 | — |
| 変異注入（evidence/test-runs/mutation.log） | — | 28 変異 × bash / dash = 56 件すべて KILLED（初回は 2 変異が生存 → ta-121 を是正して再実行） |
| CI 変更前・全件（run 47722078047 / b2f63fa0） | — | 1768 passed, 0 failed |
| CI 変更後・env 未指定の全件（run 47798669692 / 5977359b） | — | 1838 passed, 0 failed |
| CI 分割後（run 48090694628 / b76c6430） | — | main 1654 passed, 0 failed / ta-61 198 passed, 0 failed |
