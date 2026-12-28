---
task_id: TASK-1392
artifact_type: handoff
schema_version: 1
status: final
issued_at: 2026-12-28
issued_at_commit: f23c9b2148c0190f62a9a9f072ab611f49151743
author: implementer
v1_release: ""
---

# TASK-1392 Handoff

> 測定値は、断りがなければ `issued_at_commit`（CI で測った head）の時点のもの。その後に変えたのは `docs/working/TASK-1392/` の文書と証拠だけ。
> **経緯**: event の上限が 2,048 のとき、ST-32b は CI の 1 回目が合格、2 回目が不合格だった（2026-12-27）。plan を改訂し、C-3 の承認（2026-12-28）の後に上限を 1,024 に下げて実装し直し、CI で 2 回とも合格して値を確定した。確定の後の 1 回も合格。
> settings のタスクロックは解消した（`bin/plangate doctor --check-settings` がこの worktree で PASS、2026-12-28 12:00）。

## メタ情報

```yaml
task: TASK-1392
related_issue: https://github.com/s977043/PlanGate/issues/1392
author: implementer
issued_at: 2026-12-28
issued_at_commit: f23c9b2148c0190f62a9a9f072ab611f49151743
v1_release: ""
```

## 1. 要件適合確認結果

基準は `pbi-input.md` の Goal / Responsibility と、`plan.md` の Exit evidence。

| 受入基準 | 判定 | 根拠 |
|---|---|---|
| 同じ `runtime_root` では、同じトークンの commit は 1 つだけ成功する | PASS | ST-02〜05a、ST-21 系 |
| state と event の片方だけが残らない。途中で落ちても旧か新の完全な snapshot になる | PASS | ST-18 / 19 系、ST-31、ST-52e。確かめたのはプロセスの crash だけ（§2） |
| 壊れた snapshot・未知のキー・不正な遷移を load で拒否する | PASS | ST-12〜17a、ST-28 系、ST-33〜38、ST-51 |
| event の意味論を #1391 から使い、複製しない。merge / promotion の処理を持たない | PASS | ST-25、ST-26、`StaticBoundaryTests` |
| #1391 の検証の変更（`run-event-validator/2`、prefix の複製の省略、`TypeError` の修正） | PASS | ST-53a / 53b / 53e / 53f、ST-59 / 59a、ST-61 |
| 検証済み prefix の checkpoint（schema "4"） | PASS | ST-52 系、ST-30f、ST-58、ST-63 |
| 書いたものは必ず読み戻せる。入力の上限を守る | PASS | ST-54 系、ST-57、ST-62 系、ST-64〜66 系 |
| 上限に達した Run は、Decision を出せる state なら終了でき、ほかの state なら停止できる | PASS | ST-30 系、ST-56 系、ST-60 系（macOS と Linux の CI） |
| lock file を同時に作っても失敗しない | PASS | ST-55 / 55a（macOS と Linux の CI で各 200 回） |
| 合否ありの形で p95 ≤ 200 ms | PASS | ST-32b: event の上限 1,024 で CI 2 回とも 84 群すべて収まった（最大 0.1522 秒 / 0.1264 秒。1 回目は AMD EPYC 7763）。plan「fixing the value」の条件を満たし、値は確定。確定の後の 1 回も合格（最大 0.1597 秒、EPYC 7763）（[evidence](evidence/st32b/README.md)） |
| 暫定ストア（`delivery_runtime.py` / `run_state.py`）を `4350e420` から変えない | PASS | ST-53d: 差分なし、TA-87 / TA-93 PASS。main との差は `run_state.py` だけ（conflict event の型と、引数・専用型の draft・未来の revision の拒否） |
| 保存データの棚卸し（ST-53c / Preflight 4） | **WARN** | リポジトリ内は 0 件。リポジトリの外は未調査 |
| repository 全体のテスト（ST-29） | PASS | `f23c9b21` の CI 16 件すべて成功 |

**総合**: 13 基準中 12 件 PASS、1 件 WARN。**判定は条件付き PASS。V-1 とこの handoff は完了。**

