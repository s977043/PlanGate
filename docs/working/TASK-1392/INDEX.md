# TASK-1392 INDEX

> 最終更新: 2026-12-28
> 更新契約: `.claude/rules/working-context.md`「INDEX.md（L0 索引）の鮮度契約」に従い、
> plan 完了時に生成し、**以降はフェーズ遷移のたびに更新する**
> （C-3 承認 / plan 確定反映・再編集 / exec 完了 / V-1 判定確定 / WF-05 発行 / BLOCKED 化・解除）。

## チケット概要（1-2文）

V2 RunState の revision CAS と accepted RunEvent の durable commit を、1 ファイルの atomic snapshot で crash-consistent に実装する計画。**モデル B**: snapshot には #1392 の transaction envelope に包んだ accepted RunEvent だけを保存し、RunState・generation・position は load のたびに導出する。冪等性は first slice に含めず、再送の二重確定は revision + position の CAS で防ぐ。event の意味論は #1391、Decision / Verification は #1393 が持つ。

## 現在のフェーズ

done（WF-05 handoff 発行済み、`issued_at_commit: f23c9b21`。PR #1672 は Draft で、C-4 と merge が残る）

> **2026-12-28 12:05 JST 現在**: 13 基準中 12 件 PASS、1 件 WARN。**判定は条件付き PASS。V-1 とこの handoff は完了。**（`handoff.md` §1、`status: final`）残る条件は、保存データの棚卸し（テスト以外での利用と rollout は不可）だけ。settings は適用済みで、`doctor --check-settings` は PASS。ST-32b は確定の後の 1 回も合格。plan.md は `73fb2237…` のままで、C-3 の `plan_hash` と一致。詳細は `status.md` の先頭の節。

> **2026-12-28 11:45 JST 時点（履歴）**: V-1 は**条件付き PASS。V-1 とこの handoff は、まだ完了扱いにしない**（`handoff.md` §1、draft。13 基準中 12 件 PASS、1 件 WARN）。残る条件は、settings のタスクロック（`doctor --check-settings` が FAIL）と、保存データの棚卸し（テスト以外での利用と rollout は不可）。ST-32b は event の上限 1,024 で CI 2 回とも合格し、値は確定（`cd2266c1`）。LR-1〜LR-9 は完了。plan.md は `73fb2237…` のままで、C-3 の `plan_hash` と一致。詳細は `status.md` の先頭の節。

> **2026-12-28 09:58 JST 時点（履歴）**: C-3 は APPROVED（2026-12-28T00:04:37Z、`plan_hash` = 現行 plan.md の SHA-256 `73fb2237…`）。改訂の LR-1〜LR-7a が完了し、手元のテストは合格（`953876b2`、未 push）。実装の独立レビューは critical / major 0、minor 2、info 2（R-254〜R-257、反映済み）。V-1 は**不合格（対応中）**のまま: ST-32b は 1,024 での CI 計測が未実施。次は LR-8（push は Human の承諾の後）。詳細は `status.md` の先頭の節。

> **2026-12-28 07:25 JST 時点（履歴。C-3 は上の節で APPROVED）**: V-1 は**不合格（対応中）**（`handoff.md` §1、draft）。ST-32b の 2 回目の CI で、合否ありの 2 群が 200 ms を超えた（最大 0.2131 秒、AMD EPYC 7763）。65,536 の確定は取り消し。計画を改訂した（R-238〜R-241: event の上限 2,048 → 1,024、高速化 3 点、`halt_run` の修正、値の確定条件）。plan.md が変わったので 2026-12-25 の C-3 は無効で、再承認まで実装は BLOCKED。独立レビューは実施済みで（major 1、minor 6、info 1）、R-242〜R-249 として反映した。major は、失敗した `halt_run` が既存の停止を解く不具合（R-242、LR-2 で直す）。作成者以外による反映の再確認も実施済みで（critical / major 0、minor 2、info 2）、文言 4 点を R-250〜R-253 として直した。この 4 点は進行役が照合する。詳細は `status.md` の先頭の節。

> **2026-12-27 JST 時点（履歴。「合格」「確定」は上の節で取り消し）**: V-1 は**条件付き PASS**（`handoff.md` §1、draft）。ST-32b は `10393f48` の CI で合格し、要素数の上限 65,536 は確定。最終レビューは critical / major 0。残る条件は、リポジトリの外の保存データの棚卸し（テスト以外での利用と rollout は不可）と、settings のタスクロック（`doctor --check-settings` が FAIL）。plan.md は `b785f5ff…` のままで、C-3 の `plan_hash` と一致。詳細は `status.md` の先頭の節。

