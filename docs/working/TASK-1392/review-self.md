# SELF REVIEW — TASK-1392 PLAN

## I0 findings

### R-1 — multi-file WAL is unnecessary for first slice

Initial parent design inherited Legacy state/event WAL concerns. If V2 first slice stores RunState and accepted events in independently committed files, half-commit is unavoidable without a transaction protocol.

Adopted simpler equivalent:
- one atomic snapshot contains state + event stream
- one replace is the commit unit
- lock serializes CAS
- directory fsync defines durable completion

Result: half-commit is removed structurally.

### R-2 — revision / generation / event_seq must be distinct

- revision: state transition version
- generation: any durable snapshot commit, including non-state evidence/conflict
- event_seq: contiguous event order

This allows verification/failure/decision evidence without inventing state transitions.

### R-3 — conflict evidence cannot use failed expected revision as committed state

Conflict recording is a separate generation-only commit against current state revision. It records expected vs actual revision but does not change RunState revision.

### R-4 — successful response after replace but before directory fsync is unsafe

API success is returned only after directory fsync.

### R-5 — Terminal Outcome must not be encoded as a state transition

A transaction containing terminal `decision_made` cannot also append `state_transitioned` afterward. Terminality lives in RunEvent/RunEvidence, not Lifecycle State.

Resolution:
- terminal decision and transition request are mutually exclusive
- terminal decision does not increment RunState revision just to encode completion
- no later Run event is allowed

### R-6 — state enum alone must not imply all-to-all transitions

The canon lists Lifecycle State values but does not authorize arbitrary edges.

Resolution: first slice explicitly allowlists only Delivery graph edges needed by #1383 and adjacent PR convergence. WAITING_* resume is deferred until pending-action resume contract exists.

### R-7 — WAITING_* without pending_action contract would be fake durability

Resolved by keeping WAITING_* canonical values recognizable but unsupported for transition in the first slice. pending_action must remain null until a later waiting/resume contract is defined.

### R-8 — conflict evidence cannot violate terminality

A stale writer arriving after terminal Outcome cannot append STATE_CONFLICT after the terminal event. It receives terminal/stale error with zero mutation.

### R-9 — state_transitioned revision binding

Events before the transition describe the pre-transition state revision; the final state_transitioned event carries the new revision. This removes ambiguity for projection/recovery.

## Verdict

PASS for plan. Runtime remains gated by #1391 consumability and #1329 implementation preflight.

## C-1 re-run after review reflection (2026-09-25)

Scope: plan / test-cases after reflecting R-001〜R-009 (`review-external.md`).

### R-10 — idempotency must precede the revision check, and must not become a bypass

An exact retry after success always carries a stale `expected_revision`, so the ledger lookup comes first. It is not a bypass because the digest includes `expected_revision` and `transition`, and a hit performs zero mutation.

### R-11 — the stored state must be a checked cache, not a second truth

Strict load folds every event (per-event revision, allowlist edges, bound context) and the ledger `result_revision`. A snapshot whose `snapshot_ref` was recomputed after tampering with any of these is rejected (ST-28c〜h).

### R-12 — conflict evidence must be bounded without letting a refused request commit later

Per-transaction and per-revision caps bound growth. A future `expected_revision` is refused outright, so unrecorded (suppressed / invalid) requests can never become current and commit later.

### Checklist

