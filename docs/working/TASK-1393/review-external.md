# EXTERNAL / FALLBACK REVIEW — TASK-1393 PLAN

Status: C-2 R2 実施済み（2026-09-28。下記「C-2 R2」節、収束）。C-2 R1 実施済み（2026-09-25 / Revision 2.2 = `bf562301`。下記「C-2 R1」節）。C-2 R2 は未実施。以下、旧記載: C-2 R1 未実施（下記 R-001〜R-006 は PR #1407 の独立レビュー（2026-09-24）と、その是正時の正本照合で出た指摘。C-2 の 2 ラウンドは別途必要）

Questions:
1. Is decision priority fail-closed and non-ambiguous?
2. Is mapping inconclusive -> HUMAN_ESCALATED/VERIFIER_UNAVAILABLE too coarse for current taxonomy?
3. Does repairability have a stable enough value contract?
4. Is PR convergence input too much authority for the Decision Engine?
5. Is freshness checking sufficient without head/source binding in every first-slice case?
6. Can model PASS influence any deterministic-failure branch?
7. Can the API accidentally accept Worker self-report or precomputed Outcome?
8. Does the EventDraft adapter stay pure and storage-free?

## 指摘（追記専用）

出典: PR #1407 コメント「独立レビュー（2026-09-24 / head `874f4fb2` / origin/main `d6a2216f`）」。R-005 / R-006 は是正時に `docs/ai/ai-loop-v2/taxonomy.md` と照合して追加。

| ID | severity | 指摘 | 是正 |
|---|---|---|---|
| R-001 | major | DENIED / HUMAN_REQUIRED を受けたときの結果が、「Decision order」1 では fail closed、「Policy scope」では `DecisionInputError` / unsupported-policy result と 2 通りに書かれていた | Human 裁定（2026-09-25「正本準拠」）: `DENIED` → step 4 で stop / BLOCKED / [POLICY_DENIED] の Decision を返す。`HUMAN_REQUIRED` と未知値 → step 0 で `DecisionInputError`。Policy scope は表 1 つに統一 |
| R-002 | minor | Freshness が PASS にしか掛かっておらず、古い artifact の FAIL で repair が再発火しうる | PASS と FAIL の両方を `current_artifact_ref` に拘束。stale FAIL は無視し、current artifact に結果が無ければ step 3（VERIFIER_UNAVAILABLE） |
| R-003 | minor | 「deterministic FAIL だが FailureRecord が無い」の期待値が Decision order に無かった | step 0 で `DecisionInputError`（呼び出し元の契約違反）。FailureRecord に `verification_ref` を追加して対応付けを判定可能にした |
| R-004 | minor | INDEX.md / current-state.md / decision-log.jsonl が無い | 生成 |
| R-005 | major | plan の Policy 語彙 `ALLOW` が正本（taxonomy §5: `AUTO_APPROVED` / `HUMAN_REQUIRED` / `DENIED`）に存在しない | `AUTO_APPROVED` に統一。`ALLOW` は未知値として `DecisionInputError`（DC-20e） |
| R-006 | major | Policy を判定順の先頭に置いていたが、正本 §5 は「Verdict は Verifier evidence の後に評価され、deterministic FAIL を上書きできない」 | Policy（DENIED）を step 4 へ移動。DENIED + fresh deterministic FAIL は repair/replan（DC-20c） |

### 是正差分への敵対レビュー（2026-09-25 / 独立エージェント / R-001〜R-006 是正後の作業ツリー）

§7-quater の 2 ラウンド目の観点（是正が効いているか・是正で生じた穴）。判定: 要是正。#1392 の遷移 allowlist は #1406 head `c48843ab` で実物照合済み。

| ID | severity | 指摘 | クラス | 是正 |
|---|---|---|---|---|
| R-007 | critical | 「required verifier に fresh な結果が無ければ step 3」としたが、`decide()` に required の集合が無い。required な verifier Y が stale FAIL のみ・別の X が fresh PASS のとき、FAIL が無視され MERGE_READY になる（是正前は repair）。どの step にも当たらないときの既定値も無かった | 新（R-002 の是正で発生） | `required_verifiers` を必須入力に追加（空は step 0）。step 3 を required 単位で定義。step 7 = 既定は stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE]。DC-03c / DC-04e と変異を追加 |
| R-008 | major | VERIFYING で観測したばかりの FAIL には FailureRecord が無いのが正常なのに、step 0 で例外にしていた。Decision の action と #1392 の遷移 allowlist が噛み合わない | 新（R-003 の是正で発生） | state ごとの表（受理する state / 必須入力 / Decision）を追加し、Decision に `next_state` を追加。VERIFYING の FAIL → continue / DIAGNOSING。FailureRecord 必須は DIAGNOSING / PR_CONVERGING のみ。PR_CONVERGING の replan_required は allowlist に辺が無く `DecisionInputError` |
| R-009 | major | HUMAN_REQUIRED を step 0（Verifier より前）で raise しており、§5 と Human 裁定「Verifier の後」に反する | R-006 と同型の是正漏れ | step 3a へ移動。DC-20f / DC-20g を追加 |
| R-010 | major | WAITING_* が step 1〜6 に進み、AI が Human 待ちを自律で抜けうる。「terminal lifecycle_state」が未定義 | 既出（state rule の曖昧さ）の是正漏れ | 受理する state を 4 つに限定し、それ以外（WAITING_* / PLANNING / EXECUTING / REPAIRING / REPLANNING / Outcome 名）は step 0。DC-01b〜01d |
| R-011 | major | fresh FAIL が複数あるとき（repairability の混在、同じ verifier の PASS と FAIL の同時存在）の規則が無い | 新 | replan_required が 1 件でもあれば replan。同じ verifier の PASS と FAIL は `DecisionInputError`。DC-04b / DC-04d |
| R-012 | minor | step 1 / 3 の停止に DENIED が隠れ、POLICY_DENIED が stop_reasons から消える | 新 | DENIED があれば outcome を BLOCKED にし、POLICY_DENIED を追加。DC-20h / DC-20i |
| R-013 | minor | test-cases の期待値が「not X」の形のままで、結果が 1 つに決まらない | 既出（R-003 と同型）の是正漏れ | 全 DC の期待値を action / next_state、outcome / stop_reasons、または例外まで固定 |
| R-014 | minor | repair のたびに artifact が変わるので NO_PROGRESS が発火せず、budget 系の Stop Reason も範囲外の宣言が無い | 新 | plan「Out of scope: budget and repetition」に所有者と残存リスクを明記。[P1 / Human] budget 無しで出してよいか |

収束判定: R2 で新クラスが 5 件（R-007 / R-008 / R-011 / R-012 / R-014）出たため未収束。R3 を実施する。

### 敵対レビュー R3（2026-09-25 / 独立エージェント / R-007〜R-014 是正後の作業ツリー）

判定: 要是正（未収束）。R-007〜R-014 は書かれた範囲では効いている（next_state は全件が #1392 allowlist `c48843ab` の辺。DC と plan の食い違いなし）。ただし R2 の是正から新クラスが 2 件出た。

| ID | severity | 指摘 | クラス | 状態 |
|---|---|---|---|---|
| R-015 | major | `required_verifiers` を無検証で信頼している。required={(M, independent_model)} だと、deterministic の結果が 0 件のまま MERGE_READY になる。Decision / EventDraft にも残らない。照合キーも `verifier_id` と `(verifier_id, kind)` が混在 | 新（R-007 の是正で発生） | open |
| R-016 | major | Decision に from_state が無く、`next_state` と #1392 が commit する実際の遷移を突き合わせる主体がどこにも無い。Decision は continue / DIAGNOSING なのに VERIFYING→PR_CONVERGING が commit されても、allowlist 上は正しい辺なので通る | 新（R-008 の是正で発生） | open（#1391 / #1392 と所有者を決める P1） |
| R-017 | major | 表の「Required inputs」のうち step 0 が強制するのは FailureRecord だけ。`progress=None` を渡せば NO_PROGRESS を無効化できる。`pr_convergence=None` も通る。ProgressAssessment は単数形で、複数 FR にも freshness にも対応していない | 既出（R-007 と同型: 入力の不在を有利な側に読む）の是正漏れ | open |
| R-018 | major | HUMAN_REQUIRED と DENIED が同時にあると、step 3a の raise が step 4 の BLOCKED より先に出る。denied された Run が非終端のまま残る | 既出（R-012 と同型）の是正漏れ | open |
| R-019 | minor | DIAGNOSING で fresh FAIL が無いと step 7 に落ち、事実と違う VERIFIER_UNAVAILABLE を出す | 新（step 7 の既定値で発生） | open |
| R-020 | minor | step 2 の replan_required 判定が、stale な FAIL を指す FR まで拾う | 既出（R-002 と同型）の是正漏れ | open |
| R-021 | minor | 上限の無い経路が他に 3 つある（PR_CONVERGING の continue / null、PLAN_VERIFYING ⇄ REPLANNING、HUMAN_REQUIRED 下での repair の継続）が、残存リスクに書かれていない | 既出（R-014 と同型）の是正漏れ | open |

収束判定: **未収束**。R1→R2→R3 と毎ラウンド新クラスが出ており（R2: 5 件、R3: 2 件）、R3 の新クラスはどちらも前ラウンドの是正で入れた入力・フィールドから生じた。§7-quater により、打ち切りではなく **設計モデルを疑う** 段階と判定し、継ぎ当ての是正を止めて Human に返す。

R3 の設計提案（未採否）: state 別の DecisionInput 契約（必須入力・許される kind・FailureRecord と fresh FAIL の対応・progress の「初回」と「省略」の区別）を 1 つの値にまとめ、step 0 で一括検査する。Decision には from_state と required_verifiers（または LoopContract ref）を記録し、Decision と実際の遷移の一致をどこで検査するかを #1391 / #1392 と決める。

#### 回避クラス台帳（追記専用）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| 入力の不在を有利な側に読む | required の verifier に stale 結果しか無い → 別 verifier の PASS で MERGE_READY | R2 | R-007（required_verifiers と step 7） | R1 の是正（stale FAIL を無視）で初めて「結果が無い」状態が生まれた |
| state と遷移の対応が無い | VERIFYING の FAIL を例外にし、DIAGNOSING への遷移が記録されない | R2 | R-008（state 表と next_state） | R1 は Decision を state から独立した値として見ていた |
| 呼び出し側が渡す契約値を無検証で信頼する | required={model だけ} で MERGE_READY | R3 | 未是正（R-015） | R2 の是正で新たに入った入力 |
| Decision と実際の遷移の結びつきが無い | Decision は DIAGNOSING、commit は PR_CONVERGING | R3 | 未是正（R-016） | R2 の是正で新たに入ったフィールド |
| 内容による同一性が過去の区切りの観測を復活させる | Replan 前の D PASS が revert で同じ tree に戻り bound → 未実行のまま MERGE_READY | Rev2-R4 | 未是正（R-042） | SHA 同一性では revert も新 SHA で、同じ artifact に戻れなかった。R-037 の tree 化で初めて成立 |
| 解除条件の同一性が内容でなく名前 | 空 commit で artifact が「変わり」sticky FAIL と NO_PROGRESS が解除 | Rev2-R3 | 未是正（R-037） | R-036 で初めて SHA と定義され、sticky 化で解除条件が突破口になった |
| state の前提が state 内の後続観測で失効する | DIAGNOSING 入り後の CI 再実行 PASS で前提の FAIL が消え、DI-18 で張り付く | Rev2-R2 | R-030（artifact 単位の sticky FAIL） | R-022 の是正で同じ artifact 上の上書きが初めて生まれた |
| 後勝ちで FAIL を消す | flaky な verifier の FAIL→PASS で MERGE_READY | Rev2-R2 | R-031（同上） | R-022 以前は FAIL が常に勝っていた |
| revision の CAS が遷移を伴わない event を覆わない | 入力構築後の FAIL 記録が commit を止めない | Rev2-R2 | R-032（input_last_event_seq の CAS を #1392 に依頼） | 最新判定が無いうちは後続 event が判定を覆す構図が表に出なかった |
| fresh に時間順が無い | repair で artifact が変わらず同じ artifact に FAIL が 2 件 → I-5 で例外（NO_PROGRESS に届かない）。または呼び出し側が古い PASS だけ渡して MERGE_READY | Rev2-R1 | R-022（observed_seq と verifier ごとの最新） | R1〜R3 は「artifact が変わった後」だけを想定していた。同じ artifact の再検証は Rev2 の I-5 で初めて規則の対象になった |

