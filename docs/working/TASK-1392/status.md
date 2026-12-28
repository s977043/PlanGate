# TASK-1392 Status

## 2026-12-28 12:05 settings の適用、V-1 と handoff の完了 — フェーズ: done

以下の過去記録に優先する。done は WF-05 の handoff を発行したという意味で、C-4 と merge は残っている。

- **settings のタスクロックは解消**: Human が `scripts/apply-claude-settings.sh` をこの worktree で実行した。12:00 に `bin/plangate doctor --check-settings` を実行し、target がこの worktree で PASS
- **V-1: 条件付き PASS で完了**（`handoff.md` §1。13 基準中 12 件 PASS、1 件 WARN = 保存データの棚卸し）。`handoff.md` は `status: final`、`issued_at_commit` は `f23c9b21`
- Human が「push して更新」と承諾（2026-12-28、進行役のセッション経由）。進行役が main（`f3153158`、#1791 と #1792）を取り込み（`f23c9b21`、競合なし）、push し、PR 本文を更新した。force なし、PR #1672 は Draft のまま
- `f23c9b21` の CI は 16 件すべて成功（`test_run_store` 179 件、`test_incremental` + `test_delivery_v2` 120 件、repository 全体 1,735 件）
- この push で始まった ST-32b も合格（[run 52212449908](https://github.com/s977043/PlanGate/actions/runs/52212449908)、AMD EPYC 7763）。合否ありの超過 0 / 84（最大 0.1597 秒）、記録のみの超過 7 / 40（最大 0.3453 秒）。確定の後なので、確定の数には入れない
- LR-7a で補ったテストは、進行役が写しに変異を 3 つ入れ、それぞれ不合格になることを確かめた（`review-external.md` の最後の節）
- この節の変更は `docs/working/TASK-1392/` だけで、commit は未 push。plan.md は変えていない（SHA-256 `73fb2237…`）

### 残タスク

- [ ] この節の commit の push（Human の承諾。ST-32b の計測がまた始まる。結果は PR と進行役の記録に残す）
- [ ] Draft の解除、C-4、merge（Human）
- [ ] 保存データの棚卸し（テスト以外で使う前。それまで rollout も不可）

確かめていないこと: 実際の OS クラッシュと電源断。

## 2026-12-28 11:45 ST-32b が 2 回とも合格、値を確定（LR-8 / LR-9）— フェーズ: verify

12:05 の節を除き、以下の過去記録に優先する。**09:20 の節の「1,024 での CI 計測が未実施」「V-1 は不合格（対応中）」「未 push」は、この節で更新する。**

- Human が「push して計測」と承諾（2026-12-28、進行役のセッション経由）。進行役が `cd2266c1` を push した（force なし、PR #1672 は Draft のまま）
- **ST-32b は合格・確定**（[run 52208219712](https://github.com/s977043/PlanGate/actions/runs/52208219712)、event の上限 1,024）。生の値と確定した値の一覧は [evidence/st32b](evidence/st32b/README.md)

| | attempt 1 | attempt 2（ST-32b のジョブの再実行） |
|---|---|---|
| CPU | AMD EPYC 7763 | AMD EPYC 9V45 |
| 合否ありの超過（84 群） | 0（最大 0.1522 秒） | 0（最大 0.1264 秒） |
| 記録のみの超過（40 群、合否の対象外） | 6（最大 0.3320 秒） | 3（最大 0.2326 秒） |

- plan「fixing the value」の条件（同じコードで合格 2 回以上、うち 1 回以上が EPYC 7763）を満たした。確定のための計測はこれで終わり。以後の push で始まる計測でも、合否ありの超過が 1 件でもあれば Human に戻す
- `cd2266c1` の CI は 16 件すべて成功（`test_run_store` 179 件、`test_incremental` + `test_delivery_v2` 120 件、repository 全体 1,735 件）
- **V-1: 条件付き PASS**（`handoff.md` §1。13 基準中 12 件 PASS、1 件 WARN）。`bin/plangate doctor --check-settings` が **FAIL**（11:35 に再確認。この worktree に `.claude/settings.json` がない）なので、V-1 と handoff は完了扱いにしない
- LR-9: `handoff.md`（`status: draft` のまま）、証拠、記録を更新した。変えたのは `docs/working/TASK-1392/` だけで、commit は未 push
- plan.md は変えていない（SHA-256 `73fb2237…`、C-3 の `plan_hash` と一致）。承認前の記述（「C-3 待ち」「確定した値はない」）が残るが、直すと承認が無効になるのでそのままにする

### 残タスク

- [x] settings の適用（Human。`sh scripts/apply-claude-settings.sh`。`doctor --check-settings` が PASS になるまで V-1 と handoff は完了しない）（12:05 の節）
- [x] main の取り込みと push（Human の承諾。main に `decision_engine.py` と TASK-1393 の文書の変更がある。push すると ST-32b の計測が始まる）（12:05 の節）
- [x] PR 本文の更新（Human の承諾）（12:05 の節）
- [ ] Draft の解除、C-4、merge（Human）
- [ ] 保存データの棚卸し（テスト以外で使う前。それまで rollout も不可）

確かめていないこと（11:45 の時点）: 実際の OS クラッシュと電源断、LR-7a で補ったテストの作成者以外による確認。

## 2026-12-28 09:20 遅延の改訂を実装（LR-1〜LR-7）— フェーズ: exec

11:45 の節を除き、以下の過去記録に優先する。

## C-3 Gate: APPROVED

- Human が 2026-12-28T00:04:37Z（09:04 JST）に承認。`approvals/c3.json` の `plan_hash` は `sha256:73fb2237e2f1111cda3cea7ecc4533c904302b9b08bf4c1862b12592d0880fa2` で、現行の plan.md と一致
- plan「For the Human at C-3」の項目 10〜13 は、承認された plan に含まれる。1 項目ずつ確認された記録はない

### 実装した commit（未 push）

| LR | commit | 内容 |
|---|---|---|
| LR-1 | `7d1e1932` | ST-48m / ST-48n / ST-67（RED） |
| LR-2 | `8987e649` | `halt_run` の繰り返しで flush、失敗で停止を解かない |
| LR-3 | `0e9c00eb` | event の上限 1,024、ST-32 / ST-56e の数値、ST-30g。LR-6 と一緒に戻す |
| LR-4 | `77cf58c0` | `_no_duplicates` と lock 待ちの間隔 |
| LR-5 | `ce887e20` | `_walk_keys` の反復化（`VALIDATOR_REF` と golden vector は不変） |
| LR-6 | `4874fa04` | ST-32b の fixture の event 数を上限から計算 |

### RED の結果（LR-1、修正前のコード）

| ケース | 結果 | 理由 |
|---|---|---|
| ST-48m (a) | 不合格 | 2 回目の `halt_run` が flush を 1 回も呼ばない |
| ST-48m (b) | 不合格 | 2 回目の flush が失敗する設定でも `RuntimeUnwritable` にならない |
| ST-48m (c)、`.halt.tmp` だけの場合 | 合格 | — |
| ST-48n (a) 書き込み / flush、(b)、(c) | 不合格（4 件） | 失敗した呼び出しが、以前からある `.halt.tmp` を消す |
| ST-48n (d) | 合格 | — |
| ST-67（変異の対照を含む 4 件） | 合格 | 再帰版自身を参照にした比較。深さの停止がない版は 1,100 段以上で検出される |

### 検証（手元、Apple M4、Python 3.14.7、1 つずつ実行）

| コマンド | 終了コード | 件数 |
|---|---:|---|
| `test_run_store.py`（`RUN_STORE_PERF_GATE=0`） | 0 | 178 |
| `test_incremental`（unittest） | 0 | 34 |
| `test_delivery_v2.py` | 0 | 86 |
| TA-70 / TA-87 / TA-93 / TA-122（単独実行） | 0 | 9 / 1 / 2 / 1 PASS |
| `validator_vectors.py`（merge-base と origin/main に対する履歴検査） | 0 | — |

- ST-32b の fixture: 43 個、124 群がそろい、到達する上限と event 数が test-cases の表と一致（assert で確認）。最大の Decision event は上限 1,024 でも 27,042 bytes
- **ST-32b は、1,024 での CI 計測が未実施。** 手元の計測だけの実行（4 標本、load average 約 16）はエラー 0、欠けた群 0。200 ms を超えた群が合否ありの 5 群にあった（最大 0.58 秒）が、参考値で合否には使わない
- 直前の push（`ef9f126b`）の CI: run 52180737967、ST-32b のジョブは合格、CPU は AMD EPYC 7763。event の上限が 2,048 なので確定条件には数えない。2026-12-27 の不合格も取り消さない
- V-1 は**不合格（対応中）**のまま（ST-32b の CI 計測待ち）

### 計画からの変更点

- ST-67 の「最初に拒否される段数が呼び出し元の stack に依存しない」は再帰版では成り立たないので、LR-1 ではなく LR-5 の commit で足した
- `run_event.py` は `_walk_keys` のほかに `import sys` を足した（再帰の上限を読むため）

### 残タスク

- [x] LR-7a 実装の独立レビュー（下の 09:58 の節）
- [x] LR-8 Human の承諾の後に push、CI の ST-32b（合否ありの不合格が 1 件でもあれば停止）（11:45 の節）
- [x] LR-9 handoff と証拠の更新（11:45 の節）
- [x] R-250〜R-253 の文言の照合（進行役が 07:22 ごろ、`ef9f126b` の差分で 4 点とも指摘どおりと確認）
- [ ] 保存データの棚卸し（テスト以外での利用と rollout は不可）
- [ ] settings の適用（Human。`doctor --check-settings` が FAIL）
- [ ] PR 本文の更新・Draft の解除・merge（Human の承諾か判断が要る）

### 2026-12-28 09:58 LR-7a の指摘を反映（R-254〜R-257）

- 独立レビュー（`93d4b86c`、作成者以外の 3 観点と反証）: critical / major 0、minor 2、info 2。製品コードに欠陥なし
- テストの不足 3 件を `953876b2` で補った（製品コードは不変、未 push）。写しに変異を入れ、直す前は見逃し、直した後は不合格になることを確かめた。詳細は `review-external.md`。この修正は作成者以外が確かめていない
- 検証（終了コードはすべて 0）: `test_run_store.py` 179 件（時間の合否なし）、`test_incremental` 34 件、TA-122 1 PASS（179 件）
- ST-32b は 1,024 での CI 計測が未実施、V-1 は**不合格（対応中）**のまま

## 2026-12-28 06:58 ST-32b の 2 回目が不合格、計画を改訂（文書だけ）— フェーズ: C-3 待ち

以下の過去記録に優先する。**2026-12-27 の節の「ST-32b は合格」「65,536 を確定」「V-1: 条件付き PASS」「plan との差: なし」は、この節で取り消す。**

- **ST-32b は不合格**（`a89434c9`、[run 52111162811](https://github.com/s977043/PlanGate/actions/runs/52111162811) attempt 1、AMD EPYC 7763）。合否ありの 84 群のうち 2 群が 200 ms を超えた: events, nodes and bytes の同時 load 0.2131 秒、同 dense tail 0.2062 秒。1 回目の合格は速い CPU（Xeon 6973P-C）でのもの。2 回の生の値は `evidence/st32b/`
- **`MAX_SNAPSHOT_NODES` = 65,536 の確定を取り消した。** 確定した暫定値はない（R-239）
- **V-1: 不合格（対応中）**（`handoff.md` §1。13 基準中 11 件 PASS、1 件 FAIL、1 件 WARN）
- Human が「推奨案で改訂」と回答（2026-12-28）。計画の改訂と PR ブランチへの push の承諾で、**C-3 ではない**
- 改訂の内容（R-238〜R-241）: event の上限 2,048 → 1,024、処理の高速化 3 点、`halt_run` が印のあるときも flush する修正、値の確定条件の厳格化。200 ms・標本数・合否の区分・ほかの上限は変えていない
- 見込みは同時 load が約 0.163〜0.175 秒、commit が約 0.165 秒（2 回目の値への当てはめ、**未検証**）
- plan.md が変わったので、2026-12-25 の C-3（`b785f5ff…`）は無効。新しい SHA-256 は `review-self.md` の最後の節
- **独立レビューは実施済み**（`303bbcd1`、3 観点と反証）: major 1、minor 6、info 1。すべて確かめて R-242〜R-249 として反映した（07:10）。major は R-242: `.halt.tmp` だけで停止している Run で `halt_run` が失敗すると停止が解ける（以前からの不具合。LR-2 で直す）。
- **反映の再確認も実施済み**（`5b70a86f`、作成者以外の 2 名と反証）: critical / major 0、minor 2、info 2。文言 4 点を R-250〜R-253 として直した（07:25）。この 4 点の修正は進行役が照合する
- 簡易 C-1: 反映の後にやり直し、PASS with WARN（`review-self.md`）
- 手元の計測の要約は `evidence/latency-replan/summary.md`（1 回ごとの値は残っていない）
- 変えたのは `docs/working/TASK-1392/` の文書だけ。コード・テスト・workflow は `10393f48` のまま。commit は未 push

### 残タスク

- [x] R-242〜R-249 の反映の再確認（作成者以外）
- [ ] R-250〜R-253 の文言の照合（進行役）
- [ ] 改訂した plan の Human C-3（plan「For the Human at C-3」の項目 10〜13）。それまで実装は BLOCKED
  - `blocker`: 新しい `plan_hash` の `approvals/c3.json` がない / `owner`: human / `unblock_condition`: C-3 APPROVED
- [ ] 実装 LR-1〜LR-9（`todo.md`「Latency replan」）
- [ ] 保存データの棚卸し（テスト以外での利用と rollout は不可）
- [ ] settings の適用（Human。`doctor --check-settings` が FAIL）
- [ ] PR 本文の更新・Draft の解除・merge（Human の承諾か判断が要る）

## 2026-12-27 CI の実測、最終レビュー、handoff（第 4 便、文書だけ）

2026-12-28 の節を除き、以下の過去記録に優先する。

- **ST-32b は合格**（`10393f48`、[run 52088055368](https://github.com/s977043/PlanGate/actions/runs/52088055368) attempt 1）。合否ありの 84 群はすべて p95 ≤ 200 ms で、最大は 0.1261 秒（largest terminal Decision の commit）。記録のみの 40 群もすべて測れ、3 群が 200 ms を超えた（最大 0.2523 秒、合否の対象外）。生の値は `evidence/st32b/`
- **`MAX_SNAPSHOT_NODES` = 65,536 を確定**（plan「Node bound」の「fixing the value」のとおり）。記録のみの形については何も保証しない
- ST-32 / 32a も同じ CI の逐次実行で通った（20 標本、8,309,401 bytes）: commit p95 0.130 秒、load 0.060 秒、同時 load 0.124 秒。これで 2026-12-09 からの BLOCKED を解除
- ST-55（lock 作成の競合、200 回）は Linux の CI でも成功。終了の保証の条件（ST-60 系・ST-30e・ST-30f・ST-56b）も Linux で成功
- push と CI:
  - `d37d87ed` まで push（Human「push して」、2026-12-27）。CI は 15 件すべて成功
  - `test.yml` の計測ジョブは Human が採用を決め（「推奨案で採用」、2026-12-27）、Human がパッチの適用と commit を行った（`10393f48`）。push は Human の「更新して」を受けて進行役が実行。CI は 16 件すべて成功
  - この節の commit は未 push。`10393f48` の後に変えたのは `docs/working/TASK-1392/` だけ
- 最終の独立レビュー（head `10393f48`、3 観点と別担当の検証）: critical / major は 0。R-226〜R-230 を `review-external.md` に記録した。R-226（`halt_run` の成功と永続化）は、直すなら plan の改訂が要るので Human が判断する
- handoff と PR 本文の独立レビュー（head `d0292873`、2 名）: major 3、minor 4。製品コードの不具合はない。停止解除の手順、merge 後の戻し方などを直し、R-231〜R-237 として記録した。戻し方は写しで `test_delivery_v2` だけを確かめた。直した後の独立レビューは未実施
- #1329 の範囲を最終の差分で測り直した: M-1 と M-2 は変化なし。M-3 で増えるのは `run_store.py`、`test_run_store.py`、`fixtures/snapshot_v4_frozen.json`。canon（`docs/ai/ai-loop-v2/`）の変更はない
- **V-1: 条件付き PASS**（`handoff.md` §1。13 基準中 12 件 PASS、1 件 WARN）
- `bin/plangate doctor --check-settings` は **FAIL**（この worktree に `.claude/settings.json` がない）。タスクロックにより、V-1 と handoff は完了扱いにしない。解消は Human の `sh scripts/apply-claude-settings.sh`
- plan との差: なし。plan.md の SHA-256 は `b785f5ff…` のまま
- 未完了: 保存データの棚卸し（テスト以外での利用と rollout は不可）、settings の適用、`project_run_evidence` の生の `TypeError` 2 件（承認範囲の外）、PR 本文の更新・Draft の解除・merge（Human）

## 2026-12-26 実装 第 3 便（ST-32b の計測、C0〜C5）

2026-12-27 の節を除き、以下の過去記録に優先する。「CI は未実施」「push は未実施」はこの時点のもの。

### C0 便 2B の追補（独立レビューの指摘。製品コードの変更なし）

- ST-56c: prefix と tail の両方に envelope がある保存データでも、65,536 要素は読め、65,537 は `capacity`
- ST-57: 1 段深い保存データは、`tx_count` が 0 でも全 envelope でも `encoding`
- ST-52j: 拒否されるのは現在の `validator_ref` のときだけ（test-cases.md の行を訂正）。別の ref では checkpoint を使わず、`verified_prefix` 0 の全体検証で読める
- 変異確認 5/5（要素数の上限 2、入れ子の開始段 2、`validator_ref` 1）
- **テスト対象外**: load の要素数の走査が、上限を超えた時点で止まること。止まらなくても結果は同じで、時間とメモリだけが変わる

### C1〜C5 ST-32b の計測コード（`c240c7cf` で測定）

**ST-32b はコードがあるだけで、CI は未実施。** 200 ms の合否は何も分かっていない。Linux も未確認。

| 項目 | commit | 結果 |
|---|---|---|
| C1 履歴 20 形 | `9c813510` | 全形を `load_run` が受理。届いた上限・state・revision・`steps`・tail の 4 軸を計測前に assert |
| C2 commit 8 形と「Further」36 群 | `55d02bcd` | 書き込み後の event 数・要素数・bytes・checkpoint・state を事前に計算し、実際の書き込みと一致 |
| C3 計測・出力・終了コード | `d3433062` | `python3 -B scripts/ai-loop-v2/perf_run_store.py --out <file>`。期待する 124 群は組み立て側と別の定数 |
| C4 判定のテスト | `c240c7cf` | 5 件。`EXPECTED` がない状態で 5 件とも落ちることを確認してから実装。変異 15/15 を検出 |

- 手元の試走（macOS、Apple M4、`RUN_STORE_PERF_GATE=0 --samples 2`、記録のみ）: 124 群（合否あり 84、記録のみ 40）がそろい、欠け・エラー 0、exit 0。全体 29.2 秒（組み立て 9.9 秒、復元 2.6 秒 = 1 回約 12 ms）
- 失敗の確認: 記録のみの 1 群を外すと 2。gate 有効で `--samples 2` は、出力ファイルを作らず測る前に 2。store 側を壊した場合（checkpoint が前進しない、conflict が `suppressed`、load の入れ子の検査が 1 段緩い）は該当の群がエラーになる
  - **検出しないもの**: 要素数の軸の前進点が 1 要素だけ遅い store。fixture は 1 つ手前から 16 要素以上を足すため。境界そのものは ST-63 が確かめる
- 40 標本の所要時間の見積もり: 手元で約 5〜7 分。CI は手元の 1.7 倍（`evidence/node-bound/summary.md` の係数）なら約 9〜11 分、全群が 200 ms 前後かかる場合（plan の 922 秒 + 組み立て・復元・確認）でも約 20 分。CI ジョブ案の制限 40 分より短い。**見積もりであり、CI では未計測**
- テスト: `test_run_store` 159 件 OK（62.8 秒。C0 の後は 154 件・62.4 秒）。TA-70 / TA-93 / TA-122 は PASS
- 試作（`evidence/node-bound/summary.md` §11）と違う fixture の値:
  - 256 inputs の Decision: 415 → 522 event。ref を登録する軽い event が 125 件ある
  - 密な tail の要素数: 4,073 → 4,077。ほかの形も、上限により近くまで詰めた（要素数 60,132〜60,142）
  - 最大の terminal Decision: 5,300 要素・27,069 bytes → 5,340 要素・27,068 bytes（どちらも計算値で、上限 5,349 要素の範囲内）
- plan との差: なし。plan.md の SHA-256 は `b785f5ff…` のまま。`run_store.py` ほかの製品コードは変更なし
- 未完了: ST-32b の CI 実測、CI ジョブの追加（`.github/workflows/test.yml` は HO 対象なので Human が適用）、Linux での ST-55、保存データの棚卸し、`project_run_evidence` の生の `TypeError` 2 件

### 第 3 便の追補（`adaec254`、`4828211c` の独立レビューへの対応。計測コードの守りだけ）

**ST-32b の CI は未実施のまま。** 計測の形・標本数・しきい値・区分は変えていない。

- 終了コード: import とモジュール直下の組み立ての失敗も 2（traceback は出る）。例外は `perf_run_store.py` 自身の構文エラーで、Python が実行前に 1 で終わる。`test_run_store` が同じファイルを import するので、そちらで落ちる
- 途中で失敗した群: error 行に group / shape / path / n / seconds を残す。200 ms を超えた値があれば、最終行の `errors_above_limit` に最大値を出す。群は欠けた扱い（2）のまま
- fixture の assert: 密な event 1 件の tail は、conflict 記録の後にちょうど 4,095 要素（commit 形の履歴にも効く）。最大の terminal Decision は、`inputs` が 2 文字以下の ref 256 件で、要素数が上限の bytes から計算した最大に一致する。軽くした fixture がそれぞれ拒否されることを確認
- 同時 load: 2 つの呼び出しの区間が重ならなければエラー（2）。手元では 2 形 × 100 組がすべて重なった
- conflict の標本: 経過時間を確定した後に traceback を切り、循環参照を残さない
- meta: `tmpdir` と `tmpdir_filesystem`（Linux は `/proc/mounts`。macOS では null）。Linux での実際の値は未確認
- テスト: 9 件追加（実装前に落ちることを確認）。変異 15/15 を検出し、検出できない変異はなし
- 試走（2 標本、`RUN_STORE_PERF_GATE=0`、記録のみ）: 124 群がそろい、エラー 0、exit 0、29.3 秒。全群の fixture の値は前回の試走と同じ
- `test_run_store` 168 件 OK（64.6 秒）。TA-70 / TA-93 / TA-122 は PASS

plan で決まっておらず、解釈で決めた点（1〜6 は進行役が確認済み。7〜9 は実装中に決め、独立レビューで「そのままでよい」と確認済み）:

1. 密な tail でない形の checkpoint は、書き込み 1 件の後も前進しない範囲で tail が最長になる位置に置く
2. 大きな `plan_contract_bound` は 1 commit の上限の 2 MiB ちょうど。測るのは load だけ
3. 複数 event の envelope に集中した tail は、nodes and bytes の履歴の上に 20 / 21 / 21 event の 3 envelope。commit の後に 63 event・262,143 bytes になる。4 経路で同じ fixture を使う
4. 小さい event を多数入れた commit は 8,192 要素以下の最大（629 件・8,180 要素）
5. 標本ごとの復元は load にも行う
6. `perf_run_store.py` を `StateOwnerBoundaryTests.SCANNED` に載せない。計測用で store の一部ではなく、`test_run_store.py` も載っていない
7. 4 の commit の履歴（reference-heavy）は、sha256 の ref を `evidence_refs` で多数登録した `blockers_observed` 100 件で組む
8. 合否ありの commit 4 形の履歴は、event・要素数・bytes の 3 つとも上限まで詰めた密な tail。空けるのはその commit の分だけ
9. 記録のみの commit 4 形の履歴は、どれも 8,192 要素と 2 MiB を空ける（`nodes` の commit は 89,464 bytes なので、bytes は上限まで届かない）

## 2026-12-26 16:24 JST 実装 第 2 便の後半（便 2B、B1〜B5）

以下の過去記録に優先する。`1d3e325a` で測定。push は未実施。第 3 便（ST-32b の計測と CI）には入っていない。

| 項目 | commit | 結果 | 変異確認 |
|---|---|---|---|
| B1 凍結した schema "4" の snapshot（ST-52k、ST-53c の残り） | `c29347e3` | `fixtures/snapshot_v4_frozen.json`（SHA-256 `c43abbaf…`）。**作り直さない** | 4/4 |
| B2 要素数の上限（ST-56〜56e、ST-30e の要素数） | `84b4aad4` | 上限 65,536、終了用の予約 5,376。最大の終了 Decision は 5,349 で予約に収まる | 12/12 |
| B3 tail の要素数の軸（ST-63） | `8d4adf71` | 4,096 で checkpoint が前進し、4,095 では前進しない | 8/8 |
| B4 終了までの予約（ST-60〜60g） | `1d3e325a` | `PR_CONVERGING` の遷移なし `continue` の後だけ、証跡 1 件分を追加で残す | 9/10 |

- B4 で検出されない変異 1 件（`steps` の計算で state を見ない）は等価。`_fold` が、遷移なしの非終了 Decision を `PR_CONVERGING` の `continue` に限っている
- ST-60d: event は 300 履歴、bytes と要素数は各 40 履歴（seed 固定、flush は無効）。3 つの上限それぞれで `steps` を 0 に固定すると落ちる
- テスト: `test_run_store` 154（63.5 秒。便 2B の前は 136 件・30.3 秒で、増分の約 27 秒は ST-60 系）、`test_incremental` 29、`test_delivery_v2` 86、`test_decision_engine` 76、`test_limits` 7、`test_ratchet` 49、`test_integration_shadow` 2 がすべて OK。TA-87 / 93 / 122 は PASS（TA-122 は単独実行なので性能は計測のみ）
- **終了の保証**: 条件としていた ST-60 系・ST-30e・ST-30f・ST-56b は、ローカル（macOS）ですべて通った。Linux と CI は未確認。保証の範囲は plan どおり、上限に達した Run は Decision を出せる state なら終了でき、ほかの state では `halt_run` で止められること
- ST-32 / 32a のローカルの値（8.3 MB、記録のみ。合格とはみなさない）: commit p95 0.062〜0.067 秒、load 0.029〜0.033 秒、同時 load 0.073〜0.075 秒。判定は CI の ST-32b
- plan との差: なし。plan.md の SHA-256 は `b785f5ff…` のまま。`delivery_runtime.py` / `run_state.py` は `4350e420` と差分なし。main は `79a03f1f` のまま
- 未完了: ST-32b と CI（第 3 便）、Linux での ST-55 の確認、保存データの棚卸し、`project_run_evidence` の生の `TypeError` 2 件

## 2026-12-26 14:53 JST 実装 第 2 便の前半（便 2A、store の変更 A1〜A5）

便 2B の節を除き、以下の過去記録に優先する。`27adf94e` で測定。「未完了」の行はこの時点のもの。

| 項目 | commit | 結果 | 変異確認 |
|---|---|---|---|
| A1 lock 作成の競合（ST-55 / 55a） | `3be4170e` | `ENOENT` のときだけ期限内で再試行。Linux は未確認 | 5/5 |
| A2 書く前の検査（ST-54〜54d / 57 / 64a） | `7913646b` | JSON 値・往復・入れ子 12・整数の範囲を create / commit / conflict で検査 | 14/14 |
| A3 1 commit の上限（ST-62a / 62b / 64 / 64b〜64d） | `fcd35fd0` | 8,192 要素・2 MiB。計算し直した最大の終了 Decision は 5,349 要素で plan と一致 | 11/11 |
| A4 引数の結果（ST-62 / 65 / 65a / 66〜66b） | `c33f62ab` | 不正な引数は宣言済みの結果だけを返す | 13/13 |
| A5 schema "4" と増分 API（ST-52 / 52a〜52j / 30f / 58、ST-59b の残り、ST-53c の schema 4 部分） | `27adf94e` | load は `resume_stream` に event 数を渡し、commit と conflict は `append_event` を使う | 28/28 |

- テスト: `test_run_store` 132（33.1 秒。着手前は 85 件・17.9 秒）、`test_incremental` 29、`test_delivery_v2` 86 がすべて OK
- ST-32 / 32a のローカルの値（8.3 MB、記録のみ。合格とはみなさない）: commit p95 0.061 秒、load 0.030 秒、同時 load 0.073 秒。判定は CI の ST-32b
- 第 1 便に書いた `commit` の生の `TypeError` 2 件は、store が増分 API に移って `ValidationRejected` になった（`test_former_raw_type_errors_are_rejected`）。`validate_stream` を直接使う `project_run_evidence` の 2 件は**未修正**
- plan で決まっておらず、ここで決めた扱い: (1) snapshot を読めないときと想定外のファイルは理由コードなし。未知のキー・schema・`run_id`・`snapshot_ref` の不一致は `encoding` (2) tail の bytes は、prefix の後の区切りより後ろから `]` の手前まで (3) ST-64a の下限は自由記述のフィールドだけで確認（`test-cases.md` に記載）
- 未完了: ST-52k、ST-56 系、ST-60 系、ST-30e の要素数、ST-63（便 2B）、ST-32b と CI（第 3 便）、Linux での確認、保存データの棚卸し。**終了の保証は、ST-60 系・ST-30e・ST-30f・ST-56b がすべて通るまで主張しない**
- plan.md の SHA-256 は `b785f5ff…` のまま。`delivery_runtime.py` / `run_state.py` は `4350e420` と差分なし。main は `79a03f1f` のまま

### 便 2A の追補（2026-12-26 16:09、`f0c2256e` の独立レビューへの対応、テストと記録のみ）

- 製品コードは変更なし。検査を外しても通っていた箇所にテストを足した: ST-12、ST-28e / 44a、ST-52a、ST-65a、ST-54 (b)。変異 12 件をすべて検出。`test_run_store` は 136 件 OK
- **ST-54 の訂正**: `7913646b` で確かめたのは (a) だけで、(b)（checkpoint が前進する commit）はこの追補で確かめた
- **ST-64b の範囲**: 「既存のテストが書く event」は、`test_delivery_v2` が検証に渡す stream と golden vector に限る。`test_run_store` が書く event は対象に入っていない
- ST-52a の改変の例は、現在の `validator_ref` と `/0` の両方で拒否を確認した。例外は ST-52j（別の envelope の境界を指す `prefix_len`）で、`/0` では checkpoint を使わず全体を検証して読み込む
- 残存リスク:
  - ハッシュを再計算して prefix を改変すると、`1e400` が `inf` として読める（plan の Trust limit の範囲）
  - 呼び出し元のスタックが再帰の上限に近いと、書き込み側で生の `RecursionError` か `ValidationRejected` になる。snapshot と marker は変わらない（変更前からの挙動）

## 2026-12-26 JST 実装 第 1 便（main の取り込みと #1391 側の変更）

第 2 便の節を除き、以下の過去記録に優先する。

- C-3: APPROVED（Human、`approvals/c3.json`、2026-12-25T06:43:57Z）。`plan_hash` と plan.md の SHA-256 `b785f5ff…` の一致を再開時に照合した
- 取り込んだ main: `d40d3104`（merge `bd41390a`）の後に、`79a03f1f7880f211c648110752ab9cc861986b5e`（#1785 / #1786、merge `32f39120`）。衝突なし。**実装の base は `79a03f1f7880f211c648110752ab9cc861986b5e`**

### Preflight（merge `32f39120` で確認）

| 項目 | 結果 |
|---|---|
| #1391 の binding・rebinding・projection | plan と一致。`plan_contract_bound` で segment の binding が切り替わり、`harness_manifest_ref` は固定。`project_run_evidence` は `validate_stream` を使う。ST-06 / 07 / 43 / 43a / 43b のテストは PASS |
| #1391 の増分 API | `resume_stream` / `append_event` / `VALIDATOR_REF`（`run-event-validator/1`）が main にある。/2 は未使用 |
| #1393 PF-5 の値 | `limits.py` は `MAX_INPUT_REFS` 256、`MAX_REQUIRED_VERIFIERS` 16、`MAX_REF_CHARS` 71、`MAX_DECISION_EVENT_BYTES` 27,042。TASK-1393 plan（PF-5）と `decision_engine.py` の import も同じ値。`test_limits.py` 7 件 PASS |
| #1393 S1 の版への依存 | なし。`decision_engine.py` は `run_event` を import せず、テストは `finalize_event` / `validate_stream` だけを使い、`VALIDATOR_REF` も状態 event も参照しない。`VALIDATOR_REF` を進めても許可範囲の外の変更は要らない |
| #1329 の範囲（before = base `79a03f1f`、branch = merge `32f39120`） | M-1: 変化なし（`schemas/` に該当なし）。M-2: `scripts/ai-loop-v2` のみで変化なし。M-3: branch で増えるのは `run_store.py` と `test_run_store.py`。**semantic invalidation は YES**（RunEvent 契約と永続化を変える） |
| 保存データの棚卸し | **未完了**。コード上の利用元: `run_store.py` は `test_run_store.py` だけ、旧 `DurableRunStore` は `delivery_runtime.py` とテストだけで、preview（`try_delivery.py`）は一時ディレクトリだけを使う。tracked な保存データは 0 件。repo の外の `runtime_root` は調べていない（広い範囲の検索は許可されなかった）ので、有無は不明。plan Preflight 4 のとおり、隔離したテストは進めてよく、**テスト以外での利用と rollout は不可** |

merge 後のテスト: `test_incremental` 14、`test_delivery_v2` 86、`test_decision_engine` 76、`test_ratchet` 49、`test_integration_shadow` 2 は OK。`test_run_store` は 80 件中 1 件 FAIL（ST-32a、同時 load の p95 0.252 秒 > 0.2 秒、ローカル）。store の変更前なので想定どおりの未達。

### 第 1 便の結果（`984ffc4f` で測定）

| 項目 | commit | 結果 |
|---|---|---|
| `VALIDATOR_REF` /2 と golden vector（ST-53a / 53b） | `cde47aac` | main `79a03f1f` の /1 を直接読み込み、同じ event で比較。遷移と 4 トークン conflict は /1 で拒否・/2 で受理、旧 conflict は逆。新旧混在は両方で拒否。既存 3 vector は不変。履歴検査の fixture は live の版から独立させた |
| `resume_stream(adopt_prefix=)`（ST-59 / 59a） | `c39a6329` | `test_delivery_v2` が検証に渡す全 stream と golden vector で、結果・エラー・stage が既定と同じ。複製を省くのは prefix だけ |
| ST-59b | `c39a6329` | **一部のみ**。返り値や draft を変えても再読込とファイルに影響しないこと、`StateConflict` が Snapshot を持たないことを確認。`run_store.py` から `True` を渡す部分と版不一致の部分は、schema 4 が前提なので第 2 便 |
| 配列・オブジェクトの明示的な拒否（ST-61） | `33ea84d5` | 列挙された全フィールドで `EventContractError` / `ValidationRejected`。正しい値・未知の文字列・`null` の結果は /1 と同じ。拒否の vector を 10 件追加 |
| ST-53c | `984ffc4f` | **一部のみ**。未対応の schema・余分なキーは拒否し、ファイルを置き換えない。schema 4 の部分（ST-52d / 52k）は第 2 便。棚卸しは未完了 |
| ST-53d | — | `delivery_runtime.py` / `run_state.py` は `4350e420` と差分なし。4 トークンは `test_stale_cas_fails_closed` が確認。TA-87 / TA-93 PASS（期待値の変更なし） |
| ST-53e / 53f | `984ffc4f` | PASS |

- テスト: `test_run_store` 85、`test_incremental` 25、`test_delivery_v2` 86、`test_decision_engine` 76、`test_limits` 7、`test_ratchet` 49、`test_integration_shadow` 2 がすべて OK。TA-70 / 87 / 93 / 122 / 123 / 1393 は PASS。`validator_vectors.py`（base `79a03f1f`）は exit 0
- 変異確認: 複製した作業ツリーで 41 件を注入し、すべて検出
- ST-32a はこの時点のローカル計測では 0.154 秒で通ったが、同じ store のコードで直前に 0.252 秒で落ちている。**合格とはみなさない**（判定は CI の ST-32b）
- plan との差: なし。plan.md の SHA-256 は `b785f5ff…` のまま
- **残っている漏れ（ST-61 の一覧の外、未修正）**: `commit` で次の 2 つは今も生の `TypeError` になる。(1) `failure.evidence_refs` の要素が配列かオブジェクト (2) verification の `verifier_id` が配列かオブジェクトの Run で `MERGE_READY` を出す。`resume_stream` / `append_event` では (2) は契約エラーになる。承認された plan はフィールドを列挙しているので広げなかった。第 2 便で store が増分 API に移ると解消する見込みだが、未確認
  - `validate_stream` を直接使う `project_run_evidence` でも、(1) と (2) は `invalid` にならず生の `TypeError` になる（配列・オブジェクトの両方で実測）。こちらは store の変更では解消しない

### 第 1 便の追補（`0c31eaea` の独立レビューへの対応、テストのみ）

- ST-59: 拒否の stream を追加（terminal 後の event、`event_ref` の重複、evidence ref の重複、存在しない・後から現れる decision input、`MERGE_READY` での配列の `verifier_id`、`UnicodeError` と `RecursionError` の変換）。`adopt_prefix` の有無で理由・stage・元の例外が同じ
- ST-53b: `accepted` / `canonical_hex` / `digest` を 1 つずつ変えた履歴、bytes と digest を壊した vector、/9 と /10 の比較を追加
- ST-61: `stop_reasons` と `verdicts` の 2 番目の要素が配列・オブジェクトの場合を、#1391 の API と `commit` に追加
- 変異確認: scratchpad の clone で 17 件を注入。追補前のテストはすべて見逃し、追補後はすべて検出
- テスト: `test_incremental` 29、`test_delivery_v2` 86 が OK。`test_run_store` は 85 件中 1 件 FAIL（ST-32a、ローカル、8.3 MB の形で commit p95 0.304 秒・同時 load p95 0.290 秒 > 0.2 秒）。store の変更前の既知の未達で、他の 84 件は OK。製品コードと vector は変更なし

## 2026-12-24 JST 4 回目の改訂（`77cfa65f` の独立レビューの反映）

plan 一式だけを変更した。Human C-3 は未発行で、実装・main の取り込みは未実施。以下の過去記録に優先する。

- plan.md の SHA-256: `b785f5ff44fed6bc514ad86c5b871af278879af2a0fe1cc8d437f856aef329d6`（この改訂のコミット時点）。以前のハッシュ（`1e0a776b…` ほか）は使わない
- Human の承認（2026-12-24「y、6 件を直して push して」）: 指摘 6 件の文書修正と PR ブランチへの push だけ。C-3・実装・PR へのコメント・merge は未承認
- 反映: R-220〜R-225（`review-external.md` "Independent review of `77cfa65f`"）。設計・上限・200 ms は変えていない。性能の再計測はしていない
- 分類: 普通の値だけの大きな commit（2 MiB の長い文字列、sha256 の参照 + 長い文字列で両方の上限）と、ST-32b の行の残りの計測を「合否あり」にした。形の数は「合否あり」が履歴 11・commit 4、「記録のみ」が履歴 9・commit 4
- **「合否あり」の形も CI で不合格になる可能性がある**（R-221）: 147 ms は 20 回の最小値からの換算。混んだ機械での load の p95 は、同じ換算で約 267〜302 ms
- ST-32b の計測は最大約 922 秒（合否あり 600 秒、記録のみ 322 秒）で、CI ジョブの 10 分の制限を超える（R-223）
- この改訂の CI と独立レビューは未実施

Human の確認が要る点は plan.md「For the Human at C-3」の 9 件（`INDEX.md` に要約）。

次: 新しいハッシュで Human C-3。その前に独立レビューを行うかは Human かオーガナイザーが決める。

## 2026-12-24 JST 3 回目の改訂（200 ms の合否の範囲、履歴）

plan 一式だけを変更した。Human C-3 は未発行で、実装・main の取り込みは未実施。4 回目の改訂の節を除き、以下の過去記録に優先する。

- plan.md の SHA-256: `1e0a776b1f81172ce42cbc07b483ef3dbff05fc7852b9e3e30902557922516e1`（この改訂のコミット時点）。以前のハッシュ（`3df0a18b…` ほか）は使わない
- Human 決定（2026-12-24「限定してよい」）: 200 ms の合否は、実際に使う形の満杯の履歴で判定する。特殊な形も CI で測って記録するが、合否には使わない。**最初の依頼「最悪条件を固定して測る」の範囲を狭める決定**。200 ms、8 MiB、整合性の検証、入力の上限は変えない。C-3・実装は未承認
- 再レビュー（2026-12-24、head `7a3c01d6`）: 設計・反例の両レーン。L-4 / L-5 の本文も届き、R-201 を閉じた
- 反映: R-202〜R-219（`review-external.md` "Third re-review before C-3"）。根拠は `evidence/node-bound/summary.md` §11〜§13（ローカル計測）
- 計測: 「合否あり」の形はすべて換算 200 ms 未満（load 最大 147 ms、commit 最大 102 ms）。「記録のみ」の形は load 約 320 ms、commit 約 305 ms の見込み
- ST-32b の計測は最大約 659 秒で、CI ジョブの 10 分の制限を超える（R-219）。回数も形も削っていない
- この改訂の CI と独立レビューは未実施

Human の確認が要る点は plan.md「For the Human at C-3」の 9 件（`INDEX.md` に要約）。

次: 新しいハッシュで Human C-3。その前に独立レビューを行うかは Human かオーガナイザーが決める。

## 2026-12-24 JST 2 回目の改訂（入力の上限、終了か停止かの方針、履歴）

plan 一式だけを変更した。Human C-3 は未発行で、実装・main の取り込みは未実施。3 回目の改訂の節を除き、以下の過去記録に優先する。

- plan.md の SHA-256: `3df0a18befd6853f527800ce8c23af40ed470e80a4197f5f7dda0507de277e6e`（この改訂のコミット時点）。以前のハッシュ（`699e1227…` ほか）は使わない
- Human 決定（2026-12-24「推奨案で改訂」）: (1) 入れ子 12 段、1 回の commit は 8,192 要素・2 MiB、整数は 64 bit の範囲。(2) 終了の Decision を出せない state で容量が尽きたら `halt_run` で止める。C-3・実装は未承認
- 再レビュー（2026-12-24）: 設計・反例の両レーン。**設計レーンの L-4 / L-5 は本文が届かず、未判断・未反映**（R-201）
- 反映: R-186〜R-200（`review-external.md` "Second re-review before C-3"）。根拠は `evidence/node-bound/summary.md` §8〜§10（ローカル計測）
- **200 ms を超える見込みの形が残る**（R-192）: 要素数と bytes を両方上限まで使う commit が 203〜246 ms、深さ 12 のキーや鎖とエスケープの多い文字列で埋めた履歴の load が 203〜212 ms。上限の値は変えず、Human の確認事項にした
- この改訂の CI と独立レビューは未実施

Human の確認が要る点は plan.md「For the Human at C-3」の 9 件（`INDEX.md` に要約）。

次: L-4 / L-5 の確認 → 新しいハッシュで Human C-3。

## 2026-12-24 JST 改訂（案 A + B と再レビューの反映、履歴）

plan 一式だけを変更した。Human C-3 は未発行で、実装・main の取り込みは未実施。2 回目の改訂の節を除き、以下の過去記録に優先する。

- plan.md の SHA-256: `699e12272547019ba902d57ab5e492303a3ee60ba1f673e88ea932ebc1f97e06`（この改訂のコミット時点）。以前のハッシュ（`9cc5d366…` ほか）は使わない
- Human 決定（2026-12-23）: 案 A + B。plan 一式の改訂と push、案 B の変更（`run_event.py`、#1391 の担当）を #1672 の範囲に含めることを承認。C-3・実装・PR 本文の変更・merge は未承認
- 再レビュー（2026-12-23）: **反例レーンのみ有効。設計レーンは読み取り制限で未実施**
- 反映: R-175〜R-185（`review-external.md` "Re-review before C-3"）。R-175 の修正案「証拠 1 件分を一律に足す」は、試作で足りないと分かったので採らず、終了までの手数で予約する形にした。根拠は `evidence/node-bound/summary.md` §5〜§7（ローカル計測）
- この改訂の CI は未確認

Human の確認が要る点は plan.md「For the Human at C-3」の 6 件（`INDEX.md` に要約）。

次: 両レーンの独立再レビュー（新しい失敗クラスが 2 件あり未収束）→ 新しいハッシュで Human C-3。

## 2026-12-23 JST 改訂（独立レビューの反映）

plan 一式だけを変更した。Human C-3 は未発行で、実装・main の取り込みは未実施。2026-12-24 の節を除き、以下の過去記録に優先する。

- plan.md の SHA-256: `9cc5d366906dc652e25c626fe8eb520d662654ef9b785038ccee2f406e07a1bb`（この改訂のコミット時点）。以前のハッシュ（`72500c18…`、`d635144b…`）は使わない
- Human 決定（2026-12-22）: 案 A。1 Run の要素数に上限（`MAX_SNAPSHOT_NODES`、暫定 65,536）を加える。200 ms と 8 MiB は変えない。#1391 の追加の契約変更（案 B）はしない
- 反映: R-162〜R-174（`review-external.md` "Independent review before C-3"）。両レーンの指摘で不採用はなし。根拠の要約は `evidence/node-bound/summary.md`（ローカル計測）
- 前の CI: run 48598825956（head `4350e420`）の job「plangate CLI tests (main)」は failure（2026-12-10T16:55:36Z〜17:02:29Z、6 分 53 秒）、「plangate CLI tests (ta-61)」は success。この改訂の CI は未確認

Human の確認が要る点:

- **R-165**: 暫定 65,536 は、CI で同時 load が 200 ms を超える見込みが高い（換算 208〜241 ms、混雑したローカル計測）。未達なら plan どおり Human に戻す
- **R-164**: inputs 256 件の Decision が続く Run は、最大 199 周（約 400 events）で止まる。値は広げていない
- **R-174**: ST-32b の計測表が CI ジョブの 10 分制限に収まらない可能性がある。制限の変更は HO パス（workflow）なので Human が行う

次: この改訂の独立再レビュー（新しい失敗クラスが 3 件あり未収束）→ 新しいハッシュで Human C-3。

## 2026-12-19 JST 再承認候補

Replan B と Q-2(b) の方針を反映。Human C-3 は未発行。2026-12-23 の節を除き、以下の過去記録に優先する。計画のみを変更し main の取り込み・実装は未実施。

- #1735 は main `e987fec8` に反映済み。#1672 の実装基準は `4350e420`。差分の重複は run_event.py。隔離コピーの100件成功は TA-122 の性能合格を示さない。
- [旧 head の CI](https://github.com/s977043/PlanGate/actions/runs/48598825956/job/149338955626) は 8,309,226 bytes で commit 296 ms・同時 load 379 ms、基準は各 p95 200 ms。ST-32b は統合後に測る。
- 状態イベントの受理条件変更を /1 の既存3ベクトルだけでは検出できない。ST-53a〜e と ST-52 系を参照。旧データ利用状況は未確認。
- 旧 plan_hash は再利用しない。新しい plan.md の SHA-256 に対する Human 発行の承認と Preflight が必要。

### 今回の独立レビュー（計画のみ）

- R1 設計・反例の2レーン。隔離試験と実データ利用の境界、検出対象、旧ストアの比較元、契約参照の供給元、再束縛なしの遷移を明記した。
- R2 両レーンで前回指摘の解消を確認。新たな重大指摘なし。残った ST-53 の参照範囲を a〜e に統一した。簡易セルフチェックはテスト ID の重複・不足、文書間の対応とコードフェンスを確認。実装・性能合格・Human 承認は含まない。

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
| 2026-12-08 10:00 | verify（L-0 / V-1） | `abceb924` の CI（run 47752079107）で ta-61 TC-12 が TA-122 の stage-1 rc=1 を検出。ST-32 の Replan trigger 候補として Q-3 を起票し停止（下記） |
| 2026-12-09 01:17 | verify（L-0 / V-1） | Q-3 Human 決定 (a)。TA-122 は harness（逐次）でのみ ST-32 / 32a を判定し、standalone（ta-61 の並行再実行）では計測・出力のみ。閾値 0.2 秒は不変 |
| 2026-12-09 04:08 | BLOCKED | Q-3 を (c) Replan に再決定。原因を計測し `replan-proposal.md` を作成（推奨 B: compaction / checkpoint）。`blocker`: ST-32 が逐次実行でも閾値超過 / `owner`: human（C-3 再承認）/ `unblock_condition`: Replan 後の C-3 APPROVED |
| 2026-12-10 11:28 | plan | Replan 案 B を Human が選択（2026-12-09、下記「Human 決定」）。試作で実測 → plan 反映 → C-2 → 簡易 C-1 へ |
| 2026-12-11 01:54 | C-3 待ち | Replan B の C-2 R5（新クラス 1、レーン判定が割れ安全側で新扱い）→ 是正 → R6（両レーン新クラス 0）で収束。是正漏れ R-154〜R-161 を反映。簡易 C-1 は **PASS with WARN**。Human による `approvals/c3.json` の発行待ち（plan.md sha256 `d635144b…`）。exec は #1391 増分 API が main に入るまで BLOCKED のまま |
| 2026-12-23 23:15 | plan | C-3 前の独立レビュー（2026-12-22、High 3 件）と Human 決定（案 A）を反映（R-162〜R-174）。簡易 C-1 は **PASS with WARN**。独立再レビュー待ち |
| 2026-12-24 07:05 | plan | 案 A + B（Human 決定 2026-12-23）と再レビュー（反例レーンのみ有効）の指摘を反映（R-175〜R-185）。簡易 C-1 は **PASS with WARN**。両レーンの独立再レビュー待ち |
| 2026-12-24 08:00 | C-3 待ち | 両レーンの再レビューと Human 決定（入力の上限、`halt_run` での停止）を反映（R-186〜R-201）。簡易 C-1 は **PASS with WARN**。Human の確認事項 9 件、L-4 / L-5 は本文待ち |
| 2026-12-24 09:50 | C-3 待ち | 200 ms の合否の範囲を狭める Human 決定と、両レーンの再レビューの指摘を反映（R-202〜R-219）。R-201 は完了。簡易 C-1 は **PASS with WARN**。Human の確認事項 9 件 |
| 2026-12-24 15:02 | C-3 待ち | `77cfa65f` の独立レビューの指摘 6 件を反映（R-220〜R-225）。簡易 C-1 は **PASS with WARN**。Human の確認事項 9 件 |
| 2026-12-26 12:21 | exec | C-3 APPROVED（Human、2026-12-25T06:43:57Z）を照合し、main `79a03f1f` を merge。第 1 便（#1391 側の変更）に着手 |
| 2026-12-26 12:33 | exec | 第 1 便の実装とローカル検証が完了（`984ffc4f`）。push 前の差分照合待ち。ST-59b と ST-53c の schema 4 部分は第 2 便 |
| 2026-12-26 16:24 | exec | 第 2 便（便 2A `27adf94e`、便 2B `1d3e325a`）の実装とローカル検証が完了。push 前の差分照合待ち。ST-32b と CI は第 3 便 |
| 2026-12-26 18:19 | exec | 第 3 便（C0〜C5、`c240c7cf` まで）の計測コードと手元の試走が完了。ST-32b は CI 未実施。独立レビュー待ち（push 前） |
| 2026-12-26 19:24 | exec | 第 3 便の追補（`adaec254`、計測コードの守り）が完了。ST-32b は CI 未実施。確認待ち（push 前） |
| 2026-12-27 18:36 | verify（L-0 / V-1〜V-4） | `10393f48` の CI で ST-32b が合格。65,536 を確定し、ST-32 / 32a の BLOCKED を解除 |
| 2026-12-27 18:50 | verify（L-0 / V-1〜V-4） | 最終レビュー（critical / major 0）と CI の証拠を記録し、`handoff.md` を draft で作成。V-1 は **条件付き PASS**。settings のタスクロックが FAIL |
| 2026-12-27 19:10 | verify（L-0 / V-1〜V-4） | handoff と PR 本文の独立レビュー（major 3、minor 4）を反映。V-1 の判定は変わらない |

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

- **Q-2(b) 決定済み**。#1672 は暫定 adapter と run_state.py を維持。移行は #1395 の別 PR に分離。
- ST-32 は CI の実測待ち（未達なら Replan trigger として停止）→ 2026-12-27 に合格（先頭の節）
- **Q-3（ST-32 / 32a、2026-12-08）**: CI run 47752079107（head `abceb924`、merge ref）の `plangate CLI tests` は 1772 passed / 1 failed。失敗は ta-61 の `TC-12: ta-122-ai-loop-v2-run-store stage-1 classification failed — rc=1 is neither 0 nor 3`（ログ 1787 行）。
  - **事実**: 通常の extras 実行（逐次、ログ 739〜799 行）では TA-122 は 80 件 PASS。ただし境界（8,309,226 bytes）の `ST-32 concurrent load p95=0.200s` で閾値 0.2 秒と余裕ゼロ（commit 0.172 秒、load 0.100 秒）。ta-61 の stage-1 は TA-122 を他の TA と `xargs -P` で並行に再実行し、その出力（`out1`）はログに出ないため、**落ちたテスト名はログでは特定できない**。
  - **手元の対照**: stage-1 と同じ env（`PG_EXTRA_CONTRACT_PROBE=` / `PG_EXTRA_CONTRACT_TARGET=`）で TA-122 を単独実行すると rc=0（80 件 OK、境界の同時 load p95 0.176 秒）。性能以外で rc=1 になる経路は見つからなかった。→ **主因は ST-32 の閾値超過と推定（未確定）**。
  - **契約**: plan「Size and cost bound」は「CI runner での境界の commit latency、閾値は fixture で確定（暫定 p95 ≤ 200 ms）。未達は Replan trigger（compaction / WAL slice）であって境界を緩める理由ではない」、同時 reader の load も未達なら Replan trigger（共有 read lock 等）。守るものは「1 Run が上限まで育っても commit / load が実用範囲に収まること」で、測定対象は**単独の CI runner 上の実装**であり、他テストと並行する負荷下の値は前提に無い。
  - **選択肢**（plan.md は編集しない。どれも Human 判断）:
    - (a) **計測と判定の分離**: TA-122 では ST-32 を計測・出力のみとし、判定は専用の逐次実行（extras の通常実行、または別ジョブ）で行う。並行実行下の rc から外れる。閾値は不変
    - (b) **ST-32 だけ ta-61 の exclusive（逐次）枠に入れる**: ta-61 の `_T61_EXCLUSIVE` は HO 外だが、他 TA と共有の仕組みを変える。閾値は不変
    - (c) **Replan trigger として扱う**: 逐次実行でも p95 0.200 秒と余裕が無いことを未達とみなし、plan の Replan（共有 read lock / compaction / WAL slice）に進む。C-3 の再承認が要る
    - (d) **閾値を根拠付きで確定し直す**: plan は「閾値は fixture で確定」としており 200 ms は暫定。CI runner の実測分布から値を定め、Human 決定として記録（緩和と区別するため根拠と分布を残す）
  - **推奨**: (a)。理由: plan の測定対象（単独 runner）と ta-61 の並行再実行は前提が異なり、閾値を動かさずに CI の判定を契約どおりにできる。ただし逐次実行でも余裕ゼロなので、(c)/(d) の判断は別途要る
  - **2026-12-08 追記（run 48036884534、head `78087b7f`、1841 passed / 2 failed）**: 今回は**逐次の extras 実行でも ST-32 が未達**（ログ 907〜922 行。境界 8,309,226 bytes で `commit` p95 = 0.263 秒〔20 サンプルすべて 0.236〜0.264 秒〕、`concurrent load` p95 = 0.300 秒。`load` 単独は 0.139 秒）。ta-61 TC-12 の rc=1 も再発（1885 行）。並行負荷だけでは説明できず、**plan の Replan trigger（CI runner で境界の commit / 同時 load が p95 200 ms 未達）に該当**する。上の推奨 (a) は撤回し、(c) Replan か (d) 閾値の確定し直しの判断を仰ぐ。閾値は変更していない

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

- **Replan = B（compaction / checkpoint）**（2026-12-09 決定、2026-12-10 11:28 記録）: ユーザーの言葉 "Bで再承認します"。`replan-proposal.md` §6 の残りの論点は推奨どおり: strict load の保証範囲の縮小を受け入れる / #1391 に増分検証 API を依頼する（`run_event.py` は編集せず依頼文案のみ。投稿は Human）/ C-2 は設計妥当性レーン + 敵対レーンの 2 ラウンド以上 / `89caa6ea` は残す。c3.json は Human が確定後の plan_hash で発行する
- **Q-3 = (c) Replan に再決定**（2026-12-09 04:08 記録）: ユーザーの言葉 "(c) Replan で進める"。
  - (a) を取り下げた理由: (a) の前提は「逐次実行なら閾値内」だったが、run 48036884534 で逐次実行でも commit p95 0.263 秒・同時 load p95 0.300 秒（run 48104271679 でも 0.292 / 0.296 秒）と閾値 0.2 秒を超えた。plan の Replan trigger に該当する
  - 原因の内訳と候補（A shared read lock / B compaction / C WAL slice）、推奨（B）は `replan-proposal.md`。主因は全件再検証の CPU（commit で全 event の検証が 2 回）で、fsync は約 15%、ロック待ちは単独ではほぼゼロ
  - `89caa6ea` の (a) 実装は revert せず残す（扱いは提案 §5）。plan.md / todo.md / test-cases.md は C-3 判断後まで編集しない
- **Q-3 = (a)**（2026-12-09 01:17 記録、同日 (c) に再決定）: ユーザーの言葉 "(a) で進める"。
  - 実装: TA-122 は harness mode（`tests/run-tests.sh` の逐次 extras 実行）で `RUN_STORE_PERF_GATE=1`、standalone（ta-61 stage-1 / stage-2 の並行再実行を含む）で `RUN_STORE_PERF_GATE=0` を `test_run_store.py` に渡す。`0` のときは p95 を `[measure-only]` 付きで出力し assert しない。env 未設定の直接実行は判定する（安全側）。閾値 `PERF_P95_SECONDS = 0.2` と plan.md は不変。HO パスは触っていない
  - 変異注入（`PERF_P95_SECONDS` を一時的に 0.0001 秒へ。戻し済み）: harness mode を模した source 実行では ST-32 の 6 subTest が FAIL・`fail=1`（判定が残る）。ta-61 stage-1 と同じ env の standalone では 80 件 OK・rc=0（計測のみ）
  - 残課題: 2026-12-08 の run 48036884534 では逐次実行でも未達（commit p95 0.263 秒・同時 load 0.300 秒）。(a) は CI の判定を契約どおり逐次に寄せるだけで、未達そのものは解消しない。(c) Replan / (d) 閾値の確定し直しは今回行わず、未解決として残す
- **Q-1 = (a)**（2026-12-04）: ST-25 / ST-26 の正式な検査は TA-93 内の専用走査とし、Model B で追加するモジュールはすべて走査対象に足す。**plan「Implementation placement and static coverage」からの乖離**（plan は既存 checker の拡張または既存走査ディレクトリへの配置を求めていた）。plan.md は編集しない。`decision-log.jsonl` に記録

## 残タスク

- [x] 独立レビュー指摘の是正（major 1 / minor 2〜5 の塞げる部分）
- [x] Q-1 の決定
- [x] todo RED/GREEN: strict loader 〜 concurrency（`run_store.py`）
- [x] Q-3 の決定（(a)、2026-12-09）と実装
- [x] ST-32 / 32a の逐次実行での未達 — **解除**（2026-12-27、`10393f48` の CI で合格。C-3 は 2026-12-25 に APPROVED）。以前の記録: BLOCKED（Q-3 = (c) Replan。`blocker` CI 逐次実行で commit p95 0.263〜0.292 秒・同時 load 0.296〜0.300 秒 / `owner` human（C-3 再承認）/ `unblock_condition` `replan-proposal.md` の案を反映した plan の C-3 APPROVED）
- [x] Q-2(b) 分離決定。移行自体は #1395 で未実施。
- [x] handoff.md（残存脅威モデルの明記を含む。P4）。draft。settings のタスクロックが解けるまで完了扱いにしない
- [ ] リポジトリの外の保存データの棚卸し

## 2026-12-07 再検証

- Draft PR #1672 の旧 head `fabef4ab` の CLI は TA-93 成功後、TA-94 で 10 分のジョブ制限に達して中断。TA-122 の CI 判定はこの実行から得られない。main `b2f63fa0` を取り込んで再計測する。
- Model B の snapshot writer、envelope 由来 CAS position、厳密 fold は実装済み。厳密 load で配列を渡した envelope kind / event type と孤立サロゲートを `SnapshotInvalid` に揃えた。修正前の例外漏れを RED で確認。
- ST-48d の同時 halt と ST-32a の同時 reader を追加。ローカル TA-122 は 76 件 PASS、skip 0。ST-32 p95 は commit 0.095s、load 0.040s、同時 load 0.077s（各 20 サンプル、ローカルのみ）。CI runner の受入は引き続き確認する。
- 2026-12-07 時点では Q-2 は未決。2026-12-19 に (b) を選択。

### 12-07 のフォローアップ独立レビュー

- Decision 後の通常イベントを共通 fold で拒否し、禁止された draft top-level キーは CAS 前に拒否。stale token との組でも snapshot を変更しない。
- terminal reserve は共有の 27,042 byte を維持し、snapshot への transaction wrapper と区切り 30 byte を加算。最大サイズ terminal を予約枠ちょうどでコミットできることを確認。
- halt / pending marker の不正型・過深 JSON を停止クラスに分類し、ST-25 の低水準書き込み正対照を追加。
- 性能計測値をテスト行の完了後に出力して TA-122 の名指し照合を維持。TA-122 は 80 件 PASS。8,309,226-byte snapshot のローカル p95 は commit 0.148s、単独 load 0.072s、同時 load 0.161s（各 20）。CI runner での再検証は未了。
