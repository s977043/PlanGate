# SELF REVIEW — TASK-1393 PLAN

## Findings

### R-1 — no_progress must not be a fixture input

PASS after design.

It is derived from failure/artifact/evidence/blocker observations.

### R-2 — Decision Engine must not execute verifiers

PASS.

VerificationResult is an observed immutable input. The engine is pure.

### R-3 — model PASS must not cancel deterministic FAIL

PASS.

Decision order checks deterministic FAIL before success/convergence.

### R-4 — freshness is part of completion

PASS.

Completion evidence must bind current_artifact_ref.

### R-5 — scope observation stays outside Decision core

PASS.

PR convergence may carry a scope verdict from deterministic observer, but #1393 does not calculate changed paths or trust Worker scope_ok.

### R-6 — repairability free text would make Decision non-deterministic

Resolved by first-slice enum:
- repairable
- replan_required

Unknown values reject.

### R-7 — Policy Verdict mapping was under-specified

Resolved by not inventing it. First slice only accepts empty/ALLOW for automatic decision. Other policy values fail closed and cannot reach success.

### R-8 — Decision without RunState position was context-blind

Resolved by adding `lifecycle_state` as a pure snapshot input. MERGE_READY is considered only in PR_CONVERGING; Initial Plan Verification advance only in PLAN_VERIFYING.

## Verdict

PASS for plan. Production code gated by event contract and #1329 preflight.

## C-1 再実行（2026-09-25 / review-external R-001〜R-006 の確定反映後）

R-7 の「empty/ALLOW のみ受理・他は fail closed」は、R-001（出力形が 2 通り）と R-005（`ALLOW` は正本に無い語）の是正で置き換わった。

| 観点 | 判定 | 根拠 |
|---|---|---|
| 判定順の一意性（R-001） | PASS | step 0〜6 の各段が「最初の一致を返す」と明記。DENIED は Decision、HUMAN_REQUIRED / 未知値は `DecisionInputError` の 1 通りずつ |
| 正本語彙との一致（R-005） | PASS | Policy は taxonomy §5 の 3 語のみ。`ALLOW` は DC-20e で reject |
| 正本の評価順（R-006） | PASS | Policy（step 4）は Verifier evidence（step 1〜3）の後。DC-20c が deterministic FAIL の優先を固定 |
| Freshness（R-002） | PASS | PASS / FAIL の両方を拘束。DC-03a / DC-03b と変異（FAIL 側）を追加 |
| FailureRecord 欠落（R-003） | PASS | `verification_ref` で対応付け、DC-03 で `DecisionInputError` を固定 |
| 受入基準網羅 | PASS | pbi-input の First-slice decisions 6 件はすべて DC に対応（DC-01 / 02 / 16 / 08 / 05・06、model PASS は DC-02） |
| Unknowns | WARN | [P1 / Human] HUMAN_REQUIRED → WAITING_HUMAN の遷移と記録の所有（後続スライス）。#1395 が `DecisionInputError` を証跡化する責務も未確定 |
| Mode | high-risk | plan「Mode判定」。C-2 は §7-quater により 2 ラウンド以上、C-3 は Human 同期 |

判定: **PASS（Unknowns 1 件 WARN）**。C-2 R1 / R2 と Human の C-3 が残る。

### 追記（2026-09-25 11:40 / 敵対レビュー R2・R3 の後）

上の PASS は R-001〜R-006 の時点の判定。その後、敵対レビュー R2 で R-007〜R-014 が出て反映し、R3 で R-015〜R-021 が出た（未是正）。

- 判定: **FAIL（設計未収束）**。R3 で新クラスが出続けており、step 0 が state 別の必須入力を強制していない（R-015 / R-017）、Decision と実際の遷移の対応を検査する主体が無い（R-016）。
- 次: Human の設計判断（review-external「R3 の設計提案」）→ plan の再構成 → C-1 再実行 → C-2 R1 からやり直す。