### Revision 2 と敵対レビュー Rev2-R1（2026-09-25）

Human 設計判断（PR コメント 2026-09-25）に沿って plan / test-cases を作り直した（Revision 2）。R-015〜R-021 は設計変更で扱った（下の監査表）。その Revision 2 に対する独立エージェントの敵対レビュー:

判定: 要是正（未収束）。3 state × 入力の総当たりで結果は一意、step 8 は到達不能、遷移表は #1392 allowlist（`2f64beb0`）と一致。新クラス 1 件（R-022）、既出クラスの是正漏れ 4 件。

| ID | severity | 指摘 | クラス | 是正 |
|---|---|---|---|---|
| R-022 | major | fresh を artifact の一致だけで決めており時間順が無い。同じ artifact の再検証（repair で artifact が変わらない、CI 再実行）で I-5 が発火するか、呼び出し側が古い PASS を選べる | 新 | VerificationResult に `observed_seq`（#1391 の event 連番）。fresh =「束縛済みかつ verifier ごとの最新」。I-5 は同じ seq の重複のみ拒否。DV-16 / DV-17 / DD-10 / DP-13 / DI-28 |
| R-023 | major | `decided_in_state` と snapshot の state の照合が #1406 への依頼に無い。lifecycle_state を偽ると FR 必須・NO_PROGRESS を迂回できる | 既出（Decision と遷移の結びつき）の是正漏れ | #1406 に追加依頼（issuecomment-5826447020）。plan「Transition ownership」「Trust boundary」、IT-01 |
| R-024 | major | pr_convergence が current artifact に束縛されていない | 既出（R-002）の是正漏れ | `observed_artifact_ref` を必須にし P-2 で一致を検査。DI-27 |
| R-025 | major | required_verifiers の中身が LoopContract と照合されない | 既出（R-015）の是正漏れ | `loop_contract_ref` を必須（I-8）にして payload に記録。照合は #1395 / #1391（Trust boundary、IT-03） |
| R-026 | major | FIRST_ITERATION の真偽を誰も検査しない。ProgressAssessment を直接作れるかが未定義。payload に progress が残らない | 既出（R-017）の是正漏れ | ProgressAssessment は assess_progress からのみ。payload に progress 種別と fingerprint 集合。初回判定は #1395 / #1391（IT-05） |
| R-027 | minor | DI-09 の期待値が I-4 と食い違う | 既出（R-013） | I-4 を required_verifiers と results を合わせた検査に拡張 |
| R-028 | minor | VERIFYING の repair を repair round として数えると水増しになる | 新（軽微） | plan に語義を明記。repair round は DIAGNOSING / PR_CONVERGING の repair のみ |
| R-029 | info | PLAN_VERIFYING 後続化で Initial Plan Verification を判定する主体が第一リリースに無い | 既出（R-021） | Known limitations に残存リスクとして明記 |

共通の構造: R-023 / R-025 / R-026 と R-015 は「純関数の #1393 には検証できない、呼び出し側申告値の真偽」。個別の検査を #1393 に足すのではなく、plan に「Trust boundary」節を設け、値ごとに検証主体（#1392 / #1395 / #1391）と検査を割り当て、payload に記録して検査可能にした。これらの検査の実装は第一リリースの完了条件。

### 敵対レビュー Rev2-R2（2026-09-25）

判定: 要是正（未収束）。R-023 / R-024 / R-027 / R-028 / R-029 は閉じた。R-022 の是正（observed_seq と「verifier ごとの最新」）から新クラス 3 件。#1391 の `event_seq` は plan に存在（1 から +1、#1392 がロック内で採番、revision とは独立）。

| ID | severity | 指摘 | クラス | 是正 |
|---|---|---|---|---|
| R-030 | major | 最新だけが有効なため、DIAGNOSING に入った後の CI 再実行（PASS / unavailable）で前提の FAIL が消え、DI-18 で毎回例外 → DIAGNOSING に張り付く | 新「state の前提が state 内の後続観測で失効する」。前ラウンドは artifact だけで freshness が決まり、同じ artifact 上の上書きが無かった | 最新ではなく artifact 単位の verdict（FAIL は artifact が変わるまで固定）。DD-11 / DD-12 |
| R-031 | major | 後勝ちで FAIL が消え、flaky な verifier の「緑になるまで再実行」が MERGE_READY への正規経路になる | 新「後勝ちで FAIL を消す」。R-022 以前は FAIL が常に勝っていた | 同上（FAIL は sticky）。DV-17 の期待値を repair に変更 |
| R-032 | major | `verification_recorded` は revision を変えないため、入力構築後に記録された FAIL を revision の CAS が覆わない（TOCTOU） | 新「revision の CAS が遷移を伴わない event を覆わない」。最新判定が無いうちは後続 event が判定を覆す構図が無かった | `input_last_event_seq` を入力と payload に。#1392 に「stream 末尾の event_seq が超えていれば reject」を依頼。IT-04 |
| R-033 | major | payload が結果の中身を束縛していない。VerificationResult と event の対応が未定義 | 既出（契約値を無検証で信頼） | VerificationResult は受理済み `verification_recorded` event からのみ構築（`event_ref` / `observed_seq`）。payload に全 bound 結果の `event_ref` |
| R-034 | major | LoopContract を Run に束縛する event が無く、required_verifiers の照合元が存在しない | 既出（R-015 / R-025） | 「第一スライスでは未所有」と明記し、#1391 `plan_contract_bound` への束縛を Dependency / リリース条件に |
| R-035 | minor | verification_ref の一意性が無い | 既出（I-7） | I-5 に追加。DI-29 |
| R-036 | minor | artifact_ref と head SHA の名前空間が未定義 | 既出（R-024） | 第一スライスでは artifact ref = 候補の head commit SHA と定義 |

Trust boundary の脅威モデルも明記した: DecisionInput を組み立てる #1395 は Worker ではなく stream を読む決定的コードであり、防ぐ対象は Worker / fixture の自己申告と、構築から commit までの stream の変化。#1395 自体の欠陥は監査（stream から Decision を再計算して比較）で検出する。

### 敵対レビュー Rev2-R3（2026-09-25 / 上限ラウンド）

判定: 要是正（未収束）。R-030 / R-031 / R-033〜R-036 は閉じた（artifact 単位の verdict で順序非依存・結果一意、step 8 到達不能）。freshness モデル自体は安定し、新クラスは「解除条件と束縛の境界」に出た。**上限 3 ラウンドに達したため是正を止め、Human 判断へ返す**（以下は open）。

| ID | severity | 指摘 | クラス | 状態 |
|---|---|---|---|---|
| R-037 | major | artifact の同一性が commit SHA なので、空 commit / amend / rebase で「artifact が変わった」ことになり、sticky FAIL と NO_PROGRESS が同時に解除される → flaky な D の再実行で MERGE_READY | 新「解除条件の同一性が内容でなく名前」。R-036 で初めて SHA と定義され、sticky 化で解除条件が突破口として意味を持った | open（是正案: 同一性を tree hash に。SHA は head_sha として別に持つ） |
| R-038 | major | CAS の `expected_last_event_seq` と payload の `input_last_event_seq` の結びつきが無い。同じ transaction 内で decision_made より前に置いた FAIL は CAS も監査もすり抜ける | 既出（R-032 / R-016）の是正漏れ | open（是正案: #1391 の stream 検証に「decision_made の直前の event_seq == input_last_event_seq」。#1392 は decision_made を含む transaction で expected を必須化し payload と一致を要求） |
| R-039 | major | FailureRecord に event 束縛が無く、Trust boundary 表にも行が無い。repairability の取り違えを監査で検出できない | 既出（R-033）の是正漏れ（FR 側） | open（是正案: FR は受理済み `failure_recorded` event からのみ構築し、payload に event_ref と repairability） |
| R-040 | minor | 後続の FAIL で「latest FAIL」が動き、既存 FR が I-7 違反になる。「後続観測は前提を失効させない」は言い過ぎ | 既出（R-030） | open（是正案: 再診断を要すると明記し主体を #1395 に。または FR を入り口の FAIL に固定） |
| R-041 | minor | verdict を変えない同じ artifact 上の結果が evidence_delta に入るか未定義。入れば無限 repair、入れなければ NO_PROGRESS | 新（軽微）。sticky 導入で verdict と progress が同じ観測を別解釈 | open（是正案: evidence_delta から除外と定義） |

### 敵対レビュー Rev2-R4（2026-09-25 / Human 承認の追加 1 ラウンド）

判定: 要是正（未収束）。R-037 / R-038 / R-040 は閉じた（`+1` 規則は #1392 の手順 8 / 9 と合わせ、終端 `[decision_made]` と遷移 `[decision_made(n+1), state_transitioned(n+2)]` の 2 形で成立し正常系を壊さない。ただし #1392 head `2f64beb0` には依頼 4 件とも未反映）。R-039 は部分的、R-041 は定義上閉じた。新クラス 1 件。**追加ラウンドも収束しなかったため是正を止め、Human 判断へ返す**（以下は open）。

| ID | severity | 指摘 | クラス | 状態 |
|---|---|---|---|---|
| R-042 | major | 同一性を tree だけにしたため、revert で tree が戻ると、前の iteration や Replan 前の契約で記録した結果が再び bound になる。v2 で一度も実行していない D の旧 PASS で MERGE_READY | 新「内容による同一性が過去の区切りの観測を復活させる」。SHA のときは revert も新 SHA で、同じ artifact に戻ることが構造上なかった | open（是正案: bound に「observed_seq > 最新の plan_contract_bound の seq」を追加、または結果に loop_contract_ref を持たせる） |
| R-043 | major | 同じ FAIL に複数の failure_recorded があると #1395 が選べる。repairability の反転を監査で検出できない | 既出（R-022 / R-039）の是正漏れ | open（是正案: verification_ref ごとに FR 1 件を #1391 validate_append で強制、または最大 seq の FR を規則に） |
| R-044 | minor | evidence_delta の定義は結果集合から機械的に決まるのに入力値のまま。PR-10 は変異を殺せない（素通り） | 既出（R-026） | open（是正案: 純関数 `derive_evidence_delta` を #1393 に置き基準時点を定義） |
| R-045 | minor | 再診断は decision を生まないため、budget の単位（decision 回数）では数えられない | 今回の是正で発生（軽微） | open（是正案: budget に「failure_recorded 件数」を追加） |
| R-046 | minor | `+1` の load 時検査を #1392 だけに依頼しており、#1391 の stream 検証（監査経路）では掛からない。1 transaction に decision_made 2 件でも `+1` を満たせる | 既出（R-016 / R-038） | open（是正案: 規則を #1391 validate_append / validate_stream の所有に。「1 transaction に decision_made は 1 件」を依頼に追加） |

補足（残存脅威として明記を推奨）: tree 同一性でも 1 バイトの意味のない変更で tree は変わるため、sticky FAIL が保証するのは「同じ内容の再実行では緑にならない」ことだけで、変更後の flaky PASS を抑えるのは budget だけ。`+1` 規則を満たすには #1395 が入力の event を Decision より前の transaction で commit しておく必要がある。

### 敵対レビュー Rev2-R5（2026-09-25 / Revision 2.1 = `4154a459` / 独立エージェント）

前提: Human 決定（2026-09-25）で #1393 の保証範囲を「Decision = f(DecisionInput) と、DecisionInput だけで検査できる規則」に絞り、stream 束縛は #1422（B-1〜B-7）へ切り出した。R-042 / R-044 / R-045 を純関数の規則で是正し、R-043 → #1422 B-7、R-046 → #1422 B-3 へ移管した上での 1 ラウンド。

判定（レビュアー）: 要是正（収束、是正漏れのみ）。新しい回避クラスは 0 件。ただし R-047 は R-042 の是正で生まれた MERGE_READY 経路で、R-037 と同型と判定したのはレビュアーの判断（「契約の区切りで解除される」を独立クラスと見れば未収束）。**収束の裁定は Human に返す。**

閉鎖確認: R-042 部分的（区切り前の PASS は revert 後も bound にならない＝DV-21 / DP-14。残りは R-047 / R-050 / R-054）/ R-044 閉じた（evidence_delta は verdict の対から導出。PR-10 が「最新の結果」変異を殺す）/ R-045 閉じた（budget に failure_recorded 件数）。