**残る条件**: 保存データの棚卸し（WARN）だけ。終わるまで、テスト以外での利用と rollout は不可。

テストしていない ST: ST-11 は、store が `event_seq` を自分で割り当てるので、到達する入力がない。ST-48l と ST-49a は #1395 の担当。ST-50a は任意で、エラーを注入できるデバイスが要る。

## 2. 既知課題一覧

未対応の critical / major はない。major だった R-238 と R-242 は、この PR で直した。

### 最終レビューと CI で分かったもの

| 課題 | Severity | 状態 | V2 候補か |
|---|---|---|---|
| R-238: event の上限が 2,048 のとき、event 数・要素数・bytes が全部上限の履歴の同時 load が、遅い CPU で 200 ms を超えた | major | **修正済み**。上限を 1,024 に下げ、処理を 3 点速くした（`0e9c00eb`、`77cf58c0`、`ce887e20`）。同じ型の CPU で 0.2131 秒 → 0.1458 秒 / 0.1436 秒（2 回分） | No |
| R-242: `.halt.tmp` だけで停止している Run で、次の `halt_run` が失敗すると、停止が解けていた。以前からの不具合 | major | **修正済み**（`8987e649`、ST-48n）。失敗した `halt_run` は、前からの停止を解かない | No |
| R-226 / R-240: 印が既にあると、`halt_run` が flush せずに成功を返していた | minor | **修正済み**（`8987e649`、ST-48m）。印があっても flush し、失敗なら `RuntimeUnwritable` を返す | No |
| R-227: main への push では直前の push との差だけで計測の要否を決める。取り消された計測や超過の後に、無関係な push が「計測なしの成功」になる。PR では起きない | minor | open。緑だけを証拠にせず、`verdict` 行を確かめる | Yes（workflow は Human が適用） |
| 記録のみの 40 群のうち、確定に使った 2 回で 6 群と 3 群、確定の後の 1 回で 7 群が 200 ms を超えた。最大は、escape-packed non-ASCII keys, dense tail の同時 load 0.3453 秒と、both, keys, heavy history の commit 0.2538 秒（どちらも確定の後の 1 回。ほかの値は [evidence](evidence/st32b/README.md)） | minor | accepted。plan は合否の対象にしていない（R-202）。遅くなるだけで、結果と整合性の検査は同じ。**見つけた形の値で、上限ではない** | No |
| settings のタスクロック | — | **解消済み**（2026-12-28）。Human が `scripts/apply-claude-settings.sh` を実行し、`doctor --check-settings` が PASS。`.claude/settings.json` は git の管理外なので、別の worktree では適用し直す | No |
| `project_run_evidence` で、`failure.evidence_refs` の要素か、`MERGE_READY` を出す Run の `verifier_id` が配列・オブジェクトのとき、生の `TypeError` になる（2 件） | minor | open。承認範囲の外 | Yes |

### テスト以外で使う前に要ること

| 課題 | 状態 |
|---|---|
| リポジトリの外にある `runtime_root`（schema "3" や旧 stream）の棚卸し。schema "3" は読めず、移行手段もない | **未完了。テスト以外での利用と rollout は不可** |
| 主 checkout と linked worktree が同じ lock の範囲になる resolver とそのテスト（P2 / R-103） | 未着手。最初の production adapter の前提 |

### 残存リスク（Human 決定 P4 で受け入れ済みの脅威モデルと、その後の追加）

守るもの: 同じ `runtime_root` で同じトークンの二重確定が起きないこと。成功の応答は flush の後だけに返すこと。永続性が不明な snapshot を、停止させずに返さないこと。

守らないもの:

