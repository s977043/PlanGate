# ST-32b の CI 実測

**判定: 合格・確定（event の上限 1,024）。** 同じコード（`cd2266c1`）で 2 回とも合格し、うち 1 回は AMD EPYC 7763 だった。plan「Node bound」の「fixing the value」の条件（合格 2 回以上、うち 1 回以上が EPYC 7763）を満たす。

event の上限が 2,048 のときの 2 回（1 回目は合格、2 回目は不合格）は、下の「履歴」に残す。確定の数には入れていない。

## 1,024 での 2 回（2026-12-28）

| 項目 | 1 回目 | 2 回目 |
|---|---|---|
| 結果 | 合格（終了コード 0、`within the limit`） | 合格（終了コード 0、`within the limit`） |
| run | [52208219712](https://github.com/s977043/PlanGate/actions/runs/52208219712)、attempt 1 | 同じ run、attempt 2（ST-32b のジョブの再実行） |
| job | [161445636221](https://github.com/s977043/PlanGate/actions/runs/52208219712/job/161445636221) | [161448963856](https://github.com/s977043/PlanGate/actions/runs/52208219712/job/161448963856) |
| artifact（どちらも 2027-03-28 に消える） | [18015526546](https://github.com/s977043/PlanGate/actions/runs/52208219712/artifacts/18015526546) | [18016011599](https://github.com/s977043/PlanGate/actions/runs/52208219712/artifacts/18016011599) |
| head | `cd2266c18d6065d15523bcd8bd1dc02053356abf` | 同じ |
| `meta.commit`（PR の merge commit） | `9db99ab8e08003e1bd0a8df65d53f56f80717093` | 同じ |
| CPU | **AMD EPYC 7763**、4 CPU | AMD EPYC 9V45、4 CPU |
| ほかの環境 | `ubuntu-latest`、Python 3.14.4、ext4 | 同じ |
| 標本 | 124 群 × 40 = 4,960。欠け・標本不足・エラーは 0 | 同じ |
| 合否ありの超過（84 群） | 0 群 | 0 群 |
| 記録のみの超過（40 群、合否の対象外） | 6 群 | 3 群 |
| 計測の時間 | 442.5 秒 | 484.5 秒 |

### 確定した値

ST-32b が測った構成の、`run_store.py` の値:

- 1 つの Run: 1,024 event、65,536 要素、8 MiB
- 終了用の予約: 1 event、5,376 要素、27,072 bytes。`EXIT_STEP` は 1 event、4,096 bytes、64 要素
- 1 回の commit: 8,192 要素、2 MiB。入れ子 12 段
- checkpoint の tail: 64 envelope、64 event、256 KiB、4,096 要素

再試行の回数（`MAX_REDERIVE_PER_POSITION` など、#1395 が使う）はコードにまだなく、この計測の対象ではない。

### p95（秒）

太字は 200 ms を超えた値。右端は、同じ型の CPU（EPYC 7763）で測った、上限 2,048 のときの不合格の値。

| 区分 | 群 | 1 回目 | 2 回目 | 参考: 2,048 の 2 回目 |
|---|---|---:|---:|---:|
| 合否あり | both limits, refs and string の commit（1 回目の最大） | 0.1522 | 0.1128 | 0.1847 |
| 合否あり | largest terminal Decision の commit（2 回目の最大） | 0.1292 | 0.1264 | 0.1609 |
| 合否あり | events, nodes and bytes の同時 load | 0.1458 | 0.1009 | **0.2131** |
| 合否あり | events, nodes and bytes, dense tail の同時 load | 0.1441 | 0.0934 | **0.2062** |
| 合否あり | events, nodes and bytes の単独 load（どちらの回も単独 load の最大） | 0.0732 | 0.0513 | — |
| 記録のみ | escape-packed non-ASCII keys, dense tail の同時 load | **0.3320** | **0.2166** | **0.3765** |
| 記録のみ | escape-packed non-ASCII keys の同時 load | **0.3242** | **0.2001** | **0.3581** |
| 記録のみ | both, keys, heavy history の commit | **0.2451** | **0.2326** | **0.2726** |
| 記録のみ | nested chains の同時 load | **0.2411** | 0.1834 | **0.2751** |
| 記録のみ | deep keys, escape-heavy text の同時 load | **0.2189** | 0.1695 | **0.2563** |
| 記録のみ | both, keys の commit | **0.2034** | 0.1811 | **0.2194** |

EPYC 7763 どうし（1,024 の 1 回目 / 2,048 の 2 回目）の全 124 群の p95 の比は、中央値 0.82（最小 0.52、最大 1.20）。

## 確定の後の 1 回（2026-12-28、1,024）

main の取り込み（`f23c9b21`）の push で始まった計測。**合格**。確定の後なので、確定の数には入れない（R-251）。main から入った変更に、計測に使うコードは含まれない。

| 項目 | 値 |
|---|---|
| 結果 | 合格（終了コード 0、`within the limit`） |
| run / job | [52212449908](https://github.com/s977043/PlanGate/actions/runs/52212449908)、attempt 1 / [161459274703](https://github.com/s977043/PlanGate/actions/runs/52212449908/job/161459274703) |
| artifact（2027-03-28 に消える） | [18015784373](https://github.com/s977043/PlanGate/actions/runs/52212449908/artifacts/18015784373) |
| head | `f23c9b2148c0190f62a9a9f072ab611f49151743` |
| `meta.commit`（PR の merge commit） | `48d0ba2492c07368fac49ef2c4cbf9bdd5563ed1` |
| CPU | **AMD EPYC 7763**、4 CPU（ほかの環境は上の 2 回と同じ） |
| 標本 | 124 群 × 40 = 4,960。欠け・標本不足・エラーは 0 |
| 合否ありの超過（84 群） | 0 群。最大は both limits, refs and string の commit で 0.1597 秒 |
| 同時 load の最大（合否あり） | events, nodes and bytes で 0.1436 秒 |
| 記録のみの超過（40 群、合否の対象外） | 7 群。最大は escape-packed non-ASCII keys, dense tail の同時 load で 0.3453 秒、commit では both, keys, heavy history の 0.2538 秒 |
| 計測の時間 | 478.0 秒 |

同じ型の CPU で測った上の 1 回目との p95 の比は、全 124 群の中央値で 1.04（最小 0.80、最大 1.56）。

これより後の push で始まった計測の結果は、この文書には足さず、PR と進行役の記録に残す。足すたびに push が要り、また計測が始まるため。

## 履歴: 2,048 での 2 回（2026-12-27）

2 回目の不合格（R-238）で、1 回目の結果だけで書いた「65,536 は確定」を取り消し（R-239）、計画を改訂した。計測に使うコードと workflow は 2 回とも同じ。

| 項目 | 1 回目 | 2 回目 |
|---|---|---|
| 結果 | 合格（終了コード 0） | **不合格**（終了コード 1、`above the limit`） |
| run | [52088055368](https://github.com/s977043/PlanGate/actions/runs/52088055368)、attempt 1 | [52111162811](https://github.com/s977043/PlanGate/actions/runs/52111162811)、attempt 1 |
| job | [161060047704](https://github.com/s977043/PlanGate/actions/runs/52088055368/job/161060047704) | [161134268489](https://github.com/s977043/PlanGate/actions/runs/52111162811/job/161134268489) |
| artifact（どちらも 2027-03-27 に消える） | [17967313479](https://github.com/s977043/PlanGate/actions/runs/52088055368/artifacts/17967313479) | [17976409265](https://github.com/s977043/PlanGate/actions/runs/52111162811/artifacts/17976409265) |
| head | `10393f48c5a48b184d7c91c0cfc1bc7a6a555dd1` | `a89434c93b2b1fb986263e9042032b4db72843d0` |
| `meta.commit`（PR の merge commit） | `f3d27804…` | `1a7129cf…` |
| CPU | Intel Xeon 6973P-C、4 CPU | **AMD EPYC 7763**、4 CPU |
| 標本 | 124 群 × 40 = 4,960。欠け・標本不足・エラーは 0 | 同じ |
| 合否ありの超過 | 0 群（最大 0.1261 秒） | **2 群**（0.2131 秒 / 0.2062 秒） |
| 記録のみの超過 | 3 群（最大 0.2523 秒） | 12 群（最大 0.3765 秒） |
| 計測の時間 | 509.4 秒 | 548.5 秒 |

全 124 群の p95 の比（2 回目 / 1 回目）は中央値 1.42（最小 0.68、最大 2.20）。

## ファイルと読み方

どれも CI の出力そのまま。

| ファイル | event の上限 | SHA-256 |
|---|---:|---|
| `run-52208219712-attempt-1.jsonl` | 1,024 | `60e65eaa9630349812d681d25fdd680e5363c05e8493424d9d6909927c709dda` |
| `run-52208219712-attempt-2.jsonl` | 1,024 | `38a3452cf478adb54f3cbfb01cb7fcf8fe1c41385092507d2a4dce7383775889` |
| `run-52212449908-attempt-1.jsonl` | 1,024 | `5797d81612c45dc8574ce94e2d4f566a64da1bdbe46e232cce59bd6b795a4599` |
| `run-52088055368-attempt-1.jsonl` | 2,048 | `86dee71807f2b85ee6b9cbaa95c29a88c095031bfa3c3e676752b214187a06fa` |
| `run-52111162811-attempt-1.jsonl` | 2,048 | `8ac52f387e5c22c62cd74a5fbf29e0c0577eab1c07d59fe3f6dcf7e0f4eb8f42` |

- 1 行目 `meta`: 実行環境と store の定数
- 2〜125 行目 `group`: 1 行が 1 群。`group` は `judged`（合否あり）か `recorded`（記録のみ）、`shape` は履歴か commit の形、`path` は測った操作、`seconds` は 40 標本の生の値、`p95` は昇順の 38 番目
- 最終行 `verdict`: `judged_above_limit` が空なら、その run は合格。記録のみの超過は `recorded_above_limit` に出る

## 言えること・言えないこと

- 合否ありの形は、測った 2 種類の CPU（EPYC 7763、EPYC 9V45）で p95 200 ms に収まった。ほかの CPU は、上限 1,024 では測っていない
- 確定のための計測は終わり。以後の push で始まる計測でも、合否ありの超過が 1 件でもあれば Human に戻す
- 記録のみの形については何も保証しない。表の値は見つけた形の値で、上限ではない
- 同時 load は、1 プロセスの 2 スレッドまで
- job の成功だけを証拠にしない。対象の変更がない push では計測せずに成功するので、`verdict` 行を確かめる（R-227）