| ID | severity | 指摘 | クラス | 状態 |
|---|---|---|---|---|
| R-047 | major | bound の契約区切りが FAIL にも掛かるため、tree T の D FAIL(40) → replan_required → 再束縛(50) → tree は T のまま → flaky PASS(60) で continue → MERGE_READY。DV-22 がこれを正しい期待値として固定。replan は Diagnoser（モデル）が起こせる | 既出 R-037 と同型（内容が変わらずに sticky FAIL が解除）。R-042 の是正から発生 | open（是正案: 区切りを非対称に。PASS / unavailable は区切りで失効、同じ tree・同じ (verifier_id, kind) の FAIL は区切りをまたいで sticky。DV-22 を repair に） |
| R-048 | major | `policy_verdicts` と `pr_convergence` が受理済み event に束縛されていない。DENIED を渡し忘れると MERGE_READY。seq を持たないので +1 規則も監査も掛からない | 既出 R-033 / R-039 / R-024 の是正漏れ | open（是正案: event から構築し event_ref / observed_seq を I-9 の対象に。Run 中の DENIED は必ず含める。#1422 に B-8） |
| R-049 | major | #1422 B-1〜B-7 に割り当ての無い stream 不変条件が残る: 結果集合と FR 集合の完全性、FIRST_ITERATION の真偽、previous_* の真偽、監査（所有者 follow-up）。リリース条件に監査が無い | 既出 R-034 の是正漏れ（切り出しで再露出） | open（是正案: `(contract_bound_seq, input_last_event_seq]` 区間の verification_recorded 集合 == payload の ref 集合を load 時に照合。#1422 に B-8 以降、または監査をリリース条件へ） |
| R-050 | minor | I-10 が contract_bound_seq = 0（区切り無し）を受理し、R-042 の規則を丸ごと無効にできる | 既出 R-007 | open（是正案: `>= 1`、Notation の既定値を 1） |
| R-051 | minor | seq 空間の一意性を検査していない（結果の observed_seq == contract_bound_seq を DV-23 / AV-01 が正常入力扱い、FR と結果の seq 重複も通る） | 既出 R-035 | open（是正案: 結果・FR・contract_bound_seq の seq を一括で一意に。DV-23 / AV-01 は DecisionInputError、inclusive 変異は 49 / 51 の対で殺す） |
| R-052 | minor | previous_* の基準点が 1 つに決まらない（previous_verdicts は DIAGNOSING または PR_CONVERGING、IT-05 は DIAGNOSING のみ、previous_records / previous_artifact_ref は未定義）。previous_verdicts の値域も未検査 | 既出 R-026 / R-044 | open（是正案: `previous_decision_ref` 1 つから全 previous_* を取る。値域検査。IT-05 に PR_CONVERGING） |
| R-053 | minor | DV-21 / DV-22 / DP-14 に input_last_event_seq の指定が無く、期待値が一意に決まらない | 既出 R-013 | open（是正案: 例 70 を明示） |
| R-054 | minor | #1422 B-2 本文に IT-10 の照合（payload の contract_bound_seq == 直前の最新 plan_contract_bound の seq）が無い。B-7 は「その FAIL より後の failure_recorded を全部渡す」契約にすれば純関数で閉じられる | 既出 R-043 / R-034（境界の揺れ） | open（是正案: B-2 に IT-10 を追記。B-7 の純関数化を検討） |

### C-2 R1（2026-09-25 / Revision 2.2 = `bf562301`）

2 レーン（review-principles §7-bis）。
- 設計妥当性レーン: Codex CLI 0.157.0 `codex exec -s read-only`。実行モデルは rollout ログで `gpt-6-luna` と確認済み。判定は **FAIL**（major 2 / minor 1）
- コードベース整合レーン: 独立エージェント（Claude）。照合先は PR #1402 head `583608b0`（#1391〜#1395 の実装を持つ唯一の PR）と PR #1406 head `d01fcbeb`。判定は **WARN**（major 5 / minor 5 / info 2）

オーガナイザーが一次ソースで照合した点: taxonomy §3 / §5 の文言（R-055）、#1402 の `Closes #1393` と `decision_core.py` の存在（R-058）、`run_event.py` の failure キー集合に `verification_ref` が無いこと（R-059）、convergence の required キー 5 つ（R-060）、`SHA256_RE`（R-061）、#1406 の head が `d01fcbeb` であること（R-063）。

| ID | レーン | severity | 指摘 | 是正 / 状態 |
|---|---|---|---|---|
| R-055 | 設計 L-A1 | major | D FAIL + DENIED が repair（DV-13 / DD-08）になり、taxonomy §3 で「終了」とされる Run を修理し続ける。修理しても MERGE_READY には届かず、最後は BLOCKED になる | **open（Human 判断）**: 現行の規則は R-001 / R-006 の Human 裁定（正本準拠。Verdict は Verifier の後に評価）に基づく。推奨案は「DENIED なら必ず stop / BLOCKED / [POLICY_DENIED]。FAIL は evidence として残す」。「上書きできない」は FAIL を成功扱いにしない意味で、停止とは矛盾しない |
| R-056 | 設計 L-A2 | major | `pr_convergence` の ci / required_reviews / scope の型と合格基準が無く、scope の照合主体も書かれていない | reflected: 型と合格値を定義し、scope は #1395 の決定的 observer が LoopContract の許可範囲と照合した結果（pass / fail）とした。DP-03 を値つきに |
| R-057 | 設計 L-A3 | minor | todo の敵対レビュー項目が未完了のままで、監査表と食い違う | reflected |
| R-058 | 整合 L-B1 | major | PR #1402 が `Closes #1393` を掲げ、別設計の `decide()` を持つ（後の結果が勝つ / sticky 無し / VERIFIER_UNAVAILABLE は BLOCKED / scope を decide 自身が判定） | **open（Human 判断）**: #1402 の decision_core を置き換えるか・破棄するか、#1402 の `Closes #1393` を外すか。plan には module path と Dependency 行を追加（置き換える前提、Human の確定待ち） |
| R-059 | 整合 L-B2 | major | #1391（#1402 実装）の `failure_recorded.failure` に `verification_ref` が無く、I-7 を event から組み立てられない | reflected（Dependency）: #1422 B-12 候補「failure_recorded が verification_ref を運ぶ」。#1422 への追記は Human 承認待ち |
| R-060 | 整合 L-B3 | major | convergence のキー集合に head / artifact が無く、P-2 を event から満たせない | reflected（Dependency）: #1422 B-8 に `observed_artifact_ref` の追加を含める（追記は Human 承認待ち） |
| R-061 | 整合 L-B4 | major | #1391 の artifact ref 形式 `sha256:<64hex>` で git tree hash を表せない | reflected: 表記を `sha256:` + SHA-256(`git-tree:` + tree object id) と定義。所有は B-1 |
| R-062 | 整合 L-B5 | major | `decision_made` payload のサイズに上限が無い（#1392 の terminal reserve が上限を前提にしている）。#1391 の `decision` オブジェクトのキー構造との対応も未定 | reflected: `MAX_INPUT_REFS` を超える入力は `DecisionInputError`（値は #1392 と合意、Dependency）。キーの対応は exec 前の Preflight |
| R-063 | 整合 L-B6 | minor | #1406 の照合 SHA が古い（`2f64beb0` → `d01fcbeb`。表の内容は一致） | reflected |
| R-064 | 整合 L-B7 | minor | 「contract が verification より前に束縛される」を保証するのは #1391 ではなく #1392 の create envelope | reflected |
| R-065 | 整合 L-B8 | minor | #1391 の validate_stream が再束縛を binding drift として拒否する | reflected（Dependency）: B-2 の前提に追加 |
| R-066 | 整合 L-B9 | minor | #1391 の `progress_assessed` / `repair_attempted` に呼び出し側が与える no_progress / evidence_delta があり、真実の源が 2 つになる | reflected: DecisionInput には使わないと明記し、DC-11 を追加 |
| R-067 | 整合 L-B10 | minor | 値オブジェクトと「公開 constructor なし」の実現方法が未指定 | reflected: frozen dataclass + tuple / frozenset、module 内部の sentinel token。例外は `DecisionInputError(ValueError)` |
| R-068 | 整合 L-B11 | info | VERIFIER_UNAVAILABLE を HUMAN_ESCALATED にした理由の記録が無い（taxonomy の許容例は BLOCKED） | reflected: decision-log に記録 |
| R-069 | 整合 L-B12 | info | 「B-8〜B-11 は提案中」が古い（#1422 の本文に反映済み） | reflected |

追加すべき AC 候補（整合レーンから設計妥当性レーンへ返されたもの）: exec 前の Preflight（#1391 の語彙 4 点 = R-059 / R-060 / R-061 / R-062）/ payload のサイズ上限 / DC-09 の静的境界に positive control（`scripts/ai-loop-v2/` が ta-70 と `check_exec_boundary.py` の対象外。対象に加える変更が HO パスに当たる場合は Human が適用）/ #1402 との関係（R-058）/ event の `id` と plan の `verification_ref` / `failure_ref` の対応表。→ plan の「Preflight before exec」節に取り込んだ。

### C-2 R2（2026-09-28 / Revision 2.4 = `b61c6801`）

焦点: R1 の是正が効いているか、R-055 の判定順変更で生まれた穴（§7-quater）。
- 設計妥当性レーン: Codex CLI 0.157.0。実行モデルは rollout ログで `gpt-6-luna` と確認。判定 **FAIL / 未収束（新クラス 2 と主張）**
- コードベース整合レーン: 独立エージェント（Claude）。照合先は #1402 `583608b0` と #1406 `e4aaeb91`。判定 **WARN / 収束（新クラス 0）**

**収束の裁定（オーガナイザー）: 新クラス 0 件、収束。** 設計妥当性レーンが「新」とした 2 件は既出のクラスに当たる。
- L-A1（複合停止で VERIFIER_UNAVAILABLE が落ちる）は R-012（複合停止で POLICY_DENIED が落ちる）と同型
- L-A2（pbi-input Required 3 と DD-05 の食い違い）: DD-05 は R-055 より前（`bc589c98`）から BLOCKED を期待しており、R-055 で新たに生じたものではない

この分類はオーガナイザーの判断で、Human が覆せる。

オーガナイザーが一次ソースで照合した点: #1402 `decision_core.py` 227-231 行の `"required_reviews": "pass"`（R-074）/ #1406 の最新 head の plan に `MAX_DECISION_EVENT_BYTES` があること（R-072）/ DD-05 の期待値が `bc589c98` 時点で BLOCKED（R-071）。#1406 の head は本記録の時点で `5b918dcf` まで進んでいる（遷移表は `e4aaeb91` で照合済み）。

| ID | レーン | severity | 指摘 | クラス | 是正 / 状態 |
|---|---|---|---|---|---|
| R-070 | 設計 L-A1 | major | NO_PROGRESS + unavailable + DENIED の同時成立で VERIFIER_UNAVAILABLE が落ちる | R-012 の是正漏れ | reflected: stop reason の合成規則（固定順 NO_PROGRESS → VERIFIER_UNAVAILABLE → POLICY_DENIED、POLICY_DENIED があれば BLOCKED）。DD-17 / DD-18 |
| R-071 | 設計 L-A2 | major | pbi-input Required 3 が DENIED 時の BLOCKED を例外として書いていない | 既存の AC 文言の不足 | **open（Human y/n）**: pbi-input の変更は受入基準の変更にあたる |
| R-072 | 設計 L-A3 / 整合 L-C1 | major | 上限が件数だけで、#1392 が前提にするバイト数の上限（`MAX_DECISION_EVENT_BYTES`）を出せない。上限が budget より小さいと、正当な Run が停止を記録できない | R-062 の是正漏れ | reflected: I-11 に required 件数・文字列長・正規化後バイト数を追加し、自由文は payload に入れない。PF-5 に `MAX_INPUT_REFS` ≥ budget 由来の最大件数。DI-44 / DI-45 / DC-13 |
| R-073 | 設計 L-A4 | minor | blocking_threads / conflict の型境界（Python の bool は int） | R-056 の是正漏れ | reflected: bool を除く整数・厳密な boolean。DP-16 を 9 ケースに |
| R-074 | 整合 L-C2 | major | `required_reviews` の値域 `satisfied \| unsatisfied` が #1402 の `"pass"` と食い違い、#1402 の event では MERGE_READY に届かない | R-059〜R-061 と同型（語彙の不一致） | reflected: #1402 の語彙（`pass \| fail`）に統一。値域の所有は B-8、#1391 の値検査は PF-7。DP-19 |
| R-075 | 整合 L-C3 | minor | #1422 B-1 に表記が無い / `digest()` だと引用符ごとハッシュされる / `head_sha` を verification に入れられない | R-061 の是正漏れ | reflected: 生の UTF-8 バイトの SHA-256 と明記、commit SHA のフィールドを削除。#1422 B-1 への表記の追記は Human 承認待ち |
| R-076 | 整合 L-C4 | minor | ta-70 は import 境界の検査ではなく、`check_exec_boundary.py` も time / fs / os / storage を見ない | R-058 AC 候補の是正漏れ | reflected: モジュール専用の import allowlist テストと、禁止カテゴリごとの positive control（DC-12 を 7 ケースに）。PF-6 |
| R-077 | 整合 L-C5 | minor | blocker 集合の出所が `repair_attempted` / `progress_assessed`（呼び出し側の値）しか無い | R-066 の是正漏れ | reflected: 決定的 observer の event からのみ（#1422 B-13 提案）。それまでは空集合（fail-closed）。DC-11 を拡張 |
| R-078 | 整合 L-C6 | minor | 照合 SHA と状態の記述が古い | R-063 / R-069 の是正漏れ | reflected（`e4aaeb91`） |
| R-079 | 整合 L-C7 | minor | #1402 の呼び出し側（`delivery_runtime.py` / `test_delivery_v2.py` / ta-87・ta-93 fixture）の移行が書かれていない | R-058 の是正漏れ | reflected: PF-1 に移行対象と `DecisionError` → `DecisionInputError` |
| R-080 | 整合 L-C8 | info | `plan_contract_bound` が loop_contract_ref / required 集合を運べない（exec の順序） | R-065 の周辺 | reflected: PF-8 |