- **CAS の範囲**: 保証は、同じ `runtime_root` を渡す呼び出しの間だけ。違う root なら両方の commit が成功しうる。この限定なしに「durable CAS」と書かない
- **改ざん**: root に書ける者による snapshot と marker の改変。ハッシュを計算し直して prefix を変えると、`1e400` が `inf` として読まれる
- **クラッシュ**: 実際の OS クラッシュと電源断は未確認。電源断は、デバイスが flush を守る範囲だけ
- **flush エラー**: macOS と Linux 4.13 未満では、別の Run がディレクトリの flush エラーを先に受け取ることがある
- **可用性**: 共有ディレクトリの I/O エラー 1 回で、動いている Run がすべて止まりうる。snapshot を置き換えてから `.pending` の削除が終わるまでに落ちた Run は、データが無事でも Human の確認待ちになる。置き換えの前に落ちた場合は、次の呼び出しが `.pending` を消して続行する。lock を持ったまま固まった処理があると、`halt_run` も `RuntimeBusy` になり続ける
- **root の差し替え**: lock の後に 1 回だけ照合する。その後の移動・差し替えは運用の誤りとして扱う
- **再帰の上限**: 呼び出し元のスタックが上限に近いと、load は `SnapshotInvalid`、書き込みは生の `RecursionError` か `ValidationRejected` になる。snapshot は変わらない
- **`event_ref` の先回り**: 将来の event の `event_ref` を証拠として先に登録すると、その event は拒否される。書き込みの権限が要る
- **検証の版**: golden vector が通らない挙動の変更を版を上げずに出すか、2 つの branch が同じ番号で違う変更を出すと、古い checkpoint を信頼してしまう。守るのは #1391 のレビューと golden vector
- **版の混在**: 1 つの root に違う `VALIDATOR_REF` で書くのは保証の外。版を上げた直後の load と commit は全体の検証になる。終了した Run は書き直せないので、load がずっと遅いまま
- **長い Run**: 256 件の `inputs` を持つ Decision と verification の組は、最大 199 回で要素数の上限に達する（R-164）。1 つの Run に入る event は、終了の Decision の前に 1,023 件まで（1 周 10 event の修理ループなら約 100 周）
- **TASK-1623 の文書の値**: TASK-1623 に残る `MAX_EVENTS_PER_RUN` = 2048 は、TASK-1623 の Q-2 の範囲の記録で、今の上限値（1,024）ではない（R-257）
- **Plan 作成の途中**からは Run を始められない。開始は常に `PLAN_VERIFYING`
- **テストしていないこと**: load の要素数の走査が、上限を超えた時点で止まること（結果は同じで、時間とメモリだけが変わる）
- **計測コード**: `perf_run_store.py` 自身の構文エラーは、終了コードが「超過」と同じ 1 になる。同じファイルを import する `test_run_store` でも検出できる

## 3. V2 候補

| V2 候補 | 理由 | 優先度 | 関連 |
|---|---|---|---|
| `delivery_runtime` をこのストアに切り替える | Q-2(b) で分離済み | High | #1395 |
| Git common-dir の resolver | 最初の production adapter の前提（P2） | High | #1395 |
| R-227: main への push で計測が抜ける場合の扱い | workflow の変更 | Medium | Human が適用 |
| `project_run_evidence` の `TypeError` 2 件 | 承認範囲の外 | Medium | #1391 |
| R-228: 計測コードで、書き込みの経路に対応する `Write` があることを確かめる（1 行） | 今の 124 群では起きていない | Low | — |
| 冪等な再送、WAL、共有 read lock、Plan 作成中の Run、`WAITING_*` | first slice の範囲外 | Low | — |

## 4. 妥協点