| item | result |
|---|---|
| pbi-input scope covered (incl. "idempotent transaction retry") | PASS |
| TASK-1391 contract (exact retry → no second event; state/conflict evidence owned by #1392) | PASS |
| every new rule has a TC | PASS (ST-21a〜m, ST-28b〜h) |
| scope creep (no CLI, no event vocabulary beyond state/conflict evidence) | PASS |
| open decisions surfaced | WARN — [P1] no-WAL single snapshot / [P2] trusted runtime_root / `MAX_CONFLICTS_PER_REVISION` value are Human / RED-fixture decisions |

### Verdict

PASS with WARN (open decisions above). The adversarial round did not converge (new classes R-006〜R-009), so C-2 must run at least 2 rounds before C-3.

## C-1 re-run after model B and C-2 R2 (2026-09-25)

Supersedes R-10 / R-11 above where they mention a stored ledger or stored state: under model B nothing derived is stored.

### R-13 — one truth

Stored: RunEvents in #1392 envelopes (`transaction_id`, `kind`, `expected_revision`, `transition`, with per-kind null rules). Everything else — RunState, generation, per-transaction results, replay index — is derived by the fold on each load. Every stored field that could duplicate a derived value is either null by rule or cross-checked on load (R-030).

### R-14 — idempotency is narrow on purpose

Replay only for committed create / commit, with a digest computed solely from recomputable data (R-035). Conflicts are outside idempotency (R-029): a conflicted id is answered live. Tampering by a writer who can recompute `snapshot_ref` is outside the guarantee (R-031).

### R-15 — Replan changes bindings only at one defined point

One re-binding `plan_contract_bound` per `REPLANNING` visit; `harness_manifest_ref` never changes (R-034).

### Checklist

| item | result |
|---|---|
| pbi-input scope (incl. idempotent retry, with the R-017 revision note) | PASS |
| canon consistency (§4 principle text and fixture rows agree) | PASS |
| TASK-1391 contract (exact retry → no second event; state/conflict payloads owned by #1392) | PASS |
| every new rule has a TC (ST-21d〜e2, 28c〜k, 30a〜d, 41〜43a) | PASS |
| dependencies surfaced as Preflight (strip/finalize round trip, re-binding event, decision payload keys and size, event type names) | PASS |
| open decisions | WARN — [P1] no-WAL single snapshot / [P2] trusted runtime_root / provisional `MAX_*` values (Human C-3) |

### Verdict

PASS with WARN. C-2 has not converged (R2 found new classes); C-3 waits for a round without new classes.

## C-1 re-run after C-2 R3 (2026-09-25)

| item | result |
|---|---|
| create and commit share the draft rules (binding keys, envelope keys, #1392-owned types) | PASS (R-038 / R-039) |
| every stored `state_transitioned` position is constrained on load | PASS (R-039) |
| conflicted id behaviour needs no stored digest | PASS (R-037) |
| per-event binding across a re-binding | PASS (R-040) |
| Decision states enforced as a check | PASS (R-041) |
| canon principle and fixture rows agree (incl. non-recording paths) | PASS (R-044) |
| TC references exist (no removed IDs referenced in plan) | PASS (R-045) |
| external dependencies surfaced in Preflight (#1391 re-binding segment, strip round trip, top-level binding keys, decision payload keys and size, event type names) | PASS |
| open decisions | WARN — [P1] / [P2] / provisional `MAX_*` (Human C-3) |

Verdict: PASS with WARN. C-2 still not converged.

## C-1 re-run after C-2 R4 / R5 (2026-09-28)

**Supersedes** R-10, R-13 and R-14 above and the idempotency rows of the earlier checklists: since R-046 there is no `transaction_id`, replay, digest or conflicted set, and the envelope stores only `kind`.

### R-16 — no duplicate commit without idempotency

The CAS token is (`revision`, `position`); every successful commit advances `position`, so a resend with the same token is stale whether or not it transitions (R-049). Classification checks ahead first (R-055). Recovery from a lost response with a re-read token is guaranteed only for a single writer, using the `position == expected + 1` rule (R-054).

### R-17 — binding has one channel

`run_id` and binding values come only from API arguments and reach #1391 as `bound_context`; drafts never carry them (R-047).

### Checklist

| item | result |
|---|---|
| no stored value duplicates a derived one (envelope = `kind` + events) | PASS |
| every retry path has a defined outcome (same token → STATE_CONFLICT; re-read token → single-writer rule; ahead → InvalidExpectedRevision) | PASS (ST-21, 21b, 21h, 21s) |
| reserve judged after appending, for commits and conflicts | PASS (R-057, ST-30e) |
| conflict cap counted per position | PASS (R-056, ST-21g / 21g2) |
| canon §4 / taxonomy consistent with the plan (position, single writer, non-recording paths) | PASS |
| TCs have an executable input (ST-06 / 07 / 28a reworked) | PASS |
| open decisions | WARN — [P1] / [P2] / provisional `MAX_*` (Human C-3) |

Verdict: PASS with WARN. C-2 R5 found new classes (all closed by specification); C-3 waits for a round without new classes.

## C-1 re-run after C-2 R6 (2026-09-28)

Supersedes the R-16 sentence about the single-writer landed check (R-054 was replaced by R-060).

| item | result |
|---|---|
| #1392's retry guarantee is stated only as "same token never applies twice"; no landed-check rule remains in plan / TCs | PASS (R-060; ST-21s withdrawn) |
| recovery contract for #1395 written (discard, `load_run`, derive from the stream) in plan, todo and canon §4 | PASS |
| `load_run` returns only durable snapshots | PASS (R-061, ST-19a) |
| no remnant "per revision" cap wording | PASS (R-062) |
| sibling rejection scoped to this Run | PASS (R-063) |
| open decisions | WARN — [P1] / [P2] / provisional `MAX_*` (Human C-3) |

Verdict: PASS with WARN. C-2 R6 found new classes; C-3 waits for a round without new classes.

## C-1 re-run after C-2 R7 (2026-09-28)

| item | result |
|---|---|
| every outcome #1392 can return is mapped to re-derive or stop in the #1395 contract | PASS (R-065 / R-066 / R-067) |
| re-derivation is bounded | PASS (`MAX_REDERIVE_PER_POSITION`) |
| flush failure defined per step | PASS (R-067) |
| lock waits bounded; read path requirements stated | PASS (R-068) |
| guarantees worded as "same token" everywhere | PASS (R-069) |
| strict-load rules each have a TC | PASS (R-070) |
| open decisions | WARN — [P1] / [P2] / provisional `MAX_*`, `LOCK_WAIT_TIMEOUT`, `MAX_REDERIVE_PER_POSITION` (Human C-3) |

Verdict: PASS with WARN.

## C-1 re-run after C-2 R8 (2026-09-28)

| item | result |
|---|---|
| closed outcome set; every outcome (incl. unexpected exceptions) mapped once in the #1395 table | PASS (R-072, ST-49) |
| stop / unknown durability / missing Run persist across restarts | PASS (halt marker R-071, ST-48〜48d) |
| create is derived only for a freshly issued run_id | PASS (R-073) |
| read guarantee worded with its exception | PASS (R-075) |
| canon §4 paragraph consistent with the plan | PASS (R-076) |
| open decisions | WARN — [P1] / [P2] / provisional constants (`MAX_*`, `LOCK_WAIT_TIMEOUT`, `MAX_REDERIVE_PER_POSITION`, `MAX_BUSY_RETRIES`) (Human C-3) |

Verdict: PASS with WARN.

## C-1 re-run after C-2 R9 (2026-09-28)

| item | result |
|---|---|
| no crash point between replace and a durable halt decision (pending marker written before replace, resolved on every operation) | PASS (R-077, ST-19b〜d) |
| marker presence independent of content / type | PASS (R-078) |
| marker checked after the lock by every operation | PASS (R-079) |
| `halt_run` outcomes closed; stop completion defined; no recursion | PASS (R-080) |
| Human unhalt procedure per reason | PASS (R-081) |
| #1395 handoff line matches the plan table | PASS (R-082) |
| open decisions | WARN — [P1] / [P2] / provisional constants; cost of the extra flushes per commit (performance fixture) (Human C-3) |

Verdict: PASS with WARN.

## C-1 re-run after C-2 R10 (2026-09-28)

| item | result |
|---|---|
| every replace path writes the pending marker first (create, commit, conflict) | PASS (R-086) |
| every flush failure has a defined result, including pending removal and pending resolution | PASS (R-085) |
| unhalt procedure clears both markers; `halt_run` never blocked by pending | PASS (R-084) |
| fault matrix and TCs cover the pending stages and allow the halt outcome | PASS (R-087 / R-088) |
| no redundant durability mechanism left (`load_run` flush removed) | PASS (R-089) |
| open decisions | WARN — [P1] / [P2] / provisional constants / flush cost (Human C-3) |

Verdict: PASS with WARN.

## C-1 re-run after C-2 R11 (2026-09-28)

| item | result |
|---|---|
| directory flushes in a call use one descriptor opened before the first mutation | PASS (R-090, ST-50; residual on platforms without per-descriptor error reporting) |
| every halt-marker write failure has a defined result | PASS (R-091) |
| every busy loop is bounded | PASS (R-092) |
| every replace path, including Human restore, flushes file and directory | PASS (R-093) |
| no remnant of the removed `load_run` flush | PASS (R-094) |
| open decisions | WARN — [P1] / [P2] / provisional constants / flush cost (Human C-3) |

Verdict: PASS with WARN.

## C-1 final re-run after C-2 convergence (2026-09-28)

| item | result |
|---|---|
| every access in a call bound to one directory descriptor; root identity checked after the lock | PASS (R-095, ST-39a / ST-50) |
| platform scope stated consistently (plan, canon) | PASS (R-096) |
| every flush failure has a defined result | PASS (R-097) |
| TCs within the declared test scope | PASS (R-098) |
| C-2 converged with a recorded residual threat model | PASS (review-external "C-2 convergence") |
| open decisions | WARN — for Human C-3: [P1] model B / bounds / durability / flush cost; [P2] CAS scope per root; provisional constants; acceptance of the residual threat model |

Verdict: **PASS with WARN** — ready for Human C-3.

## C-1 simple re-run after the C-3 preparation revision (2026-10-22)

| item | result |
|---|---|
| every R-099〜R-104 reflected exactly once, at the cited plan / todo / test-cases location | PASS |
| #1422 owner freeze (B-3 / B-4 / B-5) consistent with Decision-bound checks 1 / 2 / 3 and strict-load re-check | PASS (R-099 / R-102) |
| `SnapshotInvalid` defined as stricter than INCONCLUSIVE and covered by a TC | PASS (R-100, ST-51) |
| size-bound dependency points at #1393 I-11 / PF-5 that exist in TASK-1393 plan | PASS (R-101) |
| Human decisions P1〜P4 recorded without widening scope | PASS (R-103) |
| #1391 dependency status dated and verified | PASS (R-104) |
| open items | WARN — exec still blocked by #1391 consumable / #1393 PF-5 / #1329 preflight (unchanged); `approvals/c3.json` is Human-issued |

Verdict: **PASS with WARN** — ready for Human C-3 (c3.json issuance).

## C-1 simple re-run after the #1393 PF-5 follow-up (2026-10-23)

| item | result |
|---|---|
| reserve matches PF-5-1: whole-event `MAX_DECISION_EVENT_BYTES`, envelope overhead 0 (TASK-1393 R-085, plan "Payload size") | PASS (R-105) |
| constants sourced from `limits.py` owned by #1393 (PF-5-2) and fixture-fixed values (PF-5-3) | PASS (R-106 / R-107) |
| "not claimed" condition consistent with the agreed but not yet implemented state | PASS (R-107; todo Preflight requires `limits.py` on main) |
| no other plan section still sizes the Decision by payload: grep of `envelope overhead` / `payload <= MAX` / `TERMINAL_RESERVE` — "Current verdict" (PF-5 agreement) and conflict reserve (R-032) agree | PASS |
| `MAX_EVENTS_PER_RUN` / `MAX_SNAPSHOT_BYTES`, ST-30c rejection owner, R-033 scope unchanged | PASS |
| AC / TC linkage: ST-30a / ST-30c / ST-30e still cover the reserve; ST-30e names the whole-event maximum | PASS |
| key names (PF-5-4) | PASS — no impact; #1392 reads only `decided_in_state` / `action` / `outcome` / `input_last_event_seq` (R-108) |
| open items | WARN — ST-30c and the plan sentence keep the wording "#1391 payload validation" (owner kept as instructed; with the whole-event bound the check is #1391 event validation — wording left for C-3); plan_hash changed, so `approvals/c3.json` must be re-issued by a Human; exec still blocked by #1391 consumable / `limits.py` on main / #1329 preflight |

Verdict: **PASS with WARN** — ready for Human C-3 re-approval (c3.json issuance).

## C-1 simple re-run after Replan B C-2 convergence (2026-12-11)

| item | result |
|---|---|
| Replan B decision reflected once (plan "Verified-prefix checkpoint", Replan trigger, strict-load guarantee narrowed, residuals, #1391 dependency) | PASS |
| C-2 R1〜R6 findings R-109〜R-161 each have a disposition and a ledger / status row in `review-external.md` | PASS |
| convergence by §7-quater: R6 no new class in either lane; residual threat model recorded in `review-external.md` "Convergence (Replan B)" and in plan residual bullets | PASS |
| no stale derived-identity form: grep of `[0-9]{1,6}$` / `` `sha256:` + 64 `` / "from the #1391 API" — only historical "replacing / replaces" mentions remain (plan:315 / 326) | PASS |
| AC / TC linkage: new rules map to ST-30f, ST-32b, ST-52a / 52a+ / 52b / 52c / 52g / 52k; todo RED/GREEN item lists them (R-158) | PASS |
| Stop condition / Replan triggers with machine values (C1-LOOP-01 / 02): threshold p95 ≤ 200 ms unchanged; next trigger stated (plan "Size and cost bound") | PASS |
| request §8 consistent (items 1〜7 in order; grammar, reserved `/0`, CI diff bump check) | PASS |
| open items | WARN — performance unproven until ST-32b on the CI runner with final shape checks (R-149); exec blocked until the #1391 incremental API (incl. `VALIDATOR_REF` grammar and golden vectors) is on main (request posted by a Human); plan_hash changed, so `approvals/c3.json` must be issued by a Human |

Verdict: **PASS with WARN** — ready for Human C-3 (c3.json issuance; plan.md sha256 `d635144b91d94298fca7ddfbafa0f7d1185f18592382021d936fdfaaabfaeaa6` at this commit).

## C-1 simple re-run after the pre-C-3 review revision (2026-12-23)

| item | result |
|---|---|
| option A reflected (Human decision 2026-12-22); 200 ms, 8 MiB and Q-2(b) unchanged; no further #1391 contract change | PASS |
| R-162〜R-174 each have a row, evidence and a place in the plan or the test cases; R and ST references resolve, no duplicate ST row, code fences and table columns consistent (script check) | PASS |
| reviewer-only claims (rollback, event count, stale text, nesting, shared lock) checked against the code or by a run before reflection | PASS |
| largest Decision and 2,046-event light histories fit the node bound (computed) | PASS (306 and at most 55,243 of 60,160) |
| every new rule has a test: ST-53f, ST-54〜54d, ST-55 / 55a, ST-56〜56e, ST-57, ST-58 | PASS |
| rollback stated for each new implementation item in todo | PASS |
| Stop condition / Replan trigger with machine values (C1-LOOP-01 / 02): p95 ≤ 200 ms per shape and path; a miss returns to the Human | PASS |
| valid histories excluded by the bound | WARN — 256-input Decisions stop after 199 rounds (R-164); Human to confirm |
| provisional node bound | WARN — likely to miss 200 ms for concurrent load on CI (R-165); unproven until ST-32b |
| CI job time for the ST-32b matrix | WARN — may exceed the 10-minute limit (R-174) |
| convergence | WARN — 3 new failure classes; independent re-review needed before C-3 |
| not measured | WARN — the lock creation race on Linux (R-168); CI of this revision |

Verdict: **PASS with WARN** — not yet ready for Human C-3; the independent re-review comes first (plan.md sha256 `9cc5d366906dc652e25c626fe8eb520d662654ef9b785038ccee2f406e07a1bb`).

## C-1 simple re-run after the A + B revision (2026-12-24)

| item | result |
|---|---|
| options A + B reflected (Human decision 2026-12-23); no text still says that option B is not adopted, except as history; 200 ms, 8 MiB and Q-2(b) unchanged | PASS |
| R-175〜R-185 each have a row, evidence and a place in the plan or the test cases; R and ST references resolve, no duplicate ST row, code fences and table columns consistent (script check) | PASS |
| reviewer claims checked by a run or in the code before reflection; the one that did not hold (a flat reserve is enough) is recorded as not adopted | PASS |
| option B: precondition, effect of a caller changing the result, separation of the public Snapshot, tail copy, default and tests are stated | PASS |
| every Run can end at each of the three bounds; the state does not recur after the evidence event | PASS as a rule (argument and local prototype); the implementation is judged by ST-60〜60d |
| every new rule has a test: ST-59〜59b, ST-60〜60d, ST-61, ST-62〜62b, ST-63 | PASS |
| rollback stated for each new implementation item in todo | PASS |
| Stop condition / Replan trigger with machine values (C1-LOOP-01 / 02): p95 ≤ 200 ms per shape and path; a miss returns to the Human | PASS |
| scope: #1391-owned changes listed for the Human; the `TypeError` fix goes beyond the approval that names option B | WARN — Human to confirm at C-3 |
| provisional node bound | WARN — highest local estimate 182 ms of 200; unproven until ST-32b on CI |
| shapes outside the guarantee | WARN — huge integers and very large single commits (R-181) |
| CI job time for the ST-32b matrix | WARN — up to about 364 s where about 3 min are left (R-185) |
| convergence | WARN — 2 new failure classes, and the design lane of the re-review was not carried out |
| not measured | WARN — CI of this revision; the lock creation race on Linux (R-168) |

Verdict: **PASS with WARN** — not yet ready for Human C-3; an independent re-review with both lanes comes first (plan.md sha256 `699e12272547019ba902d57ab5e492303a3ee60ba1f673e88ea932ebc1f97e06`).

## C-1 simple re-run after the input limits and halt policy revision (2026-12-24)

| item | result |
|---|---|
| both Human decisions of 2026-12-24 reflected with the decided values; 200 ms, 8 MiB, 65,536, options A + B and Q-2(b) unchanged | PASS |
| R-186〜R-201 each have a row; R and ST references resolve, no duplicate ST row, code fences and table columns consistent (script check) | PASS |
| findings checked by a run or in the code before reflection; the one that did not hold (the key walk has no effect) is recorded with the reason | PASS |
| existing tests, golden vectors and the largest Decision fit the new limits | PASS (238 tests on a copy) |
| the guarantee says "end in a Decision state, stop in any other"; outcome table, reserve rule, ST-60 series and #1395 handoff agree | PASS as a rule (local prototype); the implementation is judged by ST-60〜60f |
| every new rule has a test: ST-57, ST-60e / 60f, ST-62a, ST-64〜64c, ST-65, ST-66 / 66a, ST-32b fixtures and shapes | PASS |
| rollback stated for each new implementation item in todo | PASS |
| Stop condition / Replan trigger with machine values (C1-LOOP-01 / 02): p95 ≤ 200 ms per shape and path; a miss returns to the Human | PASS |
| shapes above 200 ms in the local estimate | WARN — 203〜246 ms for a commit at both limits, 203〜212 ms for two kinds of full history (R-192); Human to decide |
| stop reason for ending at a storage bound | WARN — accepted by #1391, not named by the taxonomy (R-188); Human to confirm |
| scope: the `TypeError` fix in #1391 goes beyond the approval that names option B | WARN — Human to confirm at C-3 |
| CI job time for the ST-32b matrix | WARN — up to about 452 s where about 3 min are left (R-185 / R-191) |
| findings not received | WARN — design L-4 / L-5 (R-201) |
| convergence | WARN — 1 new failure class; this revision has had no independent review |
| not measured | WARN — CI of this revision; the lock creation race on Linux (R-168); conflict recording on three of the heaviest histories |

Verdict: **PASS with WARN** — ready to be put to the Human for C-3 with the WARN items above visible (plan.md sha256 `3df0a18befd6853f527800ce8c23af40ed470e80a4197f5f7dda0507de277e6e`).

## C-1 simple re-run after the verdict scope revision (2026-12-24)

| item | result |
|---|---|
| the Human decision on the 200 ms scope is reflected and stated as **narrower** than the original request; 200 ms, 8 MiB, integrity checks and input limits unchanged | PASS |
| the two groups are defined by content; Exit evidence, Replan trigger, "fixing the value", the matrix and todo agree | PASS |
| R-202〜R-219 each have one row and a place in the documents; R-201 closed; existing rows of `review-external.md` unchanged; R and ST references resolve, no duplicate ST row, fences and table columns consistent, no local path (script check) | PASS |
| findings about behaviour checked by a run or in the code before reflection | PASS |
| every new rule has a test: ST-60g, ST-62a (4), ST-63, ST-64 / 64d, ST-65a, ST-66b | PASS |
| the retry with minimal evidence does not change the reserve calculation | PASS as a rule (argument and local prototype, 6 cases); the implementation is judged by ST-60g |
| rollback stated for each implementation item in todo | PASS |
| Stop condition / Replan trigger with machine values (C1-LOOP-01 / 02): p95 ≤ 200 ms per judged shape and path; a miss returns to the Human | PASS |
| judged shapes | WARN — local estimate at most 147 ms, not confirmed on CI |
| recorded shapes | WARN — residual risk: load about 320 ms, commit about 305 ms (R-203); no longer promised to meet 200 ms |
| CI job time for the ST-32b matrix | WARN — up to about 659 s against a 10-minute job limit (R-219); Human to choose |
| stop reason for ending at a storage bound; scope of the `TypeError` fix in #1391 | WARN — Human to confirm at C-3 (R-188 / R-178) |
| convergence | WARN — no new failure class in this round, but this revision has had no independent review |
| not measured | WARN — CI of this revision; the lock creation race on Linux (R-168) |

Verdict: **PASS with WARN** — ready to be put to the Human for C-3 with the WARN items above visible (plan.md sha256 `1e0a776b1f81172ce42cbc07b483ef3dbff05fc7852b9e3e30902557922516e1`).

## C-1 simple re-run after the independent review of `77cfa65f` (2026-12-24)

| item | result |
|---|---|
| the six findings are reflected as R-220〜R-225, one row each; design, limits and 200 ms unchanged | PASS |
| the groups follow from the content also for commits; plan, matrix, todo and shape counts agree (judged 11 + 4, recorded 9 + 4) | PASS |
| every measurement of the ST-32b row has a group; the job time adds up (340 + 260 + 322 = 922 s) | PASS |
| outcome table, its two exceptions, R-042, ST-60g and the #1395 handoff agree on a Decision made outdated by a stale conflict; the rebuild is bounded | PASS as a rule (argument only); the implementation is judged by ST-60g and by #1395's tests |
| `create_run` and the node bounds: plan "Node bound", ST-56 and ST-64d agree | PASS |
| `review-external.md` and `decision-log.jsonl` only appended; R and ST references resolve, no duplicate ST row, fences and table columns consistent, no local path (script check) | PASS |
| Stop condition / Replan trigger with machine values (C1-LOOP-01 / 02): p95 ≤ 200 ms per judged shape, path and further measurement; a miss returns to the Human | PASS |
| judged shapes | WARN — may miss on CI: 147 ms is converted from the minimum; the local p95 converts to about 267〜302 ms for the three heaviest loads and 246 ms for the commit at both limits (R-221) |
| further judged measurements | WARN — no local estimate with the present limits (R-223) |
| recorded shapes | WARN — residual risk: load about 320 ms, commit about 305 ms, the largest found and not an upper bound (R-203 / R-221) |
| CI job time for ST-32b | WARN — up to about 922 s against a 10-minute job limit (R-223); Human to choose |
| stop reason for ending at a storage bound; scope of the `TypeError` fix in #1391 | WARN — Human to confirm at C-3 (R-188 / R-178) |
| convergence | WARN — no new failure class, but this revision has had no independent review |
| not measured | WARN — CI of this revision; the lock creation race on Linux (R-168); ST-60g for the node bound (arithmetic only) |

Verdict: **PASS with WARN** — ready to be put to the Human for C-3 with the WARN items above visible (plan.md sha256 `b785f5ff44fed6bc514ad86c5b871af278879af2a0fe1cc8d437f856aef329d6`).

## C-1 simple re-run after the latency replan (2026-12-28)

| item | result |
|---|---|
| R-238〜R-241 are reflected in plan, test-cases and todo; 200 ms, 40 samples, the judged / recorded groups and the other limits unchanged | PASS |
| numbers derived from the event bound recomputed: 1,023 / 1,022, "What fits", fixture event counts; every remaining 2,048 is marked as the former value or is the #1393 limit | PASS |
| all 43 ST-32b fixtures (124 groups) can be built with 1,024 events and reach the same bounds | PASS on a copy; not timed |
| older measurements and estimates are kept and marked as taken with 2,048 events | PASS |
| `halt_run`: every passage on the existing marker says flush, then success, or `RuntimeUnwritable`; ST-48m (a) and (b) fail on the present code | PASS (failure seen on a copy) |
| `_walk_keys`: same results with the depth stop; without it they change (R-241) | PASS on a copy; the implementation is judged by ST-67 |
| the rule for confirming values agrees in "Exit evidence", "fixing the value", next Replan trigger, ST-32b, matrix, todo LR-8 | PASS |
| the confirmation of 65,536 and the ST-32b PASS are withdrawn in plan, evidence, handoff, status, INDEX and current-state; dated older entries are marked as history | PASS |
| each implementation item LR-1〜LR-9 has a checkpoint and a rollback, RED first | PASS |
| Stop condition / Replan trigger with machine values (C1-LOOP-01 / 02): one judged p95 above 200 ms in any run; at most three additional runs | PASS |
| append-only files only appended; R and ST references resolve; fences, table columns and links consistent; no local path (script check). `pbi-input.md` names no limit value and is unchanged | PASS |
| judged shapes with 1,024 events | WARN — about 0.16〜0.18 s from a fit over run 2, not measured on CI |
| judged commit at both limits | WARN — 0.1847 s in run 2, expected about 0.16〜0.17 s, not measured |
| recorded shapes | WARN — residual risk: up to 0.377 s (load, two readers) and 0.273 s (commit) in run 2 |
| how many events a real Run needs | WARN — unknown until #1395 fixes its budget |
| open Human items: 5 (stop reason), 9 (stored data), 10〜13 | WARN — for C-3 |
| independent review of this revision | WARN — not done |

Verdict: **PASS with WARN** — ready to be put to the Human for C-3 with the WARN items above visible (plan.md sha256 `53e08959d53135b32f2ba3f88df4a6ce851fb47e15316e67ffd7932d2433791a`).

## C-1 simple re-run after the independent review of `303bbcd1` (2026-12-28)

| item | result |
|---|---|
| the eight findings are reflected as R-242〜R-249, one row each; 200 ms, 40 samples, the judged / recorded groups, 8 MiB, 65,536 nodes, the input limits, the integrity checks and the proposed 1,024 events unchanged | PASS |
| R-242: plan "Halt marker", flush failure table, item 13, ST-48n, LR-1 / LR-2 and handoff §2 agree; no step of the design unlinks an existing `.halt.tmp` | PASS (failure and fix seen on copies for the file flush and the symlink; write and rename faults not tried) |
| R-243: "Speed-ups", item 11, ST-67 and LR-5 state the same scope; the reason for /2 is given | PASS on a copy; the implementation is judged by ST-67 |
| R-244: the counting rule is stated only in plan "fixing the value"; item 12, ST-32b, the matrix and LR-8 agree with it (two to five runs); the implementation review (LR-7a) comes before the CI runs | PASS |
| R-245 / R-249: the estimates were recomputed from the jsonl of run 2; the three alternatives use the same basis | PASS |
| R-246 / R-247: item 10, ST-30g and LR-3 agree; tests that depend on the bound are in LR-3; LR-3 and LR-6 name each other for the rollback; every item has a checkpoint or a rollback | PASS |
| R-248: the evidence states environment, method and summary values, and that the single durations were not kept | PASS |
| Stop condition / Replan trigger with machine values (C1-LOOP-01 / 02): one judged p95 above 200 ms in any run; at most five runs | PASS |
| append-only files only appended; R and ST references resolve; fences, table columns and links consistent; no local path (script check) | PASS |
| judged load with 1,024 events | WARN — about 0.163〜0.175 s from a fit over run 2 (0.194 s with its largest error), not measured on CI |
| judged commit at both limits | WARN — 0.1847 s in run 2, expected about 0.165 s, not measured |
| recorded shapes, events a real Run needs, open Human items 5, 9 and 10〜13 | WARN — unchanged from the section above |
| convergence | WARN — one new failure class (R-242); the reflection has not been checked by anyone but the author |

Verdict: **PASS with WARN** — not a C-3 approval. After the check of this reflection it can be put to the Human with the WARN items above visible (plan.md sha256 `36fe89991919e0abb15f786918895cc39e5d29f39e0be56bc402c93fbb3350b9`).

## C-1 simple re-run after the check of `5b70a86f` (2026-12-28)

| item | result |
|---|---|
| R-250〜R-253 are reflected, wording only; design, numbers and limits unchanged | PASS |
| R-250 / R-251: plan "fixing the value", item 12 and LR-8 agree on incomplete runs and on the five runs | PASS |
| R-252 / R-253: plan "Halt marker" and ST-67; the outcomes for the cyclic list were run on copies with both walks | PASS |
| append-only files only appended; references, tables, links and local paths (script check) | PASS |
| WARN items of the section above | WARN — unchanged, except that the reflection of R-242〜R-249 has now been checked by others (critical / major 0); the organizer compares the wording of R-250〜R-253 |

Verdict: **PASS with WARN** — not a C-3 approval (plan.md sha256 `73fb2237e2f1111cda3cea7ecc4533c904302b9b08bf4c1862b12592d0880fa2`).