## Human 決定（2026-10-21）— PF-1 の移行対象と #1422 部分凍結

レビューラウンドの指摘ではなく、C-3 承認後に出た Human 決定 2 件を、確定反映の手順（R-NNN 集約 → 1 回確定反映 → 簡易 C-1 → Human の c3.json 再発行）に載せるために採番する。

| ID | 出典 | severity | 内容 | 是正 / 状態 |
|---|---|---|---|---|
| R-081 | Human 決定 2026-10-21（2026-09-29 の #1395 コメントでの Human 指示の実施）/ #1422 裁定コメント「Not changed by this ruling」 | major | PF-1 の移行対象に `scripts/ai-loop-v2/ratchet.py` と TA-92（`scripts/ai-loop-v2/test_ratchet.py`・`tests/extras/ta-92-ai-loop-v2-ratchet.sh`）が無い。ratchet.py は `:16` で `from decision_core import DecisionError, decide` し、`:193` で `decide(loop_contract=..., run_state={"state": "PR_CONVERGING"}, verifications=..., failures=[], current_artifact_ref=..., pr_convergence=..., changed_paths=...)` を呼び、`:208` で `DecisionError` を catch して `ERROR` を返す。plan の `decide(decision_input)` と呼び出し形が違い、`changed_paths` は plan では #1393 が受け取らない（scope は #1395 observer の verdict） | open → Revision 2.6 で反映 |
| R-082 | Human 裁定 2026-10-21（<https://github.com/s977043/PlanGate/issues/1422#issuecomment-6308427967>） | major | #1422 の B 表の部分凍結。B-4 / B-5 は #1392 commit + historical replay で、再構成できない履歴は INCONCLUSIVE（PASS にしない）。B-7 は RETIRED（B-9 に統合）。B-11 は #1395 が実行し #1393 が意味論の唯一の owner。B-8 / B-13 は未凍結の gap で、B-13 未成立の間の空集合は B-13 の PASS ではない。plan の B 表・Trust boundary・Known limitations がこれを反映していない | open → Revision 2.6 で反映 |

## PR #1595 レビュー / Codex レビュー（2026-10-21、C-3 承認後）— exec 時要件

C-3 承認（Revision 2.6、`plan_hash` `ec2a0db8…`）後に出た指摘。承認後の plan 本体編集は禁止のため、**plan / todo / test-cases は変更せず、exec 時の要件**として記録する。いずれも PF-1 / RT-03 / RT-04 の既定範囲内であり plan の変更を要しない。

| ID | 出典 | severity | 内容 | 是正 / 状態 |
|---|---|---|---|---|
| R-083 | PR #1595 レビュー | major | plan PF-1 は `changed_paths` を #1393 の入力にせず、TA-92 を無変更で通すとしている。しかし origin/main（`1d624d95`、2026-10-21 実測）の `scripts/ai-loop-v2/ratchet.py` は `:182-191` の `pr_convergence` で `"scope": "pass"` を固定値で渡し（`:188`）、範囲外検出の唯一の経路は `:206` の `changed_paths` である。`scripts/ai-loop-v2/test_ratchet.py:935` `test_negative_control_failing_on_baseline_is_inconclusive` はこの経路経由の INCONCLUSIVE / `NEGATIVE_CONTROL_BASELINE_INVALID` を期待する。`changed_paths` を外すだけではこの検出が消える | open（exec 時要件）: exec で ratchet.py 側が fixture の `changed_paths` と `allowed_scope` から `pr_convergence.scope` を導出する（`pass` の固定をやめる）。当該テストを RT-04 の名指し回帰として追加する。PF-1 の既定範囲（scope = observer verdict）内であり plan 変更なし |
| R-084 | Codex レビュー | minor | RT-03 に、`make_decision_input` が拒否する入力（例: 空の `required_verifiers`）を ratchet まで届かせる注入方法が無く、`DecisionInputError` → `ERROR` の対応を明示的に assert していない | open（exec 時要件）: exec で注入方法（fixture のフィールド）を特定し、`DecisionInputError` → `ERROR` の明示 assert を置く |

**不採用**: Codex の「main に `make_decision_input` が無いので移行は実行不能」という指摘は採らない。`make_decision_input` は plan.md:141 で #1393 exec 自身が新設する API として定義されている。

## PF-5 Human 決定（2026-10-22）

PF-5（`decision_made` のキー対応と I-11 上限の #1391 / #1392 との合意）に対する Human 決定。plan は Revision 2.7 で 1 回確定反映し、再 C-3 を要する（旧 `plan_hash` `ec2a0db8…` は失効）。

| ID | 出典 | 内容（Human 決定のまま） | 是正 / 状態 |
|---|---|---|---|
| R-085 | Human 決定 PF-5-1 | `MAX_DECISION_EVENT_BYTES` は envelope + binding キーを含む event 全体の canonical size に一本化。I-11 は「入力部 + `DECISION_FIXED_OVERHEAD` + `ENVELOPE_OVERHEAD`」で安全側検査。#1392 の envelope overhead は 0 | Revision 2.7 で I-11 と Payload size 段落に反映 |
| R-086 | Human 決定 PF-5-2 | 定数は新設 `scripts/ai-loop-v2/limits.py`（葉 module、所有者 #1393）に置く | Revision 2.7 で plan に記載（実装ファイルは exec で作成。今回は作らない） |
| R-087 | Human 決定 PF-5-3 | 仮値を fixture 固定: `MAX_INPUT_REFS=256`, `MAX_REQUIRED_VERIFIERS=16`, `MAX_REF_CHARS=256`, `MAX_DECISION_EVENT_BYTES` は算出して切上げ（例 64KiB）。#1395 budget 確定時に `MAX_INPUT_REFS >= budget 最大件数` を検証 | Revision 2.7 で plan / test-cases に反映 |
| R-088 | Human 決定 PF-5-4 | キー名は #1391 の `artifact_ref` / `failure_fingerprints` / `verdicts` を採用。#1393 に対応表（`current_artifact_ref`→`artifact_ref`, `artifact_verdicts`→`verdicts`, fingerprint set→`failure_fingerprints`） | Revision 2.7 で plan に対応表を追加 |

## Revision 2.11 の指摘（2026-12-25 / origin/main `4dfecc67`）— C-2 の前の照合とレビュー

出典: main の実装（`run_event.py`、`ratchet.py`、`limits.py`、TA-92 / TA-102 / TA-123）と plan Revision 2.10 の照合、および改訂の下書きへの AI レビュー。**どれも C-2 ではない**。リポジトリのテストは実行していない（一部を試作 core と写しで計測しただけ）。

下書きのレビュー経緯（指摘はすべて反映、退けたもの 0 件）: 下書きレビュー 19 件（major 7 / minor 9 / info 3）→ TASK-1395 の計画案との照合 9 件 → 両案のレビュー第 1 ラウンド 15 件 → 第 2 ラウンド 14 件 → 第 3 ラウンド 16 件 → 修正の確認 4 件。第 3 ラウンドの後の確認でも major が 1 件（R-124）出ている。

`1393-n` と `X-*` は、Human が 2026-12-25 にすべて A を選んだ（`decision-log.jsonl`）。C-3 の承認ではない。