| 選択した実装 | 諦めた代替案 | 理由 |
|---|---|---|
| 1 ファイルの snapshot に event だけを保存し、state は導出する（モデル B） | state も保存する複数ファイル方式 | 片方だけ残る状態と、保存値の照合漏れをなくす（R-017） |
| revision + position の CAS | transaction_id による冪等な再送 | 4 ラウンド続けて新しい穴が出た（R-046 / R-049） |
| 永続性が不明なら停止し、Human が確認する | 後の flush の成功で復帰する | 後の成功は、書けていた証拠にならない（R-071 / R-077） |
| 検証済み prefix の checkpoint | 全件の再検証 | 旧実装は CI で commit 0.263〜0.292 秒、同時 load 0.296〜0.300 秒だった。その代わり、prefix の event ごとの検証は commit 時の 1 回だけになる |
| 200 ms の合否を、実際に使う形に限る | 最悪条件でも 200 ms を守る | 特殊な形は上限を下げても収まらない（R-202 / R-203）。**最初の依頼より狭い** |
| 要素数 65,536、1 commit 8,192 要素・2 MiB、入れ子 12 段、整数 64 bit | 上限なし | 時間は bytes より要素数で決まる。以前は通った入力の一部が拒否される。値は CI で確定（§1） |
| event の上限を 2,048 から 1,024 に下げる | 1,536 にする、要素数を 49,152 に下げる、200 ms を緩める | 見積もりで余裕が最も大きかった。CI の実測（合否あり、3 回分）は、同時 load が最大 0.1458 秒、全体の最大が commit の 0.1597 秒。代替案は計測していない。その代わり、1 つの Run に入る event が半分になった |

## 5. 引き継ぎ文書

### 概要

ai-loop v2 の Run の状態と event を、1 ファイルの snapshot に安全に保存する `scripts/ai-loop-v2/run_store.py` を追加した。同時書き込み、途中のクラッシュ、壊れたファイル、容量の上限を扱う。**まだどこからも使われていない。** 既存の `delivery_runtime.py` は暫定ストアのままで、切り替えは #1395 の別 PR。

**ST-32b（200 ms の合否）は合格で、event の上限 1,024 と要素数の上限 65,536 を含む値は確定した。** 上限 2,048 での不合格の後、改訂した plan の C-3（2026-12-28）を経て実装し、独立レビュー（critical / major 0、R-254〜R-257）のテストの不足も補った。補ったテストは、進行役が写しに変異を 3 つ（重複キーの検査なし、深さの停止なし、`limit = 980`）入れ、それぞれ不合格になることを確かめた（2026-12-28）。

残っているのは、Draft の解除・C-4・merge（Human）と、テスト以外で使う前の棚卸し。PR #1672 は Draft で、main（`f3153158`）は取り込み済み。一覧は [status.md](status.md) の先頭の節。

### #1395 への引き継ぎ

正本は plan.md の「Retry after a lost response」の表。

- **回復**: 応答の消失・自分の crash・`StateConflict`・`RunAlreadyExists` では、送った内容を捨て、`load_run` してから次の操作を導き直す（`position` が進まない間は `MAX_REDERIVE_PER_POSITION` 回まで）。古い draft を新しいトークンで再送しない。`RuntimeBusy` は待って同じ呼び出しを再試行する（連続 `MAX_BUSY_RETRIES` 回まで）。どちらも上限を超えたら `halt_run(CALLER_STOP)`
- **Run がないとき**: `create_run` してよいのは、一度も作成・読み込みに成功していない `run_id` だけ。それ以外は `halt_run(RUN_MISSING)`
- **停止の完了**: `halt_run` が成功したときだけ。成功なら flush 済みで、失敗しても前からの停止は解けない。`RuntimeBusy` は `MAX_HALT_BUSY_RETRIES` 回まで再試行し、証拠が原因の `ValidationRejected` は `evidence = null` で 1 回だけやり直す。それでも失敗したら自動で再開せず、Human に渡す
- **容量の上限**: `VERIFYING` / `DIAGNOSING` / `PR_CONVERGING` では、終了の Decision を #1395 が自分で組み立てる: `action = stop`、`outcome = HUMAN_ESCALATED`、`stop_reasons = [BUDGET_EXHAUSTED]`。`decision_core.decide()` では作れない（容量の入力がなく、必須の検証結果がないと `DecisionError` になる）。直前の Decision より新しい ref を引用する。ほかの 4 つの state と `create_run` では `halt_run(CALLER_STOP)`。停止した Run に Terminal Outcome はなく、RunEvidence は `partial`
- **`continue` の直後の終了**: 先に証拠 1 件を 4,096 bytes・64 要素以内で書く。拒否されたら、最小の形（ref は 1 件まで、id は 71 文字まで）で 1 回だけやり直す
- **それ以外の結果**: すべて `halt_run(CALLER_STOP)`。`RunHalted` なら何もせず止まる
- **終了の理由**: `BUDGET_EXHAUSTED` を推奨（R-188）。個別に確認した記録はないので、#1395 で使う前に Human に確かめる
- **古くなった Decision**: `position` が同じで、後に続く event が 1 件以上あり、すべて `state_conflict` のときだけ作り直す（1 つの位置で `MAX_CONFLICTS_PER_POSITION` 回まで）。後続が 0 件か、ほかの event が混ざれば停止する。`position` が進んでいたら `StateConflict` と同じに扱う
- **送る前に**: 大きな証拠は、上限（8,192 要素・2 MiB）の内側に分割するか、外に置いて参照する。拒否された後に分割して再送しない。`duplicate event_ref` の拒否は停止で、再試行ではない
- **予算**: 要素数・bytes・event 数の上限に達する前に Run を止める。同時 reader は 2 スレッドまでが 200 ms の対象
- **記録**: 発行・観測した `run_id` と、外部への作用の意図を、実行の前に永続化する。再試行の回数は crash で 0 に戻るので、再起動の方針で抑える
- **`runtime_root`**: 固定の正しい path を 1 つだけ渡す。不正な型や文字は生の例外になる。Run が動いている間は、移動も差し替えもしない
- **中断しない**: commit を timeout や signal で止めると、時点によっては Run が必ず停止する

