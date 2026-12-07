---
task_id: TASK-1684
artifact_type: handoff
schema_version: 1
status: draft
issued_at: 2026-12-07
issued_at_commit: f1535ef4
author: agent
v1_release: ""
---

# TASK-1684 Handoff

```yaml
task: TASK-1684
related_issue: https://github.com/s977043/plangate/issues/1684
issued_at: 2026-12-07
issued_at_commit: f1535ef4   # 以下の数値はこの SHA 時点の測定値
```

## 1. 要件適合確認結果

| 受入基準 | 判定 | 根拠 |
|---|---|---|
| AC-1 未指定で件数一致 | WARN | sandbox では TC-01 / TC-08(a) / TC-E15 PASS。実 runner の全件実行（TC-I1a/b）は未実施（ローカルは既存 ta-100 で中断、CI は分割前で timeout） |
| AC-2 指定した extras だけ source | PASS | ta-121 TC-02〜04 / TC-07 / TC-08 PASS（evidence/test-runs/ta-121-green.log） |
| AC-3 shard 合計 − base 1 回分 = 全件 | 未検証 | `[base]` 行は実装済み。件数照合は H-4（test.yml 適用）後の CI で行う |
| AC-4 matrix 差分 | PASS | evidence/test-yml-matrix.patch、`git apply --check` rc=0。適用手順 evidence/test-yml-matrix-apply.md |
| AC-5 適用後の実測 | 未実施 | Human 適用後（TC-H1） |

**総合**: 2/5 PASS、1 WARN、2 未検証・未実施。AC-1 / AC-3 / AC-5 はいずれも test.yml 分割後の CI でしか確かめられない。

## 2. 既知課題一覧

| 課題 | Severity | 状態 | V2 候補か |
|---|---|---|---|
| ローカル macOS で ta-100 が FAIL し全件実行が rc=2 で中断（変更前から） | minor | open | Yes（別 Issue） |
| ta-61 standalone（TC-R1）を手元で回していない | major | open | No（CI で確認） |
| #1685 の CI は単一 job のまま 10 分で cancelled | major | test.yml 適用まで解消しない | No |
| ta-121 単独の所要がローカルで約 35 秒（Replan Trigger 30 秒を超過） | minor | open | 要判断（CI の Linux 実測で再評価） |

## 3. V2 候補

- ta-100 のローカル（macOS の tmp パス）依存の解消

## 4. 妥協点

- 全件・shard の実測をローカルでなく CI に寄せた（ローカル全件が既存の ta-100 で完走しないため。Human 指示 2026-12-06 / 12-07）

## 5. 引き継ぎ

runner に選択 env を追加し、ta-121（68 件）・変異注入・ta-26 / ta-72 単独で確認した。残りは Human の test.yml 適用（H-4）と、その後の CI での AC-1 / AC-3 / AC-5 の照合。

## 6. テスト結果サマリ

| コマンド | rc | 結果 |
|---|---|---|
| `sh tests/extras/ta-121-extras-selection.sh`（変更前 runner） | 1 | 67 FAIL / 4 PASS（RED） |
| `sh tests/extras/ta-121-extras-selection.sh` | 0 | 68 PASS |
| `sh tests/extras/ta-26-plugin-sync.sh` | 0 | TC-33 PASS、FAIL 0 |
| `sh tests/extras/ta-72-extras-progress.sh` | 0 | 9 PASS |
| `git apply --check docs/working/TASK-1684/evidence/test-yml-matrix.patch` | 0 | — |
| 変異注入（evidence/test-runs/mutation.log） | — | 28 変異 × bash / dash = 56 件すべて KILLED（初回は 2 変異が生存 → ta-121 を是正して再実行） |