| ID | severity | 指摘 | 是正 |
|---|---|---|---|
| R-093 | major | plan "APIs" と DC-06 が求める項目の多くは、main の `decision_made` の key 集合（必須 9 + 任意 `artifact_ref`）に無く、書くと拒否される | key は増やさず、`inputs` の `event_ref` と stream からの再計算で表す。Decision 型・APIs・key 対応表・DI-47・DC-06・DC-14〜DC-16・DC-18（1393-1 = A） |
| R-094 | major | I-11 の件数は `pr_convergence`・base point の decision・fingerprint を数えないので、受理した入力が append で拒否されうる。TASK-1623 の前提（`inputs` + `failure_fingerprints` ≤ 256）とも違う | event に載る全件を数える。DI-43・DC-19（1393-3 = A）。上限に早く届くので #1395 budget との照合は残る |
| R-095 | major | 「TA-92 の期待結果を変えない」（PF-1 / RT-01）は step 4 と両立しない。known-bad の結果が `BLOCKED` から `HUMAN_ESCALATED` に変わる。移行だけだと known mutant の試行が `ERROR` になって検出が減っても PASS になりうる | 期待値 1 件の変更、厳密な共通判定、`KNOWN_MUTANT_TRIAL_ERROR`、保護対象の追加。RT-01・RT-03〜RT-07（1393-2 = A）。**安全検査の期待値の変更なので、C-3 で名指しの確認が要る** |
| R-096 | major | byte 定数は #1669 で main に入ったが、I-11 の byte 検査（#1623-b）が未実装で、plan は移管済みのまま | 本改訂の範囲に含め S2 で実装。DI-45・DI-46・DC-13（1393-4 = A）。**#1623 の Human 決定 D-1（後半は別の C-3）を変えるので、C-3 で名指しの確認が要る**。D-4 / H-05 の C-3 条件（MC-4 の URL と H-1391-1〜6 の証跡）は変えず、plan の冒頭に添付する |
| R-097 | major | `policy_verdict_recorded` が main の語彙に入った後も「初回は渡さない」のままだと、DENIED → 再 bound、DENIED → AUTO_APPROVED の Run が MERGE_READY になりうる（#1391 の検査は最新の bound より後の最後の 1 件だけを見る） | stream にある全件を渡す。空は stream に 1 件も無いときだけ。IT-13。B-8 は未凍結のまま |
| R-098 | major | 「Preflight before exec」と記録上の BLOCKED（status.md、current-state.md、dependency-reconciliation.md）のままでは、どのスライスも始められない | 条件をスライスごとに分ける（1393-5 = A）。**記録された BLOCKED 条件の緩和なので、C-3 で名指しの確認が要る** |
| R-099 | major | `def artifact_verdicts` を足すと TA-102（#1460）が設計どおり FAIL する | S1 の PR で #1460 の dependency preflight を再実行し、TA-102 を「定義は `scripts/ai-loop-v2/decision_engine.py` だけ」に更新。関数名は変えない。Mode B は #1467（1393-6 = A）。**既存の検査を変えるので、C-3 で名指しの確認が要る**（R-115） |
| R-100 | major | #1422 B-6 / B-9 / B-10 の照合対象が、存在しない payload の項目で書かれている。B-9 は「現在の artifact だけ」の絞り込みが `inputs` 側に無いと、stale な result を含む正当な decision を拒否する。FR の条件も I-7 / VERIFYING と食い違う | 既存の key で書き直す。IT-03・IT-11・IT-14・IT-15・IT-18。所有者と凍結状態は変えない（1393-7 = A）。**2026-10-21 に部分凍結された B-6 / B-9 の検査内容が変わるので、C-3 で名指しの確認が要る** |
| R-101 | minor | 記録できない decision（新しい input が無い停止・repair、禁止名と同じ verifier_id、append が拒否する MERGE_READY）と、event から分からない値（kind、blocker 集合、写し間違い）が plan に無い | Known limitations と Audit の段落に追記。DC-17 |
| R-102 | major | 記録済みの DENIED が後の `AUTO_APPROVED` や再 binding の後も効くことを、S1 のテストが守っていない。試作 core では、最新の verdict だけを見る変異と contract 境界で切る変異が、policy の 15 ケースをすべて通った。`HUMAN_REQUIRED` の後の `AUTO_APPROVED` にもケースが無い | DP-20〜DP-22 と mutation 2 行 |
| R-103 | major | S1〜S3 のテストを CI で動かす配線と、S1 が作る module の path が決まっていない（`test_*.py` は自動収集されない。PR #1402 は merge 済みで合意の相手がいない） | path を `scripts/ai-loop-v2/decision_engine.py` に固定。専用の `tests/extras/ta-1393-…` を S1 で追加。PF-6 は CI での PASS を求める。DC-20 |
| R-104 | minor | 基準点の decision が I-5 / I-9 の対象外で、最終 seq より未来の基準点も受理される。`failure_fingerprints` の母集合、形式検査の置き場所、`artifact_ref` の無い前回 decision のテストも書かれていない | I-5 / I-9 の対象に追加。有効な FR の fingerprint だけと定義。置き場所を Value objects に明記。DI-54・DI-55・PR-16・DC-16・RT-03 |
| R-105 | major | delivery の移行を、この改訂案は #1393 S5 に、TASK-1395 の計画案は #1395 S4 に置いていて、片方だけ承認されると二重か抜けになる。scope を「head の差分」だけで書いた点、budget 停止の記録方法、件数の計算も両案でずれている | 共通の選択 `X-DELIVERY` / `X-SPECPLAN` / `X-FIXTURE-ID`（3 つとも A）。担当は #1395 S4 の 1 か所で、#1393 は S1〜S4 で終わる。**`X-DELIVERY` は承認済みの PF-1 を変えるので、名指しの確認が要る** |
| R-106 | major | budget の loop 3（`PLAN_VERIFYING` <-> `REPLANNING`）は判断できる状態を通らないので、公開条件の `HUMAN_ESCALATED / [BUDGET_EXHAUSTED]` を残せない | `PLAN_VERIFYING -> REPLANNING` を要求する直前にも調べ、`halt_run` で止める。例外 3 つを列挙（1393-8 = A）。**承認済みの公開条件を変えるので、C-3 で名指しの確認が要る** |
| R-107 | major | 失敗記録の上限などでは FR の無い必須 FAIL が残り、DecisionInput を作れない。「draft の 3 項目だけを替える」方法では停止を記録できない | 停止の判断を、stream から 1 つの規則で組み立てる。DecisionInput を作れる場合も同じ規則 |
| R-108 | major | `X-SPECPLAN` = B と `X-FIXTURE-ID` = B で要る作業に、担当と待ち条件が無い | 下書きの担当表に追加した。どちらも A が選ばれたので対象外となり、plan からは外した |
| R-109 | minor | `make_previous_decision` の引数が event の payload か decision object か不明。TA の「次の空き番号」は PR #1672 の 122 と衝突する。ケースとスライスの対応が無く、`Decision` の 2 つの性質が S1 で検査されない | 引数を `decision` に。`ta-1393`。「Slice assignment」、PR-17・DC-21・DC-22 |
| R-110 | info | `inputs` に全結果が入るので、ratchet の `influenced_decision` が弱くなる | S4 で変わる点として明記し、必須集合にあることを条件に足す。RT-08 |
| R-111 | major | 1393-5 を承認しない場合の「条件が満たされるまで始めない」は、PF-6 が S1 の成果物なので満たせない。1393-n の質問と選択肢の一覧も無い | 訂正し、選択の一覧を置いた。1393-5 は A が選ばれた。C-3 で確認されなければ、別の緩和の決定が要る |
| R-112 | minor | TA-70 の説明が main と逆（実際は `.py` を sh で起動する事故を防ぐ検査）。S1 の新しい `.py` 2 件に要る PG-SH-GUARD が書かれていない | 説明を直し、CI wiring と todo にガードを追加 |
| R-113 | minor | 1393-8 を承認しない場合の「delivery の移行も始まらない」は、`X-DELIVERY` = B では成り立たない | 下書きで訂正した。`X-DELIVERY` = A が選ばれ、この場合分けは無くなった |
| R-114 | major | Replan の有効値 0 では「上限に達した」が件数で決まらず、例外 (c) と監査の意味が定まらない。容量による停止が例外 (c) にも停止の規則にも当たる | 「達した」を「次の操作で上限を超える」と定義。Replan の停止は `decide()` の `replan` で監査。(c) から容量を除き、DENIED の場合を明記 |
| R-115 | minor | 1393-6 は既存の検査を変えるのに名指しの一覧に無い。選択肢 B は #1467 の完了を待つと読め、循環する | 名指しの一覧に追加。B は方針の記録だけを待つと限定 |
| R-116 | major | `scope` が観測だけで決まると、main が止める「範囲外の申告だけがある Run」が通る（TASK-1395 の計画案の D-6） | 範囲外の申告も `fail` にする。申告は合格の根拠にしない |
| R-117 | minor | 1393-8 の例外 (c) と、判断できない状態での容量の停止の書き方が 4 文書で違う | (c) に「`decide()` が拒否する場合」を含め、容量の停止は #1392 の既存の契約として別に書く |
| R-118 | major | S4 は activation・known-bad の判定・`protected_paths`・digest を変えるのに、レビュー水準が無い。1393-2 の代償に activation の弱まりも無い | S4 を I4 と Human の独立した確認にする。代償に追記 |
| R-119 | minor | S1 に要る選択の一覧が無く、1393-1〜1393-3 が S1 に及ぼす影響も書かれていない | S1 に要る選択を明記した。3 つとも A が選ばれ、B を選んだ場合の記述は plan から外した |
| R-120 | minor | 緩めた TA-102 の判定を確かめるケースが無い | DC-23。定義が 0 件の場合も FAIL |
| R-121 | minor | 選択から C-3 までの手順と記録先が無く、選択の定義が repo の外にしか無い | 選択を decision-log に 1 件ずつ記録し、C-1 / C-2 の後に C-3。todo に項目を追加 |
| R-122 | info | `pr_convergence` を作る関数と値の形が無い | `make_pr_convergence` を APIs に追加。DI-40 |
| R-123 | major | TASK-1395 の D-6 が、報告された `scope` の `fail` を観測の `pass` で上書きする。main より緩くなるのは 1 件だけ、という記述も実行結果と合わない | `pass` 以外の報告も `fail` にする（1395-D-6 = B） |
| R-124 | major | main より緩くなる場合は 2 件より多い。必須 verifier の pass の後の `unavailable`、必須でない verifier の FAIL など、#1393 の判断規則から直接出る場合が抜けていて、delivery 移行の完了条件に必ず当たる | main の停止条件を 1 つずつ照らし、TASK-1395 の計画に `LOOSE-1`〜`LOOSE-7` の表を置く。**Human は未選択**で、#1395 S2〜S5 の C-3 で 1 件ずつ聞く。例外は承認された行だけ。plan の Known limitations にも書く |
| R-125 | minor | 1393-n を未選択のまま C-3 を通すと、後で選ぶときに計画の改訂と新しい C-3 が要ることが書かれていない | 下書きに明記した。8 件とも選ばれたので、この場合は無くなった |

## Revision 2.11 の C-2

計画を書いていない独立エージェント（Claude）2 体、2 レーン（review-principles §7-bis）。

### C-2 R1（2026-12-25 / plan sha256 `72c22a66…`）

件数: major 5 / minor 8 / info 1。退けたもの 0。新しいクラス 3（下の台帳）。「TA-92 の期待値の変更は 1 件だけ」は、整合レーンが試作 core と移行済みの写しで実測し、正しかった（49 件中 1 件）。

| ID | レーン | severity | 指摘 | 是正 |
|---|---|---|---|---|
| R-126 | 設計 | major | S4 の後に merge する S2 / S3 は保護対象の `decision_engine.py` を変えるのに、I4 を求めるのは `protected_paths` か digest を変える部分だけ | 保護対象のファイル・一覧・digest のどれかを変える PR は全体を I4 |
| R-127 | 設計 | major | C-3 の「名指しの確認」の記録先が無く、Stop Condition を判定できない。確認されないときの扱いも 2 通り（本文を直す／S2 を承認から外す） | ★ 1 件につき 1 行、`plan_hash` つきで decision-log に残す。確認されなければ本文を直してから C-3、に統一 |
| R-128 | 設計 | major | DI-22 の文が「渡した FR」と比べると書き、P-1（有効な FR）と違う。再診断のある正当な Run を止める誤実装を検出できない | DI-22 を直し、DD-19 と変異を追加 |
| R-129 | 設計 | minor | `unavailable` + `HUMAN_REQUIRED` と、`PR_CONVERGING` の NO_PROGRESS にケースが無い | DV-24・DP-23 と変異 2 行 |
| R-130 | 設計 | minor | `current_artifact_ref` の担当と検出方法が無く、B-9 の 2 つの説明が違う | Trust boundary に行を追加。stream 側は stream から導いた現在の artifact に統一。IT-14 |
| R-131 | 設計 | minor | 1395-D-6 の選択の記録が repo に無い | #1395 の選択で、その decision-log はまだ repo に無い、と明記 |
| R-132 | 設計 | minor | status.md と current-state.md が Revision 2.10 承認済み・exec のまま | 両方を更新 |
| R-133 | 設計 | minor | スライス分割に合わない文 3 か所（allowlist の見直し時期、S1 だけの revert、名指しの一覧に 1393-6 が無い） | 3 か所を修正 |
| R-134 | 整合 | major | ratchet.py が出所の検証に使う `run_event.py` が保護対象に入らない。変えた Candidate が PASS になる（main でも移行後の写しでも実測） | import をたどる起点に ratchet.py を加え、`run_event.py` を保護対象にする。RT-06 |
| R-135 | 整合 | major | canon（`harness-manifest.md` §4）は `inputs` を `influenced_decision` の証拠とするが、新しい `inputs` は使わなかった結果も含む | S4 で証拠欄だけを直す。**canon の変更なので、C-3 で確認する読み方に追加** |
| R-136 | 整合 | minor | append が拒否する MERGE_READY に「最新の convergence が別の artifact」が抜けている | Known limitations に追記。#1395 が現在の artifact の convergence を記録し直す |
| R-137 | 整合 | minor | 以前の tree に戻して PASS を再利用する `continue` も append が拒否する | Known limitations の 2 行と DC-17 (c) |
| R-138 | 整合 | minor | S1 で `evidence-certification-promotion.md` §13.1 の前提が古くなる | S1 の成果物に追加。変更ファイル数も更新 |
| R-139 | 整合 | info | DC-17 (b) は、再 binding の後に event が 1 件無いと I-10 で先に止まる | 前提を追記 |

### C-2 R2（2026-12-25 / plan sha256 `95902743…`）

R1 とは別の独立エージェント 2 体。焦点は R1 の是正そのもの。報告は major 7 / minor 6、重複をまとめて major 6 / minor 4。新しいクラス 4（うち major 3）。R1 の是正のうち R-126・R-127・R-132・R-135・R-136 に残りがあった。`run_event.py` を保護対象に足した写しでも、TA-92 で変わる期待値は 49 件中 1 件のまま（実測）。

