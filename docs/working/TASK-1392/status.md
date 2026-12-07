# TASK-1392 Status

## フェーズ履歴

| 日時 | フェーズ | 内容 |
|------|---------|------|
| 2026-10-23 00:19 | C-3 待ち → BLOCKED | C-3 APPROVED（`plan_hash` `sha256:f02d69cf…`）。exec は Preflight 待ち |
| 2026-11-30 10:25 | exec | 最初の差分 `be7be811`（状態イベント型の切替と ST-25 / ST-26 の静的走査）。PR #1672 |
| 2026-12-04 15:00 | exec | PR #1672 独立レビュー（major 1 / minor 4）を RED → GREEN で是正 |
| 2026-12-04 15:30 | BLOCKED | Model B 新モジュールの配置が Human 判断待ち（下記 Q-1） |
| 2026-12-04 16:00 | exec | Q-1 Human 決定 (a)。BLOCKED 解除、Model B に着手 |
| 2026-12-04 19:30 | verify（L-0 / V-1） | `run_store.py` / `test_run_store.py` / TA-120 を追加。V-1 は **WARN**（下記） |
| 2026-12-04 21:00 | verify（L-0 / V-1） | CI（run 47260248593）の ta-61 TC-20 で main の `ta-120-dispatch-preflight.sh`（#1674）と番号が重複。TA-122 に改名（121 は TASK-1684 が予約） |
| 2026-12-06 10:00 | verify（L-0 / V-1） | ta-61 のローカル実行は 24 時間以上終わらず、Human 判断で打ち切り。TC-20（番号重複）は `git ls-tree --name-only origin/main tests/extras/`（main に 122 無し・120 は dispatch-preflight のみ）と push 後の CI（merge ref）で確認する |

## 2026-12-04 Model B（`scripts/ai-loop-v2/run_store.py`）

API は plan「Integration API」どおり `create_run` / `load_run` / `commit` / `halt_run`。例外は plan の outcome 一覧と 1 対 1（`OUTCOMES`）、`outcome_class()` が #1395 表の行（rederive / retry_same_call / create_or_halt / stop）を返す。

実装上の選択（plan の範囲内）:

- snapshot は canonical encoding を load 時に要求する（`raw == canonical`）。commit は検証済みの canonical bytes に新しい envelope を連結し、全量の再 JSON 化を避ける（ST-32 対策）
- commit 側の fold は、直前の #1391 `validate_append` が返した stream を再検証しない（同じ events であることを比較してから使う）
- ST-40 の想定外ファイルは `SnapshotInvalid`、lock の symlink（`ELOOP`）は `RuntimePathChanged`
- 定数（暫定）: `MAX_EVENTS_PER_RUN=2048` / `MAX_SNAPSHOT_BYTES=8MiB` / `TERMINAL_RESERVE` = 1 event かつ `MAX_DECISION_EVENT_BYTES`（`limits.py` から import、envelope overhead 0）/ `MAX_CONFLICTS_PER_POSITION=8` / `LOCK_WAIT_TIMEOUT=5s` / `PERF_P95_SECONDS=0.2`

## V-1（test-cases.md 突合）: WARN

| 区分 | ST | 根拠 |
|------|----|------|
| PASS（`test_run_store.py`） | 01, 01a, 02〜07, 08〜10, 12〜17a, 18 / 18a〜18g, 19 / 19a〜19e（fault matrix）, 20, 21 / 21b / 21e / 21g / 21g2 / 21h / 21i / 21l / 21n〜21r / 21t, 22, 23 / 23a〜23c, 24, 27, 28, 28c〜28g, 28i, 28k, 30 / 30a〜30e, 31 / 31a, 33〜37, 36a, 38, 39 / 39a, 40, 41, 43 / 43a / 43b, 44 / 44a, 45, 46, 47 / 47a, 48 / 48a〜48g / 48i〜48k, 49, 50, 51 | TA-122 rc=0 |
| PASS（`test_delivery_v2.py`） | 25, 26 | Q-1(a) の専用走査に `run_store.py` を追加。正対照は全走査対象ファイルで FAIL を確認 |
| WARN | 32 / 32a | 境界（2039 events、1.18 MB）での p95。手元の macOS（`F_FULLFSYNC`）では commit の中央値 約 0.17 秒・p95 0.2〜0.44 秒で、実行ごとに閾値 0.2 秒の内外を行き来する。plan の測定対象は CI runner。CI で未達なら plan どおり **Replan trigger**（閾値は緩めない） |
| WARN | 48d（同時 2 つの `halt_run`） | 逐次の 2 回は PASS。同時実行は未検査（lock で直列化されるため、逐次と同じ経路を通る） |
| 対象外（#1395 / 運用） | 48h, 48l, 49a | Human の解除手順・#1395 側の上限・#1395 のテスト |
| 対象外（任意） | 50a | Linux ≥ 4.13 + エラー注入デバイスが必要 |
| CI で判定 | 29 | full repository test |
| 未実施 | 11（event gap の append 前拒否） | #1391 `validate_append` の責務。#1392 は seq を自分で割り当てるため、到達する入力が無い |

変異注入（`run_store.py`、性能テストを除く 10 クラスで判定）: 20 種中 15 種を検出。生存 5 種はいずれも別の層が同じ入力を同じ結果（`ValidationRejected`、変更ゼロ）で止める等価変異:
S14 空 commit（fold の空 envelope 検査）、S15 harness の再束縛（#1391 binding drift）、S16 terminal は最後（#1391 event after terminal）、S19 専用型 draft（fold の revision / envelope 検査）、S20 1 transaction 1 decision（#1391 の入力の新しさ）。