### Human の停止解除手順

正本は plan.md の「Human unhalt procedure」。Run を動かす側を止めてから行う。停止の印は `.halt` と `.halt.tmp` で、`.halt.tmp` だけが残っていても停止扱いになる（理由は `UNREADABLE`）。

**先に `.pending` の有無を見る。** 残っていれば、`halt` の理由にかかわらず、下の B で扱う。snapshot が永続化されたか分からないことを示す唯一の印のことがあるので、照合の前に消さない。

- **A. `CALLER_STOP` で、`.pending` がない**
  1. 停止の原因が解消したことを確かめる
  2. 停止の印だけを消し、ディレクトリを flush する
- **B. `DURABILITY_UNKNOWN` / `UNREADABLE` / `.pending` が残っている**（停止の印がない場合も含む）
  1. 独立した記録と snapshot を照合する。合わなければ、既知の写しから復元する（古い状態を受け入れることになる）。理由が `CALLER_STOP` なら原因の解消も確かめる。`RUN_MISSING` なら、復元しない限り何も消さない
  2. 復元した場合は、snapshot のファイルを flush する
  3. 復元の有無によらず、ディレクトリを flush する。**失敗したら、何も消さずに止める**
  4. 停止の印と、残っていれば `.pending` / `.pending.tmp` を消す
  5. もう一度ディレクトリを flush する
- **C. `RUN_MISSING` で、`.pending` がない**
  - 既知の写しから復元したら、B の 2 から進める。復元しないなら、その `run_id` を捨てて印を残す。作り直させるために印を消さない

### 触れないでほしいファイル

- `scripts/ai-loop-v2/fixtures/snapshot_v4_frozen.json`: 作り直すと、保存形式の互換性を確かめられなくなる
- `docs/working/TASK-1392/plan.md`: 1 byte でも変えると `plan_hash`（`sha256:73fb2237…`、2026-12-28 に C-3 で承認）が合わなくなり、承認が無効になる。冒頭などに承認前の記述（「C-3 待ち」「確定した値はない」）が残るが、そのままにする。今の状態はこの handoff と `status.md` が正しい
- `VALIDATOR_REF` と `validator_vectors.json`: merge の後は /1 に戻さない。受理の条件を変えるときは /3 に進める

### 次に手を入れるなら