| ID | レーン | severity | 指摘 | 是正 |
|---|---|---|---|---|
| R-140 | 両方 | major | R-135 で決めた canon の証拠欄が、狭すぎる（policy の `DENIED` や FailureRecord が `influenced_decision` に届かない）うえ、広すぎる（必須 verifier の古い artifact の結果も満たす） | 証拠の種類ごとに書く。結果には `bound_artifact_ref` の一致を足す |
| R-141 | 設計 | major | 1393-8・`X-DELIVERY`・`X-SPECPLAN` を待つスライスが無く、確認が抜けても止まらない。「読み方」も確認の一覧と記録に無い | ★ 8 件と読み方 5 件がそろうまで、どのスライスも始めない。記録の項目に名前と結果を足す |
| R-142 | 両方 | major | convergence の「記録し直し」に前提と上限が無い。古い値を写すと、head が動いた PR を MERGE_READY にできる。同じ evidence ref では append も拒否する | PR を観測し直し、head が現在の artifact のときだけ 1 回記録する。過去の値は写さない。IT-19 |
| R-143 | 設計 | major | Replan Trigger のファイル数に必須の作業文書が入り、規約どおりの exec が必ず止まる。Stop Condition の「need」は読み取りも含んで読める | `docs/working/TASK-1393/` を除く。「変更が要る」に直す |
| R-144 | 設計 | major | I4 の条件が Stop Condition、#1395 S4、PR #1672 に届いていない | Stop Condition を広げ、#1395 S4 は PR 全体を I4 と明記。#1672 との順序は S4 の前に決める |
| R-145 | 整合 | major | 標準 module を隠す新規ファイルと、TA-92 の合否を決める shell 2 件は保護対象に無く、変えた Candidate が PASS になる（実測。main にもある） | **塞いでいない。** Known limitations に書き、`READ-5` として C-3 で確認する。広げると無関係な PR まで I4 になるので、別の判断とする |
| R-146 | 整合 | minor | RT-06(a) の期待値と「S4 の前は PASS」は、別の入力の結果 | 入力を 2 通りに分け、reason code を書き分ける |
| R-147 | 両方 | minor | S4 は canon を変えるのに、`phase0-migration.md` §7 の I4 の最低要件が無い | S4 の完了条件に 3 点を追加 |
| R-148 | 整合 | minor | `tests/test_certification_shadow_spec.py` の docstring も S1 で古くなる | S1 の対象に追加（11 件） |
| R-149 | 設計 | minor | 監査表、フェーズ履歴、次セッション用プロンプト、INDEX の更新漏れ | 更新 |

### C-2 R3（2026-12-25 / plan sha256 `bd6eb9e0…`）

R1・R2 とは別の独立エージェント 2 体。報告は major 3 / minor 8、重複をまとめて major 2 / minor 6。**新しいクラスは 0**（両レーンが明言）。major 2 件は R-140 と R-143 の是正漏れ。

| ID | レーン | severity | 指摘 | 是正 |
|---|---|---|---|---|
| R-150 | 両方 | major | R-140 の条件がまだ広い。`decide` は最初に当たった手順で返るので、使われなかった `pr_convergence`・`HUMAN_REQUIRED`・契約境界前の PASS も証拠になる（実行で確認） | 4 種類とも、判断に使われたときだけの条件に直す |
| R-151 | 設計 | major | Stop Condition が、スライス自身の成果物（S1 の PF-6、S4 の PF-1）を開始時の条件と数え、必ず止まる | 開始前の条件と、merge 前の成果物の条件に分ける |
| R-152 | 設計 | minor | 「確認がそろうまで始めない」が INDEX・current-state・dependency-reconciliation に無い | 3 文書を更新 |
| R-153 | 両方 | minor | 観測し直した後の append 拒否の止め方が、1393-8 の例外の文に無く、上限のケースも無い | `halt_run` と明記し、`READ-6` として C-3 で確認する（1393-8 の選択は変えない）。IT-19 (c) |
| R-154 | 両方 | minor | `READ-5` の「2 つ」は数え漏れ（保護対象を隠す package、同じ shell で先に動く extras。実行で確認）。PASS で終わることも書いていない | 種類で書き、完全でないことと canon §1 を満たさないことを明記 |
| R-155 | 設計 | minor | S4 の後に `run_event.py` などを変える PR が全体で I4 になる負担が、1393-2 の代償に無い | `READ-4` で確認する。記録済みの代償の文は変えない |
| R-156 | 整合 | minor | 前の検証結果を `id` だけ変えて写しても、append は検出しない（実行で確認） | #1395 の責務と明記。IT-20 |
| R-157 | 整合 | minor | S4 の I4 条件に、別 context と水準の記録が無い | 追加 |

#### 収束判定と残存脅威

- **収束**: R3 で新しい失敗クラスが出なかったので打ち切る。指摘が無くなったという意味でも、完全という意味でもない。
- **未レビュー**: R3 の是正（R-150〜R-157）は簡易 C-1 で自分が照合しただけで、独立レビューを受けていない。とくに R-150 の条件は、R1・R2 の是正が続けて不足した箇所。S4 の I4 レビューで対象になる。
- **未検証**: 本物の `decision_engine.py` は無く、実測は試作の core による。#1672 の `halt_run`、TA-92 / TA-102 の移行後の shell、`tests/run-tests.sh` 全体は動かしていない。
- **残る穴**: 保護対象に触れずに評価器を変える経路（R-145 / R-154）。守るのは Human の C-4 だけ。#1422 B-8 / B-13 は未凍結。
- **レビューの水準**: 2 レーンとも計画の作成者と同じ系列のモデル（Claude）。別のモデルや人によるレビューではない。

#### 回避クラス台帳（Revision 2.11、追記専用）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| 承認・レビューの条件が、記録や対象範囲と結び付いていない | `plan_hash` だけの c3.json で ★ の確認の有無が決まらない（R-127）。S4 の後の S2 が I4 なしで core を変える（R-126） | R1 | Stop Condition と S4 のレビュー水準 | C-2 の前のレビューは選択が未決の下書きを見ており、承認後の進み方をたどっていない |
| 評価器の信頼の基点が、新しい core からの import だけで決まる | `run_event.py` を変える Candidate が PASS（R-134） | R1 | RT-06 の起点に ratchet.py | それまでの確認は、新しく増える import だけを見ていた |
| 記録の意味を変えると、それを証拠とする別の正本がずれる | `inputs` の意味と `influenced_decision` の定義（R-135）、§13.1 の前提（R-138） | R1 | S1 / S4 の対象に正本 2 件を追加 | 移行の対象をコードの呼び出し元から探し、文書の定義から探していなかった |
| 共通の正本を 1 つの用途に合わせて狭め、別の用途が満たせなくなる | `DENIED` で止めた Gate が `influenced_decision` に届かない（R-140） | R2 | 証拠の種類ごとの条件 | R1 は ratchet.py と正本の食い違いだけを見ていた。狭めた文は R1 の是正で入った |
| fail-closed の拒否を通す手順が、拒否の理由を消す | 古い convergence を写して MERGE_READY（R-142） | R2 | 観測し直しを条件にする | R1 は拒否される場合の列挙漏れを見ていた。手順は R1 の是正で入った |
| 停止条件が、必須の付随作業を違反に数える | 状態文書 5 件の更新で Replan Trigger に当たる（R-143） | R2 | 作業文書を除く | R1 は停止条件を判定できるかを見ており、正常な 1 周で発火しないかを見ていなかった |
| 期待値と「変更前は通る」という主張が、別の入力の結果 | RT-06(a)（R-146、minor） | R2 | 入力ごとに書き分ける | ケースは R1 の是正で入った |
| （新しいクラスではない。「記録の意味を変えると、それを証拠とする別の正本がずれる」の是正漏れ）使われなかった証拠を数える | D が FAIL、E が unavailable で repair なのに E も数える（R-158）。`replan` で `repairable` の FR も数える（R-159） | `c6afde1c` の独立確認 | 手順ごとの表から条件を作り、全組み合わせを列挙して 0 件を確かめる。S4 で RT-09 | R1〜R3 は見つかった反例ごとに文を継ぎ足し、全分岐と突き合わせていなかった |

### commit `c6afde1c` の独立確認（2026-12-25 / plan sha256 `fb598e8b…`）

別のセッションによる確認。R3 の後の是正（R-150〜R-157）が対象に入る。各件は原典で確かめてから直した。R-159 は、R-158 を直すための列挙で作成者が見つけた。

| ID | severity | 指摘 | 是正 |
|---|---|---|---|
| R-158 | major | canon の証拠欄の条件 (1)（VerificationResult）に、判断に使われたかの条件が無い。例: `VERIFYING` で D が FAIL、E が unavailable なら手順 3 で返るのに、E の結果も数える。R-150 の是正「4 種類とも」が (1) に届いていない | 文の継ぎ足しをやめ、手順ごとの表から条件を作り直した（plan "When evidence counts as `influenced_decision`"） |
| R-159 | major | 同じ文の (2) も広い。`replan` は `replan_required` の FR が 1 つあれば決まるのに、`repairable` の FR も数える | 同じ表で、`replan` のときは `repairability` が `replan_required` の FR だけにした |
| R-160 | minor | `READ-6` と todo が、append の拒否で止める場合の片方しか書いていない。拒否の原因が convergence 以外のときの止め方も読み取れない | 3 つの場合を `READ-6`・Known limitations・todo に書いた。IT-19 (d) |
| R-161 | info | Stop Condition の最後の項目が、条件として読みにくい | merge しようとする時点の条件に書き直した |
| R-162 | info | `READ-2` は B-8 も既存の key で表すと書くが、差分では B-10 だけ | 実際の差分に合わせた |
| R-163 | info | 冒頭の "Changed:" に Transition ownership と Static boundaries が無い | 追加 |
| R-164 | info | `READ-4` に、#1395 S4 の PR 全体が I4 になることが無い | 追加 |
| R-165 | minor | `status.md`「計画からの変更点」が R-125 で止まっている | C-1 / C-2 で加わったものを追加 |

#### R-158 / R-159 の列挙

手順 1〜8 と stop reason の合成を、証拠の種類ごとに分けた表。「使われた」は、返った手順の条件か、合成された stop reason の条件を満たしたことを指す。

| 返った手順 | VerificationResult（束縛され、verdict を与えたもの） | 有効な FR | policy | `pr_convergence` |
|---|---|---|---|---|
| 1 `NO_PROGRESS` | すべての verdict | すべて | `DENIED` があれば | 使わない |
| 2 `DENIED` | `unavailable` だけ | 使わない | `DENIED` | 使わない |
| 3 repair | `fail` だけ | すべて（`VERIFYING` には無い） | 使わない | 使わない |
| 3 replan | `fail` だけ | `replan_required` だけ | 使わない | 使わない |
| 4 `VERIFIER_UNAVAILABLE` | `unavailable` だけ | 無い | 使わない | 使わない |
| 5 | Decision が無い（`DecisionInputError`） | — | — | — |
| 6 MERGE_READY | `pass`（全部） | 無い | 使わない | 使う |
| 7 continue | `pass`（全部） | 無い | 使わない | `PR_CONVERGING` だけ使う |
| 8 | 到達しない | — | — | — |
| `[BUDGET_EXHAUSTED]`（`decide` の外） | 使わない | 使わない | 使わない | 使わない |

小さなモデルで全組み合わせを列挙した。3 状態、必須 verifier 2 つ（結果 9 種から 0〜2 件ずつ。古い artifact・契約境界の前・inconclusive を含む）、必須でない verifier、FR の `repairability` と置き換えられた FR の有無、progress 3 通り、policy の部分集合 8 通り、convergence の合否。Decision 1,679,838 件、`DecisionInputError` 262,002 件、予算停止の記録 1,941,840 件。

| 文 | 使われたのに数えない | 使われていないのに数える |
|---|---|---|
| R-150 の文 | 0 | 836,472 |
| 独立確認の案（VerificationResult だけを直す） | 0 | 55,488（R-159） |
| 今の表 | 0 | 0 |

モデルは試作で、repo には入れていない。`decision_engine.py` の実物ではない。

### C-2 R4（2026-12-25 / plan sha256 `644fd427…`）

作成者とも R1〜R3 とも別の独立エージェント 1 体。焦点は上の表と plan の文の一致。**表の箇所に major は無い。** critical 0 / major 0 / minor 4 / info 4、新しいクラス 0。

- 別に書いたモデルで列挙し、Decision 3,160,036 件と予算停止 3,612,688 件で、数え漏れも数えすぎも 0 件。条件を 1 つ外した対照は 19 通りのうち 18 通りで不一致が出た。残る 1 通り（`decided_in_state`）は、状態別の表が同じことを保証するので冗長。
- 作成者の列挙の件数を再現した。ratchet.py の規則と表は、96 通りの trial で一致した。
- 確かめたのは、表が「使われた」の定義と一致すること。必須 verifier 3 つ以上と、1 つの verifier の結果 3 件以上は列挙していない。