> **2026-12-26 JST 時点（履歴）**: Human C-3 は APPROVED（2026-12-25、`plan_hash` = plan.md の SHA-256 `b785f5ff…`）。第 1 便（main `79a03f1f` の取り込み、#1391 側の変更）と第 2 便（便 2A: schema "4" を含む store の変更、便 2B: 凍結 fixture・要素数の上限・終了までの予約）に続き、第 3 便（ST-32b の計測コードと手元の試走）と、その独立レビューへの追補（`adaec254`）まで commit 済み（追補の確認待ち、push 前）。**ST-32b はコードあり、CI は未実施**。詳細は `status.md` の先頭の節。

> **2026-12-24 JST 時点（4 回目の改訂、履歴）**: `77cfa65f` の独立レビューの指摘 6 件を R-220〜R-225 として plan 一式に反映した。設計・上限・200 ms は変えていない。普通の値だけの大きな commit と ST-32b の残りの計測を「合否あり」にした。147 ms は最小値からの換算で、p95 では約 267〜302 ms になるため、CI で不合格になる可能性がある。C-3・実装は未承認。確認事項 9 件は plan.md 冒頭の「For the Human at C-3」。この改訂自体の独立レビューは未実施。

> **2026-12-24 JST 時点（3 回目の改訂、履歴）**: 200 ms の合否を、実際に使う形の履歴に限定する Human 決定と、両レーンの再レビューの指摘を R-202〜R-219 として plan 一式に反映した。最初の依頼「最悪条件を固定して測る」より狭い。「合否あり」の形は換算で最大 147 ms、「記録のみ」の特殊な形は load 約 320 ms・commit 約 305 ms の見込み（ローカル計測、CI 未確認）。L-4 / L-5 は反映済み。C-3・実装は未承認。確認事項 9 件は plan.md 冒頭の「For the Human at C-3」。この改訂自体の独立レビューは未実施。

> **2026-12-24 JST 時点（2 回目の改訂、履歴）**: 両レーンの再レビューと Human 決定（入力の上限、終了の Decision を出せない state は `halt_run` で止める）を R-186〜R-201 として plan 一式に反映した。C-3・実装は未承認。確認事項 9 件は plan.md 冒頭の「For the Human at C-3」。新しい上限でも、換算で 200 ms を超える形が残る（203〜246 ms、ローカル計測）。この改訂自体の独立レビューは未実施で、設計レーンの L-4 / L-5 は本文が届かず未反映。

> **2026-12-24 JST 時点（1 回目の改訂、履歴）**: Human が案 A + B を選択（2026-12-23）。再レビューの指摘と合わせて R-175〜R-185 を plan 一式に反映した。再レビューは反例レーンのみ有効で、設計レーンは読み取り制限で未実施。新しい失敗クラスが 2 件あり未収束なので、**両レーンの独立再レビューの後**に Human C-3 を依頼する。C-3・実装は未承認。C-3 の確認事項 6 件は plan.md 冒頭の「For the Human at C-3」。

> **2026-12-23 JST 時点（履歴）**: C-3 前の独立レビュー（High 3 件）を受け、Human が案 A（要素数の上限）を選択。R-162〜R-174 を plan 一式に反映した。新しい失敗クラスが 3 件あり未収束なので、**独立再レビューの後**に新しい plan.md の SHA-256（`status.md`）で Human C-3 を依頼する。C-3・実装は未承認。Human の確認事項は R-164 と R-165。

> **2026-12-19 JST 時点**: #1735 は main e987fec8 に反映済み。Q-2(b) は #1395 の別 PR。更新版 plan.md の SHA-256 に対する Human C-3 再承認待ち。旧ハッシュは無効。以下の日付付き記録は履歴。

> **2026-12-11 追記**: Replan B（Human 決定 2026-12-09）を plan / todo / test-cases に反映し、C-2 を R1〜R6（R-109〜R-161）実施。R6 で両レーンとも新クラス 0 となり収束（`review-external.md` "Convergence (Replan B)"）。簡易 C-1 は **PASS with WARN**（`review-self.md`）。次: Human が現行 plan.md（sha256 `d635144b…`）で `approvals/c3.json` を発行。exec は承認後も #1391 増分 API が main に入るまで進めない。詳細は `status.md`

> **2026-12-09 追記**: ST-32 が CI の逐次実行でも閾値 0.2 秒を超え、Q-3 = (c) Replan（Human）。原因の内訳と候補・推奨（B: compaction / checkpoint）は `replan-proposal.md`。`blocker`: ST-32 未達 / `owner`: human（C-3 再承認）/ `unblock_condition`: Replan 後の C-3 APPROVED。詳細は `status.md`

