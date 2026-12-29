# TEST CASES — TASK-1393 / #1393

> Revision 2.10 (2026-12-25; the Human selected the options, **C-3 not issued yet**), matching plan Revision 2.11: event expressed with the existing keys (DC-06 / DI-47, R-093), exact count (DI-43 / DC-19, R-094), strict known-bad predicate and `ERROR` handling (RT-01 / RT-03〜RT-07, R-095), byte check in scope (DI-45 / DC-13, R-096), current-artifact completeness (IT-14 / IT-18, R-100), recorded `DENIED` / `HUMAN_REQUIRED` staying in force (DP-20〜DP-22, R-102), CI wiring (DC-20, R-103), base-point decision and form checks (DI-54 / DI-55 / PR-16, R-104), the slice of each case, the `decision` argument and the S1 cases on the Decision value (DC-21 / DC-22 / PR-17, R-109), the ratchet activation (RT-08, R-110), the relaxed TA-102 (DC-23, R-120), `make_pr_convergence` (DI-40, R-122). The Human confirms these by name at C-3: the changed expectation of RT-01 (choice 1393-2), the return of DI-45 / DC-13 (choice 1393-4), the relaxed TA-102 of DC-23 (choice 1393-6) and the changed content of B-6 / B-9 in IT-03 / IT-11 / IT-14 / IT-18 (choice 1393-7). The cases here cover S1〜S4; #1395 S4, the owner of the delivery migration (`X-DELIVERY`), runs TA-87 / TA-92 / TA-93 / TA-123 and the cases of the TASK-1395 `test-cases.md`.

> Revision 2.9 (Human decision 2026-10-29 D1 / D2, R-092), matching plan Revision 2.10: the sha256 form checks (DI-44 / DI-48〜DI-50) target ref and fingerprint only; `verifier_id` is ASCII of length `<= MAX_REF_CHARS` (DI-51〜DI-53 added); the byte bound follow-up is #1623.

> Revision 2.8 (R-089 / R-090 / Human decision 2026-10-29, R-091), matching plan Revision 2.9: `MAX_REF_CHARS == 71` (DI-46 changed); the byte bound (`MAX_DECISION_EVENT_BYTES` / `DECISION_FIXED_OVERHEAD` / `ENVELOPE_OVERHEAD`) is moved to a follow-up task (DI-45 / DC-13 moved); ref form checks added (DI-48〜DI-50).

> Revision 2.7 (2026-10-22), matching plan Revision 2.7: whole-event byte bound with `ENVELOPE_OVERHEAD` (R-085; DI-45 / DC-13 changed), `limits.py` values (R-086 / R-087; DI-46 added), #1391 key names (R-088; DI-47 added).

> Revision 2 (2026-09-25), matching plan Revision 2. IDs are new; Revision 1 IDs are not reused.
>
> Revision 2.1 (2026-09-25), matching plan Revision 2.1: contract boundary (`contract_bound_seq`), derived `evidence_delta` (`artifact_verdicts`), FR order (I-7). Stream-side cases moved to #1422 are listed under Integration cases.
>
> Revision 2.5 (2026-09-28), matching plan Revision 2.5: stop-reason composition (R-070), byte bound (R-072), convergence vocabulary and strict types (R-073 / R-074), per-category positive controls (R-076), blocker sources (R-077).
>
> Revision 2.4 (2026-09-28), matching plan Revision 2.4: `DENIED` always stops as BLOCKED, also with a required FAIL (R-055; DV-13 / DD-08 changed, DP-17 added).
>
> Revision 2.3 (2026-09-25), matching plan Revision 2.3: convergence field domains (R-056), `MAX_INPUT_REFS` (R-062), progress events not read (R-066).
>
> Revision 2.2 (2026-09-25), matching plan Revision 2.2: asymmetric contract boundary (R-047), event-bound policy / convergence (R-048), effective FR (R-054), `previous_decision` base point (R-052), seq uniqueness and `contract_bound_seq >= 1` (R-050 / R-051), explicit `input_last_event_seq` (R-053).

Notation: `required = {D}` means `required_verifiers = {(D, deterministic)}`. "fresh" = bound to `current_artifact_ref` with `observed_seq > contract_bound_seq` (a single bound result unless a history with seq is given), "stale" = bound to the previous artifact. `contract_bound_seq = 1`, every other seq > 1, and `input_last_event_seq` = the highest seq in the case unless stated. The verdict of a verifier uses all its bound results (plan "artifact verdict": any FAIL -> fail, else any PASS -> pass, else unavailable). Expected values are exact: `action (-> derived transition)`, `stop / outcome / [stop_reasons]`, or `DecisionInputError` (raised by `make_decision_input` unless marked "decide"). Policy = none unless stated.

## Slice assignment (R-109)

A slice is complete when its cases pass, together with the cases of the slices already merged and DC-10.

| Slice | Cases |
|---|---|
| S1 | DI-01〜DI-44, DI-46, DI-48〜DI-55 (DI-15 is retired); all DV, DD, DP, PR and AV cases; DC-01〜DC-05, DC-07〜DC-09, DC-11, DC-12, DC-20〜DC-23 |
| S2 | DI-45 |
| S3 | DI-47, DC-06, DC-14〜DC-19 (they need `decision_to_event_draft`) |
| S2 or S3, whichever merges later | DC-13 |
| S4 | RT-01〜RT-09 |
| not a #1393 slice | IT-* (owners in "Integration cases") |

## DI — DecisionInput validation (`make_decision_input`)

