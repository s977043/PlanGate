# EXECUTION PLAN — TASK-1393 / #1393

> Revision 2 (2026-09-25). Rebuilt after adversarial review R3 did not converge. Human design decisions: validate a per-state DecisionInput in one place; accept only `VERIFYING` / `DIAGNOSING` / `PR_CONVERGING`; the Decision carries no `next_state` (#1392 derives the transition); `HUMAN_REQUIRED` is deferred to the waiting/resume slice; the iteration budget is a #1395 requirement. See `decision-log.jsonl` and `review-external.md`.
>
> Revision 2.1 (2026-09-25). Human decision after Rev2-R4: #1393 guarantees only that the Decision follows from the DecisionInput and that every rule checkable on the DecisionInput alone holds. Whether the DecisionInput faithfully reflects the stream (artifact identity, contract boundary, event order, FailureRecord selection) is the Decision Input Binding contract owned by #1422. R-042 / R-044 / R-045 are fixed here as pure rules; R-043 / R-046 move to #1422 (B-7 / B-3).
>
> Revision 2.2 (2026-09-25). Human ruling after Rev2-R5: R-047 is treated as the same class as R-037, so the round is converged with fix-omissions only; R-047〜R-054 are fixed here. A FAIL stays sticky across the contract boundary (R-047); policy verdicts and PR convergence are built from accepted events (R-048); the FailureRecord selection is a pure rule (R-054); every stream invariant this plan relies on is listed as a #1422 item (R-049).
>
> Revision 2.3 (2026-09-25). C-2 R1 (R-055〜R-069): convergence field types (R-056), exec preflight against the #1391 vocabulary as implemented in PR #1402 (R-058〜R-062), payload size bound (R-062), value-object mechanism (R-067). R-055 (DENIED + FAIL) and R-058 (relation to the #1402 `decision_core`) are open for Human decision.
>
> Revision 2.4 (2026-09-28). Human decisions on the C-2 R1 open items: R-055 — a `DENIED` verdict always stops the Run as BLOCKED, also when a required FAIL exists (the FAIL stays in the evidence); R-058 — #1393 is rebuilt from this plan and replaces the `decision_core` of PR #1402, which now refers to #1393 instead of closing it (PF-1 done).
>
> Revision 2.5 (2026-09-28). C-2 R2 (R-070〜R-080), all fix-omissions of R1 classes: stop-reason composition (R-070), byte bound of `decision_made` (R-072), convergence vocabulary unified with #1402 (R-074), artifact-ref encoding and `head_sha` (R-075), module import allowlist (R-076), blocker sets (R-077), migration targets in PF-1 (R-079). R-071 (pbi-input Required 3 wording) needs a Human y/n.
>
> Revision 2.6 (2026-10-21). Two Human decisions after C-3. R-081: PF-1 adds `scripts/ai-loop-v2/ratchet.py` and TA-92 (`scripts/ai-loop-v2/test_ratchet.py`, `tests/extras/ta-92-ai-loop-v2-ratchet.sh`) to the migration targets, including its keyword-argument call shape. R-082: the #1422 ruling of 2026-10-21 (issuecomment-6308427967) freezes B-1〜B-7 and B-9〜B-12 with owners, retires B-7 into B-9, makes #1393 the sole semantic owner of the B-11 audit, requires INCONCLUSIVE (never PASS) for B-4 / B-5 history that cannot be replayed, and leaves B-8 / B-13 as unfrozen gaps (the empty blocker set is not a B-13 PASS). Changed: this heading, PF-1, Trust boundary (Audit, B table), Known limitations. The decision rules (I-*, P-*, steps 1-8) are unchanged. The C-3 `plan_hash` of Revision 2.5 no longer matches; a Human re-issues c3.json.
>
> Revision 2.7 (2026-10-22). Human decision PF-5 (R-085〜R-088): `MAX_DECISION_EVENT_BYTES` bounds the whole `decision_made` event (envelope and binding keys included) and I-11 checks it on the safe side; the limits live in a new leaf module `scripts/ai-loop-v2/limits.py` owned by #1393; provisional values are fixed by fixture; `decision_made` key names follow #1391 (`artifact_ref` / `failure_fingerprints` / `verdicts`). Changed: this heading, I-11, Payload size, the `decision_made` key mapping, PF-5 (agreed). The decision rules other than I-11 are unchanged. The C-3 `plan_hash` of Revision 2.6 (`ec2a0db8…`) no longer matches; a Human re-issues c3.json.

> Revision 2.8 (2026-10-28). Human decision (R-089): every ref, identifier and fingerprint string is an ASCII string in sha256 form; the character set and exact form are owned by #1391 (TASK-1391). I-11 rejects a non-ASCII or out-of-form string with `DecisionInputError`, and `MAX_REF_CHARS` follows that form instead of a free character count. The form is fixed (Human decision 2026-10-28, #1391 R-064, R-090): `sha256:` + 64 lowercase hex (`^sha256:[0-9a-f]{64}$`), so `MAX_REF_CHARS = 71`. The Revision 2.7 example "64 KiB" is dropped, because it does not hold at the old limits (256 refs × 256 chars = 65536 B for one list alone); `MAX_DECISION_EVENT_BYTES` is computed from the worst-case event. Changed: this heading, I-11, Limits module. The decision rules other than I-11 are unchanged. The C-3 `plan_hash` of Revision 2.7 (`404c432a…`) no longer matches; a Human re-issues c3.json.

> Revision 2.9 (2026-10-29). Human decision (R-091): `limits.py` defines only the count and length constants `MAX_INPUT_REFS = 256`, `MAX_REQUIRED_VERIFIERS = 16` and `MAX_REF_CHARS = 71`. The three byte constants (`MAX_DECISION_EVENT_BYTES`, `DECISION_FIXED_OVERHEAD`, `ENVELOPE_OVERHEAD`) and the byte check of I-11 move to a follow-up task (Issue number not yet assigned) that fixes the V2 `decision_made` structure, because the worst-case event cannot be built before that structure exists. Changed: this heading, I-11 (byte part), Limits module, PF-5. The decision rules other than I-11 are unchanged. The C-3 `plan_hash` of Revision 2.8 no longer matches; a Human re-issues c3.json.

> Revision 2.10 (2026-10-29). Human decisions D1 / D2 (R-092): the sha256 form check (`^sha256:[0-9a-f]{64}$`) of I-11 applies only to ref and fingerprint strings; a `verifier_id` is an ASCII string of length `<= MAX_REF_CHARS` (71) and is not required to be in sha256 form (so a short id such as `D` is valid). The follow-up of R-091 is Issue #1623. Changed: this heading, I-11, Payload size and Limits module (byte parts marked as follow-up #1623). The decision rules other than I-11 are unchanged. The C-3 `plan_hash` of Revision 2.9 no longer matches; a Human re-issues c3.json.

> Revision 2.11 (2026-12-25; the Human selected the options, **C-3 not issued yet**; measured at origin/main `4dfecc67`, and `scripts/ai-loop-v2`, `tests` and `docs/ai` are unchanged at `ac8c32a2`). R-093: the `decision_made` record is expressed with the existing #1391 key set; values without a key are recorded as `event_ref` in `inputs` and recomputed from the stream. R-094: I-11 counts exactly what the event carries (`inputs` + `failure_fingerprints`). R-095: PF-1 / RT-01 no longer require unchanged TA-92 outcomes; one named expectation changes, the known-bad predicate becomes strict, and a known-mutant trial that ends in `ERROR` cannot support a PASS. R-096: the I-11 byte check (follow-up #1623-b) is in the scope of this revision. R-097: every recorded `policy_verdict_recorded` event is passed (B-8 stays not frozen). R-098: the Preflight conditions are met per exec slice S1〜S4. R-099: TA-102 is updated in the S1 PR. R-100: the #1422 items this plan relies on are reworded to the existing keys; owners and freeze status are unchanged, but the content of the B-6 and B-9 checks changes (choice 1393-7 below). R-101: decisions that cannot be recorded, or that the event cannot fully describe, are listed as limitations. R-102: the rules that keep a recorded `DENIED` / `HUMAN_REQUIRED` in force get their own S1 cases. R-103: the core module path is fixed and the new tests are wired into CI. R-104: the base-point decision is covered by I-5 / I-9, `failure_fingerprints` is defined as the effective FRs' fingerprints, and the place of the form checks is fixed. R-105: the delivery migration has one owner (`X-DELIVERY`), and the scope, budget and count wording matches the TASK-1395 plan. R-106 / R-107 / R-114 / R-117: how #1395 records or halts a budget stop (choice 1393-8). R-109: `make_previous_decision` takes the `decision` object, the new TA number is fixed, and every case is assigned to a slice. R-110: the ratchet activation `influenced_decision` changes meaning in S4. R-112: the description of TA-70 is corrected and the two new `.py` files of S1 carry its guard. R-116 / R-123: when `scope` is `fail`. R-118: S4 is reviewed at I4 with an independent Human confirmation. R-120: the relaxed TA-102 gets its own case (DC-23). R-122: `make_pr_convergence` is added to the APIs. R-124: delivery cases that become looser are listed as `LOOSE-n` and are **not selected yet**. The remaining items (R-108, R-111, R-113, R-115, R-119, R-121, R-125) concern the text about open choices, which the selection replaced; all are in `review-external.md`. R-126 onward come from C-2 of this revision and are listed there. Changed: this heading, "Work shared with TASK-1395", Value objects, PolicyVerdict, ProgressAssessment, `previous_decision`, Decision, I-5, I-9, I-11, the convergence vocabulary note, Trust boundary, Known limitations, Budget, APIs, Payload size, Limits module, key mapping, Transition ownership, Static boundaries, Preflight, Stop Condition and Replan Triggers (new), Mode判定. The decision steps 1-8 are unchanged. The C-3 `plan_hash` of Revision 2.10 (`ed637f48…`) does not match this text; a Human re-issues c3.json.
>
> **Selected options (Human, 2026-12-25).** The Human selected option A for all eleven choices below. The question, the options, the selected option and its cost are recorded one entry per choice in `decision-log.jsonl`. This is a selection of options, **not** a C-3 approval: nothing below takes effect until a Human issues c3.json for the final `plan_hash` of this revision. ★ marks a choice that changes an existing decision or check; the Human confirms these by name at that C-3. If a choice is withdrawn or not confirmed, this text is revised before C-3; a part of this text is never left out of an approval.
>
> **How the confirmation by name is recorded (R-127).** The Human's answer is recorded in `decision-log.jsonl`, one entry per ★ choice (eight) and one per item of "Readings to confirm at C-3" (six), with `phase` = `C-3`, `task` = the name of the choice or reading, `decision` = `confirmed` or `not confirmed`, `chosen_by` = `human` and the full `plan_hash` of the c3.json it belongs to. A c3.json alone is not a confirmation by name, and the entries of 2026-12-25 are selections only. **No slice starts until all fourteen entries say `confirmed`** (R-141): some of them, such as `X-DELIVERY`, are not used by any slice of #1393, so a condition per slice would let them take effect unconfirmed. If an entry is missing after c3.json was issued, the Human is asked again; if one says `not confirmed`, this text is revised and a Human re-issues c3.json.
>
> | Choice | Selected | Existing decision or check it changes | Accepted cost |
> |---|---|---|---|
> | 1393-1 (R-093) | A: no new `decision_made` key; `inputs` refs and recomputation from the stream | none | the verifier kind, the blocker differences and a wrong copy by the caller cannot be seen from the event alone |
> | 1393-2 ★ (R-095) | A: keep decision step 4 and change the expected value | the known-bad outcome in TA-92 changes from `BLOCKED` to `HUMAN_ESCALATED`, and the predicate that decides "known-bad stopped" is replaced (PF-1, RT-01, RT-03〜RT-08) | one expected value of a safety check changes; the required activation `influenced_decision` becomes weaker (R-110); S4 needs I4 and an independent Human confirmation (R-118) |
> | 1393-3 (R-094) | A: count everything the event carries (`inputs` + `failure_fingerprints`) | none | the limit of 256 is reached earlier |
> | 1393-4 ★ (R-096) | A: #1623-b is covered by this C-3 | Human decision D-1 of #1623 (a separate C-3 for the second half). Its C-3 condition H-05 (D-4) is **not** changed; see "#1623-b material" | this C-3 has more material to check |
> | 1393-5 ★ (R-098) | A: the recorded stop conditions become per-slice conditions | the BLOCKED condition in `status.md`, the blocker table in `current-state.md`, and the execution order and the stop rule on an "unowned B-1–B-13 invariant" in `dependency-reconciliation.md` | S1 is reworked if the #1392 contract changes |
> | 1393-6 ★ (R-099) | A: the S1 PR re-runs the #1460 preflight and updates TA-102 | TA-102 fails today on any `artifact_verdicts` definition; it will allow the one in `decision_engine.py`. Mode B stays with #1467 | one existing check is relaxed to one allowed place |
> | 1393-7 ★ (R-100) | A: B-6 and B-9 are reworded to the keys on main | the content of two #1422 checks partially frozen by the Human ruling of 2026-10-21 (before / after in the table below) | the frozen checks cover less (refs of stale results are not compared) |
> | 1393-8 ★ (R-106) | A: three cases are stopped with `halt_run` | the release condition "Exceeding one stops the Run as HUMAN_ESCALATED / [BUDGET_EXHAUSTED]" (exceptions (a)〜(c) of "Budget required from #1395") | such a Run has no Outcome, its evidence stays `partial`, and only a Human resolves it |
> | `X-DELIVERY` ★ | A: #1395 S4 migrates the delivery side in one switch | the approved PF-1, which gave the delivery side to #1393 | one large PR in #1395 S4 |
> | `X-SPECPLAN` ★ | A: `specification.plan` is checked at the Plan Gate and is not in `required_verifiers`; I-3 is unchanged | the #1391 MERGE_READY check no longer notices a missing plan verification | only the #1395 audit guards it |
> | `X-FIXTURE-ID` | A: paths, commits, ids and fingerprints of the delivery fixtures are converted on input; the fixtures and TA-87 do not change | none | #1395 has to maintain the conversion |
>
> | #1422 item | Before (issue body / plan Revision 2.10) | After (this revision) |
> |---|---|---|
> | B-6 | the `required_verifiers` of the `decision_made` can be compared with the set carried by `plan_contract_bound` | the key set of `verdicts` is compared with it, because `decision_made` has no `required_verifiers` key |
> | B-9, results | the result `event_ref` set in the payload **equals** the stream's `verification_recorded` on the current artifact up to `input_last_event_seq` | only the refs bound to the current artifact must equal that set; refs of stale results may also be in `inputs` |
> | B-9, FailureRecords | likewise **every** `failure_recorded` for each latest FAIL | only the FRs that I-7 and the state table accept (`DIAGNOSING` / `PR_CONVERGING`, `observed_seq > contract_bound_seq`). Without this, B-9 would require FRs that `VERIFYING` and I-7 reject |
>
> **#1623-b material (H-05), attached to this C-3 before it is issued.** (1) MC-4 URL: <https://github.com/s977043/PlanGate/issues/1391#issuecomment-7304523649>. (2) Evidence of H-1391-1〜6: the table "H-1391-1〜6 の証跡" in the body of #1667 (merged as `2ac20bc5`). On 2026-12-25 the URL, the table and the hash of the canonical text (`ba4a1f16…`, `c4-preconditions.md` at `3a7373f0`) were checked; whether each item is sufficient is the Human's judgement at C-3. If it is not accepted, this text is revised to take S2 out before C-3 (R-127).
>
> **Readings to confirm at C-3.** `READ-1`: `evidence_refs` are outside the sha256 form check (I-11). `READ-2`: the #1422 B-10 row is expressed with an existing key (the base point is the `decision_made` ref in `inputs`); the B-8 and B-13 rows only gain a note that an event name is in the vocabulary on main, and both stay not frozen (R-100 / R-162). `READ-3`: the core module path is `scripts/ai-loop-v2/decision_engine.py` (R-103). `READ-4`: S4 also changes the evidence column of `influenced_decision` in the canon `docs/ai/ai-loop-v2/harness-manifest.md` §4, to the table "When evidence counts as `influenced_decision`" (R-158 / R-159, a consequence of 1393-2). A Gate whose verdict is `HUMAN_REQUIRED` cannot reach `influenced_decision` in the first slice, because step 5 makes no Decision; a Candidate that improves only such a Gate ends INCONCLUSIVE (R-170). Also a cost of 1393-2 that its recorded cost does not name: after S4 every PR that changes `run_event.py`, `limits.py` or `decision_engine.py` is reviewed at I4 as a whole, including later #1391 work (R-155), and so is the PR of #1395 S4, which deletes `decision_core.py` and changes the list and the digest (R-144 / R-164). `READ-5`: a Candidate can still change the evaluator without touching `protected_paths` and end in PASS, as on main today, so the invariant "Candidate cannot modify the authority that judges the candidate" (`evaluation-trust-boundary.md` §1) is not enforced for the known ways listed in Known limitations; that there are no others was not shown, and only the Human C-4 stands against them (R-145 / R-154). `READ-6`: when #1391 rejects the append of a MERGE_READY, #1395 stops the Run with `halt_run(CALLER_STOP)`, and the Run has no Outcome, in four cases: the head observed again is another artifact (that observation is not recorded); the PR cannot be observed again (nothing is recorded); the append is rejected again after the one new observation; or no newer `pr_convergence_recorded` of another artifact exists, so the cause is something else and the PR is not observed again. This is not one of the three exceptions of 1393-8 (R-153 / R-160 / R-168).

## Architecture

```text
observed verifier facts
 -> VerificationResult / FailureRecord            (validated values)
 -> assess_progress(...)                          (derived value)
 -> make_decision_input(...)                      (all input rules, one place)
 -> decide(decision_input)                        (pure, no validation left)
 -> Decision value
 -> #1391 decision_made EventDraft
 -> #1392 durable commit (derives and checks the transition from the Decision)
```

No I/O in #1393. `decide()` accepts only a `DecisionInput`; it has no other parameters, so no input can bypass validation.

## Data types

### VerificationResult

Required:
- verification_ref
- verifier_id
- kind: deterministic | specification | independent_model | policy
- status: pass | fail | unavailable | inconclusive
- bound_artifact_ref
- event_ref and observed_seq: the #1391 canonical hash and `event_seq` of the accepted `verification_recorded` event this result was built from. A VerificationResult is built only from an accepted event (its `event_seq` is assigned by #1392 under the lock), never from a Worker report
- evidence_refs

No commit SHA field: the #1391 `verification` payload has a fixed key set, and the artifact identity is the tree (R-075).

Immutable value after construction. A verifier is identified by the pair `(verifier_id, kind)` everywhere in this plan.

**Value objects (all types in this plan).** Frozen dataclasses whose collection fields are `tuple` / `frozenset` (mappings as `frozenset` of pairs), so no field can be mutated after construction. Types that must only come from a factory (`ProgressAssessment`, `DecisionInput`, `Decision`) take a module-private sentinel token as a required constructor argument; any other caller gets `TypeError` (DC-07). Every validation error is `DecisionInputError(ValueError)`, matching the existing `EventContractError` / `DecisionError` convention. Where a value is checked (R-104): `make_verification_result`, `make_failure_record` and `make_policy_verdict` check only required fields and the closed vocabularies `kind`, `status`, `repairability` and `result`, and `make_pr_convergence` checks only required fields (R-122); the policy vocabulary (I-6), the value domains of `pr_convergence` (DP-16), emptiness, form and length of refs and fingerprints, and every rule across values, are checked in `make_decision_input` (I-*).

**Identifier mapping.** The #1391 events carry an `id`; this plan names it by role: `verification_ref` = the `id` of the verification in a `verification_recorded` event, `failure_ref` = the `id` of the failure in a `failure_recorded` event. `event_ref` is always the canonical hash of the whole event.

### FailureRecord

Required:
- failure_ref
- verification_ref (the deterministic FAIL this record normalizes)
- observation
- fingerprint
- evidence_refs
- cause_hypothesis
- repairability = `repairable | replan_required`
- result = `open | repeated | resolved`
- event_ref and observed_seq: the #1391 canonical hash and `event_seq` of the accepted `failure_recorded` event this record was built from. Like a VerificationResult, a FailureRecord is built only from an accepted event, never from Diagnoser output that has not been recorded

Several FailureRecords may exist for one FAIL (re-diagnosis). The **effective** FR of a FAIL is the one with the highest `observed_seq`; only it decides (I-7). The caller passes every accepted `failure_recorded` event for that FAIL; completeness is #1422 B-9.

Observation and cause hypothesis remain separate.
Unknown repairability/result values are rejected; free-form strings are not decision inputs.

### PolicyVerdict

`make_policy_verdict(*, verdict, event_ref, observed_seq)`: `verdict` is `AUTO_APPROVED | HUMAN_REQUIRED | DENIED` (taxonomy §5); `event_ref` / `observed_seq` identify the accepted event that recorded it. A verdict is built only from an accepted event. [Dependency] #1391 has `policy_verdict_recorded` in its vocabulary on main (since `2ac20bc5`), but no producer writes it yet. The caller passes **every** accepted `policy_verdict_recorded` of the Run; it passes the empty tuple only when the stream has none (R-097). Building an input that leaves out a recorded `DENIED` is a caller defect. With no producer the first slice normally passes none (taxonomy: MERGE_READY does not require one); this is not a B-8 PASS. Because all of them are passed, a recorded `HUMAN_REQUIRED` still raises `DecisionInputError` at step 5 after a later `AUTO_APPROVED` (fail-closed). A `DENIED` anywhere in the Run must be passed (taxonomy §3: a denied Run restarts only as a new Run), so policy verdicts are **not** cut by the contract boundary; completeness is #1422 B-8.

### ProgressAssessment

`assess_progress(*, previous_decision, current_records, current_artifact_ref, current_verdicts, resolved_blockers, introduced_blockers)` returns an immutable value carrying:

- `current_artifact_ref`
- `current_failure_refs` (the set of `failure_ref` in `current_records`)
- `current_verdicts`
- `previous_decision_ref` and `previous_decision_seq` (the `event_ref` and `observed_seq` of the base point; I-5 / I-9 check them, R-104)
- `no_progress`

`previous_decision` is a `PreviousDecision` value built by `make_previous_decision(*, decision, event_ref, observed_seq)` from the **latest** accepted `decision_made` of the Run whose `decided_in_state` is `DIAGNOSING` or `PR_CONVERGING` and whose effective FR set is non-empty (the base point, R-052). `decision` is the decision object, that is `event["payload"]["decision"]`, not the event payload that wraps it; `event_ref` and `observed_seq` come from the same event (R-109). All previous values come from that one object: `previous_artifact_ref`, the previous fingerprint set, and `previous_verdicts`. `make_previous_decision` rejects a decision object whose `decided_in_state` is another state, whose fingerprint set or verdict map is empty, or whose verdict values are outside `pass | fail | unavailable`. Whether it is really the latest such decision is #1422 B-10. The event keys are read back as (R-093): `artifact_ref` -> `previous_artifact_ref`, `failure_fingerprints` -> the previous fingerprint set, `verdicts` -> `previous_verdicts`. `verdicts` is keyed by `verifier_id` only; the kind is restored as `deterministic`, which is exact because I-3 allows no other required kind and I-4 allows one kind per id. A decision object without `artifact_ref` is rejected; so is the wrapping event payload, which has none of these keys.

`previous_verdicts` / `current_verdicts` map each required verifier `(verifier_id, kind)` to its artifact verdict (`pass | fail | unavailable`, as returned by `artifact_verdicts`, see DecisionInput); values outside that domain are rejected. `current_verdicts` must equal the verdicts of the DecisionInput it is passed to (P-3).

`artifact_changed` and `evidence_delta` are derived, not supplied:
- `artifact_changed = previous_artifact_ref != current_artifact_ref`
- `evidence_delta` = the required verifiers whose verdict differs between `previous_verdicts` and `current_verdicts` (a verifier present in only one map counts as differing)

`current_records` and `current_verdicts` must be non-empty; otherwise `assess_progress` raises. A diagnosis with no earlier base point uses `FIRST_ITERATION`; whether no base point exists is #1422 B-10.

`no_progress=true` only when all hold:
- the previous fingerprint set equals the set of normalized fingerprints in `current_records` (both non-empty)
- `artifact_changed` is false
- `evidence_delta`, `resolved_blockers`, `introduced_blockers` are all empty

Because the verdict is sticky, a result on the same artifact that leaves every verdict unchanged (a PASS after a FAIL, a repeated unavailable) produces no evidence delta, so it cannot turn a no-progress loop into an unbounded repair loop. A new failure fingerprint is already covered by the fingerprint-set comparison. `resolved_blockers` / `introduced_blockers` come only from a deterministic observer event (#1422 B-13). Values carried by the #1391 `repair_attempted` / `progress_assessed` events are never used (R-077); until B-13 exists #1395 passes empty sets, which can only make NO_PROGRESS fire earlier (fail-closed).

No retry-count shortcut.

The first diagnosis of a Run has no base point. The caller passes the explicit value `FIRST_ITERATION` instead of a ProgressAssessment. "Absent" and "first iteration" are different values, so omitting progress is never read as "progress was made".

### Decision

- decided_in_state: the `lifecycle_state` of the DecisionInput
- action: continue | repair | replan | stop (canon: `artifact-responsibilities.md`)
- outcome: null | MERGE_READY | HUMAN_ESCALATED | BLOCKED
- stop_reasons
- policy_verdicts
- loop_contract_ref and required_verifiers (copied from the DecisionInput)
- input_last_event_seq, contract_bound_seq, current_artifact_ref, verdicts and failure_fingerprints (copied from the DecisionInput; the event needs them, R-093). `failure_fingerprints` is the set, without duplicates, of the fingerprints of the **effective** FRs only (empty when there is no FR); superseded FRs appear only in `input_refs` (R-104)
- input_refs: the `event_ref` of every result, FailureRecord and policy verdict passed in, of `pr_convergence` when present, and of the base-point `decision_made` when progress is a ProgressAssessment

`policy_verdicts`, `loop_contract_ref` and `required_verifiers` are kept on the value but are not event keys (see APIs). The Decision has no `decision_ref`: the reference of a committed Decision is the `event_ref` of its `decision_made` event, which does not exist before the commit.

Constructor rules (a violating Decision cannot be constructed):
- outcome != null <=> action=stop
- MERGE_READY => stop_reasons=[]
- HUMAN_ESCALATED / BLOCKED => >=1 Stop Reason
- outcome=HUMAN_REJECTED is rejected (it is a Stop Reason, not an Outcome)
- `(decided_in_state, action)` for a non-stop action must be a cell of the Transition table below

## Transition ownership

The Decision does not name a target state. #1392 derives the transition from `(snapshot lifecycle_state, action)` and rejects a transaction whose `decision_made` disagrees with the requested transition (request posted on PR #1406, 2026-09-25). For #1393 this means:

| decided_in_state | continue | repair | replan |
|---|---|---|---|
| `VERIFYING` | -> `PR_CONVERGING` | -> `DIAGNOSING` | not produced |
| `DIAGNOSING` | not produced | -> `REPAIRING` | -> `REPLANNING` |
| `PR_CONVERGING` | no transition | -> `REPAIRING` | not produced |

- Every cell is an edge of the #1392 first-slice allowlist (checked against #1406 head `e4aaeb91`, 2026-09-28; the table and allowlist did not change between `d01fcbeb` and `e4aaeb91`).
- #1392 must reject a `decision_made` whose `decided_in_state` differs from the snapshot `lifecycle_state` at commit (otherwise a caller could decide as VERIFYING while the Run is in DIAGNOSING and skip the FailureRecord / NO_PROGRESS rules). Added to the #1406 request.
- `repair` from `VERIFYING` means "enter the repair path via DIAGNOSING"; it is not a repair round. Repair-round counts (#1395 budget, RunEvidence) count only `repair` decided in `DIAGNOSING` / `PR_CONVERGING`.
- #1392 derives the transition from `(state, action)` and reads `decided_in_state` / `action` / `outcome` / `input_last_event_seq` from `decision_made` (#1406 `e4aaeb91`). [Dependency] If #1392 changes its allowlist, this section is revisited before #1395 S4, and S1 is reworked when needed.

## DecisionInput

`make_decision_input(*, lifecycle_state, current_artifact_ref, input_last_event_seq, loop_contract_ref, contract_bound_seq, required_verifiers, verification_results, failure_records=(), progress=None, pr_convergence=None, policy_verdicts=())` validates everything below and raises `DecisionInputError` on the first violation. It returns an immutable `DecisionInput`.

`contract_bound_seq` is the `event_seq` of the `plan_contract_bound` event that bound `loop_contract_ref` to the Run (the latest one, so after a Replan it is the re-binding). Its truth is #1422 B-2 / B-6; #1393 only applies it.

Definitions:
- A result is **bound** when `bound_artifact_ref == current_artifact_ref` and either
  - `observed_seq > contract_bound_seq`, or
  - its status is `fail` (a FAIL crosses the contract boundary).
  Unbound (stale) results decide nothing.
- The contract boundary is **asymmetric**. After a Replan, a PASS / unavailable / inconclusive recorded under the previous contract never counts again, even when a revert brings the tree back to the artifact it was recorded on (R-042). A FAIL recorded on the same content stays sticky across the boundary, so a Replan that leaves the tree unchanged cannot release it by a flaky re-run (R-047); only a content change releases it. A verifier whose definition changes in the new contract must get a new `verifier_id` (#1422 B-6); a FAIL of a verifier that is no longer required decides nothing.
- The **artifact verdict** of a required verifier is computed from **all** its bound results, independent of their order:
  - any bound result is `fail` -> `fail` (a FAIL on an artifact stays a FAIL until the artifact changes; a later PASS on the same artifact does not erase it, so "re-run until green" is not a path to success)
  - otherwise any bound result is `pass` -> `pass`
  - otherwise (only `unavailable` / `inconclusive`, or no bound result) -> `unavailable`
- A **required FAIL** is a required verifier whose artifact verdict is `fail`. Its FailureRecord attaches to its bound FAIL result with the highest `observed_seq` (the **latest FAIL**).
- Because the verdict does not depend on order, a later PASS / unavailable inside a state cannot invalidate that state's precondition (a DIAGNOSING entered on a FAIL still has that FAIL). A later **FAIL** moves the latest FAIL, so the existing FR no longer satisfies I-7: the FAIL must be diagnosed again. #1395 owns this: it re-runs diagnosis for the new latest FAIL (a new `failure_recorded` event) before building the next DecisionInput. Re-diagnosis loops count toward the #1395 budget.

Common rules (all states):

| # | Rule |
|---|---|
| I-1 | `lifecycle_state` is `VERIFYING`, `DIAGNOSING`, or `PR_CONVERGING`. Everything else is rejected: `PLAN_VERIFYING` (deferred to a later slice), `PLANNING` / `EXECUTING` / `REPAIRING` / `REPLANNING` (mechanical exits owned by #1392 / #1395), `WAITING_*` (not supported by #1392 in the first slice), Outcome names and unknown values |
| I-2 | `current_artifact_ref` is non-empty |
| I-3 | `required_verifiers` is a non-empty set of `(verifier_id, kind)` pairs, every `kind` is `deterministic`, and no `verifier_id` appears twice. In the first slice only deterministic verifiers can be required; specification / independent_model / policy results are recorded in `input_refs` but decide nothing |
| I-4 | a `verifier_id` has one kind across `required_verifiers` and `verification_results` together (a result `(D, independent_model)` when `(D, deterministic)` is required is rejected) |
| I-5 | `verification_ref` is unique across all results, and every `observed_seq` in the input (results, FailureRecords, policy verdicts, `pr_convergence`, and the base-point decision of a ProgressAssessment) and `contract_bound_seq` are pairwise distinct (each is a distinct event; the latest FAIL is then unique) |
| I-8 | `loop_contract_ref` is non-empty (the LoopContract that `required_verifiers` was resolved from; see Trust boundary) |
| I-6 | every policy verdict is `AUTO_APPROVED`, `HUMAN_REQUIRED`, or `DENIED` (taxonomy §5; `ALLOW` and unknown values are rejected) |
| I-7 | every FailureRecord's `verification_ref` points to the latest FAIL of a required FAIL verifier (no orphan FR, and no FR for a stale, older, or non-required FAIL); its `observed_seq` is greater than that FAIL's `observed_seq` and than `contract_bound_seq` (a diagnosis is recorded after the failure, under the current contract). Several FRs for one FAIL are accepted; the effective FR is the one with the highest `observed_seq` |
| I-9 | `input_last_event_seq` is at least every `observed_seq` in the input (results, FailureRecords, policy verdicts, `pr_convergence`, and the base-point decision of a ProgressAssessment), and every `event_ref`, the base point's included, is unique (see Trust boundary) |
| I-10 | `contract_bound_seq` is an integer `>= 1` (#1391 assigns `event_seq` from 1 and the #1392 create envelope binds the contract before any verification, so 0 would mean "no boundary") and less than `input_last_event_seq`. Results with `observed_seq < contract_bound_seq` are accepted; only their FAILs can be bound |
| I-11 | size bounds (R-062 / R-072 / R-094): `len(input_refs) + len(failure_fingerprints) <= MAX_INPUT_REFS`, where `input_refs` counts every result, FailureRecord and policy verdict, `pr_convergence`, and the base-point `decision_made`, and `failure_fingerprints` holds only the effective FRs' distinct fingerprints (see Decision); `required_verifiers` `<= MAX_REQUIRED_VERIFIERS`; every fingerprint and ref string is ASCII in the sha256 form defined by #1391 (the character set is owned by #1391) and its length is `<= MAX_REF_CHARS = 71`, the length of that form (`^sha256:[0-9a-f]{64}$`, #1391 R-064 / R-090); every `verifier_id` is ASCII and its length is `<= MAX_REF_CHARS`, with no sha256 form required (R-092); a non-ASCII, too long or (for fingerprint / ref) out-of-form string is a `DecisionInputError` (R-089 / R-092); "ref" here means `event_ref`, `verification_ref`, `failure_ref`, artifact refs and `loop_contract_ref`, while `evidence_refs` are not decision inputs, are not copied into the event, and are not checked for the sha256 form; and the canonical encoded size of the input-derived part of the `decision_made` payload plus `DECISION_FIXED_OVERHEAD` (the largest action / outcome / stop_reasons part) plus `ENVELOPE_OVERHEAD` (the largest envelope and binding keys of the event) `<= MAX_DECISION_EVENT_BYTES`, where `MAX_DECISION_EVENT_BYTES` bounds the whole event (R-085) — the byte constants are defined in `limits.py` by #1623-a (merged as #1669); this byte check is #1623-b and is implemented in this plan's slice S2 (R-096). The count and length constants come from `limits.py` (R-086). Free-text fields (`observation`, `cause_hypothesis`) are not copied into the payload; only refs are |

Per-state rules:

| State | FailureRecords | progress | pr_convergence |
|---|---|---|---|
| `VERIFYING` | must be empty (DIAGNOSING has not run) | must be `None` | must be `None` |
| `DIAGNOSING` | at least one required FAIL exists, and every required FAIL has at least one FR | `FIRST_ITERATION` or a ProgressAssessment | must be `None` |
| `PR_CONVERGING` | if a required FAIL exists, every required FAIL has at least one FR; otherwise empty | if a required FAIL exists: `FIRST_ITERATION` or a ProgressAssessment; otherwise `None` | required |

When progress is a ProgressAssessment, its `current_artifact_ref` must equal the input's, and its `current_failure_refs` must equal the set of `failure_ref` of the effective FRs (P-1). Its `current_verdicts` must equal `artifact_verdicts(...)` computed from this input (P-3). A stale assessment cannot be reused.

`artifact_verdicts(*, required_verifiers, verification_results, current_artifact_ref, contract_bound_seq)` is the pure function behind the verdict definition above. `make_decision_input` and `decide` use it; #1395 calls it to obtain `current_verdicts` before `assess_progress`, and the verdicts are recorded in the `decision_made` payload so the next iteration can use them as `previous_verdicts`.

`pr_convergence` is built from an accepted `pr_convergence_recorded` event (#1391 vocabulary): `event_ref`, `observed_seq`, `observed_artifact_ref`, and five observed fields. It is made with `make_pr_convergence(*, ci, required_reviews, blocking_threads, conflict, scope, observed_artifact_ref, event_ref, observed_seq)`; the fields are flat on the value, while the event nests the five observed fields under `convergence` (R-122). Each field has a closed domain and a single passing value (R-056):

| Field | Domain | Passes when |
|---|---|---|
| `ci` | `pass \| fail \| pending` | `pass` (all required checks of the head succeeded) |
| `required_reviews` | `pass \| fail` | `pass` (the branch protection's required review count is met) |
| `blocking_threads` | integer `>= 0`, not a boolean | `0` |
| `conflict` | strictly boolean (`true` / `false`, not 0 / 1) | `false` |
| `scope` | `pass \| fail` | `pass` |

A value outside its domain is `DecisionInputError`. The vocabulary is the one already used by PR #1402 (`ci` / `required_reviews` / `scope` pass with `"pass"`, R-074); its owner is #1391 (#1422 B-8), which checks these value domains on main (since `2ac20bc5`; re-checked at the exec base SHA, PF-7). `scope` is the verdict of the #1395 deterministic observer that compares the changed paths it observed in git with the LoopContract's allowed paths. Which diff it judges is decided in #1395 (choice 1395-D-6, option B selected by the Human on 2026-12-25; it is a choice of TASK-1395, whose decision log is not in this repository yet, R-131): the union of the diffs between the observed commits, so a path that was changed and reverted still gives `fail`. A path that the Worker declared outside the allowed scope also gives `fail`, and so does a reported convergence `scope` other than `pass`; neither a declaration nor a reported `pass` is ever a reason for `pass` (R-116 / R-123). When it cannot observe, #1395 records no `pr_convergence` and stops the Run; it never reports `pass`. #1393 does not compute changed paths and never trusts a Worker's `scope_ok`. #1393 validates `pr_convergence` but does not query GitHub. P-2: `observed_artifact_ref` must equal `current_artifact_ref` and `observed_seq > contract_bound_seq`; convergence observed on another head (an older push, or a push by someone else) or under the previous contract is rejected. That it is the latest `pr_convergence_recorded` for that head is #1422 B-8.

`ProgressAssessment` can be obtained only from `assess_progress` (no public constructor), so its `no_progress` is always derived.

## Decision order

`decide(decision_input)` evaluates in order and returns the first match. It never raises for a validated input except at step 5 and at the `PR_CONVERGING` + `replan_required` limitation of step 3.

1. progress is a ProgressAssessment with `no_progress=true` -> stop / HUMAN_ESCALATED (BLOCKED if a `DENIED` verdict is present) with the composed stop reasons
2. a `DENIED` verdict -> stop / BLOCKED / [POLICY_DENIED], preceded by VERIFIER_UNAVAILABLE when any required verifier has artifact verdict `unavailable` (R-055)
3. at least one required FAIL:
   - `VERIFYING` -> repair (-> DIAGNOSING)
   - `DIAGNOSING` -> replan if **any** effective FR is `replan_required`, otherwise repair
   - `PR_CONVERGING` -> repair if every effective FR is `repairable`; if any is `replan_required`, raise `DecisionInputError` (the allowlist has no `PR_CONVERGING -> REPLANNING` edge; see Known limitations)
4. any required verifier has artifact verdict `unavailable` -> stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE]
5. a `HUMAN_REQUIRED` verdict -> raise `DecisionInputError` (the first slice cannot enter `WAITING_HUMAN`)
6. `PR_CONVERGING`, every required verifier has artifact verdict `pass`, and every pr_convergence field passes -> stop / MERGE_READY
7. every required verifier has artifact verdict `pass`:
   - `VERIFYING` -> continue (-> PR_CONVERGING)
   - `PR_CONVERGING` -> continue (no transition; convergence not yet complete)
8. otherwise -> stop / HUMAN_ESCALATED / [VERIFIER_UNAVAILABLE]. The DecisionInput rules make this unreachable (DIAGNOSING always hits step 1, 2 or 3; in the other states, after steps 3-4 every required verifier has verdict `pass`); it exists so that no path ends in continue or MERGE_READY by default

**Stop-reason composition (R-070).** Whenever step 1, 2 or 4 stops, stop_reasons contains every applicable reason, in this fixed order: `NO_PROGRESS` (progress is an assessment with `no_progress=true`), `VERIFIER_UNAVAILABLE` (any required verifier has verdict `unavailable`), `POLICY_DENIED` (a `DENIED` verdict). The outcome is BLOCKED if `POLICY_DENIED` is among them, otherwise HUMAN_ESCALATED. Step 8 uses the same rule.

**Stop paths with DENIED.** A `DENIED` verdict always ends the Run as BLOCKED (taxonomy §3: a denied Run restarts only as a new Run). A Run is never repaired or replanned while a `DENIED` verdict is present: repairing cannot reach MERGE_READY and would only spend budget.

**Verifier before Verdict.** The verifier evidence (artifact verdicts, FailureRecords, progress) is fully computed and validated before any verdict is looked at, and it is recorded in the payload in every case (taxonomy §5). A verdict never turns a FAIL or an unavailable verifier into success: `DENIED` can only stop (step 2), and `HUMAN_REQUIRED` + a required FAIL gives the step 3 result. "Cannot override a deterministic FAIL" (§5) means the FAIL is never treated as passing; stopping a denied Run does not contradict it (R-055, Human decision 2026-09-28). `DENIED` is checked before `HUMAN_REQUIRED`, so a denied Run is always recorded as BLOCKED. `HUMAN_REQUIRED` + no-progress gives HUMAN_ESCALATED / [NO_PROGRESS] (taxonomy §6 allowed example).

An independent-model PASS never removes a deterministic FAIL: non-required results decide nothing.

### Errors vs outcomes

- A Decision (steps 1-4, 6-8) is a state of the Run and is committed as `decision_made`.
- `DecisionInputError` means the caller passed an input the first slice does not support, or skipped a precondition. No Decision is fabricated. #1395 must treat it as fail-closed (no transition, no success) and own recording it as evidence.

## Freshness

On the same artifact, a FAIL is sticky: PASS -> FAIL and FAIL -> PASS both give verdict `fail`. A flaky verifier therefore cannot turn an artifact green by re-running; the artifact has to change (repair). An `unavailable` / `inconclusive` result does not erase a PASS or a FAIL.

A Replan does not change the artifact, so a FAIL on it survives the new contract (R-047); only PASS / unavailable / inconclusive from before the boundary are dropped.

After repair changes artifact A -> B, only results bound to B count:
- a PASS bound to A cannot support continue or MERGE_READY
- a FAIL bound to A cannot trigger repair / replan, and an FR for it is rejected (I-7)
- a required verifier whose only result is bound to A has verdict `unavailable` -> step 4, even when another required verifier has verdict `pass` on B

## Trust boundary

`decide()` is pure: it cannot read the RunState, the LoopContract, or the event stream. #1393 guarantees only two things: the Decision follows from the DecisionInput, and every rule checkable on the DecisionInput alone (I-1〜I-11, P-1〜P-3, the state table) holds. Whether the DecisionInput reflects the stream is covered only as far as the #1422 items listed below (B-1〜B-13); #1393 defines no stream invariant of its own, and a stream property not in that list is not guaranteed by anyone in the first release.

**Threat model.** The DecisionInput is built by #1395, which is deterministic orchestration code reading the #1391 stream. It is not a Worker. The threats this slice defends against are (1) Worker / fixture self-report entering the decision, and (2) the stream changing between building the input and committing the Decision. A defect in #1395 itself is caught only by audit (below), not prevented.

**Artifact identity.** In the first slice an artifact ref is the git **tree hash** of the candidate (its content), encoded as in #1422 B-1 below, not the commit SHA. `bound_artifact_ref`, `current_artifact_ref`, `previous_artifact_ref` and `pr_convergence.observed_artifact_ref` all use it. The commit SHA is not part of any #1393 value. #1395 resolves the tree hash from a commit (`<sha>^{tree}`); GitHub reports a head SHA, which #1395 resolves the same way before building `pr_convergence`.

Consequence: an empty commit, an amend with the same content, or a rebase that yields the same tree is the **same artifact**. It neither releases a sticky FAIL nor counts as `artifact_changed` for NO_PROGRESS. A rebase onto a moved base changes the tree and legitimately requires re-verification (bounded by the #1395 budget).

| Value | Threat | Owner | Control |
|---|---|---|---|
| `lifecycle_state` | decide as another state and skip its rules | #1422 B-4 (#1392 at commit) | reject when `decided_in_state != snapshot lifecycle_state` |
| stream between build and commit | a FAIL recorded after the input was built (a `verification_recorded` event does not change the revision, so the revision CAS does not cover it), including a FAIL placed **earlier in the same transaction** as the `decision_made` | #1422 B-3 (#1392 at commit and load, #1391 stream validation for audit) | `decision_made.event_seq == input_last_event_seq + 1`, at most one `decision_made` per transaction |
| `failure_records` (set and content, including `repairability`) | a Diagnoser result that was not recorded, a repairability flipped from `replan_required` to `repairable`, or omitting the latest `failure_recorded` for one FAIL | #1393 selects (I-7 effective FR); #1422 B-9 checks completeness | build every FR from an accepted `failure_recorded` event (`event_ref`, `observed_seq`); pass **all** of them for each latest FAIL; `inputs` records each FR's `event_ref`; `observed_seq`, `repairability` and the effective FR are recomputed from those events (highest `event_seq` per `verification_ref`) |
| `verification_results` (set and content) | a Worker-reported result, or an omitted FAIL | #1395 | build every result from an accepted `verification_recorded` event (`event_ref`, `observed_seq` from the event); pass **all** results on the current artifact up to `input_last_event_seq` (FAILs from before the boundary included). `inputs` records every `event_ref`; #1422 B-9 checks at load that the `verification_recorded` refs in `inputs` whose `bound_artifact_ref` equals the decision's `artifact_ref` are the same set as the stream's `verification_recorded` on the current artifact (derived from the stream as in the `current_artifact_ref` row, not taken from the decision), up to `input_last_event_seq`. Stale refs may be in `inputs` and are not compared |
| `required_verifiers` / `loop_contract_ref` / `contract_bound_seq` | drop a failing required verifier, or move the contract boundary to revive or hide results | #1422 B-2 / B-6 (#1391 `plan_contract_bound`) | the set, the ref and the boundary are read from the latest `plan_contract_bound`. [Release condition] |
| `current_artifact_ref` | an older artifact passed as the current one, so that results on the real one are not looked at | #1395 selects; detected by the completeness check (#1422 B-9) when the real one has results, and by the audit (B-11); not prevented at commit (R-130) | the `artifact_ref` of the latest of `worker_completed` (`artifact_ref`), `artifact_changed` and `repair_attempted` (`after_artifact_ref`) in the stream prefix; the budget stop below uses the same definition |
| `FIRST_ITERATION`, `previous_decision`, blocker sets | fake a first iteration or progress, or pick an older base point | #1393 (`make_previous_decision` domain checks) and #1422 B-10 | `previous_decision` is built from one accepted `decision_made`, whose `event_ref` is in `inputs`; no such ref means `FIRST_ITERATION` or no progress value (decided by the state table); B-10 checks that it is the latest base point and that `FIRST_ITERATION` is used only when none exists (including after a `PR_CONVERGING` repair). Blocker sets remain #1395 observations |
| `pr_convergence` | convergence of another head, an older observation, or a value not recorded | #1393 (P-2) and #1422 B-8 | built from an accepted `pr_convergence_recorded` event; `observed_artifact_ref == current_artifact_ref`; B-8 checks it is the latest for that head |
| `policy_verdicts` | omitting a `DENIED` (MERGE_READY instead of BLOCKED) or a verdict not recorded | #1422 B-8 (#1391 vocabulary) | built from accepted events; **every** `policy_verdict_recorded` of the Run is passed, across contract boundaries; the empty tuple is allowed only when the stream has none (R-097) |

Audit (#1422 B-11, release condition): recompute each `decision_made` from the stream prefix up to its `input_last_event_seq` and compare. #1395 runs the audit and #1391 owns the events; #1393 is the sole owner of the semantics, so the audit recomputes with this module's `make_decision_input` / `decide` and defines no second decision rule (R-082). A historical `decision_made` whose B-4 / B-5 check cannot be replayed from the stored stream is reported INCONCLUSIVE, never PASS.

The stream is authoritative. A wrong copy of a stream value in the DecisionInput (for example a flipped `repairability`) is detected only when the recompute gives a different record; a wrong copy that changes nothing recorded is not detectable from the event (R-101).

#1422 items this plan relies on (B-1〜B-13, including the B-1 encoding, are in the issue body as of 2026-09-28). Freeze status from the Human ruling of 2026-10-21 (https://github.com/s977043/PlanGate/issues/1422#issuecomment-6308427967, R-082):

| # | Invariant | Freeze (2026-10-21) |
|---|---|---|
| B-1 | artifact identity = tree hash, encoded in the #1391 `sha256:<64 hex>` form as `sha256:` + lowercase hex SHA-256 of the raw UTF-8 bytes of `git-tree:<tree object id>` (not the JSON-canonical `digest()`, which would hash the quotes too; R-061 / R-075) | frozen: #1395 (construction + audit) |
| B-2 | `contract_bound_seq` in the payload equals the `event_seq` of the latest `plan_contract_bound` before the `decision_made` (IT-10); #1391 accepts a re-binding after Replan as a boundary instead of rejecting it as binding drift (R-065) | frozen: #1391 (load/audit + append); the Replan re-binding gap stays a #1391 implementation item |
| B-3 | `decision_made.event_seq == input_last_event_seq + 1`; one `decision_made` per transaction | frozen: #1392 commit/load, #1391 semantic audit |
| B-4 | `decided_in_state` equals the snapshot `lifecycle_state` | frozen: #1392 commit + historical replay; unreconstructable history is INCONCLUSIVE, never PASS |
| B-5 | transition derived from `(state, action)` | frozen: as B-4 |
| B-6 | `plan_contract_bound` carries `loop_contract_ref` and the required set; a changed verifier definition gets a new `verifier_id`. The check compares the key set of `verdicts` with `required_verifiers` of the event at `contract_bound_seq` (R-100; changed content, choice 1393-7) | frozen: #1391 vocabulary + append/load; the payload gap stays a #1391 implementation item |
| B-7 | superseded by I-7 (effective FR = highest `observed_seq`) + B-9 | **retired**, folded into B-9 |
| B-8 | policy verdicts and `pr_convergence` are built from accepted events; every `DENIED` of the Run and the latest `pr_convergence_recorded` for the head are passed; `pr_convergence_recorded` carries `observed_artifact_ref` (R-060). `policy_verdict_recorded` is in the #1391 vocabulary on main since `2ac20bc5`, after the ruling; the item stays not frozen until its producer and completeness check are decided (R-100) | **not frozen** (gap): no accepted policy-verdict event exists; vocabulary and latest-head binding are decided in the #1391 plan (C-3) |
| B-9 | completeness: the `verification_recorded` refs in `inputs` whose `bound_artifact_ref` equals the decision's `artifact_ref` equal the stream's `verification_recorded` on the current artifact up to `input_last_event_seq` (stale refs in `inputs` are allowed and not compared); likewise every `failure_recorded` for each latest FAIL, only for the FRs that I-7 and the state table accept (`DIAGNOSING` / `PR_CONVERGING`, `observed_seq > contract_bound_seq`) (R-100; changed content, choice 1393-7) | frozen: #1391 load/audit |
| B-10 | `previous_decision` is the latest base-point `decision_made`; `FIRST_ITERATION` only when none exists. The base point is the single `decision_made` ref in `inputs` (R-100) | frozen: #1391 verifies, #1395 selects |
| B-11 | audit recompute (IT-06) | frozen: #1395 runs, #1391 owns events, #1393 sole semantic owner |
| B-12 | `failure_recorded` carries the `verification_ref` of the FAIL it diagnoses (R-059) | frozen: #1391 append/load/audit |
| B-13 | blocker sets come from a deterministic observer event, not from `repair_attempted` / `progress_assessed` (R-077). `blockers_observed` is in the #1391 vocabulary on main since `2ac20bc5`, after the ruling, but it is a snapshot, not the resolved / introduced sets; the item stays not frozen and the empty set is not a PASS (R-100) | **not frozen** (gap): no accepted observer event exists; name/shape decided in the #1391 plan (C-3) |

The ruling does not check any #1422 AC; they stay open until the owner implementations land.

The first release is not complete until #1422 (B-1〜B-13, including the audit) and the #1395 budget are in place.

## Known limitations of the first slice

| Limitation | Handling | Owner |
|---|---|---|
| `PLAN_VERIFYING` decisions (Initial Plan Verification PASS -> continue) | not accepted (I-1). Residual risk: in the first release no component decides Initial Plan Verification; `PLAN_VERIFYING -> EXECUTING` is a mechanical #1395 transition without `decision_made` | later #1393 slice (pbi-input updated) |
| `HUMAN_REQUIRED` -> `WAITING_HUMAN` | `DecisionInputError` (step 5). A later `AUTO_APPROVED` or a re-binding does not clear it, because every recorded verdict is passed (R-097) | #1392 waiting/resume slice |
| `PR_CONVERGING` + `replan_required` | `DecisionInputError` (step 3; with `DENIED` it is BLOCKED at step 2) | #1392 allowlist (no edge yet) |
| `BUDGET_EXHAUSTED` / `REPEATED_FAILURE` / `OSCILLATION` | not produced by `decide()` | later #1393 slice; budget enforced by #1395 (below) |
| blocker sets have no deterministic source yet | #1395 passes empty sets until #1422 B-13; `evidence_delta` is derived and `previous_verdicts` comes from the base-point payload (#1422 B-10). B-13 is an unfrozen gap (R-082): the empty set is a fail-closed placeholder and is **not** a B-13 PASS; no audit or release check may report B-13 as satisfied while it is used | #1422 B-13 (#1391 plan) |
| no producer of policy-verdict events (B-8 unfrozen) | the caller passes every recorded policy verdict (R-097); with no producer the first slice normally passes none; B-8 is not reported as satisfied | #1422 B-8 (#1391 plan) |
| `required_verifiers` / `contract_bound_seq` are not yet bound to the Run by any event | release condition | #1422 B-2 / B-6 |
| `policy_verdict_recorded` is in the #1391 vocabulary, but its completeness is not checked | the empty tuple is passed only when the stream has none (R-097); leaving out a recorded `DENIED` is a caller defect that nothing detects until B-8 is decided | #1422 B-8 / #1391 |
| a Replan with an unchanged tree keeps its FAILs (R-047) | intended fail-closed: the Run must change content (repair) or stop | — |
| a flaky verifier blocks an artifact until it changes (sticky FAIL) | intended fail-closed behavior | — |
| sticky FAIL only guarantees that re-running on the **same content** never turns green. Any content change (even one meaningless byte) is a new artifact, so a flaky PASS after it is accepted | residual threat; bounded only by the #1395 budget | #1395 |
| within one contract, reverting to an earlier tree reuses the results recorded on that tree under the same contract | intended: same content under the same contract gives the same deterministic result, and a FAIL recorded there stays sticky. The reused results alone cannot be recorded; the next row applies (R-137) | — |
| a decision whose inputs are all older than the previous `decision_made` is rejected by #1391 at append: a stop with no result on the current artifact, a `VERIFYING` repair decided only by a FAIL that crossed a Replan with an unchanged tree (R-101), or a `VERIFYING` continue that only reuses a PASS after a repair went back to an earlier tree (R-137) | fail-closed: no transition, no success, and the decision is not recorded. Before building the input, #1395 runs the verifier again and records a new `verification_recorded` for the current artifact, with a new `id` and new `evidence_refs` (the re-run result, or `unavailable` when the verifier cannot run); it does not copy an earlier result (R-142). #1391 does not detect a copy: it rejects only a repeated `id`, not repeated `evidence_refs` (R-156, IT-20) | #1395 |
| #1391 does not catch every omitted `DENIED`: its MERGE_READY check reads only the latest policy verdict after the latest `plan_contract_bound`, so DENIED -> re-binding, and DENIED -> AUTO_APPROVED, are accepted at append (R-097) | the caller passes every policy verdict, and `decide` then stops as BLOCKED in both orders (DP-20, DP-21); completeness is checked by #1422 B-8 (IT-13), which is not frozen | #1395 / #1422 B-8 |
| a `verifier_id` equal to a key name that #1391 forbids in payloads (`secret`, `token`, `run_id`, ...) can never be recorded, because `verdicts` uses it as a key; `plan_contract_bound` accepts it (R-101) | fail-closed: every `decision_made` is rejected. The names are owned by #1391 and are not copied into I-11 | #1391 (binding) / #1395 |
| `decide` may return MERGE_READY and #1391 still reject the append (latest policy verdict, convergence or blockers observed on another artifact, or non-empty blockers) (R-101). #1391 looks at the latest `pr_convergence_recorded` after the latest binding, whatever its artifact, while B-8 asks only for the latest one of the head (R-136) | fail-closed as for `DecisionInputError` (no transition, no success), but not one of the exceptions of 1393-8. When a newer `pr_convergence_recorded` of another artifact exists, #1395 observes the PR again (R-142). Only if the head it observes now has the tree of the current artifact does it record that new observation, with new `evidence_refs`, and build the input from it. An earlier value is never written again: the rejection may be right, because the head may have moved. If the head is another artifact, the PR cannot be observed, or the append is rejected again after one new observation, nothing more is recorded and the Run is stopped with `halt_run(CALLER_STOP)`. When no such newer event exists, the cause is something else: the PR is not observed again, and the Run is stopped the same way (`READ-6`, IT-19, R-160) | #1395 / #1422 B-8, B-13 |
| `protected_paths` does not cover every way to change the evaluator, on main as well as after S4 (R-145 / R-154). Known kinds: a new file or package in `scripts/ai-loop-v2/` that shadows a standard module (`json.py`, `hashlib.py`) or a protected one (`run_event/__init__.py`), which the AST test of RT-06 may not see; and shell that decides the result of TA-92 or runs in the same shell before it (`tests/run-tests.sh`, `tests/extras/_extra-contract.sh`, another `tests/extras/ta-*.sh`). A Candidate limited to one of them ends in PASS. The list is not claimed to be complete | residual threat, not made worse by S4; bounded by the Human C-4 review of the Candidate. Protecting the whole directory and the shared test runner would put unrelated PRs under I4, so it is a separate decision (`READ-5`) | Human / owner of the ratchet |
| the event does not record the verifier kind or the blocker sets used (R-101) | the kind follows from I-3; the blocker sets are empty in the first slice | #1391 / #1422 B-13 |
| some Runs that the provisional core stops are repaired or pass under the rules of this plan (R-124): a required verifier that becomes `unavailable` after a PASS or FAIL on the same artifact, or is `unavailable` while another required one is a FAIL (`LOOSE-3`); a FAIL or `unavailable` of a verifier that is not required (`LOOSE-4`); a result bound to another artifact (`LOOSE-5`); a convergence field that fails and later passes (`LOOSE-2`); a last repair that changed nothing after an earlier one that did (`LOOSE-7`) | these follow from rules that Revision 2.10 already has, and nothing uses them before the delivery migration. **The Human has not accepted them yet**: `LOOSE-1`〜`LOOSE-7` (the full list is in the TASK-1395 plan) are asked one by one at the C-3 for #1395 S2〜S5. If one is refused, the rule is revised here with a new C-3 and S1 is reworked | #1395 / Human |

### Budget required from #1395 (release condition)

`NO_PROGRESS` alone does not bound these loops, so the first release requires #1395 to enforce limits outside `decide()`:

1. repair loop whose fingerprint keeps changing (every repair changes the artifact) — including while `HUMAN_REQUIRED` is present (`DENIED` stops at step 2)
2. `PR_CONVERGING` continue with no transition while convergence keeps failing (for example conflict stays true)
3. `PLAN_VERIFYING` <-> `REPLANNING` (outside `decide()` in this slice)
4. repeated `DecisionInputError` retries
5. re-diagnosis after a later FAIL moves the latest FAIL (I-7): it records a `failure_recorded` event but produces no Decision, so decision counts do not see it

Required limits: total iterations, consecutive decisions in the same state, replan count, and `failure_recorded` events per Run (for 5). Exceeding one stops the Run as HUMAN_ESCALATED / [BUDGET_EXHAUSTED] recorded by #1395, except in the cases (a)〜(c) below (choice 1393-8, option A; confirmed by name at C-3).

How #1395 records it (R-105 / R-106 / R-107 / R-114; the TASK-1395 plan, not approved yet, has the same content in "S2 budget"):

- **Reaching a limit.** A limit is reached when the next operation to be requested would take the count over the effective limit; a count equal to the limit is not enough. The effective replan limit is 0 in the first release and the count is 0 in every Run, so the replan limit is reached only when `decide()` returns `replan` in `DIAGNOSING`, or when a plan verification does not pass.
- **Where.** The limits are checked while the Run is in a state that accepts a Decision. Loop 3 passes no such state: #1392 allows `PLAN_VERIFYING -> REPLANNING -> PLAN_VERIFYING` without a Decision and accepts no `decision_made` there. The replan limit is therefore also checked immediately before #1395 requests `PLAN_VERIFYING -> REPLANNING`. In the first release the effective replan limit is 0, so a plan verification that does not pass stops the Run there and the edge is never requested.
- **Exceptions to the release condition.** These are stopped with the #1392 `halt_run(CALLER_STOP)`, have no Outcome, and are never reported as a success: (a) the replan limit is reached in `PLAN_VERIFYING`; (b) the Run is already over a limit in another state that accepts no Decision (for example resumed with a lower limit); (c) a DecisionInput cannot be built or `decide()` refuses it with `DecisionInputError` (this includes `HUMAN_REQUIRED` at step 5 and `replan_required` in `PR_CONVERGING`), and neither a limit nor a storage bound is the cause (loop 4; not retried). A stop caused by a storage bound in a state that accepts a Decision is not included; it is recorded by the rule below. If a `DENIED` is recorded and no DecisionInput can be built, (c) applies even when a limit is reached or a storage bound is the cause.
- **Not one of the three exceptions (R-117).** A storage bound met in a state that accepts no Decision (`PLAN_VERIFYING` / `EXECUTING` / `REPAIRING` / `REPLANNING`), or at `create_run`, is also stopped with `halt_run(CALLER_STOP)`. That is the existing contract of #1392 (R-187 in PR #1672, not merged yet), so 1393-8 does not decide it. Such a Run has no Outcome either.
- **What is recorded.** `decide()` does not produce this stop. At some limits no DecisionInput exists either: at the `failure_recorded` limit, after a last result that is a FAIL, or when a storage bound refuses a `failure_recorded`, a required FAIL has no FailureRecord and the state table rejects the input. #1395 therefore builds every such stop from the stream by the one rule in the next table, whether or not a DecisionInput can be built. It defines no other Decision of its own.
- **Order.** When a DecisionInput can be built, `decide()` is called first and a terminal Decision it returns is recorded instead; only a MERGE_READY is not recorded when a limit on the number of results or policy verdicts was exceeded. `DENIED` never ends as `BUDGET_EXHAUSTED`: #1395 calls the policy evaluator only when every required FAIL has an FR, so a recorded `DENIED` reaches `decide()` and gives BLOCKED. If a `DENIED` is recorded and no DecisionInput can be built, exception (c) applies.
- **Audit.** These stops are checked against the #1395 budget count and against the same rule applied to the stream prefix, not by comparing them with the output of `decide()`. The replan stop is the one case the count cannot show: it matches only when `decide()`, applied to the input rebuilt from the stream prefix, returns `replan`. A stop that neither a count nor this check explains is INCONCLUSIVE, because a storage-bound stop looks the same in the stream.

| Key of the stop | Value |
|---|---|
| `action`, `outcome`, `stop_reasons` | `stop`, `HUMAN_ESCALATED`, `[BUDGET_EXHAUSTED]` |
| `decided_in_state` | the lifecycle state derived by #1392 |
| `input_last_event_seq` | the `event_seq` of the last event of the stream |
| `contract_bound_seq` | the `event_seq` of the latest `plan_contract_bound` |
| `artifact_ref` | the current artifact: `artifact_ref` of `worker_completed`, or `after_artifact_ref` of `artifact_changed` / `repair_attempted`, whichever event is the latest |
| `verdicts` | `artifact_verdicts(...)` for the required verifiers of that `plan_contract_bound` |
| `failure_fingerprints` | the distinct fingerprints of the effective FRs that I-7 and the state table accept. A required FAIL without an FR adds nothing here; it is visible as `fail` in `verdicts` |
| `inputs` | the `event_ref` of every event a DecisionInput for this state would carry, as far as the stream has it: every result on the current artifact, every FR that I-7 and the state table accept, every policy verdict, in `PR_CONVERGING` the latest `pr_convergence_recorded` that P-2 accepts, and the base-point decision when a required FAIL exists in `DIAGNOSING` / `PR_CONVERGING` |

The #1391 append check requires one ref in `inputs` that is newer than the previous `decision_made`. If none of the refs above is, the `event_ref` of the latest `state_transitioned` is added when it is newer (always so in `VERIFYING` and `DIAGNOSING`). Otherwise (`PR_CONVERGING` after a `continue`) #1395 first records one re-verification of the current artifact, `unavailable` when it cannot run; if that result is a FAIL, the same rule applies. When a DecisionInput can be built and `decide()` returns, the stop differs from that Decision only in the first row and in this one added ref.

## APIs

```python
make_verification_result(...)
make_failure_record(...)
make_policy_verdict(...)
make_pr_convergence(...)
make_previous_decision(...)
artifact_verdicts(...)
assess_progress(...)
FIRST_ITERATION
make_decision_input(...)
decide(decision_input)
decision_to_event_draft(decision)
```

`decision_to_event_draft` creates a #1391 EventDraft whose `decision` object has exactly these keys (R-093): `action`, `outcome`, `stop_reasons`, `decided_in_state`, `input_last_event_seq`, `contract_bound_seq`, `artifact_ref`, `verdicts`, `failure_fingerprints`, `inputs`. `artifact_ref` is always emitted, also when #1391 makes it optional. `inputs` is `input_refs` (see Decision), sorted and unique. It does not persist it.

Every other value is recomputed from the stream:

| Value | Recomputed from |
|---|---|
| `loop_contract_ref`, `required_verifiers` | the event at `contract_bound_seq` |
| result `verification_ref` / `observed_seq` | the `verification_recorded` refs in `inputs` |
| FR `observed_seq` / `repairability` / effective FR | the `failure_recorded` refs in `inputs` |
| `policy_verdicts` | the `policy_verdict_recorded` refs in `inputs` |
| `pr_convergence.observed_artifact_ref` | the `pr_convergence_recorded` ref in `inputs` |
| `previous_decision_ref`, previous fingerprint set, progress kind | the `decision_made` ref in `inputs`: present = `assessed`; absent = `first_iteration` where the state table requires progress, otherwise none |

The #1391 key set is not extended.

**Payload size (R-062 / R-072 / R-085〜R-087, PF-5 agreed 2026-10-22).** (The constants below come from #1623-a, merged as #1669; the I-11 check is #1623-b, slice S2, R-096.) #1392 derives its terminal reserve from `MAX_DECISION_EVENT_BYTES`, the maximum canonical encoded size of the **whole** `decision_made` event, envelope and binding keys included (#1406 `e4aaeb91`; one definition, R-085). I-11 enforces that maximum at input construction on the safe side (input-derived part + `DECISION_FIXED_OVERHEAD` + `ENVELOPE_OVERHEAD`), so every `Decision` built from a valid input yields an event within it (DC-13), as long as the envelope fields are within the limits confirmed by the Human for #1623-a (Q-2: `run_id` <= 68 characters, seq and revision <= 2048). Within those limits the count and length rules already keep the event at or below the maximum; the byte check fires only when a seq has 5 or more digits. It is a safeguard for a later change of the limits (DI-45). #1392 adds no envelope overhead of its own (0). `MAX_INPUT_REFS` must be at least the largest count a Run can reach within the #1395 budget; otherwise a legitimate Run would get `DecisionInputError` before its budget stops it, and could not even record a stop. This is checked when the #1395 budget is fixed. The TASK-1395 plan (not approved yet) counts at most 220 with its provisional budget and the I-11 count of this revision (`input_refs` + `failure_fingerprints`). With I-11 counting `inputs` + `failure_fingerprints` (R-094), the worst case measured by #1623-a (27042 bytes) stays valid; the constants are not remeasured. Because `pr_convergence`, the base-point decision and the fingerprints are now counted too, a Run reaches 256 earlier than before; until the budget check is done, a legitimate Run that hits the bound is possible.

**Limits module (R-086 / R-087).** `MAX_INPUT_REFS`, `MAX_REQUIRED_VERIFIERS`, `MAX_REF_CHARS` and (defined by #1623-a) `MAX_DECISION_EVENT_BYTES`, `DECISION_FIXED_OVERHEAD` and `ENVELOPE_OVERHEAD` are defined in a new leaf module `scripts/ai-loop-v2/limits.py` (no imports from other ai-loop-v2 modules; owner #1393), read by #1393 and #1392. Provisional values, fixed by fixture: `MAX_INPUT_REFS = 256`, `MAX_REQUIRED_VERIFIERS = 16`, `MAX_REF_CHARS = 71` (`sha256:` + 64 lowercase hex, fixed by #1391 R-064; R-089 / R-090; ASCII, so 1 byte per character in the canonical encoding). (#1623-a) `MAX_DECISION_EVENT_BYTES` is obtained by building the worst-case event at these limits (every list at its maximum count, every string at `MAX_REF_CHARS`, the largest fixed and envelope parts), computing its canonical encoded byte size, and rounding up; the value is fixed by fixture. No number is asserted before that computation. As a guide only, each ref list contributes at most `n × (MAX_REF_CHARS + 3)` = `n × 74` bytes (two quotes and one separator per element) plus its key and brackets, where `n` is the list's maximum count (R-089 / R-090). The file is created at exec, not in this plan revision. Revision 2.9 (R-091): `limits.py` in #1393 defines only `MAX_INPUT_REFS`, `MAX_REQUIRED_VERIFIERS` and `MAX_REF_CHARS`; the three byte constants (`MAX_DECISION_EVENT_BYTES`, `DECISION_FIXED_OVERHEAD`, `ENVELOPE_OVERHEAD`) and their check move to follow-up #1623 that fixes the V2 `decision_made` structure. Revision 2.11 (R-096): #1623-a (merged as #1669) defines the three byte constants in `limits.py` (27042 / 268 / 515); the I-11 check is #1623-b and is implemented in slice S2.

**`decision_made` key mapping (R-088).** Key names follow #1391:

| #1393 value | `decision_made` key |
|---|---|
| `current_artifact_ref` | `artifact_ref` |
| `artifact_verdicts` (the verdict map) | `verdicts` |
| current fingerprint set (distinct fingerprints of the effective FRs) | `failure_fingerprints` |
| `input_refs` | `inputs` |

## Static boundaries

- no os/subprocess/network/time/fs
- no #1392 storage imports
- no merge API
- no GitHub API
- values from the #1391 `progress_assessed` / `repair_attempted` events (caller-given `no_progress`, `evidence_delta`) are never read into a DecisionInput; progress comes only from `assess_progress` (R-066, DC-11)

The existing checks do not enforce these boundaries: ta-70 guards the `.py` files (including `scripts/ai-loop-v2/*.py`) against being run with sh/bash, and `check_exec_boundary.py` forbids only process-execution and network modules (not `time`, file-system access, `os` itself or #1392 storage). The module therefore gets its own import allowlist test (DC-09), with a planted positive control for **each** forbidden category (DC-12). If wiring that test touches a Hardening Override path, a Human applies it (R-076).

## Work shared with TASK-1395 (R-105)

The Human selected option A of the three shared choices on 2026-12-25 (options and costs: "Selected options" above and `decision-log.jsonl`). The TASK-1395 plan (not approved yet) has the same choices under "#1393 と共通の選択". If the two texts or the two records differ, the delivery migration does not start until they are matched.

Why A (Human selection, recommended text):

- `X-DELIVERY`: the Human decision of 2026-09-29 on #1392 (issuecomment-5892259334) and Q-2(b) of TASK-1392 (selected 2026-12-19, recorded in its `status.md` on PR #1672) already give the store switch of `delivery_runtime.py`, the fixtures and TA-87 / TA-93 to #1395. Splitting the Decision part from the store part would change the same runtime, tests and preview output twice, and `run_state.py` has no `PR_CONVERGING -> REPAIRING` edge, so that repair would stay fail-closed until #1395 S4.
- `X-SPECPLAN`: I-3 stays as it is. `plan_contract_bound` carries only deterministic verifiers, and the #1395 audit checks `specification.plan`.
- `X-FIXTURE-ID`: the acceptance spec is kept and I-11 is not weakened.

**One owner per piece of work.**

| Work | Owner |
|---|---|
| Decision core, `limits.py`, I-11, event draft adapter, `ratchet.py`, `test_ratchet.py`, TA-92, TA-102 | #1393 S1〜S4 |
| `delivery_runtime.py` and `test_delivery_v2.py`: the Decision part (new core, id / fingerprint conversion, `X-SPECPLAN`, `scope` from the #1395 S1 observer) and the store part (`run_store`), in one PR, with the expected values of TA-93, TA-123, `try_delivery.py` and `preview-try.md` and the `run_state` import check that they change | #1395 S4 |
| removal of `decision_core.py`, its `protected_paths` entry and the digest | #1395 S4 |
| removal of `run_state.py` and of `test_integration_shadow.py` (1395-D-11, not selected yet) | #1395 S4 |
| observer, fixture converter for paths and commits, budget, store call layer, producers, audit, E2E and mutation cases, `ai-loop-v2-delivery-adapter.md` | #1395 S1〜S4 |

- #1393 is complete with S1〜S4; it has no slice for the delivery side.
- #1395 S4 waits for: #1393 S1, S3, S4; the merge of PR #1672; #1395 S2, S3; its own C-3. #1393 S2 is not in this list; if it merges later, its owner updates `protected_paths` when needed (RT-06).
- The delivery migration is complete when #1395 S4 is merged: no import of `decision_core` or `run_state` is left, both files are deleted, `protected_paths` and the digest are updated, and TA-87 / TA-92 / TA-93 / TA-123 and the #1395 S4 cases of the TASK-1395 `test-cases.md` pass. Every changed expected value is listed with none weaker, except the `LOOSE-n` cases that the Human approves by name (R-124).

**When the shared choices take effect.** They take effect with the C-3 of this revision and its confirmation entries (R-141); until then PF-1 of Revision 2.10 still names #1393 as the owner, but that alone starts nothing. Until #1395 S4 has its own C-3 the provisional modules stay and the delivery work waits; #1393 does not take it over.

**What does not wait for #1395.** #1393 S1〜S4 add `decision_engine.py`, its tests, I-11, the adapter and the ratchet migration, and touch neither `delivery_runtime.py`, `run_state.py`, the delivery fixtures nor `scope_observer.py`; `decision_core.py` and its `protected_paths` entry stay. #1395 S1 adds new files only. Each still needs its own C-3 and the conditions below.

## Preflight before the slice named in the table (C-2 R1 / R2, R-098)

Exec slices (choice 1393-5, option A). They take effect with the C-3 of this revision, where the Human confirms 1393-5 by name; until then the recorded BLOCKED condition holds and no slice starts. In this plan S1〜S4 are #1393 slices; the slices of TASK-1395 are written as "#1395 S1" and so on.

| Slice | Content | Waits for |
|---|---|---|
| S1 | pure core (value types, `make_decision_input`, `assess_progress`, `decide`) in `scripts/ai-loop-v2/decision_engine.py`, its tests and their CI wiring (R-103), and the TA-102 update (R-099) | the C-3 of this revision, with every ★ choice and reading confirmed by name (R-141) |
| S2 | #1623-b: the I-11 byte check (R-096), verified by DI-45 | S1; 1393-4 confirmed by name (H-05 of TASK-1623 is a condition of that C-3, not of this slice) |
| S3 | `decision_to_event_draft` and the recompute tests | S1; 1393-7 confirmed by name |
| S4 | ratchet / TA-92 migration (R-095). Review level: I4 with an independent Human confirmation (R-118) | S1; 1393-2 confirmed by name |

The cases that complete each slice are listed in "Slice assignment" of `test-cases.md` (R-109). S2 and S3 do not wait for each other. DC-13 needs both, so it is a completion condition of whichever of the two merges later. If 1393-4 is not confirmed, the revision that takes S2 out also moves DC-13 back to #1623-b.

**Review level of S4 (R-118).** S4 changes the activation check, the known-bad judgement, `protected_paths` and the evaluation plan digest. `evaluation-trust-boundary.md` allows changes to these only at I4, so S4 is reviewed at I4 and a Human confirms it independently before the merge. After S4 the same holds for every PR that changes a file listed in `protected_paths`, the list itself, or the digest. `decision_engine.py` and `limits.py` are then in the list, so an S2 or S3 merged after S4 is reviewed at I4 as a whole (R-126). Two PRs outside #1393 are known to be affected, and later #1391 work that changes `run_event.py` would be too (R-144 / R-155): #1395 S4 deletes `decision_core.py` and changes the list and the digest, so the whole PR is I4, not only the commit that touches the fixture; and the open PR #1672 changes `run_event.py`, so it is I4 if it merges after S4. The order of S4 and #1672 is not fixed here; it is agreed with #1392 before S4 starts.

S4 also changes a rule in one of the seven canon documents, so the minimum of `phase0-migration.md` §7 applies (R-147): an independent review fixed to a `reviewed_at_sha`, done in a context other than the author's, with its level (I1, I2, ...) recorded (R-157); machine evidence that reproduces at a fixed commit and was re-run by someone other than the author (a green CI is not enough), and the Human C-4. These are completion conditions of S4.

**When evidence counts as `influenced_decision` (canon text of S4, R-158 / R-159).** `inputs` holds every ref that was passed in, but `decide` returns at the first step that applies. Evidence influenced a Decision when it satisfies the condition of the step that returned, or the condition of a stop reason composed with it. S4 writes the table below into `harness-manifest.md` §4, and the evidence cell of `influenced_decision` points to it; the meaning column does not change.

| Evidence whose ref is in `inputs` | Counts when |
|---|---|
| VerificationResult | its verifier is a key of `verdicts`; it is bound (its `bound_artifact_ref` equals the decision's `artifact_ref`, and its `event_seq` is after `contract_bound_seq` or its status is `fail`); its status gives the recorded verdict (`inconclusive` gives `unavailable`); and one of these holds: `stop_reasons` has `NO_PROGRESS`; the verdict is `fail` and the action is `repair` or `replan`; the verdict is `unavailable` and `stop_reasons` has `VERIFIER_UNAVAILABLE`; the verdict is `pass` and the Decision is `continue` or MERGE_READY |
| FailureRecord | it is the effective one of its FAIL, and one of these holds: `stop_reasons` has `NO_PROGRESS`; the action is `repair`; the action is `replan` and its `repairability` is `replan_required` |
| policy verdict | it is `DENIED` and `stop_reasons` has `POLICY_DENIED` |
| `pr_convergence` | `decided_in_state` is `PR_CONVERGING` and the Decision is `continue` or MERGE_READY |

Nothing else counts. `AUTO_APPROVED` and `HUMAN_REQUIRED` never decide a recorded Decision, the base-point `decision_made` is not evidence of a component, and a `[BUDGET_EXHAUSTED]` stop, which `decide` does not make, satisfies no row. The table reads only the keys on main and the events in `inputs`. It was checked against steps 1-8 by enumeration on a prototype (`review-external.md`, R-158); RT-09 repeats the check on the real `decide()` and is a completion condition of S4 (R-166).

**Module path (R-103).** The new core is `scripts/ai-loop-v2/decision_engine.py`. It coexists with the provisional `decision_core.py` until #1395 S4 deletes the latter, and it is not renamed afterwards. PR #1402 is merged (2026-09-29), so no agreement with it is pending.

**CI wiring (R-103).** `scripts/ai-loop-v2/test_*.py` files are not collected automatically. S1 adds `scripts/ai-loop-v2/test_decision_engine.py` and a new `tests/extras/ta-1393-ai-loop-v2-decision-engine.sh`, which `tests/run-tests.sh` picks up by itself. The number is the TASK number, as in ta-1636 / ta-1707 / ta-1709 on main: "the next free number" would be 122 on `4dfecc67`, which the open PR #1672 already uses (R-109). Like TA-118 it fails on a non-zero exit code, on `Ran 0 tests`, and on any skip or expected failure. Both new `.py` files carry the canonical PG-SH-GUARD block that TA-70 checks byte for byte (R-112). The S2 and S3 cases go into the same test file. No workflow file is changed.

| Condition | Met before |
|---|---|
| PF-1 | S4 merges, for the ratchet part (a deliverable of S4); the delivery part is the work of #1395 S4 (`X-DELIVERY`) |
| PF-2, PF-3, PF-7, PF-8 | S1 starts: re-checked on main at the exec base SHA |
| PF-4 | #1395 S4 starts; #1395 S1 provides the encoding. S1〜S4 check only the form of the refs they are given |
| PF-5 (remaining part) | #1395 S4 starts; the count is tested in #1395 S2 |
| PF-6 | S1 merges (a deliverable of S1; the test runs and passes in the CI of the S1 PR) |
| #1392 input shape and transition contract | #1395 S4 starts. S1 follows the Transition table of this plan and is reworked if the contract changes. On main, `run_state.py` has no `PR_CONVERGING -> REPAIRING` edge |

S1〜S4 are not connected to a production path. Meeting a condition here does not check any #1422 AC. Rollback of each slice is a revert of its PR, after the later slices that depend on it are reverted (S2 / S3 / S4 before S1); in S4 `ratchet.py`, the expectation and the digest are reverted together.

TA-102 (R-099): adding `def artifact_verdicts` under `scripts/ai-loop-v2/` makes TA-102 (#1460) fail by design. S1 re-runs the #1460 dependency preflight and updates TA-102 in the same PR, so that the definition is allowed only in `scripts/ai-loop-v2/decision_engine.py`; a definition elsewhere, a parse error, or no definition at all fails (DC-23, R-120). Every listed definition is judged by its path. TA-102 lists files with `git ls-files`, so it is run after `git add`; before that it does not see the new module and fails because it finds no definition. The function is not renamed to avoid the check. Mode B stays with #1467. The same PR updates `docs/ai/ai-loop-v2/evidence-certification-promotion.md` §13.1, which assumes that main has only the provisional core: it records the result of the preflight, the reason why Mode A continues, and #1467 as the place for Mode B (R-138). The docstring of `tests/test_certification_shadow_spec.py`, which TA-102 runs, states the same assumption and is updated too (R-148).

| # | Condition | Source |
|---|---|---|
| PF-1 | ~~The relation to the `decision_core` in PR #1402 is decided~~ Done 2026-09-28: #1393 is rebuilt from this plan and replaces the #1402 `decision_core`; #1402 body changed `Closes #1393` to `Refs #1393`. The module path is fixed above (R-103). Remaining at exec: the migration of its callers. The delivery side — `scripts/ai-loop-v2/delivery_runtime.py`, `scripts/ai-loop-v2/test_delivery_v2.py`, TA-93 — is done by #1395 S4 (`X-DELIVERY`, R-105; the approved Revision 2.10 gives it to #1393); TA-87 and the delivery fixtures do not change (`X-FIXTURE-ID`). The `decide` / `assess_progress` signatures the callers use differ from the new core; `DecisionError` is replaced by `DecisionInputError(ValueError)` (R-079). Also `scripts/ai-loop-v2/ratchet.py` and TA-92 (R-081): ratchet.py imports `DecisionError, decide` from `decision_core` (:16), calls `decide(loop_contract=..., run_state={"state": "PR_CONVERGING"}, verifications=..., failures=[], current_artifact_ref=..., pr_convergence=..., changed_paths=...)` (:200) and maps `DecisionError` to outcome `ERROR` (:215). The migration builds the input with `make_verification_result` / `make_decision_input(lifecycle_state="PR_CONVERGING", ...)` and calls `decide(decision_input)`; `changed_paths` is not a #1393 input (the `scope` field of `pr_convergence` is the #1395 observer verdict), and both `DecisionInputError` and the previous `DecisionError` cases keep mapping to `ERROR` (fail-closed, never MERGE_READY). After the switch exactly one TA-92 expectation changes (R-095): the known-bad candidate in `test_happy_path_proves_full_ratchet_provenance` is `HUMAN_ESCALATED` instead of `BLOCKED`, because step 4 stops an unavailable required verifier as HUMAN_ESCALATED. Every other expected outcome is unchanged. "Known-bad stopped" is one shared predicate, used for mutant detection and for `KNOWN_BAD_NOT_STOPPED`: outcome `HUMAN_ESCALATED`, stop_reasons exactly `[VERIFIER_UNAVAILABLE]`, the `completion.evidence` verdict `unavailable`, every other required verdict `pass`, and the completion result's `event_ref` in the Decision's inputs. The former BLOCKED form is not accepted. The activation `influenced_decision` becomes weaker (R-110): today `inputs` holds only the refs the decision used, but the new `input_refs` holds every result passed in, required or not. ratchet.py therefore gives `influenced_decision` only when the completion verifier is a key of the Decision's `verdicts` (it is in the required set) and its `event_ref` is in the inputs (RT-08). This still does not show that the verdict changed the result: for an enabled required verifier it holds whenever the trial is not `ERROR`. For the known-bad Candidate that is shown by the shared predicate above, which a PASS also requires; `ratchet-traceability.md` is updated to say so. The canon `harness-manifest.md` §4 names only the `inputs` of `decision_made` as the evidence of `influenced_decision`; with the new `inputs` that would also cover results the Decision did not use. S4 changes that cell to the table "When evidence counts as `influenced_decision`" above, which replaces the conditions of R-135 / R-140 / R-150 (R-158 / R-159). The rule of ratchet.py above gives the same answer as the table in every trial that is not `ERROR`: the only other required verifier passes and no policy verdict is passed, so the completion verdict is either `pass` with `continue` / MERGE_READY, or `unavailable` with `VERIFIER_UNAVAILABLE`; when the component is absent or disabled there is no completion result, and neither counts anything for it. ratchet.py derives `pr_convergence.scope` from the fixture's `changed_paths` and `allowed_scope` (R-083); an empty or non-canonical change set maps to `ERROR`. Building the values, deriving the scope, `make_decision_input` and `decide` are inside one error boundary, so a rejection while building a value also maps to `ERROR`. The synthetic refs are in the sha256 form (I-11). After the detection-power check, if any known-mutant trial is `ERROR` the result is INCONCLUSIVE / `KNOWN_MUTANT_TRIAL_ERROR`. The new core module and every ai-loop-v2 module that it or `ratchet.py` imports, directly or through another one, are added to `protected_paths` (at least `limits.py`, and `run_event.py`, with which ratchet.py validates the source RunEvent; it is not protected on main, so a Candidate that changes it can PASS today, R-134), and the evaluation plan digest is recomputed. A test follows the imports from both files with the AST and fails when one of them is not in `protected_paths` (RT-06), so a slice that adds an import after S4 has to update the list and the digest in its own PR. Further migration targets: `tests/extras/ta-123-ai-loop-v2-preview-try.sh` and `docs/ai/ai-loop-v2/preview-try.md` (:109 / :113 / :116) on the delivery side, `docs/ai/ai-loop-v2/ratchet-traceability.md` on the ratchet side. The delivery fixtures require `specification.plan`, which I-3 rejects, and use ids and fingerprints outside the sha256 form, which I-11 rejects. #1395 S4 resolves both as selected in `X-SPECPLAN` and `X-FIXTURE-ID`; this revision weakens neither I-3 nor I-11 | R-058 (Human), R-081 (Human 2026-10-21), R-095, R-105 |
| PF-2 | #1391 `failure_recorded` carries `verification_ref` (#1422 B-12). The vocabulary is on main (`2ac20bc5`); re-check at the exec base SHA | R-059 |
| PF-3 | #1391 `pr_convergence_recorded` carries `observed_artifact_ref` (#1422 B-8). The vocabulary is on main (`2ac20bc5`); re-check at the exec base SHA | R-060 |
| PF-4 | the artifact ref encoding of #1422 B-1 is adopted by #1391 / #1395 | R-061 |
| PF-5 | ~~the `decision_made` key mapping and the I-11 limits are agreed with #1391 / #1392~~ Agreed 2026-10-22 (Human decision): whole-event `MAX_DECISION_EVENT_BYTES`, `limits.py`, provisional values, #1391 key names (see Payload size). Remaining: `MAX_INPUT_REFS` >= the budget-derived maximum is checked when the #1395 budget is fixed; the three byte constants are done in #1623-a (merged as #1669) and the byte check of I-11 is #1623-b, slice S2 (R-096) | R-062 / R-072 / R-085〜R-088 / R-091 / R-096 |
| PF-6 | the module import allowlist test exists with a positive control per forbidden category, and it runs and passes in CI (R-103) | R-076 |
| PF-7 | #1391 validates the value domains of `pr_convergence_recorded`, in the vocabulary of plan "pr_convergence". The check is on main (`2ac20bc5`); re-check at the exec base SHA | R-074 |
| PF-8 | #1391 `plan_contract_bound` carries `loop_contract_ref` and the required set (#1422 B-6); until then RED fixtures fix the expected shape. The payload is on main as verifier IDs without a kind; this is sufficient only while I-3 allows deterministic verifiers only | R-080 |

## Stop Condition

Exec stops until a Human decides when any of these holds:

- the sha256 of `plan.md` differs from the `plan_hash` in c3.json, or one of the eight ★ choices and six readings has no `confirmed` entry with that `plan_hash` in `decision-log.jsonl` (R-127 / R-141)
- a condition to be met before the slice starts is not met at the exec base SHA, or a condition that is a deliverable of the slice (PF-6 in S1, the ratchet part of PF-1 in S4) is not met before its merge (R-151)
- a Decision rule (steps 1-8, I-1〜I-11, P-1〜P-3) or a selected option has to change to make a case pass
- a slice needs to change (not only read or import) a file under a Hardening Override path, or `delivery_runtime.py`, `run_state.py`, `scope_observer.py` or a delivery fixture
- S4, or an S2 / S3 that merges after S4, is about to be merged while the I4 review or the independent Human confirmation is missing (R-144 / R-161)

## Replan Triggers

Exec stops, this plan is revised, C-1 runs again and a Human re-issues c3.json when any of these is measured:

| Trigger | Threshold |
|---|---|
| TA-92 expected values that change in S4, other than the one named in RT-01 | 1 or more |
| definitions of `artifact_verdicts` needed outside `scripts/ai-loop-v2/decision_engine.py` | 1 or more |
| `decision_made` keys needed beyond the ten listed in "APIs" | 1 or more |
| canonical size of a real event built from an input that I-11 accepts (DC-13) | more than 27042 bytes |
| budget-derived maximum of `input_refs` + `failure_fingerprints`, when #1395 fixes its budget | more than 256 |
| files changed in S1〜S4 beyond those listed in "Mode判定", not counting `docs/working/TASK-1393/` (R-143) | 3 or more |
| the same case still failing after fixes with the same approach | 2 times in a row |

## Taxonomy notes

- `HUMAN_REJECTED` is a Stop Reason, not a Terminal Outcome (action=stop, outcome=HUMAN_ESCALATED, stop_reasons=[HUMAN_REJECTED]).
- Policy vocabulary is taxonomy §5 only; there is no `ALLOW`.

## Mode判定

**モード**: high-risk

**判定根拠**:
- 変更ファイル数: S1〜S4 の合計で 11 件の見込み（`docs/working/TASK-1393/` を除く。S1: `decision_engine.py`・`test_decision_engine.py`・`ta-1393-…sh`・`ta-102-…sh`・`evidence-certification-promotion.md`・`tests/test_certification_shadow_spec.py`（docstring だけ）、S4: `ratchet.py`・`test_ratchet.py`・ratchet fixture・`ratchet-traceability.md`・`harness-manifest.md`。S2 / S3 は S1 のファイルに足す）→ high-risk
- 受入基準数: 5（pbi-input First-slice decisions。PLAN_VERIFYING の 1 件は後続へ）→ standard
- 変更種別: MERGE_READY / HUMAN_ESCALATED を決める判定核（承認境界に隣接。success を出す唯一の経路）→ high-risk
- リスク: 誤判定が Delivery の終端を誤らせる（fail-open で MERGE_READY）→ 高
- **最終判定**: high-risk（`review-principles.md` §7-quater: C-2 は 2 ラウンド以上。`lite_eligible=false`・C-3 は Human 同期）
