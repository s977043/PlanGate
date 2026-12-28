# EXTERNAL / FALLBACK REVIEW — TASK-1392 PLAN

Status: PENDING

Review questions:
1. Is one-file atomic snapshot a valid simpler equivalent to WAL for first slice?
2. Does storing full event history in each snapshot create unacceptable growth or copy cost for the first release?
3. Is conflict evidence generation safe without modifying RunState revision?
4. Is generation/event_seq/revision separation coherent?
5. Are crash points sufficient around fsync/replace?
6. Does #1392 accidentally re-own event semantics?
7. Is trusted runtime_root acceptable for first slice or must repo/common-dir discovery be included now?
8. Does snapshot_ref create false tamper guarantees without external anchor?

## PR independent review (2026-09-24 / head `d369d069`)

Source: PR #1406 comment「独立レビュー（2026-09-24）」. This is a pre-C-2 review, so it does not count as a C-2 round. C-2 (2 rounds, high-risk equivalent) is still PENDING.

| ID | severity | finding | disposition |
|---|---|---|---|
| R-001 | major | No idempotency key or duplicate detection, although pbi-input includes "idempotent transaction retry" and TASK-1391 plan delegates exact retry to #1392. A draft resent without a transition would commit twice | reflected: `transaction_id` + `request_digest` ledger; exact retry returns the current snapshot with `replayed=true`; ST-21a〜21f |
| R-002 | major | Stored `state` and the `state_transitioned` event stream are two truths that strict load does not cross-check | reflected: `state` is a derived cache; strict load folds the stream and rejects a mismatch; ST-28c / 28d |
| R-003 | minor | `state_conflict` is appended on every CAS mismatch with no bound | reflected: one per transaction_id; `MAX_CONFLICTS_PER_REVISION` with `suppressed`; ST-21d / 21g |
| R-004 | minor | INDEX.md / current-state.md / decision-log.jsonl missing | reflected: generated |

Open for Human (not resolved by the plan author): [P1] single-snapshot without WAL; [P2] trusted `runtime_root`.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-001 | reflected | (this PR, sweep commit) | |
| R-002 | reflected | (this PR, sweep commit) | |
| R-003 | reflected | (this PR, sweep commit) | cap value provisional, fixed by RED fixture |
| R-004 | reflected | (this PR, sweep commit) | |

## Adversarial review of the R-001〜R-004 fix (2026-09-25)

Independent read-only reviewer, focus per `review-principles.md` §7-quater (fix not effective / new hole from the fix / fail-closed breaking normal path). Still pre-C-2.

Verdict: fix needed (major 1 / minor 4). Confirmed as effective: digest covers `expected_revision` + `transition`, so the pre-revision lookup lets no stale or post-terminal writer through; `generation == len(transactions)` is consistent with crash / conflict / replay; `PLAN_VERIFYING` start matches taxonomy.

| ID | severity | finding | class | disposition |
|---|---|---|---|---|
| R-005 | major | Fold checked only `state_transitioned`; per-event `revision` of other events, ledger `result_revision`, and allowlist conformance of stored edges were unchecked (second truth remained) | R-002 not fully fixed | reflected: fold checks every event's revision, re-checks allowlist edges on load, ledger `result_revision`; ST-28f/g/h |
| R-006 | minor | Suppressed request is unrecorded, and a future `expected_revision` was treated as a normal conflict, so the same request could later commit | new (from R-003 fix) | reflected: `expected_revision > current` → `InvalidExpectedRevision`, zero mutation; ST-21h/i |
| R-007 | minor | Plan said `state_transitioned` fields are #1391-defined, but TASK-1391 plan says state/conflict evidence is consumed from #1392; no payload owner on main | new (ownership inversion) | reflected: payloads owned and frozen by #1392 RED fixtures |
| R-008 | minor | Empty commit (no drafts, no transition) would write a ledger entry with no event range and break strict load | new | reflected: rejected with zero mutation; ST-21l |
| R-009 | minor | Replay returned only the current snapshot, not the transaction's own outcome / event range | new (API gap) | reflected: `CommitResult.transaction`; ST-21m |

Missing TCs also added: concurrent exact retry (ST-21j), create_run retry variants (ST-21k), ledger first-entry / conflict-coverage tamper (ST-28e).

Round note (§7-quater): R-005 is the same class as R-002 (fix incomplete); R-006〜R-009 are new classes created by or exposed through the fix. **Not converged** — C-2 rounds must re-check the idempotency / fold design, not only its wording.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-005 | reflected | (this PR, sweep commit) | |
| R-006 | reflected | (this PR, sweep commit) | |
| R-007 | reflected | (this PR, sweep commit) | |
| R-008 | reflected | (this PR, sweep commit) | |
| R-009 | reflected | (this PR, sweep commit) | |

## Codex consultation on C-3 decision items (2026-09-25)

Read-only consultation (Codex), not a C-2 round. Human selected all four to reflect.

| ID | item | Codex recommendation | disposition |
|---|---|---|---|
| R-010 | [P1] no-WAL single snapshot | adopt conditionally: add size bound, performance threshold, per-OS durability definition | reflected: Durability definition / Size and cost bound; ST-30〜32 |
| R-011 | [P2] trusted `runtime_root` | allow inside the primitive, but state CAS holds only within one root; common-dir resolver + linked-worktree test before the first production adapter | reflected: CAS guarantee scope |
| R-012 | initial state | keep `PLAN_VERIFYING`; keep `PLANNING` in canon, add its edge in a later planning slice | reflected: Initial state and PLANNING |
| R-013 | C-2 rounds | 2 fixed rounds are not enough; at least 2, until no new class; next round compares the model with alternatives | reflected: INDEX / todo |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-010 | reflected | (this PR, follow-up commit) | bound values provisional |
| R-011 | reflected | (this PR, follow-up commit) | |
| R-012 | reflected | (this PR, follow-up commit) | |
| R-013 | reflected | (this PR, follow-up commit) | |

## Requests from #1393 (PR #1407 comments, 2026-09-25)

Cross-PR requests from #1407's adversarial reviews (R3 / Rev2-R1〜R3). Not a C-2 round.

| ID | request | disposition |
|---|---|---|
| R-014 | derive the transition from `(lifecycle_state, action)`; reject a mismatching `transition` and a bare Decision-bound edge; re-check on load | reflected: Decision-bound transitions (checks 3〜5); ST-35〜38 |
| R-015 | reject when `decided_in_state` differs from snapshot `lifecycle_state` | reflected: check 1; ST-33 |
| R-016 | `decision_made` must be assigned `event_seq == input_last_event_seq + 1` (replaces the withdrawn `expected_last_event_seq` argument); re-check on load | reflected: check 2; ST-34 / 34a |