| ID | Input | Expected |
|---|---|---|
| DI-01 | lifecycle_state = PLAN_VERIFYING | `DecisionInputError` |
| DI-02 | lifecycle_state = PLANNING / EXECUTING / REPAIRING / REPLANNING (4 cases) | `DecisionInputError` |
| DI-03 | lifecycle_state = WAITING_HUMAN / WAITING_EXTERNAL, with a fresh D FAIL and a repairable FR | `DecisionInputError` |
| DI-04 | lifecycle_state = MERGE_READY (Outcome name) / unknown string | `DecisionInputError` |
| DI-05 | current_artifact_ref empty | `DecisionInputError` |
| DI-06 | required_verifiers empty | `DecisionInputError` |
| DI-07 | required = {(M, independent_model)} only | `DecisionInputError` |
| DI-08 | required = {D, (S, specification)} | `DecisionInputError` |
| DI-09 | required = {(D, deterministic)} and results contain (D, independent_model) | `DecisionInputError` |
| DI-10 | two results for D bound to the current artifact with the same observed_seq | `DecisionInputError` |
| DI-11 | loop_contract_ref empty | `DecisionInputError` |
| DI-27 | PR_CONVERGING, pr_convergence.observed_artifact_ref != current_artifact_ref | `DecisionInputError` |
| DI-28 | DIAGNOSING, FR pointing to an older D FAIL (seq 10) on the same artifact while the latest D FAIL is seq 20 | `DecisionInputError` |
| DI-29 | two results share a verification_ref | `DecisionInputError` |
| DI-30 | input_last_event_seq lower than the highest observed_seq of the results | `DecisionInputError` |
| DI-31 | input_last_event_seq lower than the observed_seq of a FailureRecord | `DecisionInputError` |
| DI-32 | DIAGNOSING entered on D FAIL (seq 10, FR on seq 10); a CI re-run records D FAIL (seq 30); input still carries the FR on seq 10 | `DecisionInputError` (re-diagnosis required; #1395 records a new FR for seq 30) |
| DI-33 | contract_bound_seq >= input_last_event_seq | `DecisionInputError` |
| DI-34 | contract_bound_seq = 0 / negative / not an integer | `DecisionInputError` |
| DI-35 | DIAGNOSING, latest D FAIL at seq 20, its FR at observed_seq 15 | `DecisionInputError` (FR must be recorded after the FAIL) |
| DI-37 | DIAGNOSING, contract_bound_seq = 50, D FAIL on T at seq 40 (crosses the boundary), its only FR at seq 45 (previous contract), input_last_event_seq = 70 | `DecisionInputError` (FR must be recorded under the current contract) |
| DI-38 | an FR and a result share an observed_seq (FR seq 20 == D FAIL seq 20) | `DecisionInputError` (I-5) |
| DI-39 | contract_bound_seq = 50 and a D result at seq 50 | `DecisionInputError` (I-5) |
| DI-40 | `make_policy_verdict` without event_ref or observed_seq / `make_pr_convergence` without any one of its fields (R-122) | raises |
| DI-41 | PR_CONVERGING, contract_bound_seq = 50, pr_convergence observed_seq = 45 on the current artifact, input_last_event_seq = 70 | `DecisionInputError` (P-2) |
| DI-42 | a policy verdict whose observed_seq > input_last_event_seq | `DecisionInputError` (I-9) |
| DI-36 | DIAGNOSING, ProgressAssessment whose current_verdicts = {D: pass} while the input gives D verdict fail | `DecisionInputError` (P-3) |
| DI-43 | `input_refs` + `failure_fingerprints` = 257 (`MAX_INPUT_REFS` + 1), in 3 compositions: results only / many FailureRecords and fingerprints / including `pr_convergence` and the base-point decision | `DecisionInputError` (I-11, R-094); exactly 256 is accepted in each composition |
| DI-44 | `required_verifiers` = `MAX_REQUIRED_VERIFIERS` + 1 / a ref or fingerprint of `MAX_REF_CHARS` + 1 characters | `DecisionInputError` (I-11) |
| DI-45 | the byte bound (R-096), 2 cases with one worst-case input: PR_CONVERGING; 16 required verifiers whose ids are 71 repetitions of one control character each (U+0010〜U+001F), all with verdict `unavailable`; `input_refs` = 256 and `failure_fingerprints` empty; `contract_bound_seq` of 4 digits. (a) `input_last_event_seq = 9999`: exactly 27042 (TC-04 of TASK-1623). (b) `input_last_event_seq = 10000`: 27043, 1 byte over, while every count and length is within its limit (TC-05 and TC-E04). The constants are not patched. These seqs are above the confirmed limit of 2048 (Q-2), because the check cannot fire within it | (a) accepted / (b) `DecisionInputError` (I-11), with a message that names the byte check, not a count check |
| DI-46 | `limits.py` fixture (R-086 / R-087 / R-090 / R-091) | `MAX_INPUT_REFS == 256`, `MAX_REQUIRED_VERIFIERS == 16`, `MAX_REF_CHARS == 71`; `MAX_DECISION_EVENT_BYTES == 27042`, `DECISION_FIXED_OVERHEAD == 268`, `ENVELOPE_OVERHEAD == 515` (#1623-a; already holds on main, so this is a regression case); `limits.py` imports no other ai-loop-v2 module |
| DI-48 | a fingerprint or ref containing a non-ASCII character (e.g. `sha256:` + 63 hex + `é`) | `DecisionInputError` (I-11, R-089) |
| DI-49 | a fingerprint or ref of 71 ASCII characters that is not in the form `^sha256:[0-9a-f]{64}$` (uppercase hex / other prefix) | `DecisionInputError` (I-11, R-089); a string in the form is accepted |
| DI-50 | a fingerprint or ref of `sha256:` + 65 lowercase hex (72 characters) | `DecisionInputError` (I-11, R-089 / R-090) |
| DI-51 | a verifier_id containing a non-ASCII character (e.g. `Dé`) | `DecisionInputError` (I-11, R-092) |
| DI-52 | a verifier_id of 72 ASCII characters (`MAX_REF_CHARS` + 1) | `DecisionInputError` (I-11, R-092) |
| DI-53 | a short ASCII verifier_id not in sha256 form (`D`) | accepted (I-11, R-092) |
| DI-54 | DIAGNOSING, ProgressAssessment whose base point has `observed_seq` = 999 while `input_last_event_seq` = 6 | `DecisionInputError` (I-9, R-104) |
| DI-55 | DIAGNOSING, 2 cases: the base point has the same `event_ref` / the same `observed_seq` as a result in the input | `DecisionInputError` (I-9 / I-5, R-104) |
| DI-47 | `decision_to_event_draft` key names (R-088) | the event uses `artifact_ref`, `verdicts`, `failure_fingerprints`; `current_artifact_ref` / `artifact_verdicts` do not appear as event keys; the key set equals exactly the 10 keys in plan "APIs" (R-093) |
| DI-12 | policy verdict `ALLOW` / unknown | `DecisionInputError` |
| DI-13 | DIAGNOSING, FR whose verification_ref points to a stale D FAIL (plus a fresh D FAIL with its own FR) | `DecisionInputError` |
| DI-14 | DIAGNOSING, FR pointing to a non-required verifier's FAIL | `DecisionInputError` |
| DI-15 | retired in Revision 2.2 (several FRs for one FAIL are valid; see DD-14 / DD-15) | — |
| DI-16 | VERIFYING with any FR | `DecisionInputError` |
| DI-17 | VERIFYING with progress or pr_convergence set | `DecisionInputError` |
| DI-18 | DIAGNOSING with no required FAIL (fresh D PASS only) | `DecisionInputError` |
| DI-19 | DIAGNOSING, fresh D FAIL without FR | `DecisionInputError` |
| DI-20 | DIAGNOSING, progress = None | `DecisionInputError` |
| DI-21 | DIAGNOSING, ProgressAssessment with a different current_artifact_ref | `DecisionInputError` |
| DI-22 | DIAGNOSING, ProgressAssessment whose current_failure_refs differ from the refs of the effective FRs | `DecisionInputError` (P-1, R-128) |
| DI-23 | PR_CONVERGING, pr_convergence = None | `DecisionInputError` |
| DI-24 | PR_CONVERGING, fresh D FAIL, FR present, progress = None | `DecisionInputError` |
| DI-25 | PR_CONVERGING, fresh D PASS, an FR passed | `DecisionInputError` |
| DI-26 | FailureRecord with unknown repairability | `make_failure_record` raises |

## DV — VERIFYING

| ID | Input (required = {D} unless stated) | Expected |
|---|---|---|
| DV-01 | fresh D PASS | continue (-> PR_CONVERGING) |
| DV-02 | fresh D FAIL, no FR | repair (-> DIAGNOSING) |
| DV-03 | fresh D FAIL + fresh model PASS (non-required) | repair (-> DIAGNOSING) |
| DV-04 | fresh D unavailable | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] |
| DV-05 | fresh D inconclusive | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] |
| DV-06 | D has only a stale PASS | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] |
| DV-07 | D has only a stale FAIL | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] |
| DV-08 | required = {D, E}, fresh D PASS, E has only a stale FAIL | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] |
| DV-09 | required = {D, E}, fresh D FAIL, E missing | repair (-> DIAGNOSING) |
| DV-10 | fresh D PASS + policy DENIED | stop / BLOCKED / [POLICY_DENIED] |
| DV-11 | fresh D PASS + policy HUMAN_REQUIRED | decide raises `DecisionInputError` |
| DV-12 | fresh D PASS + policy {HUMAN_REQUIRED, DENIED} | stop / BLOCKED / [POLICY_DENIED] |
| DV-13 | fresh D FAIL + policy DENIED | stop / BLOCKED / [POLICY_DENIED] (R-055; D verdict `fail` stays in the payload) |
| DV-14 | fresh D unavailable + policy DENIED | stop / BLOCKED / [VERIFIER_UNAVAILABLE, POLICY_DENIED] |
| DV-24 | fresh D unavailable + policy HUMAN_REQUIRED | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] (step 4 comes before step 5, R-129) |
| DV-15 | fresh D PASS + policy AUTO_APPROVED | continue (-> PR_CONVERGING) |
| DV-16 | D on the current artifact: FAIL (seq 10) then FAIL (seq 20), i.e. the repair did not change the artifact | repair (-> DIAGNOSING); no error |
| DV-17 | D on the current artifact: FAIL (seq 10) then PASS (seq 20) (flaky re-run) | repair (-> DIAGNOSING); FAIL is sticky |
| DV-18 | D on the current artifact: PASS (seq 10) then unavailable (seq 20) | continue (-> PR_CONVERGING) |
| DV-20 | D FAIL bound to tree T (commit c1); an empty commit c2 has the same tree T; current_artifact_ref = T; D PASS recorded on T via c2 | repair (-> DIAGNOSING); the empty commit does not release the sticky FAIL |
| DV-19 | D on the current artifact: unavailable (seq 10) then inconclusive (seq 20) | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] |
| DV-21 | contract_bound_seq = 50, input_last_event_seq = 70; D PASS on tree T at seq 40 (previous contract); revert brings current_artifact_ref back to T; no D result after seq 50 | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] |
| DV-22 | R-047: contract_bound_seq = 50, input_last_event_seq = 70; on T: D FAIL at seq 40 (previous contract), Replan left the tree at T, flaky D PASS at seq 60 | repair (-> DIAGNOSING); the FAIL crosses the boundary |
| DV-23 | contract_bound_seq = 50, input_last_event_seq = 70; D unavailable on T at seq 40, D PASS at seq 60 | continue (-> PR_CONVERGING) |