### 追記（2026-09-25 13:xx / Revision 2 と敵対レビュー Rev2-R1〜R3 の後）

| 観点 | 判定 | 根拠 |
|---|---|---|
| Human 設計判断の反映 | PASS | DecisionInput 一括検査（I-1〜I-9 / P-1 / P-2 / state 別表）、受理 state 3 つ、next_state 廃止と #1392 導出（#1406 へ依頼 3 件）、HUMAN_REQUIRED 後続、budget を #1395 のリリース条件に |
| 受入基準網羅 | PASS | pbi-input Required 5 件（Human 承認済みの後続化 1 件を除く）はすべて DV / DD / DP に対応 |
| 判定の一意性 | PASS | Rev2-R3 で 3 state × 履歴つき入力の総当たり一意、step 8 到達不能を確認 |
| 収束（§7-quater） | **FAIL** | Rev2-R1 / R2 / R3 で新クラスが 1 / 3 / 1。freshness モデルは Rev2-R3 で安定したが、解除条件（artifact 同一性）と束縛（CAS と payload、FR の event 束縛）に R-037〜R-041 が open |

判定: **FAIL（未収束・上限ラウンド到達）**。Human の判断（打ち切り / 追加ラウンド）待ち。

追記（Rev2-R4 後）: Human 承認の追加 1 ラウンドで R-037〜R-041 を局所是正し、R-037 / R-038 / R-040 の閉鎖を確認。新クラス 1 件（R-042）ほか R-043〜R-046 が open。判定は **FAIL（未収束）** のまま。Rev2 の新クラス数は R1〜R4 で 1 / 3 / 1 / 1 件で、どれも「前ラウンドの是正が同一性・束縛の境界を動かしたこと」から生じている。

### 追記（2026-09-25 17:xx / Revision 2.2 = Rev2-R5 の R-047〜R-054 是正後）

Human 裁定（2026-09-25）: Rev2-R5 の R-047 を R-037 と同型とみなし、Rev2-R5 を**収束（是正漏れのみ）**と扱う。R-047〜R-054 を是正して C-2 へ進む。

| 観点 | 判定 | 根拠 |
|---|---|---|
| 受入基準網羅 | PASS | pbi-input Required 5 件: repair = DD-01 / DD-16、model PASS = DV-03 / DP-09、NO_PROGRESS = DD-04 / DD-10 / DD-13、MERGE_READY = DP-01、unavailable / inconclusive = DV-04 / DV-05 / DP-05。Deferred 1 件は Human 承認済み |
| 是正の反映（R-047〜R-054） | PASS | R-047 = 非対称な区切り（DV-22 / DP-15 / AV-03）、R-048 = PolicyVerdict / pr_convergence の event 構築（DI-40〜42）、R-049 = B-1〜B-11 表とリリース条件、R-050 / R-051 = I-10 `>= 1` と I-5 一括一意（DI-34 / 38 / 39）、R-052 = previous_decision（PR-09 / 12 / 14 / 15）、R-053 = input_last_event_seq 明示、R-054 = 有効 FR（DD-14 / DD-15）と B-2 の照合 |
| 整合（plan ↔ test-cases） | PASS | 旧表現（exactly one FR / previous_records / 入力としての evidence_delta / B-1〜B-7 のみ）の残存を grep で確認し 0 件。テスト ID の重複 0 件 |
| スコープ | PASS | #1393 は純関数のまま。stream 側の不変条件は B-1〜B-11 として #1422 に列挙 |
| Unknowns | WARN | B-8〜B-11 は #1422 への追加提案で未反映（Human 承認待ち）/ #1391 の第一スライス語彙に policy event が無い / #1406 への依頼（B-3〜B-5）が未反映 / `decision_made` payload キーの #1391 との合意 |
| Mode | high-risk | C-2 は §7-quater により 2 ラウンド以上、C-3 は Human 同期 |

