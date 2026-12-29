# TASK-1392 Replan 提案（Q-3 = (c)、2026-12-09）

> 状態: **B を Human が選択（2026-12-09）**。plan.md / todo.md / test-cases.md へ 1 回で反映済み（§7）。
> C-3 再承認（c3.json 発行）は Human。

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

## 7. Human 決定と試作の実測（2026-12-10）

決定: **B**（2026-12-09、ユーザーの言葉 "Bで再承認します"）。§6 の 2〜5 は推奨どおり。

試作: `evidence/replan-b/proto_b.py.txt`（scratchpad で実行、`run_store` を import して load / commit だけ差し替え。repo のコードは不変）。ST-32 と同じ fixture、各 20 サンプル、Apple M4 / Python 3.14。checkpoint は最悪位置（tail = K−1）から開始。生ログ `evidence/replan-b/measurements.txt`。

| 版（8,309,xxx bytes） | commit p95 | load p95 | 同時 load p95 | commit p95 ×1.7 | 同時 load p95 ×1.7 |
|----|----|----|----|----|----|
| v3（現行、同一機・同時刻） | 0.224〜0.364 s | 0.087〜0.203 s | 0.164〜0.373 s | 0.380〜0.619 s | 0.278〜0.634 s |
| B K=16 | 0.073 s | 0.030 s | 0.054 s | 0.125 s | 0.092 s |
| B K=64 | 0.070〜0.076 s | 0.034 s | 0.051〜0.052 s | 0.119〜0.129 s | 0.086〜0.089 s |
| B K=256 | 0.087 s | 0.048 s | 0.061 s | 0.149 s | 0.103 s |

- CI 換算（×1.7）の最悪は commit 0.149 s・同時 load 0.103 s で、**閾値 0.2 s を満たす**。換算は推定で、判定は CI runner の ST-32b
- 参考: v3 の CI 実測（0.263〜0.292 s）はローカル v3 ×1.7 より小さく、係数 1.7 はこの比較では安全側
- 試作は prefix に対しても stream 規則（seq・binding・ref・decision 入力）と fold を全件で走らせ、per-event 検証（`validate_event`）だけを tail に限った。plan の「Verified-prefix checkpoint」はこの形を採る（提案 §3 B の「prefix の意味検証を省く」より縮小幅が小さい）
- 試作の stream 規則は `run_event.validate_stream` の本体を写したもの（計測専用）。本実装では #1391 の API を使い、写しは持たない（§8）

## 8. #1391 への依頼文案（未投稿。投稿は Human の名指し承認後）

