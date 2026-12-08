# TASK-1392 Replan 提案（Q-3 = (c)、2026-12-09）

> 状態: **提案（C-3 再承認前）**。plan.md / todo.md / test-cases.md は編集していない。
> 採否と plan への反映は Human の C-3 判断後に行う。

## 1. Replan trigger

plan「Size and cost bound」: CI runner で上限サイズの commit / 同時 load の p95 が 200 ms を超えたら Replan trigger（境界を緩める理由ではない）。

| CI run | head | 実行 | commit p95 | load p95 | 同時 load p95 |
|--------|------|------|-----------|----------|--------------|
| 47752079107 | `abceb924` | extras 逐次 | 0.172 s | 0.100 s | 0.200 s |
| 48036884534 | `78087b7f` | extras 逐次 | **0.263 s** | 0.139 s | **0.300 s** |
| 48104271679 | `89caa6ea` | extras 逐次（main job） | **0.292 s** | 0.140 s | **0.296 s** |

上限サイズ = 8,309,226 bytes、2,027 transactions、各 20 サンプル。

## 2. 原因の切り分け（ローカル計測、macOS、2026-12-09）

計測: `profile_st32.py`（scratchpad。ST-32 と同じ fixture を組み、`run_store` の各区間を計時でラップ）。cProfile なし、20 サンプル。区間は入れ子を含む（`decode_snapshot` は `derive` / `validate_stream` を内包）。

### commit（中央値 154 ms / p95 239 ms）

| 区間 | 1 回あたり | 内容 |
|------|-----------|------|
| `decode_snapshot`（load 部分の合計） | 96.4 ms | 以下 3 行を含む |
| └ `json.loads` | 12.5 ms | 8 MB の parse |
| └ canonical 再 encode の照合 | 約 20 ms | `raw == canonical` の検査 |
| └ `validate_stream`（全 2,027 events） | 45.1 ms | #1391 の event 検証を全件 |
| `validate_append` | 42.2 ms | 中身は `validate_stream([*stream, candidate])`＝**全件をもう一度検証** |
| `replace`（書き込み全体） | 24.0 ms | うち fsync 系 5 回で 21.4 ms |
| `fold` ×2 | 2.4 ms | |
| lock 取得 + dirfd | 0.2 ms | |

### load（中央値 79 ms / p95 116 ms）

`decode_snapshot` 87.4 ms（`validate_stream` 45.2 ms、canonical 照合 約 20 ms、`json.loads` 12.3 ms）。lock 0.2 ms。

### 結論

- **時間の約 85% は CPU（全件の再検証と canonical 再 encode）**。O(全 event 数) の処理が commit で 2 回（load 時 + `validate_append`）走る
- fsync は commit の約 15%（21 ms）。**ロック待ちは単独実行ではほぼゼロ**
- 同時 load が load 単独の約 2 倍になるのは、全 read が排他ロックで直列化されるため（plan R-068 の想定どおり）
- CI runner はローカル中央値の約 1.7 倍（commit: CI 中央値 約 0.26 s / ローカル 0.154 s）。以下の見込み値はこの係数で換算した推定であり、試作での実測ではない

## 3. 候補

見込み値 = ローカル区間計測から変更で消える区間を差し引き、×1.7 で CI 換算した推定。

### A. shared read lock

| 項目 | 内容 |
|------|------|
| 変更 | `run_store.py`（`load_run` は `LOCK_SH`、writer は `LOCK_EX`）、`test_run_store.py`（ST-32a / 並行テスト）|
| 見込み | 同時 load ≒ load 単独 → CI 約 0.14 s（✓）。**commit は不変 約 0.26 s（✗）** |
| リスク | halt / pending marker の lock 後検査を reader が共有ロックで読む整合（R-071 / R-077）を再検証。writer 飢餓 |
| HO 接触 | なし |
| 閾値 0.2 s のまま | **満たせない**（ST-32a のみ解消。ST-32 は未達のまま）|

### B. compaction（検証済み prefix の checkpoint）

snapshot に「検証済み prefix の checkpoint」（その時点の fold 結果と、prefix 最終 event の digest / event_seq）を持たせ、load は checkpoint 以降の tail だけを #1391 検証にかける。commit は tail が K 件を超えたら checkpoint を進める。