判定: **PASS（Unknowns WARN）**。次は C-2 R1（外部レビュー、設計妥当性レーン + コードベース整合レーン）→ C-2 R2 → Human の C-3。

### 追記（2026-09-25 20:xx / 簡易 C-1 — C-2 R1 の確定反映（Revision 2.3）後）

| 観点 | 判定 | 根拠 |
|---|---|---|
| 反映の網羅 | PASS | R-056〜R-069 のうち open の 2 件（R-055 / R-058）を除く 13 件が、plan / test-cases / todo のどこに入ったか監査表で追跡できる |
| 受入基準網羅 | PASS | Required 5 件の対応は Revision 2.2 から不変（DP-03 は値つきに具体化） |
| 整合 | PASS | I-1〜I-11 の参照範囲、#1406 の照合 SHA（`d01fcbeb`）、#1422 の B 表（B-12 は提案と明記）を更新 |
| Unknowns | WARN | R-055（DENIED + FAIL）/ R-058（#1402 decision_core）が Human 判断待ち。PF-1〜PF-6 は exec 前の前提条件 |

判定: **PASS（Unknowns WARN）**。C-2 R2 は R-055 / R-058 の裁定を反映してから実施する（R2 の焦点は R1 の是正が効いているか）。

### 追記（2026-09-28 / 簡易 C-1 — Human 決定 R-055 / R-058 の反映（Revision 2.4）後）

| 観点 | 判定 | 根拠 |
|---|---|---|
| R-055 の反映 | PASS | 判定順を NO_PROGRESS → DENIED → required FAIL → unavailable → HUMAN_REQUIRED に。DV-13 / DD-08 の期待値を BLOCKED に、DP-17 / DP-18 を追加。旧 step 番号の参照 4 か所を更新（grep で残存 0） |
| R-058 の反映 | PASS | PR #1402 本文を `Refs #1393` に変更し、closing 参照から #1393 が外れたことを API で確認。PF-1 を完了扱いに |
| 受入基準網羅 | PASS | Required 5 件の対応は不変 |
| Unknowns | WARN | PF-2〜PF-6（#1391 語彙・payload 構造・静的境界）は exec 前の前提。#1422 の担当は未確定 |

判定: **PASS（Unknowns WARN）**。次は C-2 R2。

### 追記（2026-09-28 / 簡易 C-1 — C-2 R2 の確定反映（Revision 2.5）後）

| 観点 | 判定 | 根拠 |
|---|---|---|
| 反映の網羅 | PASS | R-070〜R-080 のうち R-071（Human y/n）以外の 10 件を監査表で追跡できる |
| 整合 | PASS | 旧語彙（satisfied / unsatisfied / head_sha / source_sha / ta-70 を境界検査とする記述）と B-1〜B-11 の旧範囲の残存を grep で確認し 0 件。テスト ID の重複 0 件 |
| 受入基準網羅 | WARN | Required 3 の文言が DENIED 時の BLOCKED を書いていない（R-071、Human y/n） |
| 収束（§7-quater） | PASS | C-2 は 2 ラウンド実施。R2 は新クラス 0（R-070 は R-012、R-071 は既存の AC 文言） |

判定: **PASS（受入基準の文言 1 件 WARN）**。C-2 は収束。次は Human の C-3（同期）。

追記（2026-09-28 / R-071 反映後）: Human の y を受けて pbi-input Required 3 に DENIED 時の BLOCKED を追記し、DD-05 / DD-17 と一致した。受入基準網羅は **PASS**。簡易 C-1 は **PASS**（WARN なし）。#1422 に B-1 表記と B-13 を追加し、plan の B 表の「提案」表記を外した。

### 追記（2026-10-21 14:50 / 簡易 C-1 — R-081 / R-082 の確定反映（Revision 2.6）後）

