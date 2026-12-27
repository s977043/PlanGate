# ST-32b の CI 実測（1 回目 2026-12-27 夕方、2 回目 2026-12-27 夜）

**判定: 不合格。** 2 回目の実行で、合否ありの 84 群のうち 2 群が 200 ms を超えた。plan の Replan の条件に当たる（R-238）。

**1 回目の結果だけで書いた「65,536 は確定」は取り消す**（R-239）。1 回目は速い CPU に当たっていた。計測に使うコードと workflow は 2 回とも同じ（`scripts` / `.github` / `tests` に差分なし）。

どちらも event の上限が 2,048 のときの値。上限を 1,024 に下げる改訂の後の値ではない。

| 項目 | 1 回目 | 2 回目 |
|---|---|---|
| 結果 | 合格（終了コード 0、`within the limit`） | **不合格**（終了コード 1、`above the limit`） |
| run | [52088055368](https://github.com/s977043/PlanGate/actions/runs/52088055368)、attempt 1 | [52111162811](https://github.com/s977043/PlanGate/actions/runs/52111162811)、attempt 1 |
| job | [161060047704](https://github.com/s977043/PlanGate/actions/runs/52088055368/job/161060047704) | [161134268489](https://github.com/s977043/PlanGate/actions/runs/52111162811/job/161134268489) |
| artifact（どちらも 2027-03-27 に消える） | [17967313479](https://github.com/s977043/PlanGate/actions/runs/52088055368/artifacts/17967313479) | [17976409265](https://github.com/s977043/PlanGate/actions/runs/52111162811/artifacts/17976409265) |
| head | `10393f48c5a48b184d7c91c0cfc1bc7a6a555dd1` | `a89434c93b2b1fb986263e9042032b4db72843d0` |
| `meta.commit`（PR の merge commit） | `f3d27804…` | `1a7129cf…` |
| CPU | Intel Xeon 6973P-C、4 CPU | **AMD EPYC 7763**、4 CPU |
| ほかの環境 | `ubuntu-latest`、Python 3.14.4、ext4 | 同じ |
| 標本 | 124 群 × 40 = 4,960。欠け・標本不足・エラーは 0 | 同じ |
| 合否ありの超過 | 0 群 | **2 群** |
| 記録のみの超過（合否の対象外） | 3 群 | 12 群 |
| 計測の時間 | 509.4 秒 | 548.5 秒 |

全 124 群の p95 の比（2 回目 / 1 回目）は中央値 1.42（最小 0.68、最大 2.20）。

## p95（秒）

太字は 200 ms を超えた値。

| 区分 | 群 | 1 回目 | 2 回目 | 2 回目の標本の最大 |
|---|---|---:|---:|---:|
| 合否あり | events, nodes and bytes の同時 load | 0.1222 | **0.2131** | 0.2227 |
| 合否あり | events, nodes and bytes, dense tail の同時 load | 0.1234 | **0.2062** | 0.2120 |
| 合否あり | both limits, refs and string の commit | 0.1240 | 0.1847 | 0.1914 |
| 合否あり | largest terminal Decision の commit | 0.1261 | 0.1609 | 0.1683 |
| 合否あり | events, nodes and bytes, dense tail の単独 load（2 回目の単独 load の最大） | 0.0572 | 0.1087 | — |
| 記録のみ | escape-packed non-ASCII keys, dense tail の同時 load | **0.2523** | **0.3765** | 0.3789 |
| 記録のみ | escape-packed non-ASCII keys の同時 load | **0.2248** | **0.3581** | 0.3609 |
| 記録のみ | both, keys, heavy history の commit | **0.2086** | **0.2726** | 0.2739 |

2 回目に超えた記録のみの残り 9 群: 同時 load が nested chains 0.2751 / deep keys, escape-heavy text 0.2563 / long non-ASCII keys, dense tail 0.2219 / deep keys 0.2169 / long non-ASCII keys 0.2020、commit が both, text 0.2343 / both, keys 0.2194 / escape-packed non-ASCII keys, dense tail 0.2027、同じ形の conflict の記録が 0.2029。

## ファイルと読み方

どちらも CI の出力そのまま。

| ファイル | SHA-256 |
|---|---|
| `run-52088055368-attempt-1.jsonl` | `86dee71807f2b85ee6b9cbaa95c29a88c095031bfa3c3e676752b214187a06fa` |
| `run-52111162811-attempt-1.jsonl` | `8ac52f387e5c22c62cd74a5fbf29e0c0577eab1c07d59fe3f6dcf7e0f4eb8f42` |

- 1 行目 `meta`: 実行環境と store の定数
- 2〜125 行目 `group`: 1 行が 1 群。`group` は `judged`（合否あり）か `recorded`（記録のみ）、`shape` は履歴か commit の形、`path` は測った操作、`seconds` は 40 標本の生の値、`p95` は昇順の 38 番目
- 最終行 `verdict`: `judged_above_limit` が空なら、その run は合格。記録のみの超過は `recorded_above_limit` に出る

## 言えること・言えないこと

- 今の上限（event 2,048、要素数 65,536、8 MiB）では、CI の CPU によって 200 ms を超える。**どの暫定値も確定していない**
- 1 回の合格では確定しない。確定の条件は plan「Node bound」の「fixing the value」（C-3 待ちの案）
- 改訂後の設計で 200 ms に収まるかは未計測。plan の約 0.163〜0.175 秒（同時 load）は、2 回目の値への当てはめによる見積もり
- 記録のみの形については何も保証しない。表の値は見つけた形の値で、上限ではない
- 同時 load は、1 プロセスの 2 スレッドまで
- job の成功だけを証拠にしない。対象の変更がない push では計測せずに成功するので、`verdict` 行を確かめる（R-227）