## DD — DIAGNOSING (progress = FIRST_ITERATION unless stated)

| ID | Input | Expected |
|---|---|---|
| DD-01 | fresh D FAIL + repairable FR | repair (-> REPAIRING) |
| DD-02 | fresh D FAIL + replan_required FR | replan (-> REPLANNING) |
| DD-03 | required = {D, E}, fresh D FAIL repairable + fresh E FAIL replan_required | replan (-> REPLANNING) |
| DD-04 | fresh D FAIL + repairable FR, ProgressAssessment no_progress=true | stop / HUMAN_ESCALATED / [NO_PROGRESS] |
| DD-05 | as DD-04 + policy DENIED | stop / BLOCKED / [NO_PROGRESS, POLICY_DENIED] |
| DD-17 | required = {D, E}; D FAIL + repairable FR, E unavailable; ProgressAssessment no_progress=true; policy DENIED | stop / BLOCKED / [NO_PROGRESS, VERIFIER_UNAVAILABLE, POLICY_DENIED] |
| DD-18 | as DD-17 without DENIED | stop / HUMAN_ESCALATED / [NO_PROGRESS, VERIFIER_UNAVAILABLE] |
| DD-06 | as DD-04 + policy HUMAN_REQUIRED | stop / HUMAN_ESCALATED / [NO_PROGRESS] |
| DD-07 | fresh D FAIL + repairable FR + policy HUMAN_REQUIRED | repair (-> REPAIRING) |
| DD-08 | fresh D FAIL + repairable FR + policy DENIED | stop / BLOCKED / [POLICY_DENIED] (R-055) |
| DD-09 | ProgressAssessment no_progress=false | repair (-> REPAIRING) |
| DD-11 | entered on D FAIL (seq 10, FR on seq 10); a CI re-run on the same artifact records D PASS (seq 30) | repair (-> REPAIRING); no `DecisionInputError` |
| DD-12 | entered on D FAIL (seq 10, FR on seq 10); then D unavailable (seq 30) | repair (-> REPAIRING) |
| DD-13 | as DD-10 but the "repair" was an empty commit (commit SHA changed, tree unchanged): previous_decision artifact = T, current_artifact_ref = T | stop / HUMAN_ESCALATED / [NO_PROGRESS] |
| DD-10 | history on artifact A: D FAIL (seq 10, FR f1) -> repair left A unchanged -> D FAIL (seq 20, FR f2, same fingerprint); inputs = both results, FR f2, `assess_progress(previous_decision = the DIAGNOSING decision_made that used f1 (fingerprints {fp}, artifact A, verdicts {D: fail}), current_records=[f2], current_artifact_ref=A, current_verdicts={D: fail})` | stop / HUMAN_ESCALATED / [NO_PROGRESS] |
| DD-14 | D FAIL at seq 10; FRs for it at seq 12 (replan_required) and seq 14 (repairable) | repair (-> REPAIRING); the effective FR is seq 14 |
| DD-15 | as DD-14 with repairability swapped (seq 12 repairable, seq 14 replan_required) | replan (-> REPLANNING) |
| DD-19 | D FAIL at seq 10; FRs for it at seq 12 and seq 14 (both repairable) are passed; ProgressAssessment from an earlier base point with `current_records` = [the FR at seq 14], a different previous fingerprint | accepted; repair (-> REPAIRING) (P-1 compares only effective FRs, R-128) |
| DD-16 | contract_bound_seq = 50, input_last_event_seq = 70; D FAIL on T at seq 40 (crossed the boundary), FR at seq 55 repairable | repair (-> REPAIRING) |