> **#1391 への依頼: 増分検証 API（#1392 Replan B 用）**
>
> #1392 の strict load / commit は、上限サイズ（2,027 events / 8.3 MB）で CI の p95 が 0.26〜0.30 s となり、閾値 0.2 s を超えました。時間の大半は `validate_stream` の全件実行（load で 1 回、`validate_append` の中でもう 1 回）です。#1392 は snapshot に「検証済み prefix の checkpoint」を持たせ、per-event 検証を tail に限る設計（Replan B）に移ります。stream 規則のロジックを #1392 に写さないため、#1391 に次の API をお願いします。
>
> 必要な API（名前は #1391 に委ねます）:
>
> ```python
> VALIDATOR_REF: str
>     # per-event 検証と stream 規則の版を表す値。規則を変えたら必ず変わる
>
> class StreamState:  # 不透明。#1392 は中身を読まない
>     event_count: int
>
> def resume_stream(events: list[dict], *, verified_prefix: int) -> tuple[list[dict], StreamState]:
>     # events[verified_prefix:] に validate_event を適用し、全 events に stream 規則を適用する。
>     # 0 <= verified_prefix <= len(events)。verified_prefix=0 なら validate_stream と同じ結果・同じ例外
>     # prefix の event が想定外の形でも EventContractError だけを送出（KeyError / TypeError を漏らさない）
>
> def append_event(state: StreamState, candidate: dict) -> dict:
>     # 現 validate_append の candidate 側の検査（_validate_append_only 相当）+ validate_event + stream 規則 1 件。
>     # state を更新し、検証済み event のコピーを返す。拒否されたら #1392 は呼び出しごと state を捨てる
>     # （C-2 R3 で改訂 R-132 / R-137: コピー・fork は不要。履歴比例のコピーをしないこと）
>
> # EventContractError は失敗段階を機械可読に持つ（例: .stage in {"per_event", "stream_rule"}）。R-131
> ```
>
> 理由: commit 1 回あたり O(全 event 数) の検証が 2 回走るのが主因で、これを tail と 1 件の増分にすると、試作でローカル commit p95 0.07〜0.09 s（v3: 0.22〜0.36 s）になりました。
>
> テスト観点:
> 1. 等価性: 既存の `validate_stream` の全 fixture（受理・拒否とも）で、`resume_stream(events, verified_prefix=k)` が k = 0 / 中間 / len(events) のいずれでも `validate_stream` と同じ受理結果と同じ例外クラスを返す（per-event だけの違反は k を超えた位置にあるときに限り検出される、を明記したうえで）
> 2. 増分の等価性: 任意の受理 stream について、`append_event` を 1 件ずつ畳んだ結果が `validate_append` の逐次適用と一致。拒否ケースも同じ例外クラス
> 3. 拒否後の再試行: `append_event` が例外を送出したら、`resume_stream` からやり直した新しい state で正しい candidate を足せる
> 4. 例外の閉包: prefix / tail に payload キー欠落・型違い・unhashable な `event_type` の event を置いても `EventContractError`（`.stage` 付き）以外を送出しない
> 5. `VALIDATOR_REF`（C-2 R4 で改訂 R-140）: 自動導出ではなく **#1391 が宣言する定数**（例 `"run-event-validator/1"`）。検証の挙動を変えるたびに #1391 が上げる。**golden vector テスト**（受理・拒否の event 一式と期待結果・`canonical_bytes`・`digest`。非 ASCII と境界値を含む）で固定し、挙動が変わるとベクトルと定数を同時に更新しない限り失敗するようにしてください。定数なのでプロセス・配置パス・インタプリタによらず同じ値で、import 時の I/O も不要です。値の形式は `run-event-validator/(0|[1-9][0-9]{0,5})`（`re.fullmatch`、先頭ゼロなし、最大 26 バイト）に固定し、`/0` はテスト用の予約値として宣言しないでください（#1392 の checkpoint はこの形式を厳密に検査し、最大長で容量を見積もります。C-2 R5 / R6 R-144 / R-145 / R-155 / R-156）。golden vector ファイルには作成時の `VALIDATOR_REF` を記録し、定数 == 記録値を常に検査したうえで、CI で merge-base と比較し、既存ベクトルの期待値が変わったのに記録値が変わっていなければ失敗させてください（ベクトルの追加だけなら bump 不要。同じ変更内で期待値を作り直すとツリー内のテストでは見えないため。R-146 / R-154）
> 6. 互換契約: 保存済み event の `canonical_bytes` / `digest` と受理形を変える変更は `VALIDATOR_REF` の変更ではなく snapshot schema の変更（移行付き、別 PBI）として扱う。R-128
> 7. 形の検査は明示的に: 検証が読む形（キー・型・hashable）を明示チェックして `EventContractError` にし、広い `except TypeError` で包まないでください（#1391 内部の不具合が入力違反に見えなくなるため）。R-141（番号を整列 R-152）
>
> 補足（C-2 R1 反映、R-111 / R-114）:
> - 初期 state: `resume_stream` は空配列を受け付けず、#1392 の create は従来どおり `validate_append([], first_event)` を使います。`append_event` の初期 state は `resume_stream` の戻り値だけです
> - envelope 数 → event 数の変換は #1392 が行います（`verified_prefix` は event 数）
> - テスト観点 2 には rebind・prefix と tail をまたぐ参照 / decision 入力・terminal 以後・append 専用の件数 / サイズ上限を含めてください
>
> 範囲: `validate_stream` / `validate_append` の既存の挙動と署名は変えないでください（#1392 以外の呼び出し元のため）。