- `MAX_SNAPSHOT_NODES` を下げると、保存済みの snapshot が読めなくなりうる。Human の判断が要る
- `MAX_EVENTS_PER_RUN` を下げると、上限を超えた保存済みの Run は、読めるが終了できなくなる（`halt_run` だけができる）。Human の判断が要る
- 性能に関わる変更では、CI のジョブの緑ではなく `verdict` 行を見る。コードか fixture を変えたら、確定のための計測は数え直しで、1 回の合格では決めない（plan「fixing the value」）。CPU によって p95 は中央値で 1.4 倍違った（上限 2,048 での 2 回）
- PR #1672 への push では、文書だけでも計測が始まる（merge base との差で決まるため）。合否ありの超過が 1 件でもあれば、再実行せずに Human に戻す

### merge の後に戻すとき

戻すかどうかは、毎回 Human が、使っている `runtime_root` を名指しして決める。テスト以外の root に schema "4" の snapshot があれば、そのままは戻せない。先に移行を用意する。

1. 外すもの（同じ変更で）
   - `scripts/ai-loop-v2/` の `run_store.py`、`test_run_store.py`、`perf_run_store.py`、`fixtures/snapshot_v4_frozen.json`
   - `tests/extras/ta-122-ai-loop-v2-run-store.sh`
   - `test_delivery_v2.py` の `StateOwnerBoundaryTests.SCANNED` にある `run_store.py` の項目。残すとテストが落ちる
   - `.github/workflows/test.yml` の `run-store-latency` ジョブ。HO 対象なので Human が外す。残すと `perf_run_store.py` がなくて失敗する
2. 残すもの: `run_event.py`、`VALIDATOR_REF`、`validator_vectors.json`（/2 のまま）。PR 全体の revert は #1391 の履歴の検査で落ちる

確かめたこと（2026-12-27、`d0292873` の写し）: `test.yml` 以外の 1 を外すと `test_delivery_v2` の 86 件が通り、`SCANNED` の項目を残すと落ちる。`docs/working/` を除いて残る参照は、`test.yml` のジョブと、`test_decision_engine.py` の import 検査用の文字列（ファイルは読まない）だけ。未確認: ほかのテスト、履歴の検査、CI 全体。

### 参照リンク

- Issue: [#1392](https://github.com/s977043/PlanGate/issues/1392)、PR: [#1672](https://github.com/s977043/PlanGate/pull/1672)
- [plan.md](plan.md)、[status.md](status.md)、[review-external.md](review-external.md)、[ST-32b の実測](evidence/st32b/README.md)

## 6. テスト結果サマリ

`f23c9b21` の CI（[run 52212449908](https://github.com/s977043/PlanGate/actions/runs/52212449908)、Linux）。ST-32b は、確定に使った `cd2266c1` の 2 回（[run 52208219712](https://github.com/s977043/PlanGate/actions/runs/52208219712)）も載せる。カバレッジは測っていない。

| レイヤー | 件数 | PASS | FAIL / SKIP |
|---|---:|---:|---:|
| store（TA-122、`test_run_store`） | 179 | 179 | 0 |
| event 契約と Delivery（`test_incremental` + `test_delivery_v2`） | 120 | 120 | 0 |
| repository 全体（`plangate CLI tests (main)`） | 1,735 | 1,735 | 0 |
| ST-32b の合否あり、1 回目（EPYC 7763） | 84 群 | 84 | 0 |
| ST-32b の合否あり、2 回目（EPYC 9V45） | 84 群 | 84 | 0 |
| ST-32b の合否あり、確定の後（EPYC 7763） | 84 群 | 84 | 0 |
| ST-32b の記録のみ | 40 群 | 計測済み | 合否なし（200 ms の超過は 1 回目 6 群、2 回目 3 群、確定の後 7 群） |

`plangate CLI tests (ta-61)` も成功。変異の注入の結果は `status.md` の各便の節にある。

過去の不合格: 上限 2,048 の `a89434c9`（[run 52111162811](https://github.com/s977043/PlanGate/actions/runs/52111162811)、EPYC 7763）で、ST-32b の合否あり 84 群のうち 2 群が超過した。

## 7. Metrics summary

該当なし（収集していない）。