| ID | 観点 | 判定 | 根拠 |
|---|---|---|---|
| C1-PLAN-01 | 受入基準網羅性 | PASS | pbi-input の Required 5 件は不変。判定規則（I-1〜I-11 / P-1〜P-3 / step 1-8）は変更なし |
| C1-PLAN-02 | Unknowns 処理 | WARN | #1422 B-8 / B-13 は未凍結 gap（#1391 plan の C-3 待ち）。plan では fail-closed の扱いと「PASS と報告しない」を明記済み |
| C1-PLAN-03 | スコープ制御 | PASS | 追加は PF-1 の移行対象（ratchet.py / TA-92）のみ。`changed_paths` を #1393 の入力にしないことを明記 |
| C1-PLAN-04 | テスト戦略 | PASS | RT-01〜RT-04（TA-92 回帰・import・ERROR 写像・scope の出所）と IT-16 / IT-17（INCONCLUSIVE / B-13 非 PASS）を追加 |
| C1-PLAN-05 | Work Breakdown Output | PASS | todo の RED/GREEN に caller migration（rollback 付き）と TA-92 回帰を追加 |
| C1-PLAN-06 | 依存関係 | PASS | B 表に owner / 凍結状態を列で記録。#1422 AC は未チェックのまま |
| C1-PLAN-07 | 動作検証自動化 | PASS | RT-01 は既存の `test_ratchet.py` / `ta-92` をそのまま使う |

判定: **PASS（Unknowns WARN）**。Revision 2.5 の c3.json の `plan_hash` は改訂後 plan と一致しないため、Human の c3.json 再発行待ち。

C-3 結果（2026-10-21 18:15 JST）: Human が Revision 2.6 を **APPROVED**（`plan_hash` `sha256:ec2a0db8…`）。承認後の R-083 / R-084 は plan 本体を変えず exec 時要件として扱う。

### 追記（2026-10-22 10:03 / 簡易 C-1 — PF-5 Human 決定 R-085〜R-088 の確定反映（Revision 2.7）後）

| ID | 観点 | 判定 | 根拠 |
|---|---|---|---|
| C1-PLAN-01 | 受入基準網羅性 | PASS | pbi-input の Required は不変。変更は I-11 の上限の範囲（event 全体）と定数の置き場所・キー名のみ |
| C1-PLAN-02 | Unknowns 処理 | WARN | `MAX_DECISION_EVENT_BYTES` の確定値は exec で算出（例 64KiB）、`MAX_INPUT_REFS >= budget 最大件数` は #1395 budget 確定時に検証。#1422 B-8 / B-13 は従来どおり未凍結 gap |
| C1-PLAN-03 | スコープ制御 | PASS | 新設は `scripts/ai-loop-v2/limits.py`（葉 module）のみで exec 時に作成。本改訂で実装ファイルは作らない |
| C1-PLAN-04 | テスト戦略 | PASS | DI-45 / DC-13 を event 全体に改め、DI-46（limits.py の値・葉 module）/ DI-47（キー名）を追加 |
| C1-PLAN-05 | Work Breakdown Output | PASS | todo に limits.py 作成と #1395 budget 照合、c3.json 再発行（Human）を追加 |
| C1-PLAN-06 | 依存関係 | WARN | TASK-1392 plan L293 は I-11 を「`decision_made` payload の canonical size」と記述しており、PF-5-1（event 全体）と表記が不一致。#1392 側の追従（再 C-3）が必要 |
| C1-PLAN-07 | 動作検証自動化 | PASS | DI-46 / DI-47 は fixture で機械検査できる |

判定: **PASS（Unknowns / 依存 WARN）**。Revision 2.6 の c3.json の `plan_hash`（`ec2a0db8…`）は改訂後 plan（`404c432a…`）と一致しないため、Human の c3.json 再発行待ち。

## C-1 全項目（2026-12-25 / Revision 2.11、C-2 の前）

対象: plan Revision 2.11、test-cases Revision 2.10、todo。項目の正本は `docs/working/templates/review-self.md`（25 項目）。文書の確認だけで、リポジトリのテストは実行していない。