> **2026-12-04 追記（2）**: Q-1 = (a)（Human）。Model B を `scripts/ai-loop-v2/run_store.py` に実装し、V-1 は **WARN**（ST-32 の CI 実測待ち、Q-2 = delivery_runtime の移行は Human 判断待ち）。詳細は `status.md`

> **2026-12-04 追記**: exec 開始済み（PR #1672）。独立レビューの指摘を是正し、Model B のモジュール配置が Q-1（走査範囲）の Human 判断待ち。詳細は `status.md`

> **2026-10-23 追記（C-3 APPROVED）**: Human が `bin/plangate approve` で C-3 を承認した（`approvals/c3.json`、2026-10-23T00:19:01Z、`plan_hash` = `sha256:f02d69cf…`。照合済みで、plan Rev は PR #1606 の merge 後の版）。c3.json は承認に使った worktree に untracked で保管されている。exec は blocker 待ち（`blocker`: #1391 が consumable でない・`scripts/ai-loop-v2/limits.py` が main に無い・#1329 preflight が未通過 / `owner`: #1391・#1393 の担当と Human / `unblock_condition`: todo Preflight の条件をすべて満たす）

> **2026-11-02 追記（事実更新）**: `scripts/ai-loop-v2/limits.py` は PR #1622（merge commit `46685615`、2026-10-29T16:19:12Z）で main に入った。2026-10-23 追記（C-3 APPROVED）の blocker のうち「`limits.py` が main に無い」は解消した（この追記で上書き。元の記述は履歴として残す）

> **2026-10-23 追記（#1393 PF-5 への追従、R-105〜R-108）**: PF-5 の Human 決定（2026-10-22、TASK-1393 R-085〜R-088）に合わせ、plan「Size and cost bound」の terminal reserve を event 全体基準・`TERMINAL_RESERVE >= 1 event かつ >= MAX_DECISION_EVENT_BYTES`（envelope overhead 0）・定数の出典 `limits.py` に改めた。**plan が変わったので plan_hash が変わり、C-3 の再承認（Human による `approvals/c3.json` の発行）が必要**（→ 上の 2026-10-23 追記の APPROVED がこの再承認にあたる。c3.json の `plan_hash` が現行 plan の sha256 `f02d69cf…` と一致することを 2026-11-23 に照合）。簡易 C-1 は **PASS with WARN**

> **2026-10-22 追記（C-3 準備の改訂、R-099〜R-104）**: Human 決定 P1〜P4（2026-10-21、すべて推奨案 a）を記録し、#1422 の owner 凍結（B-3 / B-4 / B-5 = #1392）、load 時の `SnapshotInvalid` は INCONCLUSIVE より厳しい（PASS 不可）、#1393 I-11 / PF-5 への参照、#1391 の現状（OPEN・TASK-1391 は C-3 未実施）を plan / todo / test-cases に 1 回で反映。簡易 C-1 は **PASS with WARN**。残るのは Human による `approvals/c3.json` の発行。issue #1392 は 2026-10-22 時点で OPEN

> **2026-09-29 追記（範囲レビュー）: main の事実との食い違い（Human 判断待ち）**
> - PR #1406（この plan）は 2026-09-29 00:04:39Z に main へ merge された。C-3 の承認記録（`approvals/c3.json`）は無い
> - issue #1392 は、その 3 分前（00:01:19Z）に PR #1402 の merge（本文の `Closes #1392`）で CLOSED（COMPLETED）になった。この plan（モデル B）は未実装
> - R-023（`run_state.py` を #1402 から外す）に反して、#1402 の複数ファイル方式の `scripts/ai-loop-v2/run_state.py` が main に入り、`delivery_runtime.py:17` が import している
> - 決めること: #1392 を reopen するか新しい issue にするか / #1402 の run_state を暫定実装として残すか、モデル B への移行順 / この plan の C-3 をどう扱うか

> **C-2 は R12 で収束（両レーンとも新しい失敗クラスなし、2026-09-28）。** 残存脅威モデルは `review-external.md` の「C-2 convergence」節。以下は経緯。