## 残る作業と判断事項

- **Q-2**: `delivery_runtime.py`（#1402 由来）を暫定 `run_state.py` から `run_store.py` に移すか。plan「Implementation placement」は「#1402 の delivery code は #1392 API を使う」とするが、移行すると暫定 store の緩い遷移（自己ループ・イベントごとの状態変更）が Model B の allowlist と decision 表に置き換わり、TA-87 / TA-93 の fixture の期待値が変わる。(a) この PR で移行し `run_state.py` を削除 / (b) 別 PR（#1395 側の fixture 改訂と一緒に）
- ST-32 は CI の実測待ち（未達なら Replan trigger として停止）

## 2026-12-04 独立レビューの是正

| 指摘 | disposition | テスト |
|------|------------|-------|
| major 1 `transition()` が専用型の draft を受理 | 是正。`state_transitioned` / `state_conflict` の draft を `EventContractError`、変更ゼロ（ST-44） | `test_st44_caller_draft_of_owner_types_is_rejected` |
| minor 2 境界値の変異が生存 | 是正。負値・bool・1 キー欠落・空文字列を追加。変異注入で全滅を確認 | `test_ev36_owner_event_payload_boundaries` |
| minor 3 数値でない CAS トークンで `TypeError` | 是正。int（bool 除く）かつ 0 以上でなければ `EventContractError` | `test_non_integer_cas_token_is_a_contract_error` |
| minor 4 未来の revision | 是正。`InvalidExpectedRevision`、変更ゼロ、conflict event なし（ST-21h） | `test_st21h_ahead_token_is_rejected_without_conflict_event` |
| minor 5 静的走査の抜け道 | 指摘の 6 形（`print(file=)` / `getattr` / 別名 / `shutil` / promote の `getattr` と別名）と `from os import write` を正対照つきで塞いだ。走査範囲は Q-1 | `test_st25_st26_positive_controls` |

残る抜け道（静的走査では塞がない）: `eval` / `exec` の文字列、変数で組み立てた `getattr` 名、`os.open` + `os.write` 以外の低水準 I/O を動的に解決する形。外部コマンドは既存の `check_exec_boundary.py` が担う。

## 計画からの変更点 / 停止理由

- plan「Implementation placement and static coverage」は、Model B のモジュール配置の前に「ST-25 / ST-26 の静的検査が実際に走査する場所に置く、または検査を拡張する」ことを求める。現行の走査は TA-93 内の専用走査で `run_event.py` / `run_state.py` の 2 ファイルだけ。検査の拡張先（ta-70 `_T70_DIRS` / `check_exec_boundary.py`、CI workflow）は HO を含みうる
- このため Model B の writer（todo RED/GREEN の strict loader 以降）は着手していない

## Human 決定

- **Q-1 = (a)**（2026-12-04）: ST-25 / ST-26 の正式な検査は TA-93 内の専用走査とし、Model B で追加するモジュールはすべて走査対象に足す。**plan「Implementation placement and static coverage」からの乖離**（plan は既存 checker の拡張または既存走査ディレクトリへの配置を求めていた）。plan.md は編集しない。`decision-log.jsonl` に記録

## 残タスク

- [x] 独立レビュー指摘の是正（major 1 / minor 2〜5 の塞げる部分）
- [x] Q-1 の決定
- [x] todo RED/GREEN: strict loader 〜 concurrency（`run_store.py`）
- [ ] ST-32 / 32a の CI 実測
- [ ] Q-2（delivery_runtime の移行）
- [ ] handoff.md（残存脅威モデルの明記を含む。P4）

## 2026-12-07 再検証

- Draft PR #1672 の旧 head `fabef4ab` の CLI は TA-93 成功後、TA-94 で 10 分のジョブ制限に達して中断。TA-122 の CI 判定はこの実行から得られない。main `b2f63fa0` を取り込んで再計測する。
- Model B の snapshot writer、envelope 由来 CAS position、厳密 fold は実装済み。厳密 load で配列を渡した envelope kind / event type と孤立サロゲートを `SnapshotInvalid` に揃えた。修正前の例外漏れを RED で確認。
- ST-48d の同時 halt と ST-32a の同時 reader を追加。ローカル TA-122 は 76 件 PASS、skip 0。ST-32 p95 は commit 0.095s、load 0.040s、同時 load 0.077s（各 20 サンプル、ローカルのみ）。CI runner の受入は引き続き確認する。
- 最初の差分のレビュー指摘は `cebba1be` で是正。Q-2 の Delivery adapter 移行は Human 判断待ち。

### 12-07 のフォローアップ独立レビュー

- Decision 後の通常イベントを共通 fold で拒否し、禁止された draft top-level キーは CAS 前に拒否。stale token との組でも snapshot を変更しない。
- terminal reserve は共有の 27,042 byte を維持し、snapshot への transaction wrapper と区切り 30 byte を加算。最大サイズ terminal を予約枠ちょうどでコミットできることを確認。
- halt / pending marker の不正型・過深 JSON を停止クラスに分類し、ST-25 の低水準書き込み正対照を追加。
- 性能計測値をテスト行の完了後に出力して TA-122 の名指し照合を維持。TA-122 は 80 件 PASS。8,309,226-byte snapshot のローカル p95 は commit 0.148s、単独 load 0.072s、同時 load 0.161s（各 20）。CI runner での再検証は未了。