| 項目 | 内容 |
|------|------|
| 変更 | `run_store.py`（snapshot 形式 schema "4"、checkpoint の作成・照合、fold の再開）、`test_run_store.py`（ST-28 系・38 / 51 の再検査範囲、checkpoint 改ざん）、**#1391 `run_event.py` に増分検証 API**（`validate_append(prefix_tail_state, candidate)` 相当）。canon §4 の snapshot 記述 |
| 見込み | load: `validate_stream` 45 ms と照合の大半が tail 分のみ → ローカル 約 35 ms → CI 約 0.06 s。commit: load 35 + 増分 append 数 ms + 書き込み 24 → ローカル 約 65 ms → CI 約 0.11 s。同時 load（直列でも）CI 約 0.12 s（✓）|
| リスク | **strict load の保証が弱まる**: prefix の event 意味検証（ST-38 / 51 の decision 再検査など）を load ごとにはやらなくなり、checkpoint の真正性を `snapshot_ref`（全体 hash）と digest chain に委ねる。#1391 側 API の追加（別 PBI の合意が要る）。snapshot 形式の移行 |
| HO 接触 | なし（`schemas/` は使わない。snapshot は `run_store.py` 内の自前形式）|
| 閾値 0.2 s のまま | **満たせる見込み**（commit 約 0.11 s、余裕 約 45%）|

### C. WAL slice

commit は snapshot を書き換えず、envelope を追記ログへ append + fsync。定期的に snapshot へ畳み込む。

| 項目 | 内容 |
|------|------|
| 変更 | `run_store.py`（ログ形式・crash 時の再生・pending marker / halt marker との整合の作り直し）、`test_run_store.py`（fault matrix ST-18〜19 の全面改訂）|
| 見込み | 書き込みは 24 ms → 数 ms に減るが、**呼び出しごとに状態を持たない設計のため commit / load は依然として全件検証**（load 約 87 ms、commit 約 130 ms ローカル）→ CI commit 約 0.22 s（✗）、load 約 0.15 s |
| リスク | 最大。C-2 R1〜R12 で収束させた crash 一貫性の設計（単一 atomic snapshot、pending marker）を作り直すことになり、C-2 の再走が要る |
| HO 接触 | なし |
| 閾値 0.2 s のまま | **単独では満たせない**（B と組み合わせて初めて効く）|

### 参考. 計画内の最適化（Replan ではない）

commit 内の二重検証をやめる（load 時に検証済みの stream に対し、candidate だけを増分検証）。ローカル −42 ms → CI commit 約 0.19 s。**余裕がほぼ無く単独では不十分**。増分検証 API は B と同じく #1391 側の変更になる。

## 4. 比較と推奨

| 案 | commit（CI 見込み） | 同時 load（CI 見込み） | 0.2 s を満たすか | 設計への影響 | #1391 への依頼 |
|----|------------------|---------------------|---------------|------------|--------------|
| A | 約 0.26 s ✗ | 約 0.14 s ✓ | ✗ | 小 | 不要 |
| **B** | **約 0.11 s ✓** | **約 0.12 s ✓** | **✓** | 中（strict load の範囲）| 増分検証 API |
| C | 約 0.22 s ✗ | 約 0.30 s ✗ | ✗ | 大（crash 設計）| 不要 |
| B + A | 約 0.11 s ✓ | 約 0.06 s ✓ | ✓ | 中 | 増分検証 API |

**推奨: B（compaction / checkpoint）**。理由:

1. 計測上の主因（全件再検証の CPU）を直接減らす唯一の候補で、閾値を変えずに commit・同時 load の両方を満たす見込みがある
2. C-2 で収束させた crash 一貫性（単一 atomic snapshot + pending marker）をそのまま使える。C は作り直しになる
3. A は ST-32a しか解消しない。B で同時 load も直列のまま閾値内に入る見込みのため、A は B の後に余裕が足りなければ足す

Human に判断してほしい論点:

- **strict load の保証範囲の縮小**（prefix の意味検証を checkpoint 作成時の 1 回に寄せる）を受け入れるか。受け入れない場合、閾値 0.2 s を変えずに満たす候補は今回の計測からは見当たらない
- #1391 に増分検証 API を依頼するか（`run_event.py` は #1391 の所有）

## 5. `89caa6ea`（Q-3 (a) の実装）の扱い

revert せず残す。B を採っても、ta-61 の並行再実行で性能テストを判定しない理由（plan の測定対象は単独 runner）は変わらないため。C-3 で B が承認された時点で、判定を逐次の harness 実行に限る現在の形を維持するか、Human の判断に委ねる。

## 6. C-3 再承認で決めること

1. 採る案（推奨 B）
2. strict load の保証範囲の変更の可否
3. #1391 への増分検証 API の依頼
4. B 採用時の C-2（設計レーン + 敵対レーン）の実施範囲
5. plan.md / todo.md / test-cases.md への反映（C-3 後、Human 承認のもとで 1 回確定反映）