| ID | severity | 指摘 | 是正 |
|---|---|---|---|
| R-166 | minor | 表を実物の `decide()` で確かめるケースが無い | RT-09 を S4 の完了条件に追加 |
| R-167 | minor | IT-19 (a) が、別の artifact の観測を記録しても通る | どの artifact の convergence も新しく記録しない、に直した |
| R-168 | minor | `READ-6` に、PR を観測し直せない場合が無い | 4 つ目の場合として、Known limitations・todo・IT-19 (e) にも追加 |
| R-169 | minor | R-158 以降の監査表・簡易 C-1・フェーズ履歴が未更新 | 更新 |
| R-170 | info | `HUMAN_REQUIRED` を出す Gate の改善は、最初のスライスでは `influenced_decision` に届かない | `READ-4` に明記 |
| R-171 | info | `dependency-reconciliation.md` の AC-6 の行が、ref だけで足りると読める | Addendum に 1 行追加 |
| R-172 | info | PF-1 の理由の文が、component が無い・無効の trial に触れていない | 追加 |
| R-173 | info | Known limitations の「`DecisionInputError` と同じ扱い」が、1393-8 の例外 (c) と読める | fail-closed である点だけが同じ、と書いた |

**収束と残り**: 新しいクラスが出ないので打ち切る。R4 の後に表の条件は変えていない。R-166〜R-173 の是正は簡易 C-1 で作成者が照合しただけで、独立レビューを受けていない。レビュアーは作成者と同じ系列のモデル（Claude）。

## S1 の実装レビュー（V-3）

### S1 R1（2026-12-25 / `e8357016`）

実装していない独立エージェント 2 体（実装者と同じ系列のモデル、Claude）。**critical 0 / major 0 / minor 6 / info 6**（重複 1 件を統合した後の件数）。

- fail-open の観点: 計画の規則から書いた参照モデルと比べ、乱数 182,683 件と列挙 104,844 件で不一致 0。参照モデルは実装を読んだ後に書かれた。値の型・ref の形・件数上限は、別に不正値を入れて確かめた。
- 計画とテストの照合: S1 の 152 件で、期待値の違いや枝の欠けは無い。CI での実行（DC-20 の一部）は未確認。

| ID | severity | 指摘 | 対応 |
|---|---|---|---|
| R-174 | minor | P-1 は `failure_ref` の集合だけを比べる。同じ `failure_ref` で fingerprint の違う FailureRecord から作った assessment が通り、NO_PROGRESS が repair になる | **直していない**。実装は P-1 の文のとおりで、直すには plan の改訂が要る。accepted event では、id の重複を #1391 が拒否するので起きない。呼び出し側の写し間違いで起きる |
| R-175 | minor | `assess_progress` に文字列でない `failure_ref` / `fingerprint` を渡すと `TypeError` が漏れる | `DecisionInputError` にした |
| R-176 | minor | 「最新の FAIL」が渡す順序に依存しないことを検査していない | DD-10 を逆順でも実行 |
| R-177 | minor | fingerprint の「重複なし」と「有効な FR だけ数える」を検査していない | DI-43 に構成を 1 つ追加 |
| R-178 | minor | `PR_CONVERGING` の decision を基準点にする正常系と、空の `artifact_ref` の拒否を検査していない | PR-01 / PR-16 に追加 |
| R-179 | minor | §13.1 の移行状況に `ratchet.py` が無い | 追加 |
| R-180 | info | module 先頭のコメントが、S2 の byte 検査まで成り立つと読める | S2 で入ると書いた |
| R-181 | info | `make_previous_decision` は前の値の sha256 形を見ない | 直していない。計画が挙げる拒否の条件に無く、前の値は DecisionInput に載らない。形の違う値は一致しないので、NO_PROGRESS に届かず repair になる |
| R-182 | info | `PreviousDecision` の直接の構築と `vars(obj)[...] =` で検査を迂回できる | 直していない。factory 専用の型は計画の 3 つで、意図的な迂回は脅威モデルの外 |
| R-183 | info | 計画に明記の無い、厳しい側の検査が 3 つある（`evidence_refs` の型、`observed_seq >= 1`、Decision の stop reason の語彙） | 残す。handoff に開示 |
| R-184 | info | TA-102 は `def` だけを見るので、`artifact_verdicts = lambda …` は見つからない | 直していない。以前からの範囲で、DC-23 の対象外 |
| R-185 | info | `tests/test_certification_shadow_spec.py` のコメント「expected future #1393 …」が古い | 直していない。S1 で変えてよいのは docstring だけ |

### S1 R2（2026-12-25 / `7652a489`）

R1 とも実装者とも別の独立エージェント 1 体（同じ系列のモデル、Claude）。焦点は R1 の是正と検査そのもの。**critical 0 / major 0 / minor 0 / info 5。新しい失敗クラスは 0。**

- R1 の是正を狙う変異 11 種は、すべて狙ったテストで落ちた。
- 実装を読む前に計画の文だけから書いた参照モデルと、乱数 50 万件で不一致 0。欠陥を植えた対照 6 種はすべて検出した。
- 本物の `finalize_event` / `validate_append` で作った 3,000 Run、12,423 入力で、不当な拒否は 0。
- 既存の fixture 2 本の Decision 4 件は、旧 core と action / outcome / stop_reasons が一致した。
- R-174 の「accepted event では起きない」を、#1391 の 3 つの経路の実行で確認した。

| ID | severity | 指摘 | 対応 |
|---|---|---|---|
| R-186 | info | R-183 の「3 つ」は少ない。空の `verifier_id` の拒否と、blocker の要素を空でない文字列に限る検査もある | 開示を 5 つに直した。コードは変えない |
| R-187 | info | 外してもテストが落ちない検査が 7 件ある（必須項目の `None` 3 件、前段と重複する 3 件、dict でない `verdicts` 1 件） | 直していない。S1 のケースの外で、安全側の検査 |
| R-188 | info | `artifact_verdicts` を直接呼び、結果に不正な型を渡すと `TypeError` / `AttributeError` が漏れる | 直していない。accepted event からは起きず、例外で止まる |
| R-189 | info | `FORCE_COLOR=1` で TA-1393 が偽の FAIL になる。既存の TA-118 も同じ | 直していない。CI に設定は無く、FAIL 側に倒れる。直すなら TA-118 と一緒に |
| R-190 | info | #1391 が受理しても core が拒否する値がある（非 ASCII か 72 文字以上の `verifier_id`、sha256 形でない id / fingerprint、`cause_hypothesis: null`、語彙外の `repairability` / `result`、`evidence_refs` の空文字や object） | #1395 への申し送り。1 件でも記録されると、それを渡す入力はすべて拒否になる。記録する前に形を保証する |

**収束と残り**: 新しい失敗クラスが出ないので打ち切る。完全だとは主張しない。

- 守るもの: DecisionInput から Decision への導出と、DecisionInput だけで検査できる規則（I-11 の byte 検査は S2）。
- 守らないもの: 入力が event stream を正しく写していること（#1422 と #1395 の監査）、Loop の打ち切り（#1395 の budget）。
- R-174 の理由は「技術的に直せない」ではなく、「承認済みの P-1 を変えるので Human の判断」である。

#### 回避クラス台帳（S1、追記専用）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|-------|------------------|------------|------|--------------------------------|
| 検証エラーでない例外の漏れ | `failure_ref=[]` の FailureRecord を `assess_progress` に渡す | R1 | R-175 | 初回。実装者のテストは `make_decision_input` 経由の型だけを見ていた |
| 渡す順序・重複・状態の枝の未検査 | FAIL 2 件を常に seq の昇順で渡していた | R1 | R-176〜R-178 | 初回。変異の一覧が test-cases.md の "Mutation targets" に寄っていた |
| ref の集合だけの照合 | 同じ `failure_ref` で fingerprint が違う | R1 | R-174（未是正） | 初回。計画のレビューは id が一意であることを前提にしていた |

### S1 の CI の指摘（2026-12-26 / PR #1786、`1fe63a2b`）

| ID | severity | 指摘 | 対応 |
|---|---|---|---|
| R-191 | minor | CI の「pages」が `evidence-certification-promotion.md` の markdownlint 8 件で失敗（run 51830695007）。MD018 が 1 件（行頭の `#1393`、S1 で入れた行）、MD036 が 7 件（太字だけの行。S1 より前からあり、文書を変えたことで検査対象になった） | 行頭を `S1 of #1393 adds …` にし、太字の 7 行を `####` の見出しにした。文言は変えていない。TA-102 の design-contract の検査、アンカーのリンク、ほかの文書からの引用は、この 7 行に依存しない |

## S2 の実装レビュー（V-3）

各ラウンドとも 2 本。1 本は別モデルの Codex CLI（`gpt-6.2-sol`、reasoning effort low、read-only なので読解と計算だけ）、1 本は実装していない独立エージェント（実装者と同じ系列のモデル、Claude。コピーで実行）。

### S2 R1（2026-12-26 / `6db02918`）

**critical 0 / major 1 / minor 3 / info 1**（重複を統合し、重い方の重大度を採った件数）。検査の式、10 個の key、括弧とコンマの数え方に指摘は無い。ASCII 128 文字と乱数の値 3,000 件で、サイズは `canonical_bytes` と一致した（Claude）。

| ID | severity | 指摘 | 対応 |
|---|---|---|---|
| R-192 | major（Codex）/ info（Claude） | 4301 桁以上の seq で、`DecisionInputError` でなく素の `ValueError` が漏れる。S1 には無く、S2 で入った。4301 桁の seq で再現した | Python が文字列にできない整数は、上限を超えたとして I-11 の `DecisionInputError` にした。#1391 も同じ整数を encode できない |
| R-193 | minor | byte 検査のテストが、`VERIFYING`、policy verdict の ref、基準点の decision の ref、4 桁でない `contract_bound_seq` の欠陥を見逃す | 4 つとも境界のケースに足した |
| R-194 | minor | 冒頭のコメントの前提に、`event_seq` と `run_id` の文字の条件が無い | 追加 |
| R-195 | info | 括弧とコンマがどの定数に入るかの説明が不正確 | 直した |
| R-196 | minor | 件数の検査で落ちる入力でも、先に verdict を集計する | 直していない。必須 verifier は 16 件以下で、走査は結果の件数に比例する。Q-2 の範囲の乱数入力で、値を作る時間を含めない 1 件あたりは 1.1 ms から 1.7 ms |

### S2 R2（2026-12-26 / `00f46385`）

R1 とは別の実行で、焦点は R1 の是正。**critical 0 / major 0 / minor 2 / info 2**。R-192〜R-195 の是正は、既定の Python の設定で効いている。

| ID | severity | 指摘 | 対応 |
|---|---|---|---|
| R-197 | minor（Codex）/ info（Claude） | 5 桁以上の `contract_bound_seq` を 9999 で頭打ちにする変異が通る | 5 桁のケースを足した |
| R-198 | minor | 冒頭のコメントの `run_id` の条件に、ASCII であることが無い | 追加 |
| R-199 | info（Codex は minor） | Python の整数の桁数の上限を変えた環境では、テストの結果が変わる。640 桁にすると 6 サブテストが落ち、0（無制限）にすると R-192 の分岐を通らない | 直していない。CI は既定値。本体は、どちらの設定でも `DecisionInputError` になる |
| R-200 | info（Codex は minor） | 桁数の上限を外した環境では、長い seq を文字列にしてから拒否する | 直していない。結果は正しく、起きるのは設定を変えたときだけ |

**収束と残り**: 本体に新しい失敗クラスが出ないので打ち切る。完全だとは主張しない。

- R-197 / R-198 の是正（`9977de32`、テストとコメントだけ）は、変異で検出を確かめたが、独立レビューは受けていない。
- 守るもの: Q-2 の範囲の envelope で、I-11 が受理した入力から作る `decision_made` が 27042 byte を超えないこと。append 側（#1391）にも同じ上限の検査があり、この検査はその前段にあたる。
- 守らないもの: `run_id`・`event_seq`・`revision` が Q-2 の範囲にあること。実際の event での確認（DC-13）は S3 と一緒に行う。

#### 回避クラス台帳（S2、追記専用）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|-------|------------------|------------|------|--------------------------------|
| 検証エラーでない例外の漏れ（S1 の台帳と同型） | `input_last_event_seq=10**4300` | R1 | R-192 | S1 は seq を文字列にしないので、起きなかった |
| 境界のケースの組み合わせの不足 | `VERIFYING` だけ検査を外す | R1、残りは R2 | R-193、R-197 | 初回の変異の一覧が、`PR_CONVERGING` の最悪値と文字のサイズに寄っていた。R2 で見つかった残りは、R1 で足した桁数が 2 桁だけだったため |
| 実行環境の設定への依存 | `PYTHONINTMAXSTRDIGITS=640` | R2 | R-199（未是正） | R-192 の是正と、seq の桁で境界を合わせるテストが、整数の桁数の設定に触れるようになった |

## 監査表（追記専用）