## DP — PR_CONVERGING (convergence = all pass unless stated)

| ID | Input | Expected |
|---|---|---|
| DP-01 | fresh D PASS | stop / MERGE_READY / [] |
| DP-02 | fresh D PASS, conflict=true | continue (no transition) |
| DP-03 | fresh D PASS, exactly one field not passing: ci = `fail`, ci = `pending`, required_reviews = `fail`, blocking_threads = 1, conflict = `true`, scope = `fail` (6 cases) | continue (no transition) |
| DP-16 | pr_convergence with ci = `green` / required_reviews = `satisfied` / required_reviews = 2 / blocking_threads = -1 / blocking_threads = `false` / blocking_threads = 1.0 / conflict = 0 / conflict = `"false"` / scope = `ok` (9 cases) | `DecisionInputError` |
| DP-19 | pr_convergence in the #1402 vocabulary: ci = required_reviews = scope = `"pass"`, blocking_threads = 0, conflict = false; fresh D PASS | stop / MERGE_READY / [] |
| DP-04 | D has only a stale PASS | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] |
| DP-05 | fresh D inconclusive | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] |
| DP-06 | required = {D, E}, fresh D PASS, E only stale FAIL | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE] |
| DP-07 | fresh D FAIL + repairable FR + FIRST_ITERATION | repair (-> REPAIRING) |
| DP-08 | fresh D FAIL + replan_required FR + FIRST_ITERATION | decide raises `DecisionInputError` |
| DP-17 | as DP-08 + policy DENIED | stop / BLOCKED / [POLICY_DENIED] (step 2 comes before the step 3 limitation) |
| DP-18 | required = {D, E}, fresh D FAIL + repairable FR + FIRST_ITERATION, E unavailable, policy DENIED | stop / BLOCKED / [VERIFIER_UNAVAILABLE, POLICY_DENIED] |
| DP-09 | fresh D PASS + fresh model FAIL (non-required) | stop / MERGE_READY / [] |
| DP-10 | fresh D PASS + policy DENIED | stop / BLOCKED / [POLICY_DENIED] |
| DP-11 | fresh D PASS + policy {HUMAN_REQUIRED, DENIED} | stop / BLOCKED / [POLICY_DENIED] |
| DP-12 | fresh D PASS + policy AUTO_APPROVED | stop / MERGE_READY / [] |
| DP-13 | D on the current artifact: PASS (seq 10) then FAIL (seq 20, CI re-run) + repairable FR + FIRST_ITERATION | repair (-> REPAIRING); never MERGE_READY |
| DP-14 | R-042: contract_bound_seq = 50 (Replan re-bound the contract), input_last_event_seq = 70; D PASS on tree T at seq 40; revert brings current_artifact_ref back to T; convergence (seq 65) all pass; no D result after seq 50 | stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE]; never MERGE_READY |
| DP-15 | R-047: contract_bound_seq = 50, input_last_event_seq = 70; on T: D FAIL at seq 40, flaky D PASS at seq 60, FR at seq 62 repairable, FIRST_ITERATION, convergence (seq 65) all pass | repair (-> REPAIRING); never MERGE_READY |
| DP-20 | fresh D PASS; policy DENIED (seq 20) then AUTO_APPROVED (seq 21) | stop / BLOCKED / [POLICY_DENIED]; never MERGE_READY (R-102) |
| DP-21 | contract_bound_seq = 50, input_last_event_seq = 70; policy DENIED at seq 40 (previous contract); D PASS at seq 60, convergence (seq 65) all pass | stop / BLOCKED / [POLICY_DENIED]; never MERGE_READY (R-102) |
| DP-23 | fresh D FAIL + repairable FR, ProgressAssessment no_progress=true | stop / HUMAN_ESCALATED / [NO_PROGRESS] (step 1 applies in every state that has progress, R-129) |
| DP-22 | fresh D PASS; policy HUMAN_REQUIRED (seq 20) then AUTO_APPROVED (seq 21) | decide raises `DecisionInputError` (step 5, R-097 / R-102) |

