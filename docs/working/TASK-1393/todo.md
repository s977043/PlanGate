# TODO — TASK-1393 / #1393

## Plan
- [x] pure core boundary
- [x] VerificationResult / FailureRecord shape
- [x] progress derivation
- [x] fail-closed decision order
- [x] freshness rule
- [x] PR convergence observation boundary
- [x] policy verdict handling aligned with taxonomy §5 (R-001 / R-005 / R-006)
- [x] freshness on FAIL side (R-002) / FailureRecord `verification_ref` (R-003)
- [x] C-1 re-run after R-001〜R-006
- [x] Revision 2: DecisionInput validated in one place, 3 accepted states, no next_state (Human decisions 2026-09-25)
- [x] adversarial review of Revision 2 (Rev2-R1〜R5; Human ruled R5 converged, 2026-09-25)
- [x] Revision 2.1 / 2.2 (scope narrowed to DecisionInput, stream binding to #1422; R-042〜R-054)
- [x] I0 plan review（Revision 2.5 / 簡易 C-1 PASS。現行 runtime I0 は別途必要）
- [x] C-2 R1 (external, 2 lanes) → Revision 2.3 (R-055〜R-069; R-055 / R-058 resolved by Human 2026-09-28)
- [x] C-2 R2 (2026-09-28 Revision 2.5 / Human裁定で収束)
- [x] C-3 (Human, 2026-09-28 22:45:37Z、承認plan限定。追加範囲は別途判定)

## Preflight

> 2026-10-08: owner 状況と gate は [dependency-reconciliation.md](dependency-reconciliation.md) に記録。#1391/#1392/#1393/#1395/#1422 は OPEN。C-3 APPROVED は BLOCKED 解消を意味しない。

- [x] #1516 scope-observer の導入と Ratchet の private `_canonical_path` 依存解消
- [x] Ratchet/TA-92 の provisional `DecisionError/decide` からの移行範囲を Human 裁定（2026-10-21、R-081: PF-1 に追加。Revision 2.6）
- [x] Revision 2.6 に対する c3.json を Human が再発行（AI は発行しない）（2026-10-21T09:15:23Z、`plan_hash` `ec2a0db8…`。2026-11-23 に c3.json の実物で照合）
- [x] #1422 B-1〜B-13 の owner / validation timing を Human 決定（2026-10-21 部分凍結、R-082。B-8 / B-13 は未凍結 gap）
- 選択の名前: この計画だけの選択は `1393-1`〜`1393-8`、#1395 と共通の選択は `X-DELIVERY` / `X-SPECPLAN` / `X-FIXTURE-ID`。Human が 2026-12-25 にすべて A を選んだ（質問・選択肢・代償は `decision-log.jsonl` と plan "Selected options"）。C-3 の承認ではない
- 次の 4 項目の対象スライスは、1393-5（R-098）を Human が C-3 で名指しで確認した後に有効になる。それまでは従来どおり全スライスの前提
- 「delivery 移行」は #1395 S4 の作業（`X-DELIVERY` = A）
- [ ] （第一リリースの完了条件。どのスライスも止めない）#1422 B-8 / B-13 の語彙・event 形状が #1391 plan（C-3）で決まる
- [x] （S1 の着手前。PF-2 / PF-3 / PF-7 / PF-8 の再確認で判定）#1391 event contract consumable（2026-12-25、`evidence/verification/s1-preflight.md`）
- [ ] （delivery 移行の着手前）#1392 RunState input shape frozen
- [ ] （delivery 移行の着手前）#1392 derives the transition from (state, action) (request on PR #1406) or this plan's Transition ownership is revisited
- [x] #1391 decision_made payload keys and I-11 limits agreed (plan PF-5, Human decision 2026-10-22, R-085〜R-088, Revision 2.7)
- [x] Revision 2.10 に対する c3.json を Human が再発行（AI は発行しない、R-092）（2026-10-29T10:09:18Z、`plan_hash` `ed637f48…`。2026-11-23 に c3.json の実物で照合）
- [x] Human の選択を反映する（R-121）: `1393-n` と `X-*` の 11 件を、質問・選択肢・選んだ案・代償と一緒に `decision-log.jsonl` に記録し、plan の文を選択済みに直して `docs/working/TASK-1393/` に置く（2026-12-25）
- [x] Revision 2.11 の C-1、続けて C-2（2 ラウンド以上）。指摘は `review-external.md` に集めて反映し、簡易 C-1 をやり直す（R-121）（2026-12-25、C-2 は 4 ラウンド）
- [x] 👤 Revision 2.11 に対する c3.json を Human が発行（AI は発行しない）（2026-12-25T06:53:22Z、`plan_hash` `293863f5…`、実物で照合）。名指しで確認するもの: 1393-2（TA-92 の期待値と判定の変更、R-095）・1393-4（#1623 の決定 D-1 の変更、R-096）・1393-5（BLOCKED 条件の緩和、R-098）・1393-6（TA-102 の変更、R-099 / R-115）・1393-7（#1422 B-6 / B-9 の検査内容の変更、R-100）・1393-8（budget の公開条件の例外、R-106）・`X-DELIVERY`（承認済みの PF-1 の変更、R-105）・`X-SPECPLAN`（#1391 の MERGE_READY 検査が計画検証の欠落に気づかなくなる、R-105）
- [x] 👤 同じ C-3 で、読み方 6 件も名指しで確認する（2026-12-25 確認済み）: `READ-1`（`evidence_refs` は sha256 形の検査の対象外）・`READ-2`（#1422 B-10 だけを既存の key で表す。B-8 / B-13 は event 名が main にあるという注記だけで、未凍結のまま）・`READ-3`（core の path）・`READ-4`（canon `harness-manifest.md` §4 の証拠欄の変更と、S4 の後は `run_event.py` などを変える PR と #1395 S4 の PR が全体で I4 になること）・`READ-5`（保護対象に触れずに評価器を変えた Candidate が PASS で終わる経路が残る。main にもある。ほかに無いとは確かめていない）・`READ-6`（append が拒否した MERGE_READY を、Outcome の無い `halt_run` で止める。4 つの場合がある: 観測し直した head が別の artifact〔その観測は記録しない〕、観測し直せない〔何も記録しない〕、1 回観測し直して記録しても拒否、別の artifact の新しい convergence が無く原因がほかにある〔観測し直さない〕。1393-8 の 3 つの例外とは別）。文は plan "Readings to confirm at C-3"
- [x] 👤 上の 8 件と読み方 6 件の確認を、1 件ずつ `decision-log.jsonl` に残す（2026-12-25、14 件とも `confirmed`。c3.json は未発行で、`plan_hash` が違えば取り直す。`phase` = `C-3`、`task` = 名前、`decision` = `confirmed` / `not confirmed`、`chosen_by` = `human`、c3.json と同じ `plan_hash`。AI は Human の回答をそのまま転記するだけ。R-127 / R-141）。14 件そろうまで、どのスライスも始めない
- [ ] 共通の選択 `X-*` を TASK-1395 の decision-log にも同じ内容で残す（#1395 側の作業。R-105）
- [x] `X-SPECPLAN` = B の作業（I-3 を広げる改訂、その C-3、S1 の手直し）: 対象外（A を選択。R-108）
- [x] C-3 資料: MC-4 の投稿 URL（#1391 issuecomment-7304523649）と H-1391-1〜6 の証跡（#1667 本文の表）を plan "#1623-b material" に添付（TASK-1623 の H-05 / D-4。条件は変えない。十分かどうかは Human が C-3 で判断）
- [x] exec: `scripts/ai-loop-v2/limits.py`（葉 module）を作成し `MAX_INPUT_REFS = 256` / `MAX_REQUIRED_VERIFIERS = 16` / `MAX_REF_CHARS = 71` の 3 定数を fixture 固定（R-086 / R-087 / R-091）（#1622 `46685615`、TA-118 の CI 配線は #1624）
- [x] follow-up #1623-a: byte 系 3 定数（`MAX_DECISION_EVENT_BYTES` / `DECISION_FIXED_OVERHEAD` / `ENVELOPE_OVERHEAD`）（R-091。#1669 `841b23fa` で merge 済み）
- [x] follow-up #1623-b: I-11 の byte 検査（DI-45）（2026-12-26、`evidence/verification/s2-v1.md`。merge はまだ）（S2、R-096。1393-4 の名指しの確認が前提。TASK-1623 の H-05 はその C-3 の条件。#1623 は AC-2 が通るまで Open）
- [ ] DC-13（実際の event の byte 数）: S2 と S3 のうち後に merge する方の完了条件
- [ ] #1395 budget 確定時に `MAX_INPUT_REFS >= budget 最大件数` を検証（R-087）。#1395 の計画（未承認）の計算では最大 220 件。#1395 の budget が決まるまで未了
- [ ] plan "Preflight before the slice named in the table"（スライスごとの分割は、1393-5 を C-3 で名指しで確認するまで無効。R-098）
  - [x] S1 の着手前: PF-2 / PF-3 / PF-7 / PF-8 を exec の base SHA で再確認（2026-12-25、`d40d3104` を merge した `f352f2f9`）
  - [x] S1 の成果物: PF-6（import allowlist テスト。S1 の PR の CI で実行され PASS）（2026-12-26、#1786 の CI）
  - [x] S2 の着手前: S1 が main にある、1393-4 の確認、`limits.py` の 3 定数（2026-12-26、`evidence/verification/s2-v1.md`）
  - [ ] S4: PF-1 の ratchet 側（delivery 側は #1395 S4 の作業）
  - [ ] delivery 移行の着手前: #1392 の入力形状と遷移契約
  - [ ] delivery 移行の着手前: PF-4 と、PF-5 の残り（`MAX_INPUT_REFS` と budget の照合）
- [x] S1: #1460 の dependency preflight を再実行し、TA-102 を同じ PR で更新する（許可先は `scripts/ai-loop-v2/decision_engine.py` だけ。Mode B は #1467）（R-099）。定義が 0 件の場合も FAIL にし、DC-23 で確かめる（R-120）。TA-102 は `git add` の後に実行する（追跡前のファイルは見えず、定義 0 件として FAIL になる）。`docs/ai/ai-loop-v2/evidence-certification-promotion.md` §13.1 に preflight の結果と Mode A を続ける理由を書く（R-138）。`tests/test_certification_shadow_spec.py` の docstring も直す（R-148）
- [ ] #1395: 前の decision より新しい input が無いとき、verifier を実行し直し、現在の artifact の `verification_recorded` を新しい `id` で先に記録する（plan Known limitations、R-101 / R-142）
- [ ] #1395: 別の artifact の convergence が後から記録されたら PR を観測し直す。head が現在の artifact のときだけ、その観測を 1 回記録する。過去の値は写さない。head が別の artifact のとき、観測し直せないとき、記録しても append が拒否したとき、別の artifact の新しい convergence が無いのに拒否されたとき（観測し直さない）は `halt_run`（R-142 / R-153 / R-160 / R-168、IT-19）。TASK-1395 の計画の「`ValidationRejected` は導き直さない」の行もそろえる
- [ ] #1395 S4 のレビュー水準を PR 全体で I4 にそろえる（TASK-1395 の計画は commit 単位で書いている。R-144）
- [ ] S4 の着手前: PR #1672（`run_event.py` を変える）との merge の順序を #1392 と決める。S4 が先なら #1672 は I4（R-144）
- [ ] #1395 budget requirement recorded (release condition)
- [ ] exact base SHA
- [x] #1329 semantic invalidation YES candidate（V2実行系変更。失効判定・canon I4 は別gate）

## RED/GREEN

各スライスの完了条件になるケースは `test-cases.md`「Slice assignment」。S1 を戻すときは、先に S2〜S4 を戻す（「呼び出し元なし」は S1 だけが merge された時点の話、R-133）。

- [x] S1: records. rollback: revert（呼び出し元なし）
- [x] S1: progress assessment. rollback: revert（呼び出し元なし）
- [x] S1: decision. rollback: revert（呼び出し元なし。TA-102 の変更も同時に戻る）
- [x] S1: CI wiring（R-103。CI での実行は PR の作成後に確認）: `scripts/ai-loop-v2/test_decision_engine.py` と `tests/extras/ta-1393-ai-loop-v2-decision-engine.sh`（番号は TASK 番号で固定。122 は PR #1672 が使っている）。TA-118 と同じく rc / `Ran 0 tests` / skip / expected failures を検査（DC-20）。rollback: revert（S1 と同時）
- [x] S1: 新しい `.py` 2 件（`decision_engine.py`、`test_decision_engine.py`）に正典の PG-SH-GUARD をそのまま入れ、TA-70 を実行する（R-112）. rollback: revert（S1 と同時）
- [x] S2: I-11 byte check (#1623-b). テストは S1 の test file に足す. rollback: revert（検査だけが外れる。append 側の検査は残る）
- [ ] S3: event draft adapter（1393-7 の名指しの確認が前提）. テストは S1 の test file に足す. rollback: revert（呼び出し元なし）
- [ ] S2 / S3 が S4 より後に merge する場合: `decision_engine.py` と `limits.py` は保護対象になっているので、PR 全体を I4 でレビューし、Human の独立した確認を得る（R-118 / R-126）。import が増えたら `protected_paths` と digest も同じ PR で更新する（RT-06b が検出）. rollback: その PR の revert
- [ ] S4: caller migration, ratchet side (PF-1 / R-081 / R-083 / R-095): `ratchet.py` (:16 import, :200 keyword call → `make_decision_input(lifecycle_state="PR_CONVERGING", ...)` + `decide(decision_input)`, `changed_paths` → `pr_convergence.scope`, `DecisionInputError` → `ERROR` at :215), `test_ratchet.py`, the ratchet fixture (`protected_paths` / digest。`run_event.py` も足す、R-134), `ratchet-traceability.md`, `harness-manifest.md` §4 の `influenced_decision` の証拠欄 (plan の表 "When evidence counts as `influenced_decision`"、R-158 / R-159). rollback: revert the migration commit (ratchet.py returns to the provisional `decision_core`; the expectation and the digest return with it)
- [ ] S4: TA-92 regression after the Ratchet switch: `python3 scripts/ai-loop-v2/test_ratchet.py` and `tests/extras/ta-92-ai-loop-v2-ratchet.sh` PASS; 期待値の変更は RT-01 に書いた 1 件だけ (RT-01〜RT-08)。ratchet.py の `influenced_decision` の条件 (PF-1、R-110) と `ratchet-traceability.md` の説明も直す。canon の条件は上の行の表 (R-158 / R-159) で、実物の `decide()` との照合は RT-09 (R-166)
- [ ] 👤 S4: I4 のレビューと Human の独立した確認（activation、known-bad の判定、`protected_paths`、digest。R-118）。canon も変えるので、`phase0-migration.md` §7 の 3 点（`reviewed_at_sha` に固定し、作成者と別の context で行い、水準を記録した独立レビュー、作成者の外で再実行した機械証跡、Human C-4）をそろえる（R-147）。確認が無ければ merge しない. rollback: 不要（判断のみ）
- [x] caller migration, delivery side（PF-1 / R-079 / R-105）: 対象外（`X-DELIVERY` = A。#1395 S4 の作業）
- [ ] mutation tests（S1 は 158 件すべて検出、2026-12-25。S2 は 50 件すべて検出、2026-12-26。S3・S4 は未）
- [ ] static boundary（S1 の import allowlist は済み。ratchet.py の RT-06b は S4）
- [ ] repository CI
- [ ] 👤 R-174（P-1 が `failure_ref` の集合だけを比べる）を、計画を改訂して直すかを決める。S1 の merge は止めない
- [ ] #1395: 記録する前に、`verifier_id`・id・fingerprint・`repairability` / `result`・`evidence_refs` の形を保証する（R-190）

## Handoff

- [ ] #1381 AC-6: accepted verifier evidence → owner RunEvent → bound DecisionInput → owner Decision → known-bad block / negative-control pass（simulationは不可）
- [ ] AC-6 / #1395 exact-head independent I3/I4 review（I0と分離）
- [ ] #1395 integration
- [ ] runtime review evidence