| R-ID | status | reflected_in(commit) | notes |
|---|---|---|---|
| R-001 | reflected | `6991816a` | [P1 / Human] HUMAN_REQUIRED → WAITING_HUMAN の遷移と記録は後続スライス |
| R-002 | reflected | `6991816a` | |
| R-003 | reflected | `6991816a` | |
| R-004 | reflected | `6991816a` | |
| R-005 | reflected | `6991816a` | |
| R-006 | reflected | `6991816a` | |
| R-007 | reflected | `6991816a` | |
| R-008 | reflected | `6991816a` | allowlist は #1406 `c48843ab` 準拠。#1392 の変更に追従が要る |
| R-009 | reflected | `6991816a` | |
| R-010 | reflected | `6991816a` | |
| R-011 | reflected | `6991816a` | |
| R-012 | reflected | `6991816a` | |
| R-013 | reflected | `6991816a` | |
| R-014 | reflected（範囲外を宣言） | `6991816a` | [P1 / Human] |
| R-015〜R-021 | open | — | 設計判断待ち（R3 節） |
| R-015 | reflected（Revision 2） | `492b85f7` | I-3 で kind を限定。中身の照合は R-025 |
| R-016 | reflected（Revision 2） | `492b85f7` | next_state を廃止し #1392 が導出（#1406 へ依頼）。decided_in_state 照合は R-023 |
| R-017 | reflected（Revision 2） | `492b85f7` | FIRST_ITERATION / P-1。初回判定の真偽は R-026 |
| R-018 | reflected（Revision 2） | `492b85f7` | step 4 DENIED → step 5 HUMAN_REQUIRED |
| R-019 | reflected（Revision 2） | `492b85f7` | DIAGNOSING は required FAIL 必須（state 別表）。DI-18 |
| R-020 | reflected（Revision 2） | `492b85f7` | I-7 |
| R-021 | reflected（範囲外を宣言） | `492b85f7` | #1395 の budget 4 経路をリリース条件に |
| R-022〜R-029 | reflected | `492b85f7` | Rev2-R1 節。R-022 の方式（verifier ごとの最新）は R-030 / R-031 で置き換え |
| R-030〜R-036 | reflected | `492b85f7` | Rev2-R2 節。R-032 は #1406 への依頼、R-034 は #1391 への Dependency |
| R-037〜R-041 | open | — | Rev2-R3 節。上限ラウンド到達で Human 判断待ち |
| R-037〜R-041 | reflected（Human 承認の追加ラウンドで是正） | `38bdc57d` | R-037 / R-038 / R-040 は Rev2-R4 で閉鎖確認。R-039 は R-043、R-041 は R-044 が残る |
| R-042〜R-046 | open | — | Rev2-R4 節。追加ラウンドも未収束で Human 判断待ち |
| R-042 | reflected（Revision 2.1、部分的） | `4154a459` | Rev2-R5: R-047 / R-050 / R-054 が残る |
| R-043 | moved（#1422 B-7） | `4154a459` | Human 決定: stream 側の不変条件。R-054 で純関数化の余地を指摘 |
| R-044 | reflected（Revision 2.1） | `4154a459` | Rev2-R5 で閉鎖確認 |
| R-045 | reflected（Revision 2.1） | `4154a459` | Rev2-R5 で閉鎖確認 |
| R-046 | moved（#1422 B-3） | `4154a459` | |
| R-047〜R-054 | open | — | Rev2-R5 節。収束の裁定（R-047 のクラス判定）を Human 判断待ち |
| R-047〜R-054 | reflected（Revision 2.2） | `3a33b429` | Human 裁定（2026-09-25）: Rev2-R5 は R-047 を R-037 同型とみなし収束扱い。B-8〜B-11 は #1422 への追加提案（未反映） |
| R-055 | open | — | C-2 R1。Human 判断（DENIED + FAIL の扱い。R-001 / R-006 裁定の再判断） |
| R-056〜R-057 | reflected（Revision 2.3） | `b33f6879` | C-2 R1 |
| R-058 | open（plan に PF-1 を追加） | `b33f6879` | Human 判断（#1402 の decision_core との関係） |
| R-059〜R-069 | reflected（Revision 2.3） | `b33f6879` | R-059 / R-060 / R-065 は #1422 側の追記（B-12・B-8・B-2）が Human 承認待ち |
| R-055 | reflected（Revision 2.4、Human 決定 2026-09-28） | `343245c4` | DENIED は required FAIL があっても stop / BLOCKED |
| R-058 | reflected（Human 決定 2026-09-28） | `343245c4` | #1402 本文 Closes → Refs（issuecomment-5862093188）。#1422 に B-12 追加・B-8 / B-2 拡張 |
| R-070, R-072〜R-080 | reflected（Revision 2.5） | `3fd00ebf` | C-2 R2。#1422 B-1 表記 / B-13 の追記は Human 承認待ち |
| R-071 | open | — | Human y/n（pbi-input Required 3 の文言） |
| R-071 | reflected（Human y、2026-09-28） | `20a1701e` | pbi-input Required 3 に DENIED 時の BLOCKED を追記。#1422 に B-1 表記と B-13 を追加（Human y） |
| R-081 | open | — | Human 決定 2026-10-21。PF-1 に ratchet.py / TA-92 を追加（Revision 2.6 で確定反映予定） |
| R-082 | open | — | Human 裁定 2026-10-21（#1422 issuecomment-6308427967）。B 表の凍結状態（Revision 2.6 で確定反映予定） |
| R-081 | reflected（Revision 2.6） | `03bae6aa` | PF-1 に ratchet.py / TA-92 と呼び出し形の移行。todo（caller migration / TA-92 回帰）、test-cases RT-01〜RT-04 |
| R-082 | reflected（Revision 2.6） | `03bae6aa` | Revision 2.6 見出し、Audit 段落、B 表の凍結列、Known limitations（B-13 / B-8）。test-cases IT-16 / IT-17 |
| R-083 | open（exec で対応） | — | exec 時要件（C-3 後のため plan 本体は不変）。ratchet.py で `pr_convergence.scope` を `changed_paths` × `allowed_scope` から導出、`test_negative_control_failing_on_baseline_is_inconclusive` を RT-04 の名指し回帰に |
| R-084 | open（exec で対応） | — | exec 時要件（plan 本体は不変）。RT-03 の注入方法（fixture フィールド）と `DecisionInputError` → `ERROR` の明示 assert |
| Codex「make_decision_input が main に無い」 | rejected | — | plan.md:141 で #1393 exec が新設する API と定義済み |
| R-085〜R-088 | reflected（Revision 2.7、PF-5 Human 決定 2026-10-22） | 本 PR（docs/1393-pf5-limits） | I-11 / Payload size / limits.py / キー対応表 / PF-5 合意済み。再 C-3 待ち |
| R-089 | reflected（Revision 2.8、Human 決定 2026-10-28 AskUserQuestion） | 本 PR（docs/1393-plan-rev28-ref-charset） | ref / identifier / fingerprint は sha256 形の ASCII に限る（文字種の正本は #1391）。I-11 に形式検査と DecisionInputError、`MAX_REF_CHARS` を形式長に、Rev2.7 の例「64 KiB」を削除（旧上限で 256 × 256 = 65536 B と 1 リストだけで超える）し worst-case event の canonical encoding から算出・fixture 固定。再 C-3 待ち |
| R-090 | reflected（Revision 2.8、Human 決定 2026-10-28 AskUserQuestion / #1391 R-064） | 本 PR（docs/1393-plan-rev28-ref-charset） | `MAX_REF_CHARS = 71` 確定（形は `sha256:` + 小文字 hex 64 桁、`^sha256:[0-9a-f]{64}$`）。Revision 2.8 段落・I-11・Limits module に反映。`MAX_DECISION_EVENT_BYTES` は引き続き exec で worst-case から算出・fixture 固定 |
| R-091 | reflected（plan Revision 2.9 / test-cases Revision 2.8、Human 決定 2026-10-29） | 本 PR（docs/1393-plan-rev28-ref-charset） | exec で V2 `decision_made` の構造が未定のため worst-case event を組めないことが判明。`limits.py` は `MAX_INPUT_REFS=256` / `MAX_REQUIRED_VERIFIERS=16` / `MAX_REF_CHARS=71` のみ。byte 系 3 定数（`MAX_DECISION_EVENT_BYTES` / `DECISION_FIXED_OVERHEAD` / `ENVELOPE_OVERHEAD`）と I-11 の byte 検査は follow-up（Issue 番号未定）へ移す。test-cases: DI-46 を 71 に、DI-45 / DC-13 を移管、DI-48〜DI-50（R-089 形式検査）追加。再 C-3 待ち |
| R-092 | reflected（plan Revision 2.10 / test-cases Revision 2.9、Human 決定 2026-10-29 D1 / D2） | 本 PR（docs/1393-plan-rev28-ref-charset） | #1619 独立レビュー（head `e715347d`）major 1 / minor 3 と #1622 minor 1。D1: sha256 形検査は ref / fingerprint に限定、verifier_id は ASCII かつ ≤ `MAX_REF_CHARS`（71）。I-11 改訂、DI-44 / DI-48〜DI-50 から verifier_id を外し DI-51〜DI-53 追加。D2: plan Payload size / Limits module の byte 記述に follow-up #1623 を明示、test-cases の失敗パターン（DI-45 / DC-13）に移管注記、todo の再 C-3 / limits.py 3 定数 / #1623 を更新。TASK-1391 R-065。#1622 の import 検査陽性対照は feat/1393-limits-py-rev28 で対応。再 C-3 待ち |
| R-093〜R-125 | reflected（plan Revision 2.11 / test-cases Revision 2.10） | 本ブランチ（docs/task-1393-rev-2.11） | C-2 の前の照合とレビュー。`1393-n` / `X-*` は Human が 2026-12-25 にすべて A を選択（decision-log）。C-2 と Human の C-3 待ち。R-095 / R-096 / R-098 / R-099 / R-100 / R-105 / R-106 は C-3 で名指しの確認が要る。R-083 / R-084 は plan 本体（PF-1、RT-03 / RT-04）に取り込んだ |
| R-126〜R-139 | reflected（plan Revision 2.11、C-2 R1） | 本ブランチ | R-126 / R-127 / R-135 / R-136 は R2 で残りが見つかり、R-144 / R-141 / R-140 / R-142 で直した |
| R-140〜R-144, R-146〜R-149 | reflected（plan Revision 2.11、C-2 R2） | 本ブランチ | R-140 は canon の変更（`READ-4`）。R-142 と R-144 には #1395 側の作業がある |
| R-145 | open（Known limitations に記載） | 本ブランチ | 塞いでいない。`READ-5` として Human が C-3 で確認する |
| R-150〜R-157 | reflected（plan Revision 2.11、C-2 R3） | 本ブランチ | 簡易 C-1 で照合。独立レビューは受けていない。`READ-4` の文を改め、`READ-6` を追加 |
| R-158〜R-165 | reflected（plan Revision 2.11、`c6afde1c` の独立確認） | 本ブランチ | R-150 の是正漏れ。C-2 R4 で表の箇所に major なし |
| R-166〜R-173 | reflected（plan Revision 2.11、C-2 R4） | 本ブランチ | 簡易 C-1 で照合。独立レビューは受けていない |
| R-175〜R-180 | reflected（S1 の実装レビュー R1） | `Refs: R-175` を持つ commit | 変異で検出を確認 |
| R-174, R-181, R-182, R-184, R-185 | open（既知の制限として handoff に記載） | — | R-174 を直すには plan の改訂が要る。Human の判断 |
| R-183 | accepted（開示） | — | 厳しくする側の追加 |
| R-186 | reflected（S1 の実装レビュー R2） | `Refs: R-186` を持つ commit | handoff §4 の開示を 5 つにした |
| R-187〜R-189 | open（既知の制限として handoff に記載） | — | info |
| R-190 | open（#1395 への申し送り） | — | handoff §5 |
| R-191 | reflected（PR #1786 の CI） | `Refs: R-191` を持つ commit | lint は手元で 0 件。ビルドとリンクの検査は CI で確かめる |
| R-192〜R-195 | reflected（S2 の実装レビュー R1） | `00f46385` | R2 で是正を確認 |
| R-196, R-199, R-200 | open（既知の制限として handoff に記載） | — | 本体の判定は変わらない |
| R-197, R-198 | reflected（S2 の実装レビュー R2） | `9977de32` | テストとコメントだけ。変異で検出を確認 |
| R-191 | CI で確認済み | — | PR #1786 の「pages」は成功（2026-12-26 に確認） |