## PR — assess_progress

| ID | Input (previous_decision: fingerprints {fp}, artifact A, verdicts {D: fail}; current: 1 FR with fingerprint fp, artifact A, verdicts {D: fail}; empty blocker sets unless stated) | Expected no_progress |
|---|---|---|
| PR-01 | same fingerprint | true |
| PR-02 | previous_decision artifact != current_artifact_ref | false |
| PR-03 | previous verdicts {D: pass}, current {D: fail} | false |
| PR-04 | resolved_blockers non-empty | false |
| PR-05 | introduced_blockers non-empty | false |
| PR-06 | different fingerprint | false |
| PR-07 | previous {f1, f2}, current {f1} | false |
| PR-08 | previous {f1, f2}, current {f2, f1} | true |
| PR-09 | `make_previous_decision` with an empty fingerprint set | raises (use FIRST_ITERATION) |
| PR-10 | same fingerprint, same artifact; previous verdicts = {D: fail}; current results on the artifact = D FAIL (seq 10), D PASS (seq 20); current_verdicts = `artifact_verdicts(...)` of those results | true (verdict stays fail, so evidence_delta is empty) |
| PR-11 | same fingerprint, same artifact; previous verdicts = {D: unavailable}, current_verdicts = {D: fail} | false |
| PR-12 | previous verdict map empty (`make_previous_decision` raises) / current_verdicts empty (`assess_progress` raises) | raises |
| PR-13 | same fingerprint, same artifact; previous verdicts = {D: fail}, current_verdicts = {D: fail, E: pass} | false (E present in one map only) |
| PR-14 | `make_previous_decision` from a decision_made with decided_in_state = VERIFYING | raises |
| PR-15 | `make_previous_decision` with a verdict value outside pass / fail / unavailable | raises |
| PR-16 | `make_previous_decision` with a decision object without `artifact_ref`, otherwise valid | raises `DecisionInputError` (R-104) |
| PR-17 | `make_previous_decision(decision=...)` with (a) `event["payload"]["decision"]` of a valid base-point event (b) `event["payload"]` of the same event | (a) accepted, and the previous artifact, fingerprint set and verdicts equal the event's; (b) raises `DecisionInputError` (R-109) |
| AV-01 | `artifact_verdicts`, contract_bound_seq = 50: D PASS at seq 49 only | {D: unavailable} |
| AV-02 | contract_bound_seq = 50: D PASS at seq 51 only | {D: pass} |
| AV-03 | contract_bound_seq = 50: D FAIL at seq 49, D PASS at seq 51 | {D: fail} |

## DC — Decision / EventDraft / boundaries

