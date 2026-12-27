# ST-32b の CI 実測（2026-12-27）

**合否ありの 84 群は、すべて p95 ≤ 200 ms。** 記録のみの 40 群もすべて測れていて、3 群が 200 ms を超えた（合否の対象外）。

| 項目 | 値 |
|---|---|
| run | [52088055368](https://github.com/s977043/PlanGate/actions/runs/52088055368)、attempt 1（この head での実行は 1 回だけ） |
| job | [161060047704](https://github.com/s977043/PlanGate/actions/runs/52088055368/job/161060047704) `RunState store latency (ST-32b)` |
| artifact | [17967313479](https://github.com/s977043/PlanGate/actions/runs/52088055368/artifacts/17967313479)（2027-03-27 に消える） |
| head | `10393f48c5a48b184d7c91c0cfc1bc7a6a555dd1`。`meta.commit` の `f3d27804…` は PR の merge commit |
| runner | `ubuntu-latest`、4 CPU、Intel Xeon 6973P-C、Python 3.14.4、一時ディレクトリは ext4 |
| 標本 | 124 群 × 40 = 4,960。欠け・標本不足・エラーは 0 |
| 終了コード | 0（`within the limit`） |
| 所要時間 | 計測 509.4 秒（組み立て 12.5 秒、復元 126.1 秒を含む）。job 全体は 8 分 36 秒（制限 40 分） |

## 最大値

| 区分 | 群 | p95（秒） | 標本の最大（秒） |
|---|---|---:|---:|
| 合否あり | largest terminal Decision の commit | 0.1261 | 0.1294 |
| 合否あり | both limits, refs and string の commit | 0.1240 | 0.1308 |
| 合否あり | events, nodes and bytes, dense tail の同時 load | 0.1234 | 0.1465 |
| 記録のみ | escape-packed non-ASCII keys, dense tail の同時 load | **0.2523** | 0.2676 |
| 記録のみ | escape-packed non-ASCII keys の同時 load | **0.2248** | 0.2271 |
| 記録のみ | both, keys, heavy history の commit | **0.2086** | 0.2158 |

合否ありの標本 1 件の最大は 0.1532 秒（sha256 refs の commit。この群の p95 は 0.0671 秒）。

## ファイルと読み方

`run-52088055368-attempt-1.jsonl`（SHA-256 `86dee71807f2b85ee6b9cbaa95c29a88c095031bfa3c3e676752b214187a06fa`）は、CI の出力そのまま。artifact の `st32b.jsonl` と SHA-256 が一致する。

- 1 行目 `meta`: 実行環境と store の定数
- 2〜125 行目 `group`: 1 行が 1 群。`group` は `judged`（合否あり）か `recorded`（記録のみ）、`shape` は履歴か commit の形、`path` は測った操作、`seconds` は 40 標本の生の値、`p95` は昇順の 38 番目
- 最終行 `verdict`: `judged_above_limit` が空なら合格。記録のみの超過は `recorded_above_limit` に出る

## 言えること・言えないこと

- plan の規則（合否ありがすべて 200 ms 以内で、記録のみがすべて測れていること）を満たすので、`MAX_SNAPSHOT_NODES` = 65,536 は**確定**
- 記録のみの形については何も保証しない。表の値は見つけた形の値で、上限ではない
- 同時 load は、1 プロセスの 2 スレッドまで
- job の成功だけを証拠にしない。対象の変更がない push では計測せずに成功するので、`verdict` 行を確かめる（R-227）
