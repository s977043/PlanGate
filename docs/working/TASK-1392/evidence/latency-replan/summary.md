# 遅延の改訂（R-238〜R-249）の手元の計測と再現（2026-12-28）

**合否の証拠ではない。** 200 ms の合否は CI の ST-32b だけで決める。

共通の環境: Apple M4（10 CPU）、macOS 26.7.4、Python 3.14.7。コードは `a89434c9` の写しで、repo の外で動かした。計測のスクリプトは repo に入れていない。

## 1. load と commit の CPU 時間

- 時刻: 2026-12-28 06:37〜06:38 JST。**負荷の高い状態**（load average は開始時 19.30、終了時 20.78）
- 方法: 3 通りを交互に 25 周。1 回の `load_run` か `commit` を `time.process_time()` で測った（ディスクの flush は除いた）
  - 旧: 今のコード、書き込み前 2,046 event の fixture
  - コードだけ: `_no_duplicates`・`_walk_keys`・lock 待ちの変更を入れたコード、同じ fixture
  - 全部: 同じ変更後のコード、1,022 event で作り直した fixture
- 計測中の `MAX_EVENTS_PER_RUN` は 3 通りとも 2,048 に固定した（違いは fixture の event 数だけ）
- **1 回ごとの値は保存していない。** 残っているのは下の要約だけ

単位は ms（最小 / 中央値）。括弧は「旧」との差（最小 / 中央値）。

| 形 | 旧 | コードだけ | 全部 |
|---|---:|---:|---:|
| events, nodes and bytes の load（CI で不合格） | 50.7 / 76.9 | 49.9 / 69.4（−1.6% / −9.7%） | 36.6 / 53.1（−27.9% / −31.1%） |
| 同 dense tail の load（CI で不合格） | 52.2 / 73.5 | 51.1 / 68.6（−2.0% / −6.6%） | 39.2 / 56.1（−24.9% / −23.7%） |
| sha256 refs の load | 20.8 / 31.2 | 21.3 / 28.6（+2.2% / −8.2%） | 17.4 / 27.5（−16.7% / −11.8%） |
| small objects の load | 27.4 / 34.8 | 19.8 / 29.7（−27.6% / −14.6%） | 17.8 / 29.2（−34.9% / −16.3%） |
| long string の load | 37.0 / 54.6 | 38.6 / 53.5（+4.5% / −2.1%） | 28.0 / 39.3（−24.3% / −28.0%） |
| both limits, refs and string の commit | 100.3 / 124.8 | 95.0 / 119.5（−5.2% / −4.3%） | 73.3 / 104.1（−26.9% / −16.6%） |

最小値と中央値の差が大きく、ばらつきが大きい。言えるのは「コードの変更だけでは足りず、event の上限の効果のほうが大きい」まで。

## 2. lock を待つ側の CPU

- 時刻: 2026-12-28 06:39 JST ごろ
- 方法: 別の descriptor が lock を持ったままの状態で、`flock`（待たない）と `sleep` の繰り返しを 3 秒ずつ、各 1 回。`run_store.py` の `_lock` そのものではなく、同じ形のループ

| 間隔 | 試行（回/秒） | CPU の割合 |
|---|---:|---:|
| 10 ms | 84 | 0.24% |
| 1 ms | 703 | 1.09% |

## 3. `_walk_keys`: 最初に拒否される入れ子の段数（R-243）

入れ子の list を持つ event で、受理から拒否に変わる段数を二分探索した。既定の再帰の上限 1,000。反復版の停止は 1,000 段（event 自身の入れ子を含む）。

| 呼び方 | 余分な frame | 再帰（今） | 反復 |
|---|---:|---:|---:|
| `resume_stream(adopt_prefix=True)` | 0 / 500 / 800 | 989 / 489 / 189 | 997 / 997 / 997 |
| `resume_stream(adopt_prefix=False)` | 0 / 500 / 800 | 493 / 243 / 93 | 493 / 243 / 93 |
| `finalize_event` | 0 / 500 / 800 | 493 / 243 / 93 | 493 / 243 / 93 |

段数は、測る側のスクリプトの stack と段の数え方で数段ずれる。

## 4. `.halt.tmp` だけで停止している Run（R-242）

snapshot のない Run で、`halt_run` が失敗した後に `load_run` を呼んだ（`RunNotFound` は「停止していない」の意味）。「今」は `a89434c9` と同じ `run_store.py`、「修正した写し」は改訂の変更に、R-242 の修正を足したもの。書き込みの失敗と rename の失敗は試していない。

| 呼び出し前 | 失敗のさせ方 | `halt_run` | その後の `load_run`（今） | 同（修正した写し） |
|---|---|---|---|---|
| 空の `.halt.tmp` | ファイルの flush に注入 | `RuntimeUnwritable` | **`RunNotFound`（停止が解けた）** | `RunHalted` |
| 宙に浮いた symlink | 注入なし | `RuntimeUnwritable` | **`RunNotFound`（停止が解けた）** | `RunHalted` |
| 空の `.halt.tmp` | ディレクトリの flush に注入 | `RuntimeUnwritable` | `RunHalted` | `RunHalted` |
| なし | ファイルの flush に注入 | `RuntimeUnwritable` | `RunNotFound` | `RunNotFound` |

修正した写しで注入をやめて再実行すると、空のファイルでは成功し、symlink では `RuntimeUnwritable` のまま停止が続いた。