> - PR 独立レビュー（R-001〜R-004）とその敵対レビュー（R-005〜R-009）、Codex 相談（R-010〜R-013）、#1407 からの依頼（R-014〜R-016）を反映済み
> - **C-2 R1**（R-017〜R-028）: 設計レーン 2 モデルとも B を推奨 → **Human 決定: R-017 = モデル B / R-023 = #1402 から run_state を外す**。canon §4 と pbi-input を改訂済み
> - **C-2 R2**（R-029〜R-036）: **要是正・未収束**（新しいクラス 4 件）→ **Human 決定: R-029 = conflict を冪等の対象外 / R-034 = REPLANNING 中の再束縛を許可**。反映済み
> - **C-2 R3**（R-037〜R-045）: **要是正・未収束**（冪等性の層でまた新しいクラス）→ **Human 決定: 冪等性は残して記述で閉じる / 再束縛は #1391 に対応を依頼（R-043、それまで Preflight で exec 停止）**。反映済み
> - **C-2 R4**（R-046〜R-053）: **要是正・未収束**（冪等性の層で 4 ラウンド連続の新クラス、binding を渡す手段が無い critical）→ **Human 決定: 冪等性を first slice から外す（R-046）/ CAS は revision + position（R-049。冪等性を外すと遷移なし commit の再送が二重確定するため）**。binding は API 引数で渡す（R-047）。反映済み
> - **C-2 R5**（R-054〜R-059）: **要是正・未収束**（新クラス 4 件、すべて記述で閉じる。同じ token での二重確定は全経路で起きないことを確認）→ **Human 決定: 応答を失ったときの回復は単一 writer を前提（R-054）**。反映済み
> - **C-2 R6**（R-060〜R-064）: **要是正・未収束**（R5 の回復規則から新クラス 3 件、load の耐久性）→ **Human 決定: 回復規則を捨て、#1395 が stream から次の action を導き直す（R-060）**。`load_run` は lock + dir fsync の後に返す（R-061）。反映済み
> - **C-2 R7**（R-065〜R-070）: **要是正・未収束**（新クラスはすべて #1395 の回復契約の記述と非機能面。記述で閉じた。残る 2 つの保証は全入力列で破れず）。反映済み
> - **C-2 R8**（R-071〜R-076）: **要是正・未収束**（判定分裂: 設計レーン=収束 / 敵対レーン=新クラス 1。実ファイルで新クラスを確認）→ **Human 決定: #1392 に halt marker を追加（R-071）**。結果の閉じた一覧と既定の停止行も追加。反映済み
> - **C-2 R9**（R-077〜R-083）: **要是正・未収束**（判定分裂: 設計レーン=新クラス / 敵対レーン=収束。両レーン共通で step 14 失敗〜marker 永続化の crash の窓）→ **Human 決定: replace 前に pending marker を書く（R-077）**。marker の判定・lock 後検査・halt_run の結果・Human の解除手順も追加。反映済み
> - **C-2 R10**（R-084〜R-089）: **要是正**（判定分裂: 設計レーン=新クラス 1（記述で閉じる）/ 敵対レーン=収束。両レーンとも設計変更不要。pending の全段階でコア保証は破れず）。記述で閉じ、`load_run` の flush を削除（オーガナイザー判断、R-089）。反映済み
> - **C-2 R11**（R-090〜R-094）: **要是正**（判定分裂: 設計レーン=収束 / 敵対レーン=新クラス 1（Run 間で共有するディレクトリの flush エラー消費）。両レーンとも設計変更不要）→ **Human 決定: 1 回の呼び出しの dir flush は事前に開いた 1 つの dirfd で行う（R-090）**。反映済み
> - **C-2 R12**（R-095〜R-098）: **収束**（両レーンとも新しいクラスなし）。是正漏れ（root の差し替え検出・dirfd への束縛・対象 OS の位置づけ・tmp 残骸の flush 失敗）を記述で閉じた
> - C-1 は R12 の反映後に再実行済みで、判定は **PASS with WARN**（WARN は C-3 の判断事項。`review-self.md`）

## 次のアクション

1. 最後の記録の commit の push（Human の承諾）→ Draft の解除、C-4、merge（Human）。テスト以外で使う前に、保存データの棚卸し
2. （前の plan の記録。2026-12-25 に C-3 は APPROVED。9 件を個別に確かめた記録はない。履歴）Human が plan.md「For the Human at C-3」の 9 件を確認し、新しいハッシュ（`status.md`）で C-3 を判断する:
   - #1391 のファイルを #1672 で変更する（案 B、`VALIDATOR_REF` /2、`TypeError` の修正）
   - 200 ms の合否は実際に使う形だけ（決定済み、R-202）。特殊な形は遅くなりうるという残存リスク（R-203）。「合否あり」の形も CI で不合格になる可能性がある（R-221）
   - 新しい上限で拒否される入力（R-186 / R-211）、1 回の上限を超えた Run は余裕があっても終了か停止（R-207）、上限で止まる正当な履歴（R-164）
   - halt の方針で変わる保証（R-187）。テスト通過後に成立する（R-214）
   - 保存容量で終了するときの stop reason（R-188。推奨 `BUDGET_EXHAUSTED`）
   - 200 ms の保証は同時 2 reader まで（R-169）
   - ST-32b の CI 時間は最大約 922 秒で、10 分の制限を超える。別 job か制限の延長か（R-185 / R-219 / R-223）
   - 暫定値はすべて CI で未確認
   - v2 の保存データをテスト以外で使っていないこと
