# 要素数の上限と関連指摘の根拠（要約）

- 実施: 2026-12-23。**すべてローカル計測・計算で、CI の実測ではない**（macOS arm64、Python 3.14.7）
- 対象: main `93bfe2cf` と head `eef7ea78` の試験的 merge のコードの写しと、その上に組んだ schema "4" の試作。repo のコードは変えていない
- 計測中のマシンは他の処理で混んでいた（load average 12〜20）。時間は傾向だけを見る。合否は CI の ST-32b で決める
- 数え方: `transactions` の値に含まれる object / array / scalar を各 1。key・header・checkpoint は数えない

## 1. 上限に収まるか（計算。非 terminal の上限 60,160 = 65,536 − 5,376）

| 履歴 | 要素数 | 結果 |
|---|---:|---|
| 最大の Decision（inputs 256 件、envelope 込み、PF-5 fixture） | terminal 306 / 非 terminal 297（27,042 / 26,827 bytes） | 収まる |
| #1391 が 27,042 bytes 以内で受理する terminal Decision の最大（1〜2 文字の fingerprint 約 5,000 件） | 5,349 | 予約 5,376 に収まる |
| 2,046 events、`worker_completed` / `state_transitioned` / `artifact_changed`（最小） | 32,737 | 収まる |
| 2,046 events、`policy_verdict_recorded` / `blockers_observed` / `state_conflict` | 36,829 | 収まる |
| 2,046 events、`verification_recorded`（ref 0 / 1 件） | 42,967 / 45,013 | 収まる |
| 2,046 events、`repair_attempted`（path 1 件） | 45,013 | 収まる |
| 2,046 events、`progress_assessed` / `pr_convergence_recorded` | 47,059 | 収まる |
| 2,046 events、`failure_recorded` | 49,105 | 収まる |
| 2,046 events、`decision_made`（inputs 2 件） | 55,243 | 収まる |
| 修復ループ（1 周 10 events・206 要素）を 2,046 events まで | 約 42,000 | 収まる |
| verification と inputs 256 件の Decision の繰り返し（1 周 302） | — | **最大 199 周で止まる** |
| 同上、inputs を 256 件まで増やしながら最初から並べる | 275,248（2,046 events） | **620 events・Decision 307 件で止まる** |

「2,046 events」の行は、1 envelope に 1 event を入れ、同じ種類だけを並べた場合の単純計算。
最後の 2 行は、2,048 events と 8 MiB の上限では受理される正当な履歴（R-164。Human の確認事項）。sha256 の inputs 256 件の Decision は 1 件 19,634 bytes で、8 MiB に 427 件入る。

## 2. 形ごとの CPU 時間（各 20 回、最小 / 中央値、ms）

要素数かバイト数の上限近くまで詰めた履歴。flush の待ちは含まない。

| 形 | 要素数 | bytes | load | commit |
|---|---:|---:|---:|---:|
| 長い文字列（ST-32 の形） | 32,748 | 8,358,590 | 47 / 55 | 55 / 64 |
| sha256 の参照 | 60,136 | 2,687,293 | 61 / 79 | 72 / 91 |
| 短い参照 | 60,136 | 1,577,585 | 39 / 47 | 62 / 78 |
| 小さい object | 60,135 | 1,691,411 | 62 / 74 | 68 / 82 |
| inputs 256 件の Decision | 59,678 | 1,429,457 | 50 / 64 | 54 / 72 |
| 混合 | 60,136 | 2,367,140 | 57 / 74 | 67 / 76 |
| tail に集中 | 60,147 | 1,298,670 | 68 / 80 | 68 / 82 |
| 要素数とバイト数の両方 | 60,136 | 8,358,545 | 71 / 80 | 84 / 105 |

同時 load は 2 回分が直列になる。最小値 × 2 × CI 係数 1.7 は、両方を詰めた形で約 241 ms、sha256 の参照・小さい object・tail 集中で約 208〜231 ms。**暫定値 65,536 は CI で 200 ms に届かない見込みが高い**（R-165）。混雑で CPU 時間も伸びているため、確定した値ではない。

要素数を数える費用は、65,388 要素で中央値 5.8 ms。上の load に含む。

## 3. 共有ロックの効果（全員の load が終わるまでの時間、20 周を交互に計測、最小 / 中央値、ms）

| 条件 | 最も軽い形 | 参照の多い形 |
|---|---:|---:|
| 1 者 | 45 / 61 | 75 / 94 |
| 2 スレッド 排他 → 共有 | 89 / 133 → 73 / 118 | 156 / 182 → 134 / 169 |
| 2 プロセス 排他 → 共有 | 129 / 185 → 68 / 99 | 196 / 237 → 109 / 130 |
| 4 スレッド 排他 → 共有 | 196 / 266 → 171 / 262 | 323 / 383 → 259 / 376 |

2 スレッドでは共有にしてもほぼ直列のまま。2 プロセスでは大きく縮む（R-169）。

## 4. そのほかの再現

| 指摘 | 結果 |
|---|---|
| R-166 | `NaN` / `Infinity` / 整数キー `{2, 10}` は commit が成功し、直後の load が `SnapshotInvalid` |
| R-167 | set・型の混ざったキーは `TypeError`、孤立サロゲートは `UnicodeEncodeError` が commit から漏れる |
| R-168 | lock file が無い状態の同時 `create_run`（2 プロセス、200 回）で、負けた側の `RuntimeUnwritable` は 81 回。2026-12-22 の実行では 180 回。lock file が先にあれば 0 回。Linux は未計測 |
| R-170 | main の履歴検査で、PR 全体の revert は `missing golden vector`、/1 への戻しは `validator version rollback`、/2 のままの期待値変更と /3 での vector 削除も失敗。/3 で期待値だけを変える場合と、store だけの revert は通る |
| R-171 | `verified_prefix` に envelope 数を渡しても Snapshot は同じ（正しい値 2,046、誤った値 68）。結果の比較では検出できない |
| R-173 | commit は入れ子 492 段まで通り、その snapshot は 20 frame 深い呼び出し元から読めない（`RecursionError`）。32 段なら 918 frame 深くても読める |