Open dependency: #1391 must freeze the `decision_made` payload keys (`decided_in_state`, `action`, `outcome`, `input_last_event_seq`) before RED fixtures.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-014 | reflected | (this PR, #1407-requests commit) | |
| R-015 | reflected | (this PR, #1407-requests commit) | |
| R-016 | reflected | (this PR, #1407-requests commit) | |

## C-2 round 1 (2026-09-25 / reviewed head `2f64beb0`)

Two lanes per `review-principles.md` §7-bis. Design lane run twice: Codex `gpt-5.6-sol` and Codex `gpt-6-sol` (model confirmed from the Codex rollout log, not from the report). Codebase lane: independent Claude agent. Key codebase claims were re-checked against files (main has 0 `validate_append`; #1402 `run_event.py` has `state_conflict_recorded` and no `state_transitioned`; #1402 `run_state.py` is multi-file + journal with plain `os.fsync` and WAITING_* / self edges).

Verdict: **fix needed; not converged** (new classes R-018 / R-020 / R-022).

| ID | lane | severity | finding | disposition |
|---|---|---|---|---|
| R-017 | design (both models) | major | Model A stores derived state and ledger aggregates and re-derives them on every load; R-002 → R-005 was the same class. Both models recommend model B (store only events + #1392 transaction envelope, derive state / index) with the same single-file atomic replace. B conflicts with canon §4 (CAS writes `new_state`) and pbi-input (single snapshot incl. RunState), so **B requires a canon revision** | **Human decision (C-3)** — not changed by the plan author |
| R-018 | design (both models) | major | A fixed `TERMINAL_RESERVE` does not prove a terminal Decision fits | reflected: reserve derived from `MAX_DECISION_EVENT_BYTES`; guarantee not claimed until #1391/#1393 bound the payload; ST-30c |
| R-019 | design (gpt-6-sol) | major | Boundary between replay and canon §4 "mismatch -> STATE_CONFLICT" undefined | reflected: replay = re-delivery for the same transaction_id + digest only; everything else stale is STATE_CONFLICT |
| R-020 | design (gpt-5.6-sol) | major | `request_digest` is not re-derivable from stored data, so a consistent-looking ledger replacement is undetectable | open: disappears under model B (envelope stores the request identity with its events); under A needs the canonical request stored with the entry. Depends on R-017 |
| R-021 | design (gpt-5.6-sol) | major | Owner boundary of a B-style transaction envelope vs #1391 RunEvent is undefined | open: depends on R-017 |
| R-022 | codebase | major | #1391 implementation exists only in PR #1402; its closed `EVENT_PAYLOAD_KEYS` has no `state_transitioned` (name there: `state_conflict_recorded`) | reflected: "consumable" preflight now requires the #1391 API on main and either the state event types or an extension point |
| R-023 | codebase | major | #1402 `run_state.py` already implements #1392 with a different model (multi-file + journal, plain fsync, WAITING_* / self edges) | **Human decision (C-3)**: replace or exclude #1402's run_state |
| R-024 | codebase | major | No re-open + dev/ino check after flock (TASK-1025 had `runtime_path_changed`) | reflected: Locking; ST-39 |
| R-025 | codebase | major | #1393 requests not in plan at `2f64beb0` | already reflected in `77d7802d` (R-014〜R-016) |
| R-026 | codebase | minor | TA number collisions (main ta-88; open PRs ta-88〜91; sweep reserves 92〜93) | reflected: ta-94 or later |
| R-027 | codebase | minor | `scripts/ai-loop-v2/` is outside ta-70 / exec-boundary scans, so ST-25/26 would pass vacuously | reflected: Implementation placement and static coverage (positive control required) |
| R-028 | codebase | minor | temp file naming undefined | reflected: fixed `<run-id>.json.tmp`, other siblings rejected; ST-40 |

Info (not reflected): TA-87 fixture on main models state per event with a REPAIRING self edge and +1 revision on terminal decision — hand over to #1395. `F_FULLFSYNC` succeeded on this machine (APFS) for file and directory.

Round note (§7-quater): the design lane in two independent models reached the same verdict (move to B), and the codebase lane found a competing implementation of this slice. The next round should not start until the Human decides R-017 / R-023, because both change what is being reviewed.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-017 | human-decision | — | canon §4 / pbi-input revision if B |
| R-018 | reflected | (C-2 R1 commit) | |
| R-019 | reflected | (C-2 R1 commit) | |
| R-020 | open | — | depends on R-017 |
| R-021 | open | — | depends on R-017 |
| R-022 | reflected | (C-2 R1 commit) | |
| R-023 | human-decision | — | |
| R-024 | reflected | (C-2 R1 commit) | |
| R-025 | reflected | `77d7802d` | |
| R-026 | reflected | (C-2 R1 commit) | |
| R-027 | reflected | (C-2 R1 commit) | |
| R-028 | reflected | (C-2 R1 commit) | |

## Human decisions on C-2 R1 (2026-09-25)

| ID | decision | reflected |
|---|---|---|
| R-017 | **model B** | plan: Snapshot / Transaction identity / create_run / commit / Revision conflict / Strict loading / Integration API / Tests; test-cases ST-28c〜e, 28h, 28i, 41; pbi-input Key design decision (revision note); canon `artifact-responsibilities.md` §4 (RunState is logical; CAS may be realised by an appended transition event; replay is not a CAS retry) |
| R-023 | **exclude `run_state.py` from #1402**; #1406 is the owner of RunState persistence and #1402 consumes the #1392 API | plan: Implementation placement; request posted to PR #1402 |

Status updates (append-only):

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-017 | reflected | (model B commit) | canon §4 revised in this PR |
| R-020 | reflected | (model B commit) | digest of commit/create envelopes recomputed from stored events; conflict digest carried in the #1392-owned payload (tampering changes only the zero-mutation answer); ST-28i |
| R-021 | reflected | (model B commit) | envelope = #1392 metadata, RunEvent = #1391 type, no key crosses; ST-41 |
| R-023 | reflected | (model B commit) | |

C-2 round 2 reviews the model-B plan (§7-quater: is the fix effective / did it create new holes / did fail-closed break the normal path), including the new dependency that #1391 `finalize_event` adds only a closed set of binding keys.

## C-2 round 2 (2026-09-25 / reviewed head `47b7927f`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent (diff `2f64beb0..47b7927f`, model-A remnant grep, TC ↔ rule mapping). Key claims re-checked against files (canon fixture row still distinguished no transaction id; create digest included the unstored `initial_state`; `transition` check was one-directional).

Verdict: **fix needed; not converged** — new classes R-032 / R-033 / R-034 / R-035 and the conflict-digest response variance (R-029). The idempotency layer has produced a new class every round (R-001 → R-006〜R-009 → R-020 → R-029 / R-035), so the Human was asked to narrow it.

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-029 | design | major | conflict digest cannot be re-derived, so the same request can get a different answer after tampering | new | **Human decision: conflicts are outside idempotency.** Replay only for committed create / commit; a conflicted id gets a live RevisionConflict, no digest kept |
| R-030 | both | major | conflict envelope vs payload not cross-checked; `transition` checked one way only; create / conflict `expected_revision` undefined | R-017 fix incomplete | reflected: numbers only in the payload, envelope fields null per kind, `transition` iff trailing `state_transitioned`, conflict consistency on load; ST-28j / 28k |
| R-031 | adversarial | major | renaming an events-only envelope's `transaction_id` (snapshot_ref recomputed) lets the original request append again; "cannot append twice" claim was wrong | R-020 fix incomplete | reflected: claim withdrawn; Trust limit stated (unkeyed hash, hostile writer out of scope); ST-28i narrowed to corruption |
| R-032 | design | major | conflict evidence consumes the terminal reserve | new | reflected: conflicts recorded only outside the reserve, else `suppressed`; ST-30d |
| R-033 | adversarial | minor | states that accept `stop` undefined; a Run at the reserve in EXECUTING cannot terminate | new | reflected: guarantee scoped to Decision states; #1395 budget must stop earlier; residual in handoff; ST-30a pinned to VERIFYING |
| R-034 | adversarial | major | `plan_hash` cannot change but `REPLANNING -> PLAN_VERIFYING` is allowed, so a new Plan is rejected | new | **Human decision: allow one re-binding `plan_contract_bound` while REPLANNING**; ST-43 / 43a; #1391 dependency |
| R-035 | adversarial | major | digest input set ≠ recomputable set (`initial_state` unstored, trailing `state_transitioned` not excluded, #1391 canonicalization may change drafts) → legitimate retries get `TransactionIdReuse` | new | reflected: digest over recomputable data only, no `initial_state` input, trailing transition excluded, drafts with binding keys rejected, Preflight `strip(finalize(d)) == d`; ST-21e / 21e2 / 42 |
| R-036 | adversarial | major/minor | canon fixture row contradicts the revised §4; ST-41 recursive check would reject valid conflicts; model-A remnants in INDEX / current-state / review-self / todo | R-019 fix incomplete / cleanup | reflected: canon fixture rows split (new id → STATE_CONFLICT / same request → replay / conflicted id → live conflict); ST-41 top-level only; remnants cleaned |

Info (not reflected): `resumed_from_run_id?` in pbi-input has no deriving event under B (to be defined by the waiting/resume or Replan-as-new-Run slice). Cost: B recomputes digests on load; compute lazily for the looked-up id only (performance fixture decides).

Round note (§7-quater): not converged. R3 should check that the narrowed idempotency and the re-binding rule are effective and create no new hole; if R3 again finds a new class in the idempotency layer, the next step is to drop idempotency from the first slice (the third option offered to the Human).

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-029 | reflected | (C-2 R2 commit) | Human decision |
| R-030 | reflected | (C-2 R2 commit) | |
| R-031 | reflected | (C-2 R2 commit) | residual, documented |
| R-032 | reflected | (C-2 R2 commit) | |
| R-033 | reflected | (C-2 R2 commit) | residual for #1395 |
| R-034 | reflected | (C-2 R2 commit) | Human decision; #1391 dependency |
| R-035 | reflected | (C-2 R2 commit) | #1391 dependency |
| R-036 | reflected | (C-2 R2 commit) | |

## C-2 round 3 (2026-09-25 / reviewed head `2d2cdc78`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent (R2 fixes traced with concrete input sequences, TC ↔ rule mapping). Key claims re-checked against files (create_run had no 2c; TASK-1391 plan checks binding continuity and invalidates on binding mismatch; canon :94 vs :109; stale ST-28b / 28h references).

Verdict: **fix needed; not converged.** New classes in the idempotency layer again (R-037 / R-038), in re-binding (R-043) and in draft injection (R-039). Per the R2 round note the Human was offered "drop idempotency from the first slice"; the Human chose to **keep it and close by specification**, and to **ask #1391 for re-binding support**.

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-037 | both | major | "different body under a conflicted id → `TransactionIdReuse`" needs a digest that R-029 removed | new (from the R-029 fix) | reflected: a conflicted id always gets the live conflict, body not examined; ST-21d2 |
| R-038 | adversarial | major | create path lacked the binding-key rejection and the location of binding keys / depth of strip was undefined → false replay for a different `plan_hash` | new (R-035 fix incomplete on create) | reflected: create step 0, binding keys top level only, strip top level only; ST-21f2 |
| R-039 | adversarial | major | caller drafts of #1392-owned types accepted; load's iff check looked only at the last event | new | reflected: commit step 2d; `state_transitioned` only as the last event of a commit envelope; ST-44 / 44a |
| R-040 | design | minor | commit step 5 bound one context for the whole transaction, so events after a re-binding would carry the old binding | R-034 fix incomplete | reflected: per-event binding from the fold |
| R-041 | adversarial | major | "terminal Decision only in Decision states" was not one of the checks | R-033 fix incomplete | reflected: Decision-bound check 6; ST-45 |
| R-042 | adversarial | minor | a stale `state_conflict` between input and Decision rejects the legitimate Decision | new (residual) | reflected as residual (intended strictness, bounded by the per-revision cap); ST-46 |
| R-043 | adversarial | major | re-binding conflicts with #1391 binding continuity and "binding mismatch -> invalid"; #1391 has no Lifecycle State | new | **Human decision: ask #1391** to treat re-binding as a segment boundary; #1392 checks the state condition; Preflight stops exec until then; ST-43b |
| R-044 | adversarial | major | canon principle "CAS failure is recorded" vs four non-recording paths | R-036 fix incomplete | reflected: canon principle lists the four exceptions |
| R-045 | adversarial | minor | stale references to removed ST-28b / 28h | cleanup | reflected in plan (review-self's older section is superseded by the later C-1 section) |

Round note (§7-quater): the idempotency layer produced a new class in every round (R1 → R3). The Human kept it; the next round must say explicitly whether that layer produced a new class again.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-037 | reflected | (C-2 R3 commit) | |
| R-038 | reflected | (C-2 R3 commit) | |
| R-039 | reflected | (C-2 R3 commit) | |
| R-040 | reflected | (C-2 R3 commit) | |
| R-041 | reflected | (C-2 R3 commit) | |
| R-042 | reflected | (C-2 R3 commit) | residual |
| R-043 | reflected | (C-2 R3 commit) | Human decision; request to #1391 |
| R-044 | reflected | (C-2 R3 commit) | canon |
| R-045 | reflected | (C-2 R3 commit) | |

## C-2 round 4 (2026-09-25 / reviewed head `bea4a94c`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent. Key claims re-checked against files (`create_run` had no `run_id` / binding arguments; TASK-1391 EventDraft carries no binding and `finalize_event` takes `bound_context`; plan:101 claimed an ahead request could never commit).

Verdict: **fix needed; not converged.** Both lanes: **new class in the idempotency layer = Yes** — the fourth round in a row. Per the R3 round note the Human was offered "drop idempotency from the first slice" again and chose it.

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-046 | both | major | idempotency layer: conflicted id used by `create_run` has no defined answer (design); binding values are neither inputs nor in the digest, so a create with only `plan_hash` changed gets `replayed=true` (adversarial) | new (4th round) | **Human decision: remove idempotency from the first slice** (`transaction_id`, replay, digest, conflicted set, and the related ST-21a〜m / 21d2 / 21e2 / 21f2 / 42 withdrawn) |
| R-047 | adversarial | critical | no channel to supply `run_id` and binding values: the API had no arguments and R-038 closed the draft channel; Replan (R-034 / R-040) could never succeed | new (from the R-038 fix) | reflected: `create_run(run_id, binding, ...)`, `commit(..., rebinding=...)`; drafts never carry binding keys; ST-21n〜p / 43 |
| R-048 | adversarial | major | "an `InvalidExpectedRevision` request can never commit later" was false | R-006 wording | reflected: an ahead request is an ordinary CAS once the store catches up; ST-21i |
| R-049 | organizer (found while applying R-046) | critical | without idempotency, a revision-only CAS lets an **events-only** commit be resent and applied twice (the original R-001), because the revision changes only on transitions | new (from the R-046 decision) | **Human decision: CAS on revision + `position`** (number of create / commit envelopes; conflicts not counted); ST-21b / 21q / 21r; canon §4 principle and fixture rows |
| R-050 | adversarial | major | ST-07 / ST-28d had no re-binding exception and contradicted ST-43 | R-034 fix incomplete | reflected |
| R-051 | adversarial | major | canon's non-recording exceptions missed one path | R-044 fix incomplete | reflected: canon lists 3 exceptions after idempotency removal (cap / reserve / after terminal); `InvalidExpectedRevision` is not a CAS failure |
| R-052 | adversarial | minor | create path lacked TCs for envelope-key rejection and #1392-owned types | TC gap | reflected: ST-21n / ST-44 cover create |
| R-053 | design | minor | create with a conflicted id | obsolete | withdrawn with R-046 |

Round note (§7-quater): the layer that produced a new class in every round is gone. R5 must check that removing it did not reopen R-001-type duplicates (R-049) or create new ones, and that the binding arguments are consistent with #1391.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-046 | reflected | (C-2 R4 commit) | Human decision |
| R-047 | reflected | (C-2 R4 commit) | |
| R-048 | reflected | (C-2 R4 commit) | |
| R-049 | reflected | (C-2 R4 commit) | Human decision |
| R-050 | reflected | (C-2 R4 commit) | |
| R-051 | reflected | (C-2 R4 commit) | canon |
| R-052 | reflected | (C-2 R4 commit) | |
| R-053 | withdrawn | — | obsolete after R-046 |

## C-2 round 5 (2026-09-25〜28 / reviewed head `d01fcbeb`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent (duplicate-commit input sequences, remnant grep, TC ↔ rule mapping). Both lanes: the same-token resend path no longer duplicates (non-transition / transition / terminal / re-binding / create / concurrent conflict / crash after replace / OS crash between replace and dir fsync).

Verdict: **fix needed; not converged** — new classes R-054 / R-055 / R-056 / R-057, **all closed by specification** (no design change).

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-054 | adversarial | major | a caller that lost a response and resends with a re-read token can apply the same content twice; with several writers it cannot tell whether its commit landed | new (exposed by R-046) | **Human decision: single-writer premise** for recovery; landed check `position == expected_position + 1` with a `commit` envelope; written into plan / canon §4 / #1395 handoff; ST-21s |
| R-055 | adversarial | minor | stale / ahead not a partition for a 2-component token; (R+1, P−1) recorded as a conflict makes the Run unloadable | new (from R-049) | reflected: classify ahead first; ST-21h |
| R-056 | adversarial | minor | conflict cap counted per revision stops recording during long non-transition runs | new (from R-049) | reflected: cap per position; ST-21g / 21g2 |
| R-057 | design | major | reserve judged before appending; a commit can straddle into the reserve | new | reflected: judged after appending for commits and conflicts; ST-30e |
| R-058 | both | major / minor | review-self / current-state / INDEX still described idempotency; taxonomy STATE_CONFLICT said "revision CAS" only | remnant | reflected: C-1 re-run supersedes R-10 / R-13 / R-14; current-state / INDEX updated; taxonomy revised |
| R-059 | adversarial | minor | `bound_context` contents unspecified; no TC for payload binding vs argument; ST-28a / 06 / 07 had no executable input; ST-01〜03 used a revision-only token | TC / wording | reflected: `bound_context` defined; ST-21t; ST-06 / 07 / 28a reworked; ST-01〜03 use the 2-component token |

Round note (§7-quater): the idempotency layer is gone; R5's new classes come from the 2-component token and the lost-response path and were closable by specification. R6 checks whether the specification closes them and creates no new class.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-054 | reflected | (C-2 R5 commit) | Human decision |
| R-055 | reflected | (C-2 R5 commit) | |
| R-056 | reflected | (C-2 R5 commit) | |
| R-057 | reflected | (C-2 R5 commit) | |
| R-058 | reflected | (C-2 R5 commit) | canon taxonomy |
| R-059 | reflected | (C-2 R5 commit) | |

## C-2 round 6 (2026-09-28 / reviewed head `df4abb13`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent. Both lanes confirmed R-055 / R-056 / R-057 effective on concrete input sequences.

Verdict: **fix needed; not converged.** The R-054 landed-check rule (added in R5) produced three new classes at once; the Human was asked whether to keep narrowing it or move recovery out of #1392.

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-060 | both | major | the landed check misidentifies the request: one writer can have several in-flight requests; "the envelope at that position" is ambiguous across conflict envelopes (re-send after a conflict leads to a double commit); `kind` / position are not in the public API; a caller crash loses `expected_position` | new ×3 (from R-054) | **Human decision: drop the landed-check rule.** #1392 guarantees only "same token never applies twice"; recovery is a #1395 contract — discard the in-flight request, `load_run`, derive the next action from the stream. ST-21s withdrawn; canon §4 revised |
| R-061 | adversarial | major | `load_run` could return a replaced but not yet directory-flushed snapshot; a caller could act on it and lose it to an OS crash; this also broke "an ahead token cannot come from a correct caller" | new | reflected: Durable read (lock + directory flush before returning, fail closed); ST-19a |
| R-062 | both | minor | remnant "per-revision cap" wording | R-056 fix incomplete | reflected |
| R-063 | adversarial | minor | "any other sibling" could reject other Runs' files in the same `runtime_root` | new | reflected: limited to this Run's `<safe-run-id>.` prefix; ST-40 |
| R-064 | adversarial | minor | ST-21i used a revision-only token; no TC for "terminal decision is the last event" | TC gap | reflected: ST-21i; ST-23c |

Round note (§7-quater): the idempotency layer (R1〜R4) and the landed-check rule (R5〜R6) each produced new classes every round; both are now out of #1392. R7 checks that the remaining guarantee (same-token CAS, durable read) holds and that the #1395 contract is stated precisely enough to hand over.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-060 | reflected | (C-2 R6 commit) | Human decision; #1395 handoff |
| R-061 | reflected | (C-2 R6 commit) | canon |
| R-062 | reflected | (C-2 R6 commit) | |
| R-063 | reflected | (C-2 R6 commit) | |
| R-064 | reflected | (C-2 R6 commit) | |

## C-2 round 7 (2026-09-28 / reviewed head `f1104ee8`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent. Both lanes: the two remaining guarantees (same token never applies twice; reads return only durable snapshots) held on every input sequence tried (lost response landed / not landed, interleaved commit or conflict, late landing of a discarded request, lost Decision response, caller crash).

Verdict: **fix needed; not converged** — new classes, all in the #1395 recovery contract wording and non-functional limits, **all closed by specification** (no design decision required).

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-065 | both | major | "re-derive after an error" applied to every error loops forever on deterministic rejections (e.g. `SnapshotCapacityExceeded` at the bound in EXECUTING) | new | reflected: outcomes split into re-derive (lost response, own crash, STATE_CONFLICT, RunAlreadyExists, RuntimeBusy; bounded by `MAX_REDERIVE_PER_POSITION`) and stop (validation, capacity, InvalidExpectedRevision, runtime / durability errors); canon §4 |
| R-066 | design | major | before the first create there is no stream to re-derive from; `load_run` on an absent Run was undefined | new | reflected: `RunNotFound` → derive `create_run`; ST-01a |
| R-067 | adversarial | minor | result of a directory-flush failure after replace was undefined; ST-31 expected "old snapshot intact" for it; a later flush success can be false on Linux | new | reflected: flush-failure-by-step table, `DurabilityUnknown` in the stop class, residual stated; ST-31 / 31a |
| R-068 | both | minor | Durable read serialises readers, lock wait unbounded, no load latency fixture, read-only root behaviour undefined | new (non-functional side of R-061) | reflected: `LOCK_WAIT_TIMEOUT` / `RuntimeBusy`, load latency in the performance fixture, writable root required; ST-32a / 47 / 47a |
| R-069 | adversarial | minor | "can never commit again" lacked "with the same token" (test-cases invariant, pbi-input) | R-060 wording | reflected |
| R-070 | adversarial | minor / info | TC gaps (run_id vs file name, lock symlink, UTF-8 / schema_version, initial `PLAN_VERIFYING`); ST-46 asserted #1395 behaviour; external side effects not in the stream can repeat on re-derivation | TC gap / residual | reflected: ST-01 / 14a / 16a / 17a; ST-46 limited to #1392; side-effect residual in the handoff contract |

Round note (§7-quater): the core guarantees were not broken in R7; the new classes are in the boundary contract with #1395 and in non-functional limits. R8 checks whether the specification closes them without a new class.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-065 | reflected | (C-2 R7 commit) | canon |
| R-066 | reflected | (C-2 R7 commit) | |
| R-067 | reflected | (C-2 R7 commit) | residual |
| R-068 | reflected | (C-2 R7 commit) | |
| R-069 | reflected | (C-2 R7 commit) | |
| R-070 | reflected | (C-2 R7 commit) | residual |

## C-2 round 8 (2026-09-28 / reviewed head `6bbdfeea`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent. **Split verdict**: design lane "converged, no new class"; adversarial lane "one new class". The organizer checked the adversarial claim against the file: plan.md:101 derived `create_run` on every `RunNotFound`, so the class is real (created by the R-066 fix). Both lanes: the two core guarantees still held.

Verdict: **fix needed; not converged.** Three findings share one cause — "stopped", "durability unknown" and "this Run existed" could not survive a restart. The Human decided where to keep them.

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-071 | organizer (common cause) | — | stop / unknown-durability / observed-Run states had no durable home | — | **Human decision: #1392 halt marker** `<run-id>.halt` (lock, flush, replace; `RunHalted` for every call until a Human removes it; `halt_run` API) |
| R-072 | adversarial | major | #1392 outcomes not all classified (strict-load reject, load flush failure, ENOSPC, terminal stale, unexpected exception, create flush failure); no default row | R-065 fix incomplete | reflected: closed outcome set with names; default stop row; ST-49 |
| R-073 | adversarial | major | `RunNotFound` always derived `create_run`, so a deleted snapshot or a wrong root restarts the Run from scratch | new (from R-066) | reflected: create only for a run_id #1395 just issued and never loaded; otherwise `halt_run(RUN_MISSING)`; ST-48b |
| R-074 | both | minor | `RuntimeBusy` counted with the per-position re-derive limit, which cannot count before a position is read | R-065 / R-068 fix incomplete | reflected: retry the same call, `MAX_BUSY_RETRIES` per call, then halt |
| R-075 | both | major | after `DurabilityUnknown`, a later `load_run` whose flush succeeds returned the snapshot although a later success is not proof | R-067 fix incomplete | reflected: #1392 writes the `DURABILITY_UNKNOWN` marker before returning; guarantee reworded "durable unless a halt marker says otherwise"; ST-48a |
| R-076 | adversarial | minor | canon §4 recovery paragraph contradicted itself and differed from the plan's list; stopped state not persisted outside Decision states; TC gaps (unknown `kind`, create `RuntimeBusy`, error names in ST-19a / 30b / 40) | R-060 wording / R-033 | reflected: canon paragraph rewritten, halt principle added; TCs updated |

Residual threat model proposed by the design lane (recorded for C-3): protected — double commit with the same token within one `runtime_root` (#1392 lock + revision/position CAS), flush before a success response (#1392); not protected — split-brain across roots, a writer who can replace the snapshot, devices that ignore flush; recovery and external side effects — #1395 re-derivation and intent / receipt contract.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-071 | reflected | (C-2 R8 commit) | Human decision |
| R-072 | reflected | (C-2 R8 commit) | |
| R-073 | reflected | (C-2 R8 commit) | #1395 handoff |
| R-074 | reflected | (C-2 R8 commit) | |
| R-075 | reflected | (C-2 R8 commit) | canon |
| R-076 | reflected | (C-2 R8 commit) | canon |

## C-2 round 9 (2026-09-28 / reviewed head `e4aaeb91`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent. **Split verdict**: design lane "new class, design change needed"; adversarial lane "converged, no new class" but raised the same crash window as a major needing either a residual or a design change. Guarantee 1 (same token) held in both lanes.

Verdict: **fix needed; not converged.** The crash window between a step-14 failure and a durable halt marker breaks guarantee 2 after a restart (both lanes). The Human chose a design change.

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-077 | both | critical / major | a crash between the replace / failed step 14 and a durable halt marker leaves no marker; after restart a later flush succeeds and an undurable snapshot is returned. Same for a failed `load_run` flush not writing a marker | new (two persistent artifacts, ordering) | **Human decision: pending marker written and flushed before the replace**, resolved on every operation (old ref → remove; otherwise halt with `DURABILITY_UNKNOWN`); `load_run` flush failure also writes the halt marker; ST-19b〜d, ST-48c |
| R-078 | both | major / minor | marker presence undefined for corrupt content, symlinks, leftover `.halt.tmp` | new (marker input surface) | reflected: presence by `lstat` on the entry names; unparseable → reason `UNREADABLE`; ST-48e |
| R-079 | adversarial | minor | marker checked after the lock only for `load_run`; a `halt_run` could slip in before a commit | new | reflected: every operation checks after taking the lock; ST-48f |
| R-080 | both | major / minor | `halt_run` outcomes not in the closed set; a busy `halt_run` left the stop unpersisted; recursion through the stop row; sibling rejection could block `halt_run`; `halt_run` missing from Locking | new | reflected: `halt_run` outcomes listed; stopping completes only on success; busy retried; other failures → Human, no auto-resume; exempt from sibling rejection; lock inode check; ST-48d / 48g |
| R-081 | both | major | no defined Human procedure for removing a marker; removing `DURABILITY_UNKNOWN` by deletion alone re-trusts an unproven snapshot | new | reflected: unhalt procedure per reason in plan and handoff; ST-48h |
| R-082 | adversarial | major / minor | "never loaded" was not enough (a create success followed by a crash and a wrong root recreates the Run); `RunNotFound` from `commit` fell only into the default row; todo's #1395 handoff lagged behind R-073 / R-074 | R-073 fix incomplete / wording | reflected: "never successfully created or loaded"; explicit `commit` row; handoff line rewritten to point at the plan table; ST-49a |
| R-083 | adversarial | info | an internal call to the public `halt_run` from inside a locked commit would wait on its own lock | info | reflected implicitly: #1392 writes the marker internally under the held lock (Halt marker bullet) |

Residual threat model (adversarial lane, updated for R-077): protected — same-token double commit within one root; success only after flush; stop / unknown durability / missing Run persist once the marker or pending marker is durable. Not protected — split-brain across roots; tampering or marker deletion by anyone who can write the root; devices ignoring flush; a failure to persist the pending marker itself (then nothing was replaced); durability after a Human removes a marker without following the procedure. Guarantors — #1392 (CAS, flush, markers), #1395 (re-derivation, limits, run_id records, intent / receipt), Human (unhalt), C-4 review.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-077 | reflected | (C-2 R9 commit) | Human decision; canon |
| R-078 | reflected | (C-2 R9 commit) | |
| R-079 | reflected | (C-2 R9 commit) | |
| R-080 | reflected | (C-2 R9 commit) | handoff |
| R-081 | reflected | (C-2 R9 commit) | handoff |
| R-082 | reflected | (C-2 R9 commit) | handoff |
| R-083 | reflected | (C-2 R9 commit) | info |

## C-2 round 10 (2026-09-28 / reviewed head `ca9f1c65`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent. **Split verdict**: design lane "one new class, closed by specification"; adversarial lane "converged, no new class; five fix leaks, closed by specification". **Both lanes: no design change needed.** The adversarial lane attacked every pending-marker stage (tmp write, pending replace, pending flush, snapshot replace, step 14, pending removal, removal flush, OS crash in each) and found no path that breaks guarantee 1 or 2.

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-084 | adversarial | major | the unhalt procedure did not remove a leftover new-ref pending marker, so a correctly unhalted Run halted again; `halt_run` resolving a pending marker could return `RunHalted`, outside its outcome set | R-077 / R-081 / R-080 fix incomplete | reflected: procedure removes `.pending` / `.pending.tmp`; `halt_run` never resolves pending; ST-48i / 48j / 48k |
| R-085 | design | major | results of a failed directory flush after pending removal, and while resolving an old-ref pending, were undefined | new (stages added by R-077), closed by specification | reflected: removal-flush failure still returns success (commit durable; a reappearing pending halts conservatively); resolve-flush failure → `RuntimeUnwritable`, do not proceed; ST-18b / 19e |
| R-086 | adversarial | minor | pending was specified only for commit / create, not for conflict recording | R-077 scope | reflected: every replace path; ST-18d |
| R-087 | adversarial | minor | a leftover `.pending.tmp` alone was undefined (treating it as halt would contradict ST-18) | R-078 type | reflected: pre-replace residue, removed under the lock; ST-18 |
| R-088 | adversarial | minor | fault-injection labels and the fault-matrix invariant predated pending (no halt outcome); ST-21e contradicted ST-19b | stale TCs | reflected: labels per pending stage; invariant allows `RunHalted`; ST-21e split |
| R-089 | organizer (from the adversarial lane's info) | — | with pending on every replace path, `load_run`'s own directory flush became redundant, and its transient failure halted a healthy Run | simplification | **organizer decision (reversible)**: `load_run` no longer flushes; the pending marker carries the guarantee; ST-19a updated; canon wording updated |

Residual threat model (adversarial lane): protected — same-token double commit within one root; success only after flush; every crash between a replace and its durable flush halts via the pending marker; stop / unknown durability / missing Run persist once the marker is durable. Not protected — split-brain across roots; marker deletion or snapshot tampering by anyone who can write the root; devices ignoring flush or power loss beyond what flush guarantees; failure to persist the pending marker itself (then nothing was replaced); durability after a Human removes markers without the procedure; #1395 counters reset by crashes; external side effects not recorded in the stream. Guarantors — #1392 (CAS, flush, two markers), #1395 (re-derivation, limits, run_id records, intent / receipt), Human (unhalt), C-4 review.

Round note (§7-quater): the class found in this round (R-085) is a result-definition gap at a stage R-077 added, closed by specification; the adversarial lane found no new class. R11 checks whether this round's specification introduces anything new.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-084 | reflected | (C-2 R10 commit) | handoff |
| R-085 | reflected | (C-2 R10 commit) | |
| R-086 | reflected | (C-2 R10 commit) | |
| R-087 | reflected | (C-2 R10 commit) | |
| R-088 | reflected | (C-2 R10 commit) | |
| R-089 | reflected | (C-2 R10 commit) | organizer decision; canon |

## C-2 round 11 (2026-09-28 / reviewed head `5b918dcf`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent. **Split verdict**: design lane "converged, no new class"; adversarial lane "one new class, closed by specification". Both: no design change needed; R-084〜R-089 effective within a Run; R-089 (no `load_run` flush) breaks no guarantee within a Run.

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-090 | adversarial | major | all Runs share the `runtime_root` directory inode while locks are per Run; another Run's directory flush can consume this Run's writeback error, so this Run's step 14 (on a freshly opened descriptor) can succeed and an answered commit can silently roll back after an OS crash | new (durability signal crossing the lock boundary) | **Human decision: one directory descriptor per call**, opened before the first mutation and used for every directory flush in the call (Linux ≥ 4.13 reports to every descriptor open at error time); other platforms: residual; ST-50 |
| R-091 | adversarial | minor | result undefined when writing the halt marker fails while resolving a new-ref pending marker; no unhalt path for "pending without halt" | R-085 type | reflected: return `RunHalted` from the pending marker; unhalt procedure covers pending-only; ST-18e |
| R-092 | adversarial | minor | "`LOCK_WAIT_TIMEOUT` bounds the lock holder" was wrong (it bounds waiters); a hung holder made `halt_run` retry forever | R-080 / R-074 wording | reflected: `MAX_HALT_BUSY_RETRIES`, then Human; ST-48l |
| R-093 | adversarial | minor | Human restore was a replace path without a file flush | R-081 incomplete | reflected: restored files are file-flushed before the directory flush |
| R-094 | both | minor | remnants of the removed `load_run` flush (outcome table, ST-48a, current-state, performance note); ST-39 only for commit | R-089 wording | reflected |

Info (handoff): a kill of the writer between the pending write and step 14 always halts the Run, so #1395 must not interrupt commits with its own timeouts or signals.

Residual threat model (design lane): protected — same-token double commit within one root; durability of snapshots after a success response; no undurable snapshot returned without halting. Not protected — split-brain across roots; marker removal or tampering by anyone who can write the root; devices ignoring flush; external effects not in the stream; cross-Run flush-error consumption on platforms without per-descriptor error reporting (R-090). Guarantors — #1392 (lock, CAS, flush, markers), #1395 (re-derivation and limits), Human (unhalt after verification).

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-090 | reflected | (C-2 R11 commit) | Human decision; residual on other platforms |
| R-091 | reflected | (C-2 R11 commit) | |
| R-092 | reflected | (C-2 R11 commit) | handoff |
| R-093 | reflected | (C-2 R11 commit) | handoff |
| R-094 | reflected | (C-2 R11 commit) | |

## C-2 round 12 (2026-09-28 / reviewed head `ed6da155`)

Lanes: design — Codex `gpt-6-sol` (model confirmed from the rollout log); adversarial — independent Claude agent. **Both lanes: converged, no new failure class.** Remaining findings were fix leaks of known classes (ST-39 type at the root level, R-085 type, R-090 wording), closed by specification.

Process note: the design lane reported that it once searched a Codex memory registry outside the working directory, against the read-only instruction; it states that the result was not used for the review. No files, git or GitHub were written.

| ID | lane | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-095 | adversarial | major | the per-call directory descriptor was not the one used for the lock and for snapshot access, and path-based `os.replace` could follow a replaced root; moving and copying `runtime_root` during a call let two writers commit with the same token and a success be flushed on the wrong inode | ST-39 type (root level) | reflected: one descriptor opened at call start, every access relative to it; after the lock, `lstat(root)` vs `fstat(dirfd)` → `RuntimePathChanged`; later replacement = operator error (residual); ST-39a |
| R-096 | adversarial | minor | "Linux ≥ 4.13 only" conflicted with "fail closed if required semantics are missing"; canon's read guarantee lacked the qualifier | R-090 wording | reflected: per-descriptor reporting is not a required semantic; other platforms supported with a stated residual; canon qualified; availability note (one I/O error can halt all active Runs) |
| R-097 | adversarial | minor | flush failure after removing a lone `.pending.tmp` undefined | R-085 type | reflected: `RuntimeUnwritable`, do not proceed; ST-18g |
| R-098 | adversarial | minor | ST-50 relied on kernel fault injection outside the test scope and covered only commit | TC | reflected: ST-50 is a structural spy test over all paths; kernel injection moved to optional ST-50a |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-095 | reflected | (C-2 R12 commit) | handoff |
| R-096 | reflected | (C-2 R12 commit) | canon |
| R-097 | reflected | (C-2 R12 commit) | |
| R-098 | reflected | (C-2 R12 commit) | |

## C-2 convergence (2026-09-28)

C-2 converged at round 12 by the §7-quater criterion: in R12 neither lane found a new failure class. Twelve rounds, two lanes each (design: Codex `gpt-5.6-sol` in R1, `gpt-6-sol` from R1 onward; adversarial / codebase: independent Claude agents), findings R-017〜R-098. Completeness is **not** claimed; this review is one layer of defence.

The layers that produced new classes round after round were removed or replaced rather than patched further, by Human decision: stored derived state (→ model B, R-017), idempotency (→ removed, CAS on revision + position, R-046 / R-049), the landed-check rule (→ #1395 re-derivation, R-060). Stop / unknown-durability states were given a durable home (halt marker R-071, pending marker R-077).

Residual threat model (for C-3):

- **Protected** (guarantor #1392): no double commit with the same CAS token within one `runtime_root` inode; a success response only after the snapshot and its directory entry are flushed; a snapshot whose durability is unknown is never returned without halting; stop / unknown durability / missing Run persist across restarts once the marker is durable
- **Not protected**: split-brain across different roots; moving or replacing the root during a call (checked once after the lock); anyone who can write the root deleting markers or tampering with snapshots (`snapshot_ref` is unkeyed); devices that ignore flush, and power loss beyond what flush guarantees; cross-Run consumption of a directory flush error on platforms without per-descriptor error reporting (macOS, Linux < 4.13); external side effects not recorded in the stream; loss of a stop if `halt_run` fails and #1395 restarts; #1395 counters reset by crashes
- **Availability costs accepted**: a writer crash between the pending write and a successful step 14 always halts the Run for a Human; one I/O error on the shared directory can halt every concurrently active Run; 5 flushes per commit (performance fixture decides)
- **Other guarantors**: #1395 (re-derivation from the stream, retry limits, durable run_id and intent records, persisting stops via `halt_run`); Human (root operation, unhalt procedure, restore); #1391 (event validation, binding segments, payload bounds — Preflight); C-4 review; implementation-time fault injection (not yet run — this is a plan-level review)

## C-3 preparation revision (2026-10-22 / base `origin/main` `29dbafa9`)

Source: Human-approved revision items (2026-10-21) for the C-3 hand-over, each checked against its primary source before recording. Not a C-2 round; no new failure class is claimed.

| ID | source | severity | finding | disposition |
|---|---|---|---|---|
| R-099 | #1422 Human ruling (2026-10-21, issuecomment-6308427967, by s977043) | major | the plan did not reference the owner freeze: B-3 seq adjacency = #1392 commit/load check (#1391 semantic audit); B-4 decided state and B-5 transition = #1392 commit + historical replay, "unreconstructable history is INCONCLUSIVE, never PASS" | reflected: plan "Decision-bound transitions" cites the ruling and maps checks 1 / 2 / 3 to B-4 / B-3 / B-5 |
| R-100 | #1422 ruling (B-4 / B-5 wording) | major | the plan did not say how a #1392 strict-load failure relates to INCONCLUSIVE | reflected: plan "Strict loading" — `SnapshotInvalid` on load is stricter than INCONCLUSIVE (no Snapshot returned, stop class, never PASS); ST-51 |
| R-101 | `docs/working/TASK-1393/plan.md` I-11 (size bounds incl. `MAX_DECISION_EVENT_BYTES`) and PF-5 (limits agreed with #1391 / #1392 before exec) | minor | "Size and cost bound" said "#1391 / #1393 must bound the `decision_made` payload" without pointing at the place #1393 now does so | reflected: dependency rewritten to reference I-11 / PF-5 |
| R-102 | #1422 ruling | minor | the source line of "Decision-bound transitions" cited only PR #1407 comments | reflected: the #1422 ruling is added as an owner source (same edit as R-099) |
| R-103 | Human C-3 pre-decisions P1〜P4 (2026-10-21, all recommended option a) | — | P1: no WAL, single snapshot — approved. P2: CAS limited to one `runtime_root` — approved; a Git common-dir resolver precedes the first production adapter. P3: `MAX_*` fixed by fixtures; `TERMINAL_RESERVE` fixed at the #1393 PF-5 agreement. P4: acceptance of the residual threat model is stated in the handoff | reflected: plan "Current verdict", "CAS guarantee scope", "Size and cost bound"; todo (C-3 item, handoff) |
| R-104 | `gh issue view 1391` (OPEN) and `docs/working/TASK-1391/` on `origin/main` | minor | plan said "TASK-1391 has not frozen them yet" without a dated status | reflected: re-checked 2026-10-22 — #1391 OPEN; TASK-1391 plan present on main (PR #1397) with no `approvals/` (C-3 not done) and no `decision_made` key names |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-099 | reflected | (C-3 preparation commit) | #1422 |
| R-100 | reflected | (C-3 preparation commit) | ST-51 |
| R-101 | reflected | (C-3 preparation commit) | #1393 |
| R-102 | reflected | (C-3 preparation commit) | |
| R-103 | reflected | (C-3 preparation commit) | Human decision; c3.json is Human-issued |
| R-104 | reflected | (C-3 preparation commit) | |

## #1393 PF-5 follow-up (2026-10-23 / base `origin/main` `742f63f6`)

Source: #1393 PF-5 Human decision (2026-10-22), recorded in `docs/working/TASK-1393/review-external.md` R-085〜R-088 and TASK-1393 plan Revision 2.7 (I-11, "Payload size", PF-5 row). Also flagged by `docs/working/TASK-1391/review-external.md` "R-034 前提の照合" (TASK-1392 still said "payload"). Not a C-2 round; no new failure class is claimed.

| ID | source | severity | finding | disposition |
|---|---|---|---|---|
| R-105 | TASK-1393 R-085 (PF-5-1) | major | "Size and cost bound" sized the reserve as `MAX_DECISION_EVENT_BYTES + envelope overhead` and described I-11 as bounding the `decision_made` **payload**; PF-5-1 defines `MAX_DECISION_EVENT_BYTES` as the whole event (envelope and binding keys included) and fixes #1392's envelope overhead at 0 | reflected: `TERMINAL_RESERVE >= 1 event and >= MAX_DECISION_EVENT_BYTES`, bound target = whole event, "agreed at PF-5"; ST-30e names the whole-event maximum; todo Preflight records the agreement |
| R-106 | TASK-1393 R-086 (PF-5-2) | minor | the plan did not say where the constants live | reflected: imported from `scripts/ai-loop-v2/limits.py` (leaf, owner #1393); todo Preflight requires it on main |
| R-107 | TASK-1393 R-087 (PF-5-3) | minor | "until then … not claimed" was conditioned on the PF-5 agreement, which has now happened, while the values are still provisional and the module does not exist yet | reflected: the guarantee is claimed only once `limits.py` exists on main with fixture-fixed values and #1392's reserve fixture derives from it |
| R-108 | TASK-1393 R-088 (PF-5-4) | info | key names `artifact_ref` / `failure_fingerprints` / `verdicts` adopted from #1391 | no change: #1392 reads only `decided_in_state` / `action` / `outcome` / `input_last_event_seq`, none of which is renamed |

Unchanged on purpose: `MAX_EVENTS_PER_RUN` / `MAX_SNAPSHOT_BYTES`, ST-30c (rejection by #1391, not by the capacity check), and the R-033 scope of the guarantee. The plan text changed, so the C-3 `plan_hash` must be re-issued by a Human.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-105 | reflected | (PF-5 follow-up commit) | plan / test-cases / todo |
| R-106 | reflected | (PF-5 follow-up commit) | |
| R-107 | reflected | (PF-5 follow-up commit) | |
| R-108 | no change | — | |

## C-2 Replan B round 1 (2026-12-10 / reviewed head `6c85de21`)

Lanes: design — Codex (codex-rescue); adversarial — independent Claude agent (scratch reproductions under the session scratchpad, no repo writes). Design: major 6 / minor 2. Adversarial: critical 0 / major 4 / minor 5 / info 2. Merged by class below.

| ID | lanes | severity | finding | class | disposition |
|---|---|---|---|---|---|
| R-109 | design 1, adv F8 | major | checkpoint bytes grow (digits, unbounded `validator_ref`) and can push a terminal Decision out of the reserve | reserve-underbudget | reflected: fixed-width checkpoint budgeted at its maximum; ST-30f |
| R-110 | design 2, adv F4 | major | only commit described; create / conflict recording / commit step 7 undefined, conflict keeps O(N) | writer-path-coverage-gap | reflected: every writer uses `append_event` and the same advance rule; ST-32b / 52e cover conflict |
| R-111 | design 3, adv F3 | major | rules-table digest misses code changes; stale checkpoint never refreshed (terminal Runs forever at v3 cost) | stale-validator-identity | reflected: `VALIDATOR_REF` from module bytes + Python version; re-issue on next write; terminal residual stated; ST-52b (2) |
| R-112 | design 4, adv F1 | major | ST-52 "same outcome" impossible for per-event-only rules (ST-41) and `snapshot_ref` differs across files | equivalence-claim-overreach | reflected: ST-52 limited to stream / fold rules with logical comparison; ST-52g for per-event rules |
| R-113 | adv F2, F6 | major | fold reads unvalidated prefix events; `AttributeError` / `UnicodeEncodeError` / non-dict checkpoint escape the closed set | fold-input-trust-shift | reflected: any `Exception` on load → `SnapshotInvalid`; ST-52a / 52c shapes |
| R-114 | design 5, adv F9 | major | API lacks initial state, envelope↔event unit, returned event; ST-52f passes with first-event failure only | incremental-api-contract-gap | reflected: request §8 supplement; ST-52f with later-event failure, byte equality, no temp / pending |
| R-115 | design 6, adv F7 | major / minor | prototype samples drift off the worst tail after the first advancing commit; ×1.7 is not an upper bound | sample-drifts-off-worst-case | reflected: evidence labelled observation / estimate; adversarial fixed-tail measurement (tail 255: load max 0.035 s, commit max 0.076 s) recorded; ST-32b measures each case separately |
| R-116 | design 7, adv F5, F10 | minor | `tx_count = 0` accepts any `prefix_len`; empty / full framing and `snapshot_ref` byte relation ambiguous | non-unique-checkpoint-encoding | reflected: framing bullet; ST-52a negatives and positive controls |
| R-117 | design 8 | minor | ST-52e oracle too weak (any old-or-new-or-halt); §3 B wording superseded | recovery-oracle-weak | reflected: per-point expectations from ST-18 / 19 with exact file comparison |
| R-118 | adv F11 | info | prefix events returned as shared objects | — | reflected: load returns copies; ST-52h |

Crash safety / atomicity / pending marker: no break found by either lane.

### Failure-class ledger (Replan B, append-only)

| class | minimal reproduction | round | fix | why the earlier round could not see it |
|---|---|---|---|---|
| reserve-underbudget | terminal commit at byte bound that advances the checkpoint | R1 | R-109 | first review of B |
| writer-path-coverage-gap | stale CAS conflict at tail K−1 | R1 | R-110 | first review of B |
| stale-validator-identity | validator bug fix in a function body, same rules table | R1 | R-111 | first review of B |
| equivalence-claim-overreach | ST-41 event inside checkpointed prefix | R1 | R-112 | first review of B |
| fold-input-trust-shift | lone surrogate / list payload in prefix | R1 | R-113 | first review of B |
| incremental-api-contract-gap | create with empty stream; second event rejected | R1 | R-114 | first review of B |
| sample-drifts-off-worst-case | K=64 run, commits after the first | R1 | R-115 | first review of B |
| non-unique-checkpoint-encoding | `tx_count=0`, `prefix_len=-5` | R1 | R-116 | first review of B |
| recovery-oracle-weak | unnecessary halt before replace passes ST-52e | R1 | R-117 | first review of B |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-109〜R-118 | reflected | (Replan B C-2 R1 commit) | not converged: 9 new classes |

## C-2 Replan B round 2 (2026-12-10 / reviewed head `fc757ce7`)

Focus (§7-quater): fixes that do not work, holes created by fixes, fail-closed breaking the normal path. Design (Codex): major 3 / minor 1, 2 new classes + 1 repeat. Adversarial (Claude, local measurement `advR2/copycost.py`): major 4 / minor 2, 3 new classes (outcome-misattribution merged into closed-outcome-masks-defects) + 2 repeats.

| ID | lanes | severity | finding | class | new / repeat | disposition |
|---|---|---|---|---|---|---|
| R-119 | design 1 | major | a commit from tail K−1 always advances, so "non-advancing commit at K−1" cannot be measured | sample-drifts-off-worst-case | repeat (R-115) | reflected: non-advancing from one below the advance point; advancing from it; checkpoint asserted per sample |
| R-120 | design 2 | major | envelope-count bound lets multi-event envelopes concentrate per-event work in the tail | tail-workload-undercoverage | new | reflected: advance also on tail events / bytes; ST-32b concentrated-tail fixture |
| R-121 | design 3 | major | per-event non-mutating copies make an M-draft commit O(M·N) under the lock | per-event-state-copy-amplification | new | reflected: one fork per transaction; API request revised |
| R-122 | design 4 | minor | todo RED/GREEN item omitted ST-30f / 52g / 52h | acceptance-checklist-coverage-gap | new | reflected: todo |
| R-123 | adv F1 | major | R-118 copy adds ~37 ms local (~75 ms CI) per load / commit, outside the evidence; commit would exceed 200 ms | fix-cost-outside-evidence | new | reflected: no copy; fresh parse, no cache, so nothing is shared |
| R-124 | adv F2, F6 | major / minor | mapping every `Exception` to `SnapshotInvalid` makes negative tests pass for #1392's own bugs; `MemoryError` / read errors misattributed | closed-outcome-masks-defects | new | reflected: reason codes, `internal_exception` only in ST-52c, `MemoryError` not mapped, narrow try scope |
| R-125 | adv F3, F5 | major / minor | `VALIDATOR_REF` source unspecified (lazy read, sys.path shadowing, .pyc, extra modules); canonical encoder changes | stale-validator-identity | repeat (R-111) | reflected: computed once at import from loaded modules declared by #1391; prefix bytes reused only on matching ref |
| R-126 | adv F4 | major / minor | mixed-version writers on one root thrash the checkpoint; every active Run's first call after upgrade pays v3 cost | validator-identity-thrash | new | reflected: stated residual (mixed versions outside the guarantee), handoff |
| R-127 | adv (note) | info | tail comparison must be anchored at `prefix_len` | — | — | reflected: one sentence |

Ledger additions (append-only):

| class | minimal reproduction | round | fix | why the earlier round could not see it |
|---|---|---|---|---|
| tail-workload-undercoverage | 63 envelopes each holding many events at the byte bound | R2 | R-120 | R1 looked at sample drift within one fixture, not at legal redistributions of the tail |
| per-event-state-copy-amplification | 50-draft commit over a 2,000-ref history | R2 | R-121 | the O(refs) copy allowance was introduced by the R1 fix (R-114) |
| acceptance-checklist-coverage-gap | close the RED/GREEN item with ST-30f / 52g / 52h missing | R2 | R-122 | those STs were added by the R1 fixes |
| fix-cost-outside-evidence | deepcopy of the 9.7 MB stream on each load | R2 | R-123 | the copy was added by the R1 fix (R-118) after the evidence was taken |
| closed-outcome-masks-defects | inject `TypeError` into a B-4 check; negative fixtures still pass | R2 | R-124 | the blanket mapping was introduced by the R1 fix (R-113) |
| validator-identity-thrash | two Python versions writing one root alternately | R2 | R-126 | re-issue on write was introduced by the R1 fix (R-111) |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-119〜R-127 | reflected | (Replan B C-2 R2 commit) | not converged: 6 new classes (5 created by R1 fixes) |

## C-2 Replan B round 3 (2026-12-10 / reviewed head `eb84b064`)

Design (Codex): major 4 / minor 2 — **2 new classes**, 4 repeats. Adversarial (Claude, `advR3/p1.py`, `p2.py`): major 1 / minor 3 / info 2 — **no new class**, all repeats.

| ID | lanes | severity | finding | class | new / repeat | disposition |
|---|---|---|---|---|---|---|
| R-128 | design 1 | major | a #1391 change of `canonical_bytes` / `digest` makes full validation after a ref change reject old snapshots (stop), not just cost time | validator-upgrade-read-incompatibility | new | reflected: stored representation is a #1391 compatibility contract; such changes are schema changes with migration; ST-52k; request §8 point 6 |
| R-129 | design 2 | major | reverting B leaves v4 snapshots unreadable by v3 | rollback-format-incompatibility | new | reflected: rollback only while no non-test root holds v4 (true until the first production adapter); afterwards migration + Human decision |
| R-130 | design 3 | major | `create_run` with a 300 KiB `plan_contract_bound` stays at `tx_count = 0` above the tail byte bound | tail-workload-undercoverage | repeat (R-120) | reflected: create applies the advance rule; ST-32b load after an oversized create |
| R-131 | design 4, adv F1 | major | per-event stage missing from the mapped phases; unhashable `event_type` raises raw `TypeError`; stages not distinguishable from #1391 errors | closed-outcome-masks-defects | repeat (R-124) | reflected: per-event stage mapped; `.stage` requested from #1391; ST-52c tail shapes; ST-52i injection fixture separate |
| R-132 | design 5 | minor | §8 code example and test point 3 still describe the non-mutating API | incremental-api-contract-gap | repeat (R-114) | reflected: §8 rewritten consistently |
| R-133 | design 6 | minor | `tx_count` / `prefix_len` pointing at different envelope boundaries not a required fixture | acceptance-checklist-coverage-gap | repeat (R-122) | reflected: ST-52j |
| R-134 | adv F2, F6 | minor / info | source hashing misses unchecked-hash `.pyc`, sourceless install, patch-level Python; module list completeness; reload | stale-validator-identity | repeat (R-125) | reflected: code objects + full `sys.version`; transitive-closure test; reload out of guarantee |
| R-135 | adv F3 | minor | ST-52h passes by construction | recovery-oracle-weak | repeat | reflected: labelled regression guard; commit result included |
| R-136 | adv F4 | minor | "one below the advance point" undefined with three axes | sample-drifts-off-worst-case | repeat (R-119) | reflected: per-axis worst tail |
| R-137 | adv F5 | info | the fork protects nothing (state discarded per call) | fix-cost-outside-evidence | repeat (R-123) | reflected: no copy, no fork |

Ledger additions (append-only):

| class | minimal reproduction | round | fix | why the earlier round could not see it |
|---|---|---|---|---|
| validator-upgrade-read-incompatibility | old snapshot with non-ASCII `evidence_ref`, #1391 changes escaping | R3 | R-128 | R1 / R2 treated a ref change as a cost (R-111 / R-126); R3 asked whether full validation can *fail* on old data |
| rollback-format-incompatibility | revert B after a v4 write on the same root | R3 | R-129 | R1 / R2 reviewed forward paths only; the rollback line in todo was not examined |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-128〜R-137 | reflected | (Replan B C-2 R3 commit) | design lane: 2 new classes (not converged); adversarial lane: none |

## C-2 Replan B round 4 (2026-12-10 / reviewed head `b0569b2c`)

Design (Codex): major 5 / minor 1 — 1 new class (conditional hypothesis), 5 repeats. Adversarial (Claude, `advR4/h.py`): major 2 / minor 2 — 1 new class (reproduced), 3 repeats.

| ID | lanes | severity | finding | class | new / repeat | disposition |
|---|---|---|---|---|---|---|
| R-138 | design 3 | major | envelope and event axes (both 64) always fire together, so "one below each axis" cannot be built | sample-drifts-off-worst-case | repeat (R-136) | reflected: post-write definition, coinciding axes as one case |
| R-139 | design 2 | major | two contradictory create rules; ST-32b passes without advancing | tail-workload-undercoverage | repeat (R-130) | reflected: one create rule; assert `tx_count = 1`, empty tail |
| R-140 | adv F-1, design 1 | major | marshal of code objects depends on `co_filename` (install path) and refcount (`FLAG_REF`): identical code thrashes the checkpoint; re-reading `.pyc` at import can fail and take `halt_run` down | non-deterministic-identity-encoding; validator-identity-bootstrap-failure | **new ×2** | reflected by **changing the model**: `VALIDATOR_REF` is a constant declared by #1391 and enforced by golden vectors (no derivation, no I/O). Residual: an unexercised behaviour change shipped without a bump |
| R-141 | design 4, adv F-3 | major / minor | fold has no `.stage`; broad `except TypeError` in #1391 turns injected defects into input violations; ST-52c vs ST-52i contradictory | closed-outcome-masks-defects | repeat (R-131) | reflected: explicit shape checks in #1391 and in the fold (`_FoldError`); ST-52i injects in both |
| R-142 | design 5, adv F-4 | major / minor | rollback condition unobservable; dev callers can create non-test v4 roots before any adapter | rollback-format-incompatibility | repeat (R-129) | reflected: after merge, rollback is always a Human decision naming the roots |
| R-143 | adv F-2, design 6 | major / minor | compatibility contract has no detector; ST-52k positive only | acceptance-checklist-coverage-gap | repeat (R-133) | reflected: committed golden v4 snapshot (non-ASCII) + #1391 golden vectors |

Ledger additions (append-only):

| class | minimal reproduction | round | fix | why the earlier round could not see it |
|---|---|---|---|---|
| non-deterministic-identity-encoding | same `m.py` in two directories → different marshal hashes; extra references → different hash in one process | R4 | R-140 (model change) | marshal was introduced by the R3 fix (R-134); R1〜R3 hashed source text |
| validator-identity-bootstrap-failure | sourceless `limits.pyc` removed after load; `get_code()` at import raises | R4 | R-140 (model change) | the import-time code capture was introduced by the R3 fix |

Note (§7-quater): validator identity produced a new class in R1, R2, R3 and R4 (stale identity, thrash, read incompatibility, non-determinism / bootstrap). This was taken as a sign the derived-identity model was wrong, and it was replaced by a declared constant + golden vectors instead of a fifth patch.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-138〜R-143 | reflected | (Replan B C-2 R4 commit) | 2 new classes, both from the R3 fix; model replaced |

## C-2 Replan B round 5 (2026-12-11 / reviewed head `710b5ebb`)

Focus (§7-quater, rounds 2+): R4 fixes that do not work, holes created by the R4 model change (declared `VALIDATOR_REF` + golden vectors), fail-closed breaking the normal path. Design (Codex): major 6 / minor 3 — 1 new class claimed, 8 repeats. Adversarial (Claude, plan reading, no scratch run): major 1 / minor 3 / info 1 — no new class; it classed the same defect as a repeat of `reserve-underbudget`.

Class decision: the two lanes disagree on R-144. Per the safe-side rule (judgement uncertain → treat as applying) it is counted as **new**: a strict loader rejecting the value its own writer stores on the normal path (same version, no upgrade) is a different failure from under-reserving bytes.

| ID | lanes | severity | finding | class | new / repeat | disposition |
|---|---|---|---|---|---|---|
| R-144 | design 1, adv F1 | major | the load checks `validator_ref` as `sha256:` + 64 hex (R-109) while R-140 declares `"run-event-validator/1"`: every snapshot B writes is `SnapshotInvalid(checkpoint)` on its next load; plan still said "from the #1391 API" | validator-ref-format-incompatibility | **new** | reflected: grammar `^run-event-validator/[0-9]{1,6}$` declared by #1391 and checked exactly; ST-52a negatives + same-version positive control; request §8 item 5 |
| R-145 | design 2, adv F1 | major | a declared value without a length bound breaks the fixed-width reserve | reserve-underbudget | repeat (R-109) | reflected: max 26 bytes budgeted; ST-30f with short → max-width ref re-issue |
| R-146 | design 3, adv F3 | major / minor | golden vectors can be updated without a bump; same number bumped on two branches | stale-validator-identity | repeat (R-134) | reflected: vector file records its ref, test fails on changed expectations with unchanged ref; residual names same-number collisions |
| R-147 | design 4, adv F2 | major / minor | ST-52k mismatch path never runs while the golden is "current"; regeneration loses coverage | acceptance-checklist-coverage-gap | repeat (R-143) | reflected: frozen golden + derived `run-event-validator/0` variant; both on every upgrade |
| R-148 | design 5, adv F4 | minor | unhashable `event_type` in prefix not fixed; "always an input reason" backed by a finite shape list | closed-outcome-masks-defects | repeat (R-141) | reflected: claim bounded by a fold-read inventory checked against the code; ST-52c (3) |
| R-149 | design 7 | major | R-141 shape checks run on the prefix every load, cost outside the evidence | fix-cost-outside-evidence | repeat (R-123) | reflected: ST-32b measured with final shape checks; stated in plan |
| R-150 | design 6 | major | advancing samples start "at the advance point", which a legal writer never stores | sample-drifts-off-worst-case | repeat (R-138) | reflected: restored fixture below every axis that the new write first reaches |
| R-151 | design 8 | minor | todo rollback line still the R3 wording | rollback-format-incompatibility | repeat (R-142) | reflected: todo |
| R-152 | design 9 | minor | request items ordered 5 → 7 → 6 | acceptance-checklist-coverage-gap | repeat (R-122) | reflected: reordered |
| R-153 | adv F5 | info | downgrade to an older constant → full validation, may stop | validator-upgrade-read-incompatibility | repeat (R-128) | no change: covered by R-126 / R-128 |

Ledger additions (append-only):

| class | minimal reproduction | round | fix | why the earlier round could not see it |
|---|---|---|---|---|
| validator-ref-format-incompatibility | create with `VALIDATOR_REF = "run-event-validator/1"`, reload with the same version | R5 | R-144 | the stored format and the derived value were the same until R4 changed the model; R4 reviewed the identity source, not the stored-format check |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-144〜R-153 | reflected | (Replan B C-2 R5 commit) | not converged: 1 new class (lanes split; counted new on the safe side), created by the R4 fix |

## C-2 Replan B round 6 (2026-12-11 / reviewed head `52ba2479`)

Focus (§7-quater): R5 fixes that do not work, holes created by them (strict ref grammar, bump enforcement, frozen golden + `/0` variant, fold-read inventory, restored-fixture samples), fail-closed breaking the normal path. Design (Codex): major 4 / minor 2 — **no new class**. Adversarial (Claude, plan reading, no scratch run): major 2 / minor 2 — **no new class**. Both lanes: the R5 fixes do not break the normal path; no remaining dependence on the derived identity.

| ID | lanes | severity | finding | class | new / repeat | disposition |
|---|---|---|---|---|---|---|
| R-154 | design 1, adv 1 | major | the in-tree bump check passes when behaviour and expectations are regenerated together; constant == recorded ref not required | stale-validator-identity | repeat (R-146) | reflected: constant == recorded ref always; CI diff against merge-base on existing vectors is the guarantor; added vectors need no bump |
| R-155 | design 2, adv 2 | major | `/0` is a legal declared value, so the ST-52k variant can equal the current ref and skip full validation; `/00` vs `/0` | recovery-oracle-weak / acceptance-checklist-coverage-gap | repeat (R-147) | reflected: `/0` reserved, never declared; ST-52k asserts inequality and the full path via a spy |
| R-156 | design 5, adv 3 | minor | Python `$` matches before a trailing LF (28 bytes, over budget); non-ASCII digits; leading zeros | validator-ref-format-incompatibility | repeat (R-144) | reflected: `re.fullmatch`, no `\d`, no leading zeros; ST-52a negatives |
| R-157 | design 3, adv 4 | major / minor | the inventory covers key presence, not operand types (`to_state = []` → `TypeError` in set membership); static scan can be circular | closed-outcome-masks-defects | repeat (R-148) | reflected: per-operation preconditions in the inventory; dynamic access recording with a mutation control; ST-52c (4) |
| R-158 | design 5 | minor | ST-52a positive controls share the row whose expectation is `SnapshotInvalid` | acceptance-checklist-coverage-gap | repeat (R-152) | reflected: ST-52a+ row |
| R-159 | design 4 | major | advancing samples may start from an empty stored tail | sample-drifts-off-worst-case | repeat (R-150) | reflected: largest realizable stored tail per axis |
| R-160 | design 6 | minor | ST-52b / 52g mismatch fixtures could use an out-of-grammar ref and pass on `checkpoint` | validator-ref-format-incompatibility | repeat (R-144) | reflected: in-grammar ref, assert `per_event` |
| R-161 | adv (note) | info | stricter bump enforcement + every bump re-encodes checkpoints | validator-identity-thrash | repeat (R-126) | reflected via R-154 (additions need no bump) |

No ledger additions.

### Convergence (Replan B)

Round 6 produced **no new failure class** in either lane (R5: 1, counted new on a lane split; R4: 2; R3: 2; R2: 6; R1: 9). By §7-quater the convergence criterion is "no new class", not "no findings"; the R6 repeats were fixed as fix gaps (R-154〜R-161). Not a completeness claim.

Residual threat model (Replan B, in addition to the plan's Trust limit and earlier residuals):
- protects: accidental corruption of the prefix (`prefix_sha256` / `snapshot_ref`), stream and fold rules over the whole stream on every load, per-event rules on the tail and on any ref mismatch, closed outcomes with reason codes, crash consistency of the checkpoint with its snapshot
- does not protect: deliberate tampering with recomputed hashes (Trust limit, R-031); a #1391 behaviour change that no golden vector exercises and is shipped without a bump, or two branches bumping to the same number (guarantor: #1391 review + CI diff check); mixed `VALIDATOR_REF` writers on one root (cost, R-126); fold reads outside the inventory (surface as `internal_exception`, still closed); rollback after merge (Human decision, R-142)
- this is one layer: guarantors are the #1391 golden vectors and CI diff check, ST-32b on the CI runner (performance is unproven until then), and C-4 Human review

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-154〜R-161 | reflected | (Replan B C-2 R6 commit) | converged: no new class |

## Independent review before C-3 (2026-12-22 / reviewed head `eef7ea78` merged with main `93bfe2cf`)

Two lanes, without seeing each other's results. Design: High 2 / Medium 2 / Low 1 (D-1〜D-5). Adversarial: High 3 / Medium 1 / Low 3 (H-1〜H-3, M-1, L-1〜L-3). The Human chose option A for D-1 / H-1 on 2026-12-22 and approved the plan revision and the push; C-3 and implementation are not approved. Items marked "revision" were found while reflecting the findings (2026-12-23). Every row was checked against the code or by a local run before it was reflected; figures: `evidence/node-bound/summary.md` (local, not CI).

| ID | source | severity | finding | evidence | disposition → where |
|---|---|---|---|---|---|
| R-162 | D-1, H-1 | High | time follows the number of JSON values, not only bytes; accepted histories with many values miss 200 ms, and ST-32b names no history shape | reviewers' measurement, re-run by the organizer; CPU time re-measured per shape | adopted (Human: option A): `MAX_SNAPSHOT_NODES`, provisional 65,536; 200 ms and 8 MiB unchanged → plan "Node bound", ST-32b matrix, ST-56〜56e |
| R-163 | revision | High | a node reserve taken from the PF-5 maximum Decision (306 nodes) is too small: #1391 accepts a terminal Decision of 5,349 nodes within 27,042 bytes (many short fingerprints), which would then fail at the bound | computed with the #1391 validator | adopted: `TERMINAL_RESERVE_NODES = 5,376` → plan "Node bound", ST-56b |
| R-164 | revision | Medium | the bound newly stops valid histories: Decisions with 256 `inputs` stop after 199 rounds, or at event 620 when inputs grow from the start | computed | value not widened; **reported to the Human** → plan "What fits", #1395 handoff |
| R-165 | revision | High | a history can fill nodes and bytes together; with this and three node-only shapes the converted estimate for concurrent load is 208〜241 ms, so the provisional value is likely to miss on CI | CPU time, busy local machine | adopted: shape added to ST-32b; a miss returns to the Human → plan "Node bound", ST-32b matrix |
| R-166 | D-2, H-2 | High | `NaN` / `Infinity` / integer keys in `evidence_delta` commit and the next load is `SnapshotInvalid`; the Run becomes unreadable | reproduced (3 cases) | adopted: round-trip check on create, commit and conflict → plan "Write-then-read check", framing bullet, ST-54 / 54a / 54b / 54d |
| R-167 | revision | Medium | set, mixed keys and lone surrogates leave `commit` as raw `TypeError` / `UnicodeEncodeError` | reproduced | adopted: JSON value check before #1391 → same section, ST-54c |
| R-168 | H-3 | High | with no lock file, the loser of two concurrent calls gets `RuntimeUnwritable` (stop) instead of `RunAlreadyExists` | reproduced on macOS: 180 and 81 of 200; 0 with the lock file present. Linux not measured | adopted: bounded retry on `ENOENT` after the root check → plan "Locking", ST-55 / 55a |
| R-169 | D-3, L-2 | Medium | a shared lock hardly helps two threads (GIL); more than two readers are not covered | confirmed: two threads 89 → 73 ms, two processes 129 → 68 ms (minimum) | adopted: candidate qualified; guarantee stated as two readers → plan "Size and cost bound" |
| R-170 | D-4 | Medium | reverting the whole PR after merge fails the #1391 history check | confirmed with `check_version` on main | adopted: revert the store only; #1391 goes forward to /3, keeping every vector → plan rollback bullet, ST-53f |
| R-171 | M-1 | Medium | passing the envelope count as `verified_prefix` can pass the tests | confirmed: same Snapshot for 2,046 and 68 | adopted: spy with a mutation control → plan Preflight dependency bullet, ST-58 |
| R-172 | D-5, L (stale text) | Low | commit step 7, the #1391 dependency notes and the reserve formula describe an older state | checked against main and `run_store.py` | adopted: wording only → plan commit step 7, retry, reserve, Decision and re-binding dependencies |
| R-173 | L-1 | Low | no nesting limit: commit accepts 492 levels, and a caller 20 frames deeper cannot load the result | reproduced (Python 3.14) | adopted: `MAX_EVENT_DEPTH = 32`; at that nesting load works from 918 frames deeper → plan "Nesting limit", ST-57 |
| R-174 | L-3 | Low | p95 of 20 samples does not show a single outlier | arithmetic (19th of 20) | adopted: at least 40 samples, all durations and the maximum recorded; the 10-minute CI job limit may not hold the matrix → ST-32b matrix |

No finding of the two lanes was rejected. Not adopted: option B (dropping the prefix copy in #1391) and option C (guaranteeing only the lightest shape), by the Human decision.

Ledger additions (append-only):

| class | minimal reproduction | round | fix | why the earlier round could not see it |
|---|---|---|---|---|
| cost-axis-not-bounded | 2,046 events holding 60,000 JSON values | pre-C-3 | R-162 / R-165 | R1〜R6 measured one shape (one long string per event), where bytes and time move together |
| written-but-unreadable | commit `evidence_delta: [NaN]`, then load | pre-C-3 | R-166 / R-167 | R1〜R6 took "the writer produces canonical bytes" as given and attacked the reader |
| first-use-race | two processes create with no lock file | pre-C-3 | R-168 | earlier rounds and tests ran with the lock file present or in one process |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-162〜R-174 | reflected | (pre-C-3 revision commit, 2026-12-23) | 3 new classes, so **not converged**; an independent re-review of this revision is needed before C-3 |

## Re-review before C-3 (2026-12-23 / reviewed head `e1babfdb`)

**Only the counterexample lane is valid. The design lane was not carried out, because of a read restriction.** This is therefore not a two-lane review of the R-162〜R-174 revision, and the design lane is still owed. The organizer reproduced the High finding separately. The Human chose options A + B on 2026-12-23 and approved the plan revision, the push and the `run_event.py` change in the scope of #1672; C-3, implementation, the PR body and merge are not approved. Items marked "revision" were found while reflecting the findings (2026-12-24). Every row was checked against the code or by a local run first; figures: `evidence/node-bound/summary.md` §5〜§7 (local, not CI).

| ID | source | severity | finding | evidence | disposition → where |
|---|---|---|---|---|---|
| R-175 | counterexample lane, organizer | High | a Run whose last non-terminal slot holds a `continue` Decision without transition can never end: no terminal Decision is valid without a newer ref, and no evidence can be written. The existing event bound has the same defect | reproduced: 4 terminal variants `ValidationRejected`, new evidence `SnapshotCapacityExceeded` | adopted and **widened**. The proposed fix (add one evidence event to the reserve) is not enough: a flat addition is itself reserved, and the other states stay stuck (prototype: refused exits in 5 states). The reserve follows the number of steps to the terminal Decision, for all three bounds; it also closes the R-033 residual → plan "Reserve until termination", ST-60〜60d, #1395 handoff |
| R-176 | Human decision | — | option B: drop the per-event copy of the verified prefix | precondition checked: the store parses the file in every call and keeps no cache | adopted as the opt-in `adopt_prefix`, default unchanged; replaces "not adopted" of R-162 / 2026-12-22 → plan "prefix adoption", ST-59〜59b |
| R-177 | revision | Medium | the prefix is copied in **two** places; `StreamState._accept` copies five event types again. Dropping only the `_prepare` copy gives about half of the saving (empty objects 254 → 192 → 132 ms). The organizer's "no copy" figures (143 / 146 ms) switched off every copy, the tail included | code; measured with the tail copy kept | adopted: both places, tail kept → same section, ST-59a |
| R-178 | counterexample lane | Medium | an array or object in an enum field leaves `commit` as a raw `TypeError` | reproduced: 9 of 9 fields | adopted in #1391 (string check before the membership test); acceptance unchanged; listed for the Human → plan "Write-then-read check", ST-61 |
| R-179 | counterexample lane | Medium | at the same node count, empty objects and long non-ASCII keys cost more than the shapes of the matrix | reproduced: 254 and 232 ms with today's copy, against 105 for short refs | adopted: 5 shapes added (these two, each also with a dense tail, and nested chains, the heaviest prefix shape found: 329 → 182 ms) → ST-32b matrix, plan "Node bound" |
| R-180 | revision | High | option B does not help nodes concentrated in the tail, because the tail is still copied: 57,000 empty objects fit below the 256 KiB tail bound and give 213〜291 ms | measured, two runs | adopted: the checkpoint also advances on the tail's node count (provisional 4,096) → plan "tail bound", ST-63 |
| R-181 | revision | Medium | two heavy shapes remain: 4,200-digit integers (4,748 nodes, 130 ms per load) and one commit that writes about 60,000 values (180〜190 ms CPU). Options A and B help with neither | measured | not fixed: a limit would narrow accepted inputs. Recorded without a verdict and **reported to the Human** → plan "Node bound", ST-32b matrix |
| R-182 | counterexample lane | Low | `expected_revision = 10**5000` leaves `commit` as a raw `ValueError` | reproduced (formatting of the message) | adopted: numbers are not formatted → plan "Revision conflict", ST-62 |
| R-183 | counterexample lane | Low | shared list references make the encoding explode (23 levels: 25 MB, 0.74 s) | reproduced | adopted: the walk stops at the node bound. A byte lower bound is added, because a long shared string passes the node count → plan "Write-then-read check", ST-62a / 62b |
| R-184 | organizer's questions | Low | four points were implicit: what the round-trip check covers, outcomes per limit on write and load, what is counted, total wait with the `ENOENT` retry | plan text | the counting scope was already clear; the other three are now explicit → plan "Write-then-read check", "Locking" |
| R-185 | revision | Low | the larger matrix needs up to about 364 s; about 3 min are left in the CI job | arithmetic | reported to the Human (workflow = HO path) → ST-32b matrix |

Not adopted: "one evidence event is enough" as the fix of R-175 (above). No change needed: deep or surrogate halt evidence (probed; the outcomes are already closed).

Ledger additions (append-only):

| class | minimal reproduction | round | fix | why the earlier round could not see it |
|---|---|---|---|---|
| unendable-run-at-bound | `continue` in `PR_CONVERGING` on the last non-terminal slot | pre-C-3 re-review | R-175 | earlier rounds checked that the terminal Decision **fits**, not that #1391 still **accepts** one there |
| amplified-input | a list of two references to one shared list, 23 levels | pre-C-3 re-review | R-183 | the value check was new in the previous revision; it bounded depth, not the expanded size |

R-178 and R-182 repeat the class of R-167 (raw exceptions); R-177, R-179〜R-181 repeat `cost-axis-not-bounded`.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-175〜R-185 | reflected (R-181 / R-185: reported) | (A + B revision commit, 2026-12-24) | 2 new classes and a missing design lane, so **not converged**; an independent re-review with both lanes is needed before C-3 |

## Second re-review before C-3 (2026-12-24 / reviewed head `d8f43135`)

Two lanes: design (High 1, Low L-1〜L-5) and counterexample (High 2, exceptions, Low-1 / Low-2). The author received the organizer's summary, not the full reports; **the text of L-4 and L-5 did not arrive** (R-201). On 2026-12-24 the Human decided "revise as recommended": input limits, and `halt_run` for states that accept no Decision. C-3 and implementation are not approved. Items marked "revision" were found while reflecting the findings. Every row was checked against the code or by a local run first; figures: `evidence/node-bound/summary.md` §8〜§10 (local, not CI).

| ID | source | severity | finding | evidence | disposition → where |
|---|---|---|---|---|---|
| R-186 | Human decision | — | input limits: nesting 12, one commit 8,192 values and 2 MiB, integers of 64 bit | 238 existing tests, 3 golden vectors and the largest Decision fit (at most 474 values, 30,265 bytes, nesting 4, integer 1,234,567; terminal Decision 5,349 values) | adopted. Signed range, both ends included; checked by #1392 on drafts, `binding`, `rebinding` and halt evidence. Size: `SnapshotCapacityExceeded`; depth and range: `ValidationRejected`. Applies to every write; write side only, except depth. The early stop of R-183 uses the new constants → plan "Write-then-read check", ST-57, ST-62a, ST-64〜64c |
| R-187 | Human decision | — | states that accept no Decision are stopped with `halt_run` at a bound | prototype: of 8,337 attempts 4,046 ended, 4,291 halted, none failed; terminal reserve alone: 693 failed | adopted: one step in `PR_CONVERGING` only. The guarantee is restated as "end in a Decision state, stop in any other"; a stopped Run has no outcome. Replaces the 1〜3 step paths of R-175 → plan "Reserve until termination", outcome table, ST-60〜60e, #1395 handoff |
| R-188 | organizer | Medium | who builds the terminal Decision, and with which stop reason | `decide()` raises `DecisionError` without required results and has no capacity input; #1391 accepts `BUDGET_EXHAUSTED` and refuses `HUMAN_ESCALATED` without a reason; the taxonomy does not name storage | adopted: #1395 builds it. `BUDGET_EXHAUSTED` is proposed and **put to the Human** → plan outcome table, "For the Human at C-3" |
| R-189 | counterexample Low-1 | Low | an `event_ref` registered in advance makes the real event a duplicate | reproduced for a transition and for one exact terminal Decision; `halt_run` and a Decision citing another ref succeed | no longer blocks ending or stopping; remains as a way to force a stop. Residual → plan "Refs registered in advance", ST-60f |
| R-190 | design High | High | the performance fixtures name no state, step count or event count; the ST-32 fixture (revision 0, 2,047 events) broke the 2-step reserve of the previous revision | prototype: 2,047th event refused with 2 steps, accepted with 0, the next one refused | adopted: state, steps and events for ST-32 / 32a and each ST-32b shape, asserted by the fixture; "What fits" judges nodes only → ST-32 rows, matrix, plan "What fits" |
| R-191 | counterexample High (2) | High | the matrix has no shape with many keys at the nesting limit and none for a large single commit | measured at exactly 12 levels and at each per-commit limit | adopted: 2 history shapes, 4 commit shapes, nested chains with escape-heavy text; conflict recording measured on every history shape; up to about 452 s → ST-32b matrix |
| R-192 | revision | High | the new limits remove both shapes of R-181, but other shapes are still above 200 ms: a commit that uses both limits 203〜246 ms, full-history loads with depth-12 keys or chains and escape-heavy text 203〜212 ms | 20 samples each | the limits were **not** changed; numbers and options **put to the Human**; the shapes keep a verdict → plan "Node bound", "For the Human at C-3" |
| R-193 | counterexample (exceptions) | Medium | raw exceptions: `transition` lone surrogate, `halt_run` reason list / object, `source_sha = 10**5000` in `binding` and `rebinding` | reproduced: `UnicodeEncodeError`, `TypeError`, `ValueError` | adopted: type and name checks first; the integer range closes the third → plan commit step 2-0, "halt_run arguments", ST-65 / 66 |
| R-194 | counterexample (halt evidence) | Medium | halt evidence has no bound: `NaN` is written and later read as `UNREADABLE`, 18 shared levels write 1.3 MB, 100,000 levels are accepted on Python 3.14. The note "no change needed: deep or surrogate halt evidence" of the previous section holds for the outcomes tried there only | reproduced | adopted: the same value check with its own budget, and a second call with `evidence = null` so that a stop is not lost → plan "halt_run arguments", ST-66a, #1395 handoff |
| R-195 | design L-1 | Low | the plan and ST-59b speak of a Snapshot returned by a conflict | `StateConflict` holds only `conflict_evidence` | adopted: wording → plan "prefix adoption", Integration API, ST-59b |
| R-196 | design L-2 | Low | "nothing else refers to them" is not true and not needed | the parsed document, the fold and the Snapshot refer to the events | adopted: nobody **changes** them while the cursor is in use → plan "prefix adoption" |
| R-197 | design L-3 | Low | rollback names no target; main has no `run_store.py` | `git ls-tree` at `36889bbf` | adopted: before the merge the branch at `4350e420`; after it, removal or a forward fix → plan rollback bullet |
| R-198 | counterexample Low-2 | Low | adoption accepts the same input only within the recursion limit of the copy | code | adopted: limit stated; #1392 stays within 12 levels → plan "prefix adoption", ST-59 |
| R-199 | organizer | Low | the iterative key walk was reported to have no effect, against "45 → 31 ms" in the plan | **not confirmed**: that harness restores the recursive function before the timed section, so both arms measured it. With the iterative version asserted inside the timed calls: 59 → 46 and 42 → 30 ms at 32 levels, 50 → 45 and 35 → 29 ms at 12 | kept as a candidate, with the smaller effect at 12 levels stated → plan "next Replan trigger" |
| R-200 | organizer | — | "For the Human at C-3" lists points that are already decided | plan text | rewritten to the 9 open points |
| R-201 | revision | — | design L-4 and L-5 are named in the request without content | the text was not found in the material available to the author | **open**: not judged, not reflected → todo |

Ledger additions (append-only):

| class | minimal reproduction | round | fix | why the earlier round could not see it |
|---|---|---|---|---|
| fixture-breaks-own-rule | ST-32 at 2,047 events in `PLAN_VERIFYING` under a 2-step reserve | second re-review | R-190 | the reserve was new in the previous revision, and its tests were checked against the rule, but the older performance fixture was not |

R-191 / R-192 repeat `cost-axis-not-bounded`; R-193 / R-194 repeat the raw-exception class of R-167 and `amplified-input`.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-186〜R-200 | reflected (R-188 / R-192: put to the Human) | (limits and halt policy revision commit, 2026-12-24) | 1 new class. This revision itself has had no independent review |
| R-201 | open | — | text of L-4 / L-5 needed |

## Third re-review before C-3 (2026-12-24 / reviewed head `7a3c01d6`)

Two lanes: design (conditional; High 1, Medium 3, Low 5 with the texts of L-4 / L-5) and counterexample (High 2, Medium 1, Low 3). The counterexample lane found no counterexample to the ending and stopping rules or to "what is written can be read". The Human then limited the scope of the 200 ms verdict. C-3 and implementation are not approved. Items marked "revision" were found while reflecting the findings. Findings were checked against the code or by a local run where they make a claim about behaviour; figures: `evidence/node-bound/summary.md` §11〜§13 (local, not CI).

| ID | source | severity | finding | evidence | disposition → where |
|---|---|---|---|---|---|
| R-202 | Human decision | — | the 200 ms verdict may be limited to histories of the kind actually used ("限定してよい", 2026-12-24) | — | adopted: judged and recorded groups, defined by content. **This narrows the original request "fix the worst case and measure it".** 200 ms, 8 MiB, the integrity checks and the input limits are unchanged. Replaces "every shape keeps a verdict" of R-192 → plan "Which shapes are judged", Exit evidence, next Replan trigger, "fixing the value", ST-32b matrix |
| R-203 | counterexample High-1 / High-2 | High | inside the new limits there are heavier shapes than those of R-192: loads up to 318 ms, one commit up to 305 ms; at 8,192 values and 1 MiB still 242〜252 ms | the heaviest load and commit re-measured: 301〜314 and 300 ms | adopted: added to the recorded group; stated as residual risk → plan "Node bound", ST-32b matrix |
| R-204 | design H-2 | High | the options (a)〜(c) of item 2 were misleading: 4,096 values refuse the largest terminal Decision (5,349), (b) helps only the commit, (c) only the load | code and figures | closed by removing the options (R-202) → plan "For the Human at C-3" item 2 |
| R-205 | design M-4, counterexample Medium-1 | Medium | the `create_run` cases of ST-64 and ST-63 at a node limit cannot be built: a create envelope has at most 33 values | reproduced; the byte limit is reachable through `evidence_ref` | adopted: bytes only on `create_run`, plus an oversized draft refused before #1391 → plan create_run step 6, ST-63, ST-64, ST-64d |
| R-206 | counterexample Medium-1 | Medium | ST-66a passes with an implementation that judges halt evidence by its length only | reproduced: 1,500,000 control characters, 9,000,002 bytes encoded | adopted: the limit is on the encoded evidence → plan "halt_run arguments", ST-66b |
| R-207 | design M-5 | Medium | the Human is not told that a Run is ended or stopped by a per-commit limit even with room left | plan text | adopted: not split and resent; #1395 splits before sending → plan item 3, outcome table, #1395 handoff |
| R-208 | design M-6 | Medium | "Stopping is complete" does not mention the retry with `evidence = null` | plan text | adopted: once, for `ValidationRejected` of the evidence only → plan outcome table, #1395 handoff |
| R-209 | design L-4 (closes R-201) | Low | the capacity exception does not say what happens on `create_run` | `halt_run` works without a snapshot; a later `create_run` returns `RunHalted` | adopted: `commit` only; `create_run` → `halt_run(CALLER_STOP)` → plan outcome table, #1395 handoff |
| R-210 | design L-5 (closes R-201) | Low | ST-62a (4) allows two outcomes | plan text | adopted: order of the checks fixed, outcome `ValidationRejected` (depth) → plan "Write-then-read check", ST-62a |
| R-211 | design L-7 | Low | tuples and non-string keys, accepted today, are not in the list of inputs to be refused | reproduced: they commit and load today | adopted → plan item 3 |
| R-212 | design L-8 | Low | the table of limits has no row for halt evidence | plan text | adopted. **Correction of R-186**: "Size: `SnapshotCapacityExceeded`" holds for drafts, `binding` and `rebinding`; for halt evidence every limit is `ValidationRejected` → plan "Outcomes when a limit is exceeded" |
| R-213 | design L-9 | Low | loads of long non-ASCII or control-character keys with escape-heavy text are not in the matrix | figures of §8: 203〜204 ms | adopted: represented by the heavier escape-packed keys, stated in the matrix → ST-32b matrix |
| R-214 | design (item 4) | Low | "can always end" is stated without its condition | plan text | adopted: only once the ST-60 series and ST-30e / ST-30f / ST-56b pass → plan item 4 |
| R-215 | counterexample Low-1 | Low | an invalid `runtime_root` leaves `load_run` and `halt_run` as a raw exception | reproduced: 4 values | not changed, now explicit: an argument of the trusted caller, outside the closed outcome set → plan Integration API, #1395 handoff |
| R-216 | counterexample Low-2 | Low | evidence above `EXIT_STEP` on the exit path is refused and leads straight to a halt | reproduced; the minimal evidence is then accepted, also after a stale conflict | adopted: one retry with the minimal form, then halt. The refusal changes nothing, so the reserve calculation stays → plan outcome table, "Reserve until termination", ST-60g, #1395 handoff |
| R-217 | counterexample Low-3 | Low | ST-65 does not combine a stale token with an invalid `transition`; an implementation that checks after the conflict passes | reproduced: today a conflict is recorded | adopted → ST-65a |
| R-218 | revision | Medium | the judged shapes had no figures under the new limits, and "dense tail" built from `worker_completed` stops at about 37,000 values; ordinary values can also fill events, values and bytes together, which no shape did | 20 samples each: load at most 147 ms, commit at most 102 ms | adopted: "dense tail" uses small verifications; three judged history shapes and two judged commit shapes added → plan "Which shapes are judged", ST-32b matrix |
| R-219 | revision | Low | with 20 history and 7 commit shapes the matrix needs up to about 659 s, more than the 10-minute job limit | arithmetic: judged 324 s, recorded 335 s | reported to the Human (workflow = HO path); nothing was cut → plan item 7, ST-32b matrix |

No new failure class: R-203 / R-218 repeat `cost-axis-not-bounded`, R-215 / R-217 the raw-exception class of R-167 and R-193, R-206 `amplified-input`. R-205 is a test that cannot be built.

Not verified: Linux and CI, the real time of two concurrent loads, stopping in `REPAIRING` / `REPLANNING` on the implementation, the projection to `partial`.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-201 | closed by R-209 / R-210 | (verdict scope revision commit, 2026-12-24) | the texts of L-4 / L-5 arrived |
| R-202〜R-219 | reflected (R-215: documented only; R-219: reported to the Human) | (verdict scope revision commit, 2026-12-24) | this revision itself has had no independent review |

## Independent review of `77cfa65f` (2026-12-24)

High 1, Medium 3, Low 2. The author received the organizer's list of the six findings, not the full report. On 2026-12-24 the Human approved correcting these six in the documents and pushing them; C-3, implementation, PR comments and merge are not approved. Nothing was measured again: the figures are those of `evidence/node-bound/summary.md` §8 and §11, converted or added up here.

| ID | source | severity | finding | evidence | disposition → where |
|---|---|---|---|---|---|
| R-220 | High-1 | High | "every other large commit" puts commits of ordinary values into the recorded group, against the rule that the group follows from the content | the 2 MiB string and "refs and a long string at both limits" hold only ordinary values | adopted: recorded commits are limited to those built from the unusual forms. The 2 MiB string moves to the judged commits and "both limits, refs and string" is added: judged 4 (was 2), recorded 4 (was 5) → plan "Which shapes are judged", item 2, ST-32b matrix, todo |
| R-221 | Medium-1 | Medium | item 2 gives 147 ms without saying that it is converted from the minimum of 20 runs, while the verdict uses the p95; 320 / 305 ms read like upper bounds | §11: load p95 83.2 / 78.6 / 88.8 ms on a busy machine, × 2 × 1.7 = about 283 / 267 / 302 ms; commit p95 at both limits 144.9 ms × 1.7 = about 246 ms | adopted: stated that a judged shape may miss on CI, and that 320 / 305 ms are the largest found → plan item 2, "Which shapes are judged", todo handoff |
| R-222 | Medium-2 | Medium | a stale conflict recorded between the minimal evidence and the terminal Decision makes the prepared Decision `ValidationRejected`, which the outcome table stops, against R-042 (rebuild the input) | plan text; the freshness rule allows no event in between | adopted: in this case only, #1395 loads again and rebuilds the input, at most `MAX_CONFLICTS_PER_POSITION` times at one position; not a stop. The condition is written for every prepared Decision, because R-042 already asks for the rebuild there → plan outcome table and its two exceptions, "Reserve until termination", R-042, ST-60g, #1395 handoff |
| R-223 | Medium-3 | Medium | the remaining measurements of the ST-32b row have no group and are missing from the job time | ST-32b row against the matrix | adopted: all judged. 1,300 waits of 200 ms = 260 s. ST-32b in total up to about 922 s: judged 340 + 260 = 600 s, recorded 322 s. Replaces the 659 s of R-219 → test-cases "Further judged measurements", job time, plan item 7, Exit evidence |
| R-224 | Low-1 | Low | "Node bound" and ST-56 say that `create_run` meets the per-commit node limit first, but it reaches neither (at most 33 values); the Replan candidate "smaller per-commit limits" names no floor | R-205; largest terminal Decision 5,349 values | adopted: wording, reference to ST-64d, floor of 5,376 values → plan "Node bound", next Replan trigger, ST-56 |
| R-225 | Low-2 | Low | four Human decisions are missing from `decision-log.jsonl` | the log ended at 2026-12-10 | adopted: 2026-12-22 (option A), 2026-12-23 (A + B), 2026-12-24 (input limits and halt policy), 2026-12-24 (scope of the 200 ms verdict) appended; `ts` is the time of recording, the decision date is in the text → `decision-log.jsonl` |

No new failure class: R-222 is an incomplete reflection of R-042 / R-216, and R-220 / R-223 of R-202.

Not verified: the ST-60g outcome for the node bound after a conflict (arithmetic only), the 2 MiB string on a judged history (the 141 ms were measured on a "deep keys" history), and the durations of the further judged measurements, for which there is no estimate with these limits.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-220〜R-225 | reflected | (independent review revision commit, 2026-12-24) | this revision itself has had no independent review |

## Final independent review of the implementation (2026-12-27 / reviewed head `10393f48`)

Three lanes (product code, measurement, specification and records), each finding checked by a separate reviewer. **Critical 0, major 0.** The author received the organizer's list, not the full report. R-226〜R-228 were read again in the code and the workflow before recording: the described behaviour is there. No code was changed.

| ID | source | severity | finding | disposition |
|---|---|---|---|---|
| R-226 | product-1 | minor | when `halt_run` fails in the directory flush, `.halt` stays; the next `halt_run` sees it and returns success without a flush. A success therefore does not always mean that the stop is durable. This agrees with "already present" in the plan's list of `halt_run` outcomes (line 88), but not with "Stopping is complete only when `halt_run` succeeds" and "the stop is persisted by the halt marker" (lines 204 / 206). It matters only if an OS crash follows directly | not fixed in this PR, known issue. A fix needs a change of the plan text, so the Human decides → handoff §2 |
| R-227 | measure-1 | minor | on a push to main the job compares only with the previous push, so after a cancelled measurement or a miss an unrelated push ends as "success without a measurement". It does not happen on a PR, which compares with the merge base | known issue. A green job is not evidence by itself: check the `verdict` line → handoff §2, `evidence/st32b/README.md` |
| R-228 | measure-2 | info | a write path without a matching `Write` in the fixture would be timed as a load. None of the 124 groups does this today | V2 candidate (one check) → handoff §3 |
| R-229 | spec-1 | minor | the records are older than the state of the branch | corrected in status / INDEX / current-state / todo |
| R-230 | spec-2 | info | the same subject (the list gives one text for both) | corrected together with R-229 |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-226 | accepted, open | handoff §2 | Human decision |
| R-227 | accepted, open | handoff §2 | workflow = HO path |
| R-228 | deferred | handoff §3 | |
| R-229 / R-230 | reflected | (handoff commit, 2026-12-27) | |

## Independent review of the handoff and the PR text (2026-12-27 / reviewed head `d0292873`)

Two reviewers, documents only. **Major 3, minor 4** after merging duplicates; no defect in the product code. The author received the organizer's list of corrections, not the reports. The list gives the total of 3 major but not which findings they are, so the severity per row is the author's reading. Each finding was checked against plan.md and the code before the correction, and all of them hold.

| ID | severity | finding | evidence | disposition |
|---|---|---|---|---|
| R-231 | major | the unhalt procedure removes `.pending` for every reason, also for `CALLER_STOP`, without comparing the snapshot with an independent record. `halt_run` does not resolve a pending marker, so it can be the only sign of unknown durability | plan lines 90, 107, 109; `_write_halt`, `_resolve_pending` | corrected: `.pending` is looked at first and leads to the `DURABILITY_UNKNOWN` steps whatever the reason → handoff §5 |
| R-232 | major | the directory flush before the marker is removed is asked for only after a restore | plan line 90 ("make the directory durable with a fresh flush, then remove the marker") | corrected: always flushed, and nothing is removed if it fails → handoff §5 |
| R-233 | major | "remove only the store and its tests" after the merge breaks CI: `StateOwnerBoundaryTests.SCANNED` reads `run_store.py`, and the `run-store-latency` job runs `perf_run_store.py` | rehearsed on a `git archive` copy of `d0292873`: `test_delivery_v2` fails with 2 errors while the `SCANNED` entry stays, and passes (86 tests) without it; the job's command ends with exit code 2 | corrected with the full list, what stays at /2, and the migration condition → handoff §5, PR text. Other tests, the history check and the whole CI were not run |
| R-234 | minor | `.halt.tmp` alone also halts the Run (`UNREADABLE`), but the procedure does not name it | plan line 85; `_check_halt` | corrected → handoff §5 |
| R-235 | minor | the window in which a crash always needs a Human is given as "pending write to directory flush". It runs from the snapshot replace to the end of the pending removal | plan lines 101, 106, 113; `_replace`, `_resolve_pending` | corrected → handoff §2, todo. Older rows of this file keep their wording |
| R-236 | minor | the bound for `RuntimeBusy` (`MAX_BUSY_RETRIES`) and the action beyond both bounds are missing | plan lines 191 / 192 | corrected → handoff §5 |
| R-237 | minor | the content of the terminal Decision, and that `decision_core.decide()` cannot build it, are missing | plan line 202 | corrected; the Human still confirms the reason before #1395 uses it → handoff §5 |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-231〜R-237 | reflected | (document correction commit, 2026-12-27) | the correction itself has had no independent review |

## ST-32b run 2 and the latency replan (2026-12-28 / measured head `a89434c9`)

Not a reviewer round: findings from the second CI run of ST-32b and from checking the revision that answers it. The Human answered "推奨案で改訂" on 2026-12-28. That covers the revision of the documents, not C-3. **Major 2, minor 2.** The checks marked "copy" were made on copies of the code outside the repository; nothing in `scripts/` was changed.

| ID | source | severity | finding | evidence | disposition |
|---|---|---|---|---|---|
| R-238 | CI run 52111162811 attempt 1 (AMD EPYC 7763) | major | ST-32b misses 200 ms in 2 of 84 judged groups: concurrent load of "events, nodes and bytes" 0.2131 s, the same with a dense tail 0.2062 s. The next Replan trigger of the plan fires | `evidence/st32b/run-52111162811-attempt-1.jsonl`; 124 groups × 40 samples, nothing missing; `scripts`, `.github` and `tests` are identical to run 1 | `MAX_EVENTS_PER_RUN` 2,048 → 1,024, `_no_duplicates` through the `dict` length, iterative `_walk_keys`, lock poll 1 ms → plan "Event bound" / "Speed-ups", test-cases, todo LR-3〜LR-6. The effect (0.202 → about 0.163 s fitted) is unverified; ST-32b decides. Threshold, samples and groups unchanged |
| R-239 | organizer | major | 65,536 nodes were declared confirmed after one passing run. That run was on a faster CPU (Xeon 6973P-C); the median ratio of all p95 values, run 2 to run 1, is 1.42 | both jsonl files; plan "fixing the value" before this revision asked for one run only | the confirmation is withdrawn everywhere. New rule: two passing runs, one on an EPYC 7763; one judged miss is Replan; at most three additional runs while all pass → plan "fixing the value" / "Exit evidence" / next Replan trigger, test-cases ST-32b, todo LR-8. For the Human at C-3 (item 12) |
| R-240 | Human decision 2026-12-28 | minor | change of the disposition of R-226: it was to stay a known issue (Human, 2026-12-27) and is now fixed in this PR | copy: on the present code the second `halt_run` returns success without a flush, also when that flush would fail; with the fix it flushes, or returns `RuntimeUnwritable`, and the first marker keeps its content | plan "Halt marker" / "Pending marker" / flush failure table, ST-48d / ST-48m, todo LR-1 / LR-2. The row of R-226 above keeps its wording |
| R-241 | author, while checking the iterative `_walk_keys` | minor | a plain iterative walk is not equivalent for very deep input: with `adopt_prefix=True`, a prefix event nested 1,100 levels is accepted instead of refused, and a list that contains itself never ends. Today the recursion limit stops both | copy: lists and objects at 10〜100,000 levels, with and without `adopt_prefix`; with a depth stop at the recursion limit every outcome equals today's. #1392 refuses more than 12 levels before #1391 | the depth stop is required → plan "Speed-ups", ST-67, todo LR-5. `VALIDATOR_REF` stays at /2 |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-238〜R-241 | reflected in the documents | (latency replan commit, 2026-12-28) | not implemented; needs Human C-3 on the new plan. The revision itself has had no independent review |

## Independent review of `303bbcd1` (2026-12-28)

Three lanes and a refutation pass, run by the organizer (Workflow run `wf_9afb0415-79e`). **Major 1, minor 6, info 1.** The author received the organizer's list, not the reports, and checked each finding against the code, on copies, or by recomputing before the correction. All of them hold. R-242 is a new failure class: until now the reviews of the halt marker looked at a stop that is not written, not at a failed stop that removes an existing one.

| ID | severity | finding | evidence | disposition |
|---|---|---|---|---|
| R-242 | major | a Run halted only by `.halt.tmp` is no longer halted after a further `halt_run` fails: the failure path of `_write_halt` unlinks the entry although it was there before the call. Older than this revision | `run_store.py` `_write_halt`; reproduced on a copy with an empty file and a failing file flush, and with a dangling symlink without injection: `evidence/latency-replan/summary.md` §4 | only an entry that this call created is removed; an existing regular file is overwritten in place, an entry that cannot be opened stays → plan "Halt marker", flush failure table, item 13; ST-48n; LR-1 / LR-2; handoff §2 |
| R-243 | minor | "same outcome as today" for `_walk_keys` is too wide: the recursive walk depends on the caller's stack, the iterative one does not | measured again: 989 / 489 / 189 → 997 levels with 0 / 500 / 800 extra frames, `adopt_prefix=True` only (the review measured 990 / 490 / 190 → 1,000; the offset is the harness): summary §3 | scope corrected, reason for /2 stated → plan "Speed-ups", item 11; ST-67; LR-5 |
| R-244 | minor | the number of runs and which runs count are ambiguous, and the implementation review came after the CI runs | plan "fixing the value" of `303bbcd1`, item 12, LR-8 / LR-9 | one rule in plan "fixing the value": two runs, up to three more, five at most; document-only runs count, cancelled ones and runs with 2,048 events do not, code changes start again. Other places refer to it. The review is LR-7a, before LR-8 |
| R-245 | minor | the alternatives of item 10 are not compared on the same basis, and the computed points are not stated | recomputed from the jsonl of run 2: 0.1631 / 0.1824 / 0.1778 s, residual 0.0114 s, largest error 0.0313 s | the same range for all three, and the points → plan item 10, "Event bound"; handoff §4 |
| R-246 | minor | item 10 does not say that a stored Run above the new bound cannot be ended, and no test covers it | `_check_capacity` (write side only); 2,046-event file on a copy | item 10, ST-30g, LR-3 |
| R-247 | minor | order and rollback of LR-1 / LR-3 / LR-6: numbers that depend on the bound were in LR-1 and LR-6 | todo of `303bbcd1` | LR-1 holds ST-48m / ST-48n / ST-67 only; ST-32 and ST-56e moved to LR-3; LR-3 and LR-6 are reverted together |
| R-248 | minor | the local measurements quoted in the plan have no evidence file | — | `evidence/latency-replan/summary.md`, with the environment, the method and the summary values. The single durations were not kept, and the file says so |
| R-249 | info | the commit estimate mixes two conversions | fit of the 18 single loads of run 2: 0.0204 s per 1,024 events; 0.1847 − 0.020 = about 0.165 s | plan "Commit margin". The row of the C-1 re-run in `review-self.md` keeps its wording |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-242〜R-249 | reflected in the documents | (review reflection commit, 2026-12-28) | not implemented; the reflection has not been checked by anyone but the author |

## Check of the reflection `5b70a86f` (2026-12-28)

Two reviewers other than the author and a refutation pass, run by the organizer. **Critical / major 0, minor 2, info 2.** The organizer also reports that ST-48m and ST-48n, including the write and rename faults, were implemented on a copy: they fail on the present code and pass after the fix (macOS only, not a test of this repository; the author has not seen the output).

| ID | severity | finding | evidence | disposition |
|---|---|---|---|---|
| R-250 | minor | the rule does not say what a judged miss inside an incomplete or cancelled run means | `perf_run_store.py` `judge`: `judged_above_limit` is filled although the result is `incomplete` | not counted for the confirmation, but a fully measured judged group above 200 ms is a miss and returns to the Human → plan "fixing the value" |
| R-251 | minor | it is unclear whether runs started by later pushes are among the five, and item 12 leaves out their cost | plan "fixing the value" and item 12 of `5b70a86f` | the five are the runs to reach the confirmation; document-only runs before it are among them, runs after it are not, but are reported and a miss returns to the Human; cost per later push added → plan, item 12, LR-8 |
| R-252 | info | overwriting `.halt.tmp` loses the reason and evidence it held | plan "Halt marker" | stated; only `.halt` keeps the first reason |
| R-253 | info | ST-67 names one outcome for the cyclic list, but it depends on the function | run by the author on copies: `finalize_event` `RecursionError`, `resume_stream` `EventContractError`, the same with both walks | ST-67 |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-242〜R-249 | reflection checked | `5b70a86f` | by two reviewers other than the author; not implemented |
| R-250〜R-253 | reflected in the documents | (wording commit, 2026-12-28) | the organizer compares the wording; needs Human C-3 |

## Independent review of the implementation `93d4b86c` (LR-7a, 2026-12-28)

Three lanes other than the author (storage and halt / key walk and tests / measurement and records) and a refutation pass, run by the organizer (Workflow run `wf_49b8d8ec-e71`). **Critical / major 0, minor 2, info 2; no defect in the product code.** The author received the organizer's list, not the reports, and reproduced R-254〜R-256 on copies before the correction. Product code unchanged.

| ID | severity | finding | evidence | disposition |
|---|---|---|---|---|
| R-254 | minor | ST-67, cyclic list: the alarm is set once, so after the first timeout the other cases never end | copy without the depth stop: the first case is an error, the second still runs when stopped after 75 s | the alarm (3 s) is set again for each walk. On the same mutation the whole file now ends in 32 s and FAILS, with one timeout for each of the 9 cases of the iterative walk |
| R-255 | minor | no test fails when the check of `_no_duplicates` is removed. For a duplicate key in `.pending` it is the only guard | copy without the check: all 178 tests pass | `test_st14_duplicate_key_in_pending`: `RunHalted` (`DURABILITY_UNKNOWN`), snapshot unchanged, `.pending` stays; without the duplicate the same marker is resolved. FAILS on the mutation → ST-14 |
| R-256 | info | ST-67 does not check near the bound that the iterative walk refuses nothing the recursive one accepts | copy with `limit = 980`: passes | first refused depth ≥ that of the recursive walk with 0 extra frames, and it follows `sys.getrecursionlimit()`. The recursive walk is measured in a new thread: inside the test runner its depth is lower, and 980 still passed that comparison. `limit = 980`, `limit = 1000` and `sys.getrecursionlimit() - 20` all FAIL → ST-67 |
| R-257 | info | the documents of TASK-1623 still give `MAX_EVENTS_PER_RUN` as 2048 | `TASK-1623/plan.md` Q-2, `pbi-input.md` U-2, `status.md` | TASK-1623 is not touched; one line in the handoff |

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-250〜R-253 | wording checked | `ef9f126b` | by the organizer, 2026-12-28 about 07:22: all four as found |
| R-254〜R-256 | fixed in the tests | `953876b2` | the fixes have not been reviewed by anyone but the author |
| R-257 | recorded | handoff (record commit, 2026-12-28) | — |

## State of R-238〜R-253 after the CI runs of `cd2266c1` (LR-8 / LR-9, 2026-12-28)

Not a reviewer round. Run 52208219712, attempts 1 and 2, with the event bound of 1,024: no judged miss, `evidence/st32b/README.md`. The rows above keep their wording; for these findings this table is the later state.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-238 | fixed, measured | `0e9c00eb`, `77cf58c0`, `ce887e20`, `4874fa04` | on an EPYC 7763 the two groups that missed are now at 0.1458 s and 0.1441 s (were 0.2131 s and 0.2062 s) |
| R-239 | applied | `evidence/st32b/README.md` | the rule is met: two passing runs, one on an EPYC 7763. The values are confirmed |
| R-240 / R-242 | fixed | `8987e649` | ST-48m / ST-48n. With this R-226 is closed too |
| R-241 / R-243 | implemented | `ce887e20` | ST-67; its gaps are R-254 / R-256 |
| R-244 / R-250 / R-251 | applied | LR-7a before LR-8; two counted runs, none incomplete | a judged miss in a later run still returns to the Human |
| R-245 / R-248 / R-249 | closed, documents only | `5b70a86f` | the estimates are now replaced by the measurement: concurrent load at most 0.1458 s, commit at most 0.1522 s |
| R-246 / R-247 | implemented | `0e9c00eb`, `4874fa04` | ST-30g; LR-3 and LR-6 are reverted together |
| R-252 / R-253 | closed, documents only | `ef9f126b` | — |

## Check of the LR-7a test fixes and the run after the confirmation (2026-12-28)

Not a reviewer round. The organizer reports that the fixed tests were run on copies with one mutation each: without the check of `_no_duplicates`, without the depth stop, and with `limit = 980`. Each of the three FAILS. The author has not seen the output.

| ID | status | reflected_in | notes |
|---|---|---|---|
| R-254〜R-256 | fixes checked by the organizer | `953876b2` | replaces "not reviewed by anyone but the author" above. `limit = 1000` and `sys.getrecursionlimit() - 20` were run by the author only |
| R-238 / R-245 | measured once more | `evidence/st32b/README.md` | run 52212449908 on `f23c9b21`, EPYC 7763, no judged miss: concurrent load at most 0.1436 s, commit at most 0.1597 s. It is outside the count of R-251 |