| check_id | 判定 | 根拠 |
|---|---|---|
| C1-PLAN-01 受入基準網羅性 | PASS | pbi-input の Required 5 件: repair = DD-01、model PASS = DV-03 / DP-09、NO_PROGRESS = DD-04 / DD-05、MERGE_READY = DP-01、unavailable = DV-04 / DP-05。判定の手順 1〜8 は Revision 2.10 から不変 |
| C1-PLAN-02 Unknowns 処理 | WARN | 未確定: #1422 B-8 / B-13（未凍結）、#1395 の budget と `MAX_INPUT_REFS` の照合、`LOOSE-2`〜`5`・`7`（未選択）。どれも担当と時期を書いてあり、S1〜S4 は止めない。`LOOSE-n` が認められなければ S1 に手戻りが出る |
| C1-PLAN-03 スコープ制御 | PASS | S1〜S4 だけ。delivery 側は #1395 S4 と明記。触らないファイルを列挙 |
| C1-PLAN-04 テスト戦略 | PASS | スライスごとの完了条件を test-cases「Slice assignment」に割り当て。変異の一覧あり |
| C1-PLAN-05 Work Breakdown Output | PASS | スライス表に成果物、todo にファイル名 |
| C1-PLAN-06 依存関係 | PASS | スライス表の "Waits for" と条件表の "Met before"。循環なし（S2 と S3 は互いに待たない） |
| C1-PLAN-07 動作検証自動化 | PASS | TA-1393 を `tests/run-tests.sh` から実行（DC-20）。TA-92 / TA-102 / TA-70 は既存 |
| C1-PLAN-08-AEE Stop Condition（C1-LOOP-01） | PASS | 当初は未記入で、high-risk では FAIL。節を追加した |
| C1-PLAN-09-AEE Replan Triggers（C1-LOOP-02） | PASS | 当初は未記入で、high-risk では FAIL。機械値つきの表を追加した |
| C1-SUP-PLAN-01 No Placeholders | PASS | `TBD` / `TODO` / 後で実装 / 必要に応じて / 適切に を grep し、該当は todo.md の題名だけ |
| C1-SUP-PLAN-02 Task Sizing | PASS | スライスごとに PR・テスト・戻し方が分かれる |
| C1-TODO-08 タスク粒度 | WARN | 「S1: decision」などは 2〜5 分の粒度ではない。スライス内の順序は records → progress → decision。exec の開始時に分ける |
| C1-TODO-09 depends_on | PASS | 前提になる選択とスライスを各項目に記載 |
| C1-TODO-10 チェックポイント | PASS | スライスの merge ごと |
| C1-TODO-11 Iron Law | PASS | C-3 の再発行を Human の未完了項目として置き、それまで BLOCKED が続くと明記 |
| C1-TODO-12 完了条件 | PASS | test-cases「Slice assignment」 |
| C1-TODO-RB rollback | PASS | S1〜S4 の実装項目に記載。TA-102 の変更は S1 の revert で戻る |
| C1-TEST-13 AC→TC 網羅 | PASS | C1-PLAN-01 と同じ |
| C1-TEST-14 具体性 | PASS | 期待値は値で書いてある。DC-14 と DI-46 は変更前でも満たすので、回帰と明記し、証拠に数えない |
| C1-TEST-15 エッジケース | PASS | 256 / 257 件、27042 / 27043 byte、71 / 72 文字、空、非 ASCII、seq の重複 |
| C1-B1B2-16 確認質問 | PASS | 11 件を Human が選択（decision-log） |
| C1-B1B2-17 アプローチ比較 | PASS | 選択ごとに 2〜3 案と代償を decision-log に記録 |
| C1-SEC-01 秘密情報 非接触 | PASS | 秘密情報を扱わない。4 文書に作業者の PC の絶対パスが無いことを grep で確認 |
| C1-SCOPE-DISC-01 発見事項の分離 | PASS | B-8 / B-13、Mode B（#1467）、delivery 側（#1395）を別の担当に分離 |
| C1-UI-01 | N/A | UI なし |