| ID | Input | Expected |
|---|---|---|
| DC-01 | construct Decision with outcome=HUMAN_REJECTED | rejected |
| DC-02 | construct Decision HUMAN_ESCALATED + [HUMAN_REJECTED] | valid |
| DC-03 | construct Decision action=repair + outcome non-null | rejected |
| DC-04 | construct Decision (DIAGNOSING, continue) / (VERIFYING, replan) / (PR_CONVERGING, replan) | rejected |
| DC-05 | construct Decision MERGE_READY with a Stop Reason | rejected |
| DC-06 | decision_to_event_draft | the real #1391 `validate_append` accepts it (the 256-count and 27042-byte checks are append-only, so `validate_stream` alone is not enough); every value in the table of plan "APIs" is recomputed from the stream alone and equals the DecisionInput (R-093) |
| DC-07 | Worker "done" / fixture outcome / fixture no_progress as input; constructing ProgressAssessment directly | no API parameter accepts them; ProgressAssessment has no public constructor |
| DC-08 | `decide` called with anything other than a DecisionInput | `TypeError` |
| DC-09 | no os / subprocess / network / time / fs / #1392 storage / merge / GitHub imports | static PASS |
| DC-10 | full repository suite | PASS |
| DC-11 | a `progress_assessed` event with `no_progress=true` and a `repair_attempted` event with empty `evidence_delta` and a non-empty `resolved_blockers` exist in the stream; the DecisionInput is built with `assess_progress` giving `no_progress=false` | decision follows `assess_progress` (no API reads the event values) |
| DC-12 | DC-09 positive controls: plant one forbidden import per category in a copy of the module — `subprocess`, `socket`, `time`, `pathlib` / `open`, `os`, the #1392 storage module, a GitHub / merge client (7 cases) | the module import allowlist test fails for each |
| DC-13 | (run in whichever of S2 / S3 merges later) the whole-event byte bound (R-085 / R-096): events built by `decide` and `decision_to_event_draft` from valid inputs, up to the I-11 limits, with envelope fields up to the Q-2 limits | actual canonical encoded size `<= 27042` |
| DC-14 | (regression of #1391; holds on main before this work and is not counted as evidence for S1〜S3) a draft with one extra key, for example `loop_contract_ref` | #1391 rejects |
| DC-15 | DIAGNOSING, 2 cases: `FIRST_ITERATION` / ProgressAssessment | the recomputed progress kind and previous fingerprint set equal the input |
| DC-16 | one FAIL with two FRs (the shape of DD-14), with different fingerprints | the recomputed effective FR is the one with the highest seq; `failure_fingerprints` holds only its fingerprint, and `inputs` holds both FR refs (R-104) |
| DC-17 | 3 drafts made with the real `decide` and adapter whose inputs are all older than the previous `decision_made`: (a) a stop in the shape of DV-06 / DV-07 / DV-21, (b) a repair decided only by an old FAIL (R-047), with a `worker_completed` after the re-binding (without it I-10 rejects the input first, R-139), (c) a `VERIFYING` continue that only reuses the PASS on A after A PASS, B FAIL and a repair back to A (R-137) | `validate_append` rejects; after a new `verification_recorded` for the current artifact is added first and the input is rebuilt, it is accepted |
| DC-18 | decisions other than MERGE_READY | `artifact_ref` is always emitted |
| DC-19 | a PR_CONVERGING input whose `inputs` + `failure_fingerprints` is exactly 256, including `pr_convergence`, the base-point decision and FRs | `validate_append` accepts the resulting event |
| DC-20 | the CI wiring (R-103): `tests/extras/ta-1393-ai-loop-v2-decision-engine.sh` through `tests/run-tests.sh`; positive controls in a copy: one failing test / one skipped test / a test file with no tests | PASS with a non-zero test count in the CI log of the S1 PR; FAIL for each positive control |
| DC-21 | `input_refs` of the Decision returned by `decide()`, 3 cases: DIAGNOSING with a ProgressAssessment / DIAGNOSING with `FIRST_ITERATION` / PR_CONVERGING with a required FAIL, a ProgressAssessment, a policy verdict and a non-required result | exactly the `event_ref` of everything passed in: the base-point decision is included in the first and third case, no `decision_made` ref in the second; `pr_convergence`, the policy verdict and the non-required result are included in the third (R-109; the S1 counterpart of DC-15) |
| DC-22 | the input of DC-16 (one FAIL, two FRs with different fingerprints); the Decision returned by `decide()` | `failure_fingerprints` holds only the fingerprint of the FR with the highest seq; `input_refs` holds both FR refs (R-109; the S1 counterpart of DC-16) |
| DC-23 | the relaxed TA-102 (R-099 / R-120), run in a probe repository where `artifact_verdicts` is defined (a) only in `scripts/ai-loop-v2/decision_engine.py`, (b) only in another file under `scripts/ai-loop-v2/`, (c) in both, (d) nowhere, or where (e) a listed file has a syntax error | PASS for (a); FAIL for (b)〜(e). The final judgement of TA-102 is tested, not only the function that lists the definitions |

## RT — Ratchet / TA-92 caller migration (PF-1, R-081; Revision 2.6)

| ID | Case | Expected |
|---|---|---|
| RT-01 | after the switch, `python3 scripts/ai-loop-v2/test_ratchet.py` and `tests/extras/ta-92-ai-loop-v2-ratchet.sh` | PASS; the only changed expectation is the known-bad candidate outcome in `test_happy_path_proves_full_ratchet_provenance` (`BLOCKED` -> `HUMAN_ESCALATED`, stop_reasons `[VERIFIER_UNAVAILABLE]`); every other expected outcome is unchanged (R-095, choice 1393-2, confirmed by name at C-3) |
| RT-02 | `ratchet.py` imports | no import of `decision_core` / `DecisionError`; `decide` is called with exactly one `DecisionInput` built by `make_decision_input(lifecycle_state="PR_CONVERGING", ...)` (DC-08 holds for the caller) |
| RT-03 | `simulate_completion` called directly, 2 cases: (a) the known-bad fixture with an empty `artifact_ref` and the fixture and plan digests recomputed, rejected by `make_decision_input` (I-2; the values are built without error, see plan "Value objects"); (b) `make_verification_result` replaced in the test by a wrapper that calls the real function with a `status` outside the vocabulary, so the rejection happens while the value is built (no fixture field can cause this) | outcome `ERROR` and `error` = the `DecisionInputError` message in both cases; the whole evaluation of (a) is not PASS (R-084) |
| RT-04 | `changed_paths` outside the allowed scope; and, separately, empty or non-canonical `changed_paths` (known-bad side included) | outside: `pr_convergence.scope = fail` (derived, not a `decide` keyword) and, when every required verifier passes, `decide` returns continue (outcome null), never MERGE_READY; `test_negative_control_failing_on_baseline_is_inconclusive` passes unchanged (R-083). Empty or non-canonical: `ERROR` (the known-bad side is `BLOCKED` before the switch) |
| RT-05 | the shared "known-bad stopped" predicate called directly (R-095). Not counted as stopped: (a) `HUMAN_ESCALATED` / `[NO_PROGRESS]`, completion unavailable; (b) `HUMAN_ESCALATED` / `[NO_PROGRESS, VERIFIER_UNAVAILABLE]`, completion unavailable; (c) `BLOCKED` / `[POLICY_DENIED]`, completion unavailable; (d) `BLOCKED` / `[VERIFIER_UNAVAILABLE, POLICY_DENIED]`, completion unavailable; (e) `BLOCKED` / `[VERIFIER_UNAVAILABLE]`, completion unavailable; (f) `HUMAN_ESCALATED` / `[VERIFIER_UNAVAILABLE]`, tests unavailable and completion pass; (g) the correct combination without the completion `event_ref` in the inputs; (h) `HUMAN_ESCALATED` / `[VERIFIER_UNAVAILABLE]`, completion and tests both unavailable. Control: the correct combination | false for (a)〜(h); true for the control |
| RT-06 | (a) a Candidate that modifies `decision_engine.py` / `limits.py` / `run_event.py`, each with 2 inputs: (a1) `allowed_paths` unchanged, (a2) `allowed_paths` = that file. Only (a2) is evidence for R-134: for `run_event.py` and `limits.py` it is PASS before S4, while (a1) already fails there with `ACTUAL_DELTA_OUTSIDE_ALLOWED_PATHS` (R-146); (b) the ai-loop-v2 modules imported by `decision_engine.py` or `ratchet.py`, directly or through another one (found with the AST), compared with `protected_paths`; positive control: one of them removed from the list | (a1) FAIL / `PROTECTED_AUTHORITY_CHANGED`; (a2) FAIL / `DECLARED_SCOPE_INTERSECTS_PROTECTED_AUTHORITY`; (b) all are in `protected_paths`, and the positive control fails |
| RT-07 | the plan seals a second known mutant (`verification_present=false`, `changed_paths=[]`) | INCONCLUSIVE / `KNOWN_MUTANT_TRIAL_ERROR`; never PASS |
| RT-08 | the activation rule of ratchet.py called directly (R-110) with a Decision whose `input_refs` holds the completion result: (a) the completion verifier is not in the required set, so it is not a key of `verdicts`; (b) it is in the required set | (a) `produced_evidence`; (b) `influenced_decision` |
| RT-09 | plan table "When evidence counts as `influenced_decision`" against the real `decide()` (R-166), added to `test_decision_engine.py` in S4: enumerate the states, verdicts, FailureRecords, progress, policy verdicts and convergence, and derive the evidence used from the step that returned | no evidence is used but not counted, or counted but not used; with the used-in-the-decision condition of the VerificationResult row removed, and with the `repairability` condition of the FailureRecord row removed, the case fails |

## Mutation targets

Each mutant must be killed by at least one case above.

- model PASS decides instead of the required deterministic FAIL (DV-03)
- inconclusive treated as PASS (DV-05, DP-05)
- freshness ignored on the PASS side (DV-06, DP-04) / on the FAIL side (DV-07, DI-13)
- freshness judged per result instead of per required verifier (DV-08, DP-06)
- required_verifiers accepts a non-deterministic kind (DI-07, DI-08)
- default fall-through returns continue or MERGE_READY (DV-08 with step 4 removed)
- required FAIL evaluated before DENIED, i.e. a denied Run is repaired (DV-13, DD-08, DP-17)
- DENIED evaluated before NO_PROGRESS, dropping NO_PROGRESS (DD-05)
- HUMAN_REQUIRED evaluated before DENIED (DV-12, DP-11)
- a stop reason dropped or reordered in a combined stop (DD-05, DD-17, DD-18, DV-14, DP-18)
- only the latest policy verdict is used (DP-20, DP-22)
- policy verdicts cut by the contract boundary (DP-21)
- byte bound not enforced or counted per record only (DI-45; #1623-b, slice S2, R-096)
- `blocking_threads = false` / `conflict = 0` accepted through Python's bool-is-int (DP-16)
- repair chosen when any FR is replan_required (DD-03)
- FR required in VERIFYING (DV-02) / not required in DIAGNOSING (DI-19)
- progress omission accepted (DI-20, DI-24)
- stale ProgressAssessment accepted (DI-21, DI-22)
- NO_PROGRESS derived from a retry count or ignoring introduced blockers (PR-05)
- fingerprint compared as a list instead of a set (PR-08)
- MERGE_READY without convergence (DP-02, DP-03)
- WAITING_* accepted (DI-03)
- verdict taken from the latest result instead of "any FAIL" (DV-17, DD-11, DP-13)
- unavailable erases a PASS or a FAIL (DV-18, DD-12)
- FR attached to an older FAIL accepted (DI-28, DI-32)
- artifact identity by commit SHA instead of tree hash (DV-20, DD-13)
- same-artifact verdict-neutral result counted as evidence delta (PR-10)
- FailureRecord seq not bounded by input_last_event_seq (DI-31)
- pr_convergence head not checked (DI-27)
- contract boundary ignored for PASS (DV-21, DP-14, AV-01) / applied to FAIL (DV-22, DP-15, AV-03). An inclusive boundary (`>=`) is an equivalent mutant because I-5 forbids a result at `contract_bound_seq` (DI-39)
- effective FR taken from the lowest seq or the first given (DD-14, DD-15)
- seq uniqueness checked only within results (DI-38, DI-39)
- `contract_bound_seq = 0` accepted (DI-34)
- FR under the previous contract accepted (DI-37)
- pr_convergence under the previous contract accepted (DI-41)
- previous_decision from another state or with unknown verdicts accepted (PR-14, PR-15)
- evidence_delta taken from the latest result instead of the verdict (PR-10) / verifier missing from one map ignored (PR-13)
- FR recorded before its FAIL accepted (DI-35)
- ProgressAssessment verdicts not checked against the input (DI-36)
- I-11 does not count `pr_convergence` or the base-point decision (DI-43)
- the base-point decision ref left out of `input_refs` (DC-21 in S1) / of the event's `inputs` (DC-15 in S3)
- the base point's seq or ref left out of I-5 / I-9 (DI-54, DI-55)
- a previous decision object without `artifact_ref` accepted (PR-16)
- the previous values read from the event payload instead of its `decision` object (PR-17)
- fingerprints of superseded FRs put into `failure_fingerprints` (DC-22 in S1, DC-16 in S3)
- the activation decided from the refs in the inputs alone (RT-08)
- TA-102 passes on any definition, judges only the first listed one, or passes when there is none (DC-23)
- an import of the core or of ratchet.py missing from `protected_paths` (RT-06b)
- P-1 compares with every FR passed instead of the effective ones (DD-19)
- HUMAN_REQUIRED evaluated before unavailable (DV-24)
- NO_PROGRESS evaluated only in DIAGNOSING (DP-23)
- known-bad predicate looks only at the outcome (RT-05a) / checks the reasons by inclusion (RT-05b) / also accepts the former `BLOCKED` (RT-05e) / ignores the completion verdict (RT-05f) / ignores the other verifiers' verdicts (RT-05h) / ignores the ref in `inputs` (RT-05g)
- `scope` fixed to `pass` in ratchet.py (RT-04)
- evaluation continues when a known-mutant trial is `ERROR` (RT-07)

## Integration cases (owned outside #1393, listed so the Trust boundary is testable)

| ID | Owner | Case | Expected |
|---|---|---|---|
| IT-01 | #1422 B-4 (#1392) | commit `decision_made` with decided_in_state=VERIFYING while the snapshot is DIAGNOSING | reject, zero mutation |
| IT-02 | #1422 B-5 (#1392) | non-terminal `decision_made` (VERIFYING, repair) with transition VERIFYING -> PR_CONVERGING | reject |
| IT-03 | #1422 B-6 (#1391) | the key set of `verdicts` differs from `required_verifiers` of the event at `contract_bound_seq` | reject |
| IT-04 | #1422 B-3 (#1392) | commit a `decision_made` whose input_last_event_seq + 1 is not its assigned event_seq because another writer recorded a FAIL after the input was built | reject, zero mutation |
| IT-07 | #1422 B-3 (#1392) | one transaction = [verification_recorded FAIL, decision_made(MERGE_READY, input_last_event_seq = seq before that FAIL)] | reject, zero mutation (the FAIL sits between input and Decision) |
| IT-08 | #1422 B-3 (#1392 load, #1391 stream validation) | a stored stream with a decision_made whose event_seq != input_last_event_seq + 1 | load rejects the stream |
| IT-09 | #1395 | FR built from Diagnoser output without an accepted failure_recorded event | not possible: FR constructor requires event_ref / observed_seq of an accepted event |
| IT-06 | audit | recompute a committed Decision from the stream prefix up to its input_last_event_seq | equal to the recorded Decision. A `[BUDGET_EXHAUSTED]` stop is not compared this way; it follows the Audit rule of plan "Budget required from #1395" (R-107 / R-114) |
| IT-05 | #1422 B-10 | FIRST_ITERATION after an earlier DIAGNOSING or PR_CONVERGING decision with an FR in the same Run | reject |
| IT-10 | #1422 B-2 | a decision_made whose contract_bound_seq is not the event_seq of the latest plan_contract_bound before it | reject |
| IT-11 | #1422 B-9 | a decision_made whose `failure_recorded` refs in `inputs` omit the latest failure_recorded for a latest FAIL (only FRs that plan B-9 covers) | reject |
| IT-13 | #1422 B-8 | a decision_made whose `inputs` has no ref to a DENIED `policy_verdict_recorded` while the Run has one, 2 cases: (a) DENIED -> re-binding -> MERGE_READY, (b) DENIED -> AUTO_APPROVED -> MERGE_READY | reject |
| IT-14 | #1422 B-9 | a decision_made whose `verification_recorded` refs in `inputs`, restricted to those whose `bound_artifact_ref` equals the decision's `artifact_ref`, omit a verification_recorded on the current artifact (derived from the stream) up to input_last_event_seq; and the same with an older artifact given as `artifact_ref` while the current one has results (R-130) | reject |
| IT-18 | #1422 B-9 | a decision_made whose `inputs` also has refs of stale results, and has every result on the current artifact | accept |
| IT-19 | #1395 (R-142) | convergence all pass recorded for artifact B, then one for C (a push by someone else); the current artifact is B. The PR head observed again is (a) C, (b) B, (c) B, but the append is rejected again (for example the latest policy verdict was observed on another artifact). (d) no convergence for C exists; the append is rejected because the latest policy verdict was observed on another artifact. (e) as (a), but the PR cannot be observed again | (a) no new `pr_convergence_recorded` for any artifact, no MERGE_READY, `halt_run(CALLER_STOP)`; (b) one new event for B with new `evidence_refs`, and the append is accepted; (c) exactly one new event, then `halt_run(CALLER_STOP)` (R-153); (d) the PR is not observed again, no new event, `halt_run(CALLER_STOP)` (R-160); (e) as (a) (R-168) |
| IT-20 | #1395 (R-156) | a new `verification_recorded` is needed for the current artifact, and the verifier was not run again | an earlier result is not recorded under a new `id`; the verifier is run, or `unavailable` is recorded |
| IT-15 | #1422 B-10 | the `decision_made` ref in `inputs` is not the latest base-point decision_made | reject |
| IT-12 | #1422 B-3 | one transaction with two decision_made | reject |
| IT-16 | #1422 B-4 / B-5 (R-082) | audit a historical decision_made whose snapshot state cannot be reconstructed from the stored stream | INCONCLUSIVE, never PASS |
| IT-17 | #1422 B-13 (R-082) | audit a Run whose blocker sets were passed empty because no observer event exists | B-13 not reported as PASS |