3. todo.md の Preflight の結果は `status.md` の先頭の節を見る

### 過去の判断（現行の着手許可には使わない）

1. ~~**Human C-3**（`approvals/c3.json` の発行）~~ → 2026-10-23 APPROVED（上記の追記）。下記の判断事項は 2026-10-21 に P1〜P4 として決定済み（R-103）:
   - [P1] WAL なしの単一 snapshot（モデル B）と、容量上限・durability の定義・flush 回数（commit あたり 5 回）
   - [P2] CAS の保証を同じ `runtime_root` の中に限る扱い
   - 暫定値（`MAX_EVENTS_PER_RUN` / `MAX_SNAPSHOT_BYTES` / `TERMINAL_RESERVE` / `MAX_CONFLICTS_PER_POSITION` / `LOCK_WAIT_TIMEOUT` / `MAX_REDERIVE_PER_POSITION` / `MAX_BUSY_RETRIES` / `MAX_HALT_BUSY_RETRIES`）を fixture で確定する進め方
   - 残存脅威モデルの受け入れ（とくに Linux 4.13 未満・macOS での Run 間の flush エラー消費）
2. C-3 承認後も、exec は #1391 が consumable になり（todo Preflight の条件）、#1329 preflight を通ってから

## ファイルマップ（読み込み優先度）

| ファイル | フェーズ依存 | 説明 |
|---------|------------|------|
| pbi-input.md | plan, review | 要件・責務境界（R-017 の改訂注記あり） |
| plan.md | exec, review | 実行計画（2026-12-28 に改訂、C-3 APPROVED。編集しない） |
| todo.md | exec | タスク一覧・進捗（Preflight に #1391 consumable の条件） |
| test-cases.md | exec, review | テストケース定義（ST-01〜ST-67 と ST-32b の計測表。取り下げた ST は冒頭の注記を参照） |
| review-self.md | C-3, review | C-1 結果（最新の節が有効） |
| handoff.md | review, 引き継ぎ | 判定、既知課題と残存リスク、#1395 への引き継ぎ（`status: final`） |
| review-external.md | C-3, review | R-001〜R-257、Human 決定、残存脅威モデル（追記専用） |
| evidence/st32b/README.md | review | ST-32b の CI 実測の要約と生の値（上限 1,024 で 2 回とも合格・確定、確定の後の 1 回も合格。2,048 での合格と不合格は履歴） |
| evidence/latency-replan/summary.md | C-3, review | 2026-12-28 の改訂の手元の計測と再現（R-238〜R-249） |
| evidence/node-bound/summary.md | C-3, review | 要素数の上限の計算と、R-162〜R-218 のローカル計測の要約 |
| current-state.md | status, 復旧 | 現在状態スナップショット |
| decision-log.jsonl | 監査, 振返り | 判断履歴（append-only） |

## 変更ファイル一覧（概要）

main `79a03f1f` との差分（`docs/working/TASK-1392/` を除く）。CLI は追加しない。canon `docs/ai/ai-loop-v2/artifact-responsibilities.md` §4 の改訂は #1667 で main に入っている。

- `scripts/ai-loop-v2/run_store.py`（新規）: 永続化 module（lock / strict loader / envelope と fold / commit / conflict / halt）
- `scripts/ai-loop-v2/test_run_store.py`、`fixtures/snapshot_v4_frozen.json`、`tests/extras/ta-122-ai-loop-v2-run-store.sh`（新規）: テスト一式。凍結 fixture は作り直さない
- `scripts/ai-loop-v2/perf_run_store.py`（新規）: ST-32b の計測と判定（124 群）。テストの自動実行には入らない
- `.github/workflows/test.yml`: ST-32b の計測ジョブ。HO 対象なので Human が適用・commit した（`10393f48`）
- `scripts/ai-loop-v2/run_event.py`、`validator_vectors.json`、`test_incremental.py`: #1391 側の変更（`run-event-validator/2`、prefix の複製の省略、`_walk_keys` の反復化）
- `scripts/ai-loop-v2/run_state.py`、`test_delivery_v2.py`: conflict event の置き換えと境界の検査