件数: PASS 22 / WARN 2 / FAIL 0 / N/A 1。判定: **PASS（WARN 2 件）**。

自動修正: Stop Condition と Replan Triggers を追加（C1-PLAN-08 / 09）。Mode判定の変更ファイル数を 3-5 から 8 件の見込みに直した（最終判定は high-risk のまま）。

## 簡易 C-1（2026-12-25 / Revision 2.11、C-2 R1〜R3 の反映後）

対象: plan sha256 `fb598e8bc9943efdb4cae5b324dc95f9cd0d5c82849c9f334876c60e89f9e038`。R-126〜R-157 の反映で変わった項目だけを見直した。残りは上の結果のまま。文書の確認だけで、作成者自身の照合である。

| check_id | 判定 | 根拠 |
|---|---|---|
| C1-PLAN-01 受入基準網羅性 | PASS | 判定の手順 1〜8 と pbi-input は不変 |
| C1-PLAN-02 Unknowns 処理 | WARN | 上の未確定に、保護対象の外から評価器を変える経路（R-145 / R-154、`READ-5`）と、S4 と #1672 の順序（R-144）が加わった。担当と時期は書いてある |
| C1-PLAN-03 スコープ制御 | PASS | S1 に正本 1 件と docstring 1 件、S4 に canon 1 件が加わり、変更ファイルは 11 件の見込み。Mode判定と一致 |
| C1-PLAN-04 テスト戦略 | PASS | 追加した DV-24・DD-19・DP-23 は S1、RT-06 の変更は S4、IT-19・IT-20 は #1395。「Slice assignment」の範囲に入る |
| C1-PLAN-06 依存関係 | PASS | ★ 8 件と読み方 6 件の数が plan・todo・status・INDEX・current-state で一致（grep） |
| C1-PLAN-08-AEE / 09-AEE | PASS | 開始前の条件と成果物の条件を分け、作業文書を件数から除いた（R-143 / R-151） |
| C1-TODO-08 タスク粒度 | WARN | 変わらず。exec の開始時に分ける |
| C1-TODO-RB rollback | PASS | S1 を戻す前に S2〜S4 を戻すと明記（R-133） |

判定: **PASS（WARN 2 件、FAIL 0 件）**。R-150〜R-157 の是正は独立レビューを受けていない（review-external.md「収束判定と残存脅威」）。

## 簡易 C-1（2026-12-25 / Revision 2.11、R-158〜R-173 の反映後）

対象: plan sha256 `293863f5bf8eb3317334723e188fd00e270f17e75dd6f9760d5e898f667f22ba`。変わった項目だけを見直した。作成者自身の照合である。

| check_id | 判定 | 根拠 |
|---|---|---|
| C1-PLAN-01 受入基準網羅性 | PASS | 判定の手順 1〜8・I-*・P-*・選択 11 件の表・decision-log・pbi-input は `c6afde1c` から不変（diff） |
| C1-PLAN-02 Unknowns 処理 | WARN | 前回と同じ。R-166〜R-173 の是正は独立レビューを受けていない |
| C1-PLAN-04 テスト戦略 | PASS | RT-09 は S4、IT-19 (d)・(e) は #1395 に割り当て済み |
| C1-PLAN-06 依存関係 | PASS | `READ-6` の 4 つの場合が plan 2 か所・todo 2 か所・IT-19 で一致。読み方は 6 件のまま |
| C1-PLAN-08-AEE | PASS | Stop Condition の最後の項目を、merge しようとする時点の条件に書き直した（R-161） |
| C1-TODO-08 タスク粒度 | WARN | 変わらず。exec の開始時に分ける |

判定: **PASS（WARN 2 件、FAIL 0 件）**。
