# TEST CASES — TASK-1392 / #1392

> 2026-09-25: idempotency removed from the first slice (Human decision R-046). The former ST-21a〜m / 21d2 / 21e2 / 21f2 / 42 (replay, transaction_id, digest) are withdrawn; see `review-external.md` for their history.

| ID | Condition | Expected |
|---|---|---|
| ST-01 | create_run | `lifecycle_state=PLAN_VERIFYING`, revision=0, position=1, generation=1, event_seq=1 |
| ST-01a | `load_run` before any Run exists | `RunNotFound` (R-066) |
| ST-02 | valid transition with token (N, P) | revision=N+1, position=P+1 |
| ST-03 | two writers with the same token (N, P) | exactly one commit succeeds |
| ST-04 | stale writer | RevisionConflict + state revision unchanged |
| ST-05 | non-terminal conflict event | generation +1, conflict evidence appended |
| ST-05a | stale writer after terminal Outcome | `RunTerminal`, no new event/generation |
| ST-06 | `rebinding` that changes `harness_manifest_ref` | reject (commit and load) |
| ST-07 | `rebinding` outside `REPLANNING` (the only request path that could change `plan_hash` / `source_sha`) | reject; see ST-43a for the full set |
| ST-08 | transition target / stored `to_state` = BLOCKED | reject (commit and load) |
| ST-09 | transition target / stored `to_state` = NO_PROGRESS | reject (commit and load) |
| ST-10 | transition target / stored `to_state` = MERGE_READY | reject (commit and load) |
| ST-11 | event gap/invalid append | reject before durable replace |
| ST-12 | snapshot_ref tamper | reject |
| ST-13 | event tamper | reject |
| ST-14 | duplicate JSON key; also in an otherwise valid `.pending` (R-255) | reject; for `.pending`: `RunHalted` (`DURABILITY_UNKNOWN`), snapshot unchanged, `.pending` stays |
| ST-14a | invalid UTF-8 / unknown `schema_version` | reject |
| ST-15 | NaN/Infinity | reject |
| ST-16 | path traversal run id | reject |
| ST-16a | file `run_id` differs from the file name / events' `run_id` | strict load reject |
| ST-17 | snapshot symlink | reject |
| ST-17a | lock file is a symlink | reject (no-follow open) |
| ST-18 | crash before replace (after `.pending.tmp` only / after the pending replace / after its directory flush) | old snapshot only; the leftover `.pending.tmp` or pending marker matching the old ref is removed on the next call, no halt (R-087) |
| ST-18a | pending marker write or its directory flush fails | `RuntimeUnwritable`, zero mutation, nothing replaced |
| ST-18b | resolving a pending marker that matches the old ref, and the directory flush after its removal fails | `RuntimeUnwritable`, the call does not proceed; `RuntimeUnwritable` is in #1395's stop class, so the next resolution happens only after a Human handles the stop (R-085) |
| ST-18e | resolving a new-ref pending marker, and writing the halt marker fails | `RunHalted` (reason `DURABILITY_UNKNOWN` from the pending marker); every later call halts again from the leftover pending marker (R-091) |
| ST-18f | pending marker present, no snapshot, `old_snapshot_ref` not null | `RunHalted` (the snapshot disappeared after the replace) |
| ST-18c | `create_run` crash with `old_snapshot_ref = null`: before the replace / after the replace | no snapshot → pending removed, create may proceed / snapshot present → `RunHalted` |
| ST-18d | conflict recording crashes after its replace, before step 14 | next call returns `RunHalted` (pending applies to conflict recording, R-086) |
| ST-19 | crash after a successful step 14 and pending removal, before API return | new snapshot authoritative; no halt |
| ST-19b | crash after replace, before step 14 succeeds (pending marker present with the new ref) | next operation writes `DURABILITY_UNKNOWN` and returns `RunHalted` (R-077) |
| ST-19c | step 14 succeeds, crash before the pending marker is removed | next operation halts (conservative; documented) |
| ST-19d | pending marker unreadable / symlink | halted (R-077 / R-078) |
| ST-19a | writer crashes after replace, before the directory fsync; then `load_run` | `load_run` never returns that snapshot: the pending marker halts the Run (as ST-19b); `load_run` does not flush the directory itself (R-089) |
| ST-19e | step 14 succeeds, the directory flush after removing the pending marker fails | the commit returns success; if a crash then undoes the removal, the next call halts (R-085) |
| ST-20 | stale temp file | deterministic cleanup/ignore under lock |
| ST-21 | a committed request with a transition resent after its response was lost (same body, same token) | `STATE_CONFLICT`; its drafts are not appended a second time; conflict evidence recorded within the bound (R-046) |
| ST-21b | a committed **events-only** request resent (revision unchanged, `expected_revision` still equal) | `STATE_CONFLICT` because `expected_position` is stale; no second copy of its events (R-049; the original R-001) |
| ST-21q | a stale writer's conflict is recorded while a legitimate writer holds the current token | the legitimate commit still succeeds (`conflict` envelopes do not advance `position`) |
| ST-21r | token with a current revision but a stale position, or the reverse | `STATE_CONFLICT` (stale) |
| ST-21e | `create_run` resent after its response was lost: (a) crash after step 14 and pending removal / (b) crash between replace and step 14 | (a) `RunAlreadyExists`, zero mutation; `load_run` shows the created Run / (b) `RunHalted` via the pending marker (R-046 / R-077) |
| ST-21g | conflicts at one position exceed `MAX_CONFLICTS_PER_POSITION` | RevisionConflict `conflict_evidence="suppressed"`, zero mutation |
| ST-21g2 | a long run of non-transition commits at one revision, with conflicts between them | conflicts are recorded again after each new position (cap counted per position, R-056) |
| ST-21h | `expected_revision` or `expected_position` greater than current, including mixed tokens such as (R+1, P−1) | `InvalidExpectedRevision`, zero mutation, no conflict event; the Run still loads (R-055) |
| ST-21s | (withdrawn with R-060: #1392 has no landed-check rule; recovery is #1395's re-derivation from the stream) | — |
| ST-21t | loop_contract_ref supplied as a binding/rebinding argument, missing from the bound payload, or binding keys injected into the payload | reject (R-047) |
| ST-21i | the same ahead request after the store reaches that token (revision and position) | ordinary CAS: commits (R-048) |
| ST-21l | empty commit (no drafts, no transition) | reject, zero mutation |
| ST-21n | `create_run` / `commit` with a draft containing a binding key or an envelope key at top level | reject, zero mutation (R-047) |
| ST-21o | `create_run` with an invalid `run_id` or a `plan_event_draft` that is not `plan_contract_bound` | reject |
| ST-21p | `create_run` binds `harness_manifest_ref` / `plan_hash` / `source_sha` from the `binding` argument | the first event carries exactly those values (R-047) |
| ST-22 | multiple non-state events one transaction | contiguous event_seq; revision unchanged |
| ST-23 | non-terminal transition + other events | state_transitioned is transaction-final event and carries new revision |
| ST-23a | terminal decision + state transition request | reject before commit |
| ST-23c | terminal `decision_made` followed by another draft in the same transaction | reject before commit (terminal decision must be the final event) |
| ST-23b | terminal decision only | commit without RunState revision increment |
| ST-24 | terminal stream then append | reject through #1391 |
| ST-25 | direct event writer duplicated in #1392 | static boundary FAIL |
| ST-26 | merge/promotion primitive | static boundary FAIL |
| ST-27 | unsupported state edge, e.g. EXECUTING -> REPAIRING | reject |
| ST-28 | transition to/from WAITING_* without resume contract | reject in first slice |
| ST-28a | (merged into ST-28c: a non-null `pending_action` is not representable in model B; any key that could carry it is an unknown key) | — |
| ST-28c | file contains a stored `state` / `generation` / aggregate key or an envelope key other than `kind` / `events` (snapshot_ref recomputed) | strict load reject (unknown key) |
| ST-28d | bound context changes within the stream other than at a valid re-binding (snapshot_ref recomputed) | strict load reject |
| ST-28e | envelope tamper: unknown `kind` value / empty envelope / first envelope not `create` with `plan_contract_bound` / `conflict` envelope holding anything but one `state_conflict` / `state_conflict` outside a `conflict` envelope | strict load reject |
| ST-28f | non-transition or `state_conflict` event carries a revision other than the folded one (snapshot_ref recomputed) | strict load reject |
| ST-28g | stored `state_transitioned` edge outside the first-slice allowlist, e.g. EXECUTING -> REPAIRING with consistent from_state/+1 | strict load reject |
| ST-28i | accidental corruption (snapshot_ref not recomputed) | load reject. A hostile writer who recomputes `snapshot_ref` is out of scope (Trust limit, R-031) |
| ST-28k | `state_conflict` with `actual_revision` / `actual_position` ≠ fold, or a recorded token that is not stale | strict load reject (R-030 / R-049) |
| ST-30 | commit whose result would exceed `MAX_EVENTS_PER_RUN` or `MAX_SNAPSHOT_BYTES` | `SnapshotCapacityExceeded` before temp write, zero mutation |
| ST-30a | snapshot within `TERMINAL_RESERVE` of a bound, Run in `VERIFYING` | non-terminal commit rejected; terminal `decision_made` still commits |
| ST-30g | stored snapshot with more than `MAX_EVENTS_PER_RUN` (1,024) events, valid otherwise and in a Decision state (built with a raised constant) | `load_run` succeeds; a small commit and the terminal Decision are both `SnapshotCapacityExceeded`, zero mutation; `halt_run` succeeds (R-246) |
| ST-30b | ENOSPC during temp write | `RuntimeUnwritable`; old snapshot authoritative, stale temp handled as ST-20 |
| ST-30c | terminal `decision_made` larger than `MAX_DECISION_EVENT_BYTES` | rejected by #1391 payload validation (not by the capacity check) |
| ST-30e | file just outside the reserve; a small non-terminal commit would end inside it, then a maximum-size terminal Decision (whole event, envelope and binding keys included, = `MAX_DECISION_EVENT_BYTES` from `limits.py`; R-105) | the non-terminal commit is rejected (judged after appending); the terminal Decision commits (R-057) |
| ST-30d | stale conflicts arriving near the bound | conflict recorded only outside the reserve, otherwise `suppressed`; the terminal Decision still commits afterwards (R-032) |
| ST-31 | temp-file flush fails or the primitive is unavailable (macOS `F_FULLFSYNC` / unsupported platform) before replace | fail closed (`runtime_unwritable`), no fallback to plain `fsync`, old snapshot intact |
| ST-31a | directory flush fails after replace (step 14) | `DurabilityUnknown`; the result is in the stop class, not re-derived (R-067) |
| ST-32 | commit latency at the size bound on the CI runner. Fixture: state `PLAN_VERIFYING`, revision 0, `steps = 0`; events up to seq 1,003 in advance, then 20 timed commits up to **1,023** events, the non-terminal bound of that state (R-190; 2,027 and 2,047 with the event bound of 2,048). The variant that also fills the bytes needs about 7,640 characters of padding per event instead of 3,520 (R-238) | within the threshold fixed by the fixture; a miss is a Replan trigger |
| ST-32a | `load_run` latency at the size bound, alone and with two concurrent readers, on the file ST-32 leaves (`PLAN_VERIFYING`, revision 0, `steps = 0`, 1,023 events) | within the fixture threshold; a miss is a Replan trigger (R-068) |
| ST-32b | ST-32 / 32a with the verified-prefix checkpoint (Replan B), each measured separately and repeated from a restored fixture (R-115): load and concurrent load at the largest non-advancing tail **for each advance axis** (envelopes, events, bytes, nodes — R-136 / R-180); a non-advancing commit whose **post-write** tail is one below the advance point, with axes that necessarily fire together (envelopes and events at equal bounds) treated as one case (R-119 / R-138); `create_run` with an oversized `plan_contract_bound` asserts `tx_count = 1` and an empty tail, then load is timed (R-130 / R-139); an advancing commit and an advancing conflict recording from a restored fixture whose stored tail is the largest realizable below each axis (one case per axis, coinciding axes as one) and which the new write is the first to reach (R-159) (each sample asserts the checkpoint before / after; R-150); all with the final shape checks of R-141 in place (R-149); a tail where events and bytes are concentrated in multi-event envelopes up to the tail bounds (R-120); a multi-draft commit over a reference-heavy history (R-121); event count and bytes at the bound; no copy of the stream outside what is measured (R-123). **History shapes, their group and samples: see "ST-32b measurement matrix" below** (R-162 / R-165 / R-174 / R-179 / R-190 / R-191 / R-202) | **judged** shapes, and every other measurement named in this row ("Further judged measurements" below, R-223): each p95 ≤ 200 ms on the CI runner, for every such shape and path (threshold unchanged); a miss in **any** run is the next Replan trigger (plan "Size and cost bound"), also when other runs passed. One passing run does not confirm the values; the rule is in plan "fixing the value" (R-239 / R-244). **Recorded** shapes: measured in the same run and reported, no time limit; the test fails if one was not measured |
| ST-52 | equivalence for rules of the stream and the fold: every stored-stream fixture of ST-28 series / 33〜38 / 43a / 44a / 45 / 51 loaded with the checkpoint at 0, at the middle and at the end (`tx_count` = all envelopes) | the same outcome in all three: `SnapshotInvalid`, or for valid fixtures the same logical Snapshot (`snapshot_ref` compared per file, not across files) (R-112) |
| ST-52g | digest-only event_ref mismatch with intact shape and no dependent refs | `SnapshotInvalid(per_event)` when the event is in the tail or `validator_ref` mismatches (an in-grammar ref, R-160); inside a current-validator prefix with hashes recomputed: the accepted residual (R-112) |
| ST-52a | checkpoint tampered: `prefix_sha256` stale after a prefix byte change (`snapshot_ref` recomputed); `tx_count` / `prefix_len` negative / bool / out of range; `tx_count = 0` with non-zero `prefix_len` or a non-empty hash; separator not `,` (middle) or `]` (all); `checkpoint` not an object / keys missing / extra; `prefix_sha256` / `validator_ref` wrong type or format (`validator_ref` outside the grammar: 7 digits, a `sha256:` value, a trailing LF `…/1\n`, a non-ASCII digit `…/١`, a leading zero `…/01`); non-canonical header; non-canonical tail (R-116 / R-144 / R-156) | `SnapshotInvalid(checkpoint)` (or `encoding` for the header / tail cases), no Snapshot returned |
| ST-52a+ | positive controls of ST-52a: `tx_count = 0` and `tx_count = all`; a snapshot created and reloaded by the same version with the declared ref (R-158) | loads |
| ST-52b | `validator_ref` differs from the current validator: the mismatching ref is in the grammar (`run-event-validator/0`), never a malformed value (R-160); (1) prefix holds an event failing per-event validation → `SnapshotInvalid(per_event)`; (2) valid prefix → loads, the next commit re-issues the checkpoint under the current validator, the reload uses it (R-111) | as stated |
| ST-52c | malformed event with hashes recomputed: (1) in a current-validator prefix, in shapes the fold / stream rules read: missing key, wrong type, list for object, int for list, lone surrogate; (2) the same shapes and an unhashable `event_type` in the tail (R-131); (3) an unhashable `event_type` in a current-validator prefix; shapes the fold reads fixed to `fold` (`_FoldError`) and #1391 shapes to #1391's stage, each asserted separately; a test compares the fold-read inventory with the fold code (R-148); (4) a value of the right key but wrong operand type in a prefix (e.g. `state_transitioned.payload.to_state = []`) → `SnapshotInvalid(per_event)` when #1391 rejects first, and _FoldError when testing the fold alone; the inventory test records accesses dynamically and includes a mutation control (R-157) | `SnapshotInvalid` with the reason of the stage that rejects it (per #1391's stage); never an exception outside the closed outcome set (ST-49) (R-113) |
| ST-52i | an unexpected `TypeError` injected (a) inside a #1391 check and (b) inside the #1392 fold | `SnapshotInvalid(internal_exception)` in both, distinguishable from every input-violation reason; ST-52c shapes never yield `internal_exception` (R-131 / R-141) |
| ST-52j | `tx_count` = 1 with `prefix_len` at the correct `,` after envelope 2, `prefix_sha256` and `snapshot_ref` recomputed | `SnapshotInvalid(checkpoint)` with the current `validator_ref` (R-133); under another one the checkpoint is not used and the whole stream is validated |
| ST-52k | (1) frozen committed golden schema "4" snapshot (non-ASCII `evidence_ref`, never regenerated); (2) its derived variant with `validator_ref` = `run-event-validator/0` and `snapshot_ref` recomputed | (1) loads; (2) asserts the variant ref ≠ the current `VALIDATOR_REF` and, through a spy, that the full-validation path ran with verified prefix 0 (R-155); loads with full validation, the next write re-issues the checkpoint with `tx_count` = all envelopes under the current ref, the reload uses it. Run on every #1391 upgrade (R-128 / R-143 / R-147) |
| ST-52d | schema "3" snapshot | `SnapshotInvalid` (no migration) |
| ST-52e | fault matrix: each ST-18 / 19 crash point, with its own expected result from ST-18 / 19, on a commit and on a conflict recording that advance the checkpoint; the resulting snapshot's `snapshot_ref` and checkpoint compared with the old or new file exactly (R-117) | as ST-18 / 19 per point; never a checkpoint from one file and transactions from the other |
| ST-52f | commit with a valid CAS token whose first event passes and a later event fails per-event validation or a stream rule, at tail 0 and `CHECKPOINT_TAIL_MAX` − 1 | `ValidationRejected`; snapshot and checkpoint bytes unchanged; no temp / pending file created; the same token commits correct drafts afterwards (R-114) |
| ST-30f | ST-30e on schema "4": the terminal commit advances the checkpoint at the byte bound; also with a stored short ref (`run-event-validator/1`) re-issued under a maximum-width ref (6 digits) by that commit (R-145) | the terminal Decision commits (R-109) |
| ST-52h | regression guard for "no cache" (R-135): load result and commit result (`snapshot`, `transaction`) mutated by the caller, then reloaded | the reload is unaffected (R-118) |
| ST-53a | Replay identical valid transition, four-token conflict and legacy conflict on pinned main /1 and candidate /2 via full validation, resume(0) and append with a valid predecessor | Reject/reject/accept on /1, accept/accept/reject on /2. Reject mixed old/new histories. Reject missing positions, bool tokens and non-string states on /2. |
| ST-53b | Keep the original three vectors. Add the ST-53a cases with independently fixed canonical bytes and digests. Mutate the version, original expectations and vector membership separately | /1 with new semantics fails even if generic addition passes. Ref mismatch, deletion, rollback and same-version expectation drift fail. Unchanged /1 vectors remain byte stable on /2. |
| ST-53c | Inventory roots and legacy consumers. Try schema 3 and schema 4 with unknown or corrupt metadata, then a valid older validator ref with correct hashes (ST-52d/k) | No snapshot replacement on rejection. Isolated tests may proceed before inventory completion. Schema 3 and malformed metadata stop. A valid ref mismatch forces prefix zero, accepts valid events and rejects invalid events. Unknown usage or required data preservation blocks rollout pending migration review. |
| ST-53d | Compare delivery_runtime.py and run_state.py to 4350e420, exercise a stale provisional-store revision and assert the four CAS fields, run TA-87 and TA-93, inspect execution logs | No adapter switch or legacy deletion, no fixture expectation relaxation. Both pass. Owner migration remains with #1395. |
| ST-47 | lock held longer than `LOCK_WAIT_TIMEOUT` | `create_run` / `commit` / `load_run` / `halt_run` return `RuntimeBusy` without reading or writing the snapshot (only the lock file may have been created) (R-068) |
| ST-47a | read-only `runtime_root` | `load_run` fails closed (`RuntimeUnwritable`) |
| ST-48 | halt marker present | `create_run` / `commit` / `load_run` return `RunHalted` with its reason; the snapshot is neither read nor written (R-071) |
| ST-48a | directory flush fails after replace (commit or create) | the `DURABILITY_UNKNOWN` marker is written before `DurabilityUnknown` is returned; every later call, including `load_run`, returns `RunHalted` (R-075) |
| ST-48l | `halt_run` keeps getting `RuntimeBusy` (lock holder hung) | after `MAX_HALT_BUSY_RETRIES`, #1395 raises to a Human and does not resume the Run (R-092) |
| ST-50 | structural: every open / read / write / replace / unlink / flush in `create_run`, `commit` (incl. conflict recording), pending resolution, `load_run` and `halt_run` goes through the one descriptor opened at the start of the call (spy on the file-system layer) | no path-based access; one descriptor per call (R-090) |
| ST-51 | stored stream fails a strict-load check, incl. a B-3 / B-4 / B-5 re-check (input freshness, decided state, derived transition) | `load_run` returns `SnapshotInvalid`, no Snapshot / RunState is returned, #1395 maps it to the stop class; never reported as PASS or INCONCLUSIVE (R-100) |
| ST-50a | optional, Linux ≥ 4.13 with an error-injecting device: Run B's flush consumes an error caused by Run A's replace, then A runs step 14 | A observes the error → `DurabilityUnknown` (OS behaviour; not part of the default suite, per Durability definition) |
| ST-48b | `halt_run(RUN_MISSING)` for a `run_id` with no snapshot, then `create_run` | `RunHalted`; the Run cannot be silently recreated (R-073) |
| ST-48c | writing the halt marker itself fails after a step-14 failure | `DurabilityUnknown` is still returned; the pending marker keeps the Run halted on the next call (ST-19b) |
| ST-48d | `halt_run` when a marker already exists, and two concurrent `halt_run` calls | the first marker is kept; both calls succeed, each after a directory flush (R-240) |
| ST-48m | `halt_run` when an earlier `halt_run` failed in the directory flush after the rename (injected): (a) the second call's flush succeeds, (b) the second call's flush fails too, (c) the marker after both; and only `.halt.tmp` present without a fault | the first call returns `RuntimeUnwritable`. (a) success, and the directory flush was called in the second call; (b) `RuntimeUnwritable` again; (c) reason and evidence are those of the first call. With only `.halt.tmp` as a regular file, the marker is written as before (failures: ST-48n). **RED**: on the code before the fix, (a) and (b) must fail, because the second call returns success without a flush (seen on a copy of `a89434c9`); (c) passes there (R-240) |
| ST-48n | a Run with a snapshot is halted only by a `.halt.tmp` that was there before the call, then `halt_run` fails: (a) regular file, the write or the file flush fails (injected); (b) dangling symlink, nothing injected; (c) regular file, the rename fails (injected); (d) control: no entry before, the file flush fails | (a)〜(c) `RuntimeUnwritable`, the entry is still there, and `load_run` and `commit` keep returning `RunHalted`; after (a) and (c) a further `halt_run` without a fault succeeds, after (b) it stays `RuntimeUnwritable`. (d) `RuntimeUnwritable`, no `.halt.tmp` left, the Run is not halted, as today. **RED**: on the code before the fix, (a)〜(c) must fail because the call removes the entry ((a) with the file flush and (b) seen on a copy; the write fault and (c) follow from the same `except` branch); (d) passes there (R-242) |
| ST-48e | halt marker is corrupt / a dangling symlink / only `.halt.tmp` exists | `RunHalted` (reason `UNREADABLE` when unparseable); presence decided by `lstat` (R-078) |
| ST-48f | `halt_run` acquires the lock between another caller's lock wait and its commit | the commit sees the marker after taking the lock and returns `RunHalted`; no commit lands after a halt (R-079) |
| ST-48g | `halt_run` with an unknown reason / on a read-only root / with a replaced lock inode | `ValidationRejected` / `RuntimeUnwritable` / `RuntimePathChanged` (R-080) |
| ST-48h | a Human removes the marker after following the unhalt procedure | the next call proceeds; removal is followed by a directory flush (R-081; operator procedure, checked by the handoff review, not by #1392 code) |
| ST-48i | halt marker and a new-ref pending marker both present; the Human removes only the halt marker | the next call resolves the pending marker and halts again; removing both per the procedure lets the Run proceed (R-084) |
| ST-48j | `halt_run` while a pending marker is present | `halt_run` does not resolve the pending marker, writes (or keeps) the halt marker and returns success (R-084) |
| ST-48k | halt marker and pending marker both present, any other call | `RunHalted` from the halt marker; the pending marker is not touched (halt is checked first) |
| ST-49a (#1395 handoff) | `RunNotFound` for a run_id that #1395 has received a successful `create_run` or `load_run` for | `halt_run(RUN_MISSING)`, never `create_run` (R-082; checked in #1395's tests) |
| ST-49 | every #1392 outcome, including an unexpected exception | maps to exactly one row of the #1395 table (re-derive / retry same call / create / stop); the table has a default stop row (R-072) |
| ST-33 | `decision_made.decided_in_state` differs from the folded `lifecycle_state` (terminal and non-terminal) | reject, zero mutation (#1393 IT-01 / IT-02) |
| ST-34 | `decision_made` assigned `event_seq != input_last_event_seq + 1` by another writer's event | reject, zero mutation (#1393 IT-04) |
| ST-34a | `[verification_recorded FAIL, decision_made]` in one transaction | reject, zero mutation (#1393 IT-07 / IT-08) |
| ST-35 | VERIFYING + continue with `transition` to DIAGNOSING | reject |
| ST-35a | PR_CONVERGING + continue with any `transition` | reject |
| ST-35b | VERIFYING + replan / DIAGNOSING + continue | reject |
| ST-35c | each table cell with the matching `transition` | commit |
| ST-36 | `transition` VERIFYING -> PR_CONVERGING without `decision_made` in the transaction | reject |
| ST-36a | mechanical edge (e.g. EXECUTING -> VERIFYING) without `decision_made` | commit |
| ST-37 | two `decision_made` in one transaction | reject |
| ST-38 | stored stream violating any of ST-33〜37 / 45 (snapshot_ref recomputed) | strict load reject |
| ST-39 | lock file replaced between open and flock (commit, create_run, load_run, halt_run) | `runtime_path_changed`, fail closed, no mutation |
| ST-39a | `runtime_root` moved and replaced by a copy after the descriptor was opened, before the lock check | `RuntimePathChanged`, zero mutation; two writers cannot both commit with the same token (R-095) |
| ST-18g | only `.pending.tmp` exists and the directory flush after removing it fails | `RuntimeUnwritable`, the call does not proceed (R-097) |
| ST-40 | unexpected file with this Run's `<safe-run-id>.` prefix other than `.lock` / `.json` / `.json.tmp` / `.halt` / `.halt.tmp` / `.pending` / `.pending.tmp` (e.g. a random-named temp); `halt_run` still succeeds in that state | reject under lock; another Run's files in the same `runtime_root` do not affect this Run |
| ST-41 | envelope key at a RunEvent's top level, or a RunEvent top-level key in the envelope | reject (commit and load) |
| ST-43 | `commit(rebinding=B)` in `REPLANNING` with `event_drafts[0]` = `plan_contract_bound`, then `REPLANNING -> PLAN_VERIFYING` | commit; later events carry the new `plan_hash` / `source_sha`; load accepts |
| ST-53e | Exit without new bound vs empty rebinding with a leading bound | Commit and reload preserve original contract in the first case. Second case starts a new segment, retains omitted fields and consumes one rebind. Empty rebinding without bound fails at commit. |
| ST-53f | history check with synthetic inputs from a base at /2 that holds one vector added at /2: (1) whole-PR revert (/1, added vector gone); (2) /1 with all vectors kept; (3) /2 kept, one expectation changed back; (4) /3, all vector ids kept, expectation changed back; (5) /3, a vector deleted; (6) store-only revert (validator and vectors untouched) | (1) (2) (3) (5) fail; (4) (6) pass (R-170) |
| ST-54 | commit a `repair_attempted` whose `evidence_delta` holds `NaN`, `Infinity`, or an object with integer keys `{2: …, 10: …}`: (a) at an ordinary tail, (b) when the commit would advance the checkpoint | `ValidationRejected`; snapshot and checkpoint bytes unchanged, no temp / pending file; the next `load_run` succeeds and the same token commits a correct draft (R-166) |
| ST-54a | `create_run` with each ST-54 value in the draft payload | `ValidationRejected`; no snapshot; the JSON value check rejects it before #1391 sees it (asserted by a spy: `plan_contract_bound` has no free-form field, so #1391 alone would also reject it) |
| ST-54b | round-trip check isolated from the JSON value check: the encoder is patched so that the stored bytes (1) do not parse, (2) parse but re-encode differently; on `create_run`, `commit` and conflict recording | `ValidationRejected` in all six cases, nothing written; mutation control: removing the check on any one path must FAIL (R-166) |
| ST-54c | commit with a tuple, a set, mixed `int` / `str` keys, a `True` key, a lone surrogate, an integer beyond the interpreter's digit limit | `ValidationRejected`, never `TypeError` / `UnicodeEncodeError` / `ValueError` (R-167) |
| ST-54d | positive control: nested lists / objects, non-ASCII strings, finite floats, `true` / `null`, the integers −2^63 and 2^63 − 1 | commits; the `CommitResult` snapshot equals the next `load_run` |
| ST-55 | no lock file: (a) two processes call `create_run` at the same time, (b) two processes call `load_run` on an existing Run whose lock file was removed; repeated 200 times, on macOS and on the Linux CI runner | (a) exactly one success and one `RunAlreadyExists` every time; (b) both succeed; never `RuntimeUnwritable` (R-168) |
| ST-55a | lock open returns `ENOENT` (injected) while the root is (1) removed, (2) replaced by another directory, (3) intact for the first n opens, (4) intact but `ENOENT` persists | (1) `RuntimeUnwritable` without waiting; (2) `RuntimePathChanged` without waiting; (3) succeeds; (4) `RuntimeUnwritable` after one `LOCK_WAIT_TIMEOUT` in total, shared with the `flock` wait; nothing is written in (1) (2) (4) |
| ST-56 | node bound, where `steps = 0` (ST-60 covers `steps = 1`): a non-terminal commit whose result has exactly `MAX_SNAPSHOT_NODES − TERMINAL_RESERVE_NODES` nodes / one more. `create_run` cannot reach this bound: its envelope has at most 33 values (ST-64d, R-224) | commits / `SnapshotCapacityExceeded` before the temp file, zero mutation (R-162) |
| ST-56a | conflict recording that would end above the non-terminal node bound | `StateConflict` with `conflict_evidence="suppressed"`, zero mutation |
| ST-56b | history at exactly the non-terminal node bound in a Decision state, then the terminal Decision with the most nodes that #1391 accepts within `MAX_DECISION_EVENT_BYTES` (many 1〜2 character fingerprints), built from `limits.py`; also the PF-5 maximum Decision | both commit; the fixture asserts its maximum, envelope included, `<= TERMINAL_RESERVE_NODES` (R-163) |
| ST-56c | stored snapshot with hashes recomputed: exactly `MAX_SNAPSHOT_NODES` / one more | loads / `SnapshotInvalid(capacity)`, before the tail re-encode |
| ST-56d | counting rule: a fixture of known count (every value kind, empty containers, keys) and the count reused by a commit against a fresh count of the written file | equal; keys, header and checkpoint not counted |
| ST-56e | 1,022 small events (each event type except `plan_contract_bound`; one per envelope) and one Decision with 256 `inputs` | within the non-terminal **node** bound (plan "Node bound", What fits). Node arithmetic only: a history of one event type need not be a valid stream (R-190) |
| ST-57 | event nested to exactly `MAX_EVENT_DEPTH` (12, the RunEvent counted as 1) / one deeper, once with an object and once with a list as the innermost container, on commit; the latter also stored with hashes recomputed | commits, and loads from a caller 500 frames deeper / `ValidationRejected`; `SnapshotInvalid(encoding)` on load; never `RecursionError` (R-173) |
| ST-58 | history whose envelopes hold several events each (envelope count ≠ event count), checkpoint at the middle and at the end; spy on #1391 `resume_stream` in `load_run`, `commit` and conflict recording | `verified_prefix` equals the number of **events** in the first `tx_count` envelopes; mutation control: passing `tx_count` must FAIL. A result comparison is not enough: both values return the same Snapshot (R-171) |
| ST-59 | #1391 `resume_stream` with `adopt_prefix` absent / `False` / `True` over every accepted and rejected stream fixture and golden vector, prefix at 0, middle and all, then `append_event` of one valid and one invalid event | same result, or same error and stage; same `canonical_bytes` and digests; the input list is unchanged (deep comparison before and after) (R-176). The fixtures stay within what `copy.deepcopy` can copy; beyond that the results may differ (R-198) |
| ST-59a | identity: which returned events are the caller's objects | default: none; `True`: exactly the first `verified_prefix`, and the cursor's bound and segment events are those same objects; the tail and appended events are copies, in the return value and in the cursor. Mutation controls: copying the prefix in either place, or not copying the tail, must FAIL (R-177) |
| ST-59b | #1392: change every object of the Snapshot returned by `load_run` and `commit`, and the caller's drafts after a commit; then load again. A `StateConflict` is asserted to carry `conflict_evidence` and no Snapshot (R-195). A spy asserts that `adopt_prefix=True` is passed and that the events come from this call's parse | the reload and the file bytes are unaffected; a `validator_ref` mismatch adopts nothing (extends ST-52h) |
| ST-60 | for each bound (events, bytes, nodes) alone and each state row of plan "Reserve until termination": a non-terminal write that leaves exactly `TERMINAL_RESERVE + steps × EXIT_STEP` / one unit less (`steps` is 1 only in the third row, 0 in the others) | commits / `SnapshotCapacityExceeded`, zero mutation (R-175 / R-187) |
| ST-60a | from each accepted case of ST-60 in a Decision state: with `steps = 1`, one evidence event of maximum `EXIT_STEP` size first; then the terminal Decision (`HUMAN_ESCALATED`, `[BUDGET_EXHAUSTED]`) with the most bytes (and, for nodes, the most nodes) citing the newest ref | every commit succeeds; includes the reproduced case (`continue` without transition in the last slot of `PR_CONVERGING`), which must FAIL with the reserve of today and with a flat extra reserve |
| ST-60e | from each accepted case of ST-60 in `PLAN_VERIFYING`, `EXECUTING`, `REPAIRING`, `REPLANNING`, and after a refused write there: `halt_run(CALLER_STOP)` | the marker is written; `load_run` returns `RunHalted`; the snapshot bytes are unchanged; the stream projects to `partial` with no outcome (R-187) |
| ST-60f | an `event_ref` computed in advance is stored as an evidence ref: (1) of the transition `EXECUTING -> VERIFYING`, (2) of one exact terminal Decision in `VERIFYING` | (1) the transition is `ValidationRejected`, `halt_run` succeeds; (2) that Decision is `ValidationRejected`, the same Decision citing another ref commits (R-189) |
| ST-60g | `steps = 1` with exactly `TERMINAL_RESERVE + EXIT_STEP` left, for each bound: (1) an evidence commit larger than `EXIT_STEP`; (2) then the minimal evidence (one event, one ref, ids of `MAX_REF_CHARS`); (3) then the terminal Decision; repeated with a stale conflict sent between (1) and (2); repeated with the Decision of (3) prepared after (2) and a stale conflict sent before it is committed | (1) `SnapshotCapacityExceeded`, snapshot bytes unchanged; (2) and (3) commit; a conflict between (1) and (2) is `suppressed` (R-216). Conflict after (2): for bytes it is recorded, the prepared Decision is `ValidationRejected` with zero mutation, and a Decision rebuilt from a new `load_run` commits; for events it is `suppressed` and the prepared Decision commits; for nodes the outcome follows from the room left and the fixture asserts which one it is (by arithmetic, at most 22 + 18 of 64 nodes, so recorded as for bytes). In every case the Run ends (R-222). Halting after a second refusal is #1395's part |
| ST-60b | after the evidence event of ST-60a, another `continue` | `SnapshotCapacityExceeded`; the terminal Decision still commits, so the state does not recur |
| ST-60c | stale conflicts sent at every point of ST-60a (last envelope a `conflict`, right after the `continue`) | recorded or `suppressed`; `steps` is unchanged and ending the Run still succeeds |
| ST-60d | seeded random histories with small bounds; after every operation, on a copy: end the Run (Decision states) or halt it (the others) | it always succeeds; mutation control: `steps` fixed to 0 must FAIL **for each of the three bounds** (40 histories were too few for the event bound in the prototype, 300 were enough) |
| ST-61 | an array and an object in each of: Decision `action`, `outcome`, `decided_in_state`, a `stop_reasons` item, a `verdicts` value; verification `kind`, `status`; policy `verdict`; each convergence domain; `event_type`. On #1391 `finalize_event` / `validate_event` / `append_event` and on #1392 `commit` | `EventContractError`; `ValidationRejected`, zero mutation; never `TypeError`. The same fields with a valid value, an unknown string and `null` keep the outcome recorded before the change. Reject vectors added at /2 (R-178) |
| ST-62 | `expected_revision` / `expected_position` = `10**5000` | `InvalidExpectedRevision`, zero mutation, never `ValueError` (R-182) |
| ST-62a | a draft with (1) at each level a list of eight references to one shared list, down to nesting 12; (2) one long string shared by many items, few nodes but above `MAX_COMMIT_BYTES` when encoded; (3) the same split over two drafts of one commit; (4) a list that contains only itself | (1)〜(3) `SnapshotCapacityExceeded`, (4) `ValidationRejected` (depth), because the nesting limit is checked on entering a container, before it is counted (R-210); zero mutation; a spy asserts that `canonical_bytes` and #1391 were not called and that the walk visited at most `MAX_COMMIT_NODES + 1` values (R-183 / R-186) |
| ST-62b | positive control: a small object shared twice within the limits | commits; both occurrences are stored |
| ST-63 | a write after which the tail holds `CHECKPOINT_TAIL_MAX_NODES − 1` / exactly that many nodes, below every other axis; on commit and conflict recording. On `create_run` the node axis cannot be reached (at most 33 values): there, a create envelope one byte below / exactly at `CHECKPOINT_TAIL_MAX_BYTES` | not advanced / advanced with an empty tail; the loaded Snapshot is the same as with full validation (R-180 / R-205) |
| ST-64 | per-commit limits, each alone, on `commit`: a new envelope of exactly `MAX_COMMIT_NODES` / one more, and of exactly `MAX_COMMIT_BYTES` / one more; in one event and spread over many | commits and loads / `SnapshotCapacityExceeded` before the temp file, zero mutation (R-186) |
| ST-64d | per-commit limits on `create_run`: (1) an envelope of exactly `MAX_COMMIT_BYTES` / one more, through a long `evidence_ref`; (2) a draft whose `required_verifiers` holds more than `MAX_COMMIT_NODES` strings | (1) creates and loads / `SnapshotCapacityExceeded`; (2) `SnapshotCapacityExceeded`, and a spy asserts that #1391 was not called; no snapshot in the refused cases. No case for exactly `MAX_COMMIT_NODES`: #1391 accepts at most 16 verifiers (R-205) |
| ST-64a | integers −2^63, 2^63 − 1 / one beyond each, in a free-form field and in a #1391 integer field; `true` in a free-form field | commits / `ValidationRejected`, zero mutation; `true` commits |
| ST-64a (scope) | the lower bound −2^63 is checked in a free-form field only: every #1391 integer field refuses negative values, so "−2^63 in a #1391 integer field commits" cannot be built | — (exec, 2026-12-26) |
| ST-64b | the terminal Decisions of ST-56b (most nodes, most bytes), the golden vectors, and every event the existing suites write | within the per-commit limits, nesting 12 and the integer range; recomputed from `limits.py`, so a larger Decision bound fails this test |
| ST-64c | stored snapshot with hashes recomputed whose envelope is above the per-commit limits but within the snapshot bounds | loads (write-side limits, plan "Per-commit limits") |
| ST-65 | `transition` = a list, an object, an integer, a lone surrogate, an unknown name; `binding` / `rebinding` with `source_sha` = `10**5000`, 2^63, a list, a lone surrogate | `ValidationRejected`, zero mutation, never a raw `TypeError` / `UnicodeEncodeError` / `ValueError`; positive control: each valid value keeps its outcome (R-193) |
| ST-65a | a **stale** token together with each invalid `transition` of ST-65 | `ValidationRejected`, no conflict event, generation and snapshot bytes unchanged: the check runs before the token comparison. Today an unknown name and a lone surrogate record a conflict here, so an implementation that checks after the conflict must FAIL (R-217) |
| ST-66 | `halt_run` with `reason` = a list, an object, an unknown string | `ValidationRejected`, no marker (R-193) |
| ST-66a | `halt_run` evidence: nesting 12 / 13; `NaN`; a lone surrogate; an integer out of range; a set; shared references that expand above `MAX_COMMIT_NODES`; a string above `MAX_COMMIT_BYTES` | the first writes the marker and `RunHalted` reports the given reason / the others `ValidationRejected`, no marker; then `halt_run` with the same reason and `evidence = null` succeeds (R-194) |
| ST-66b | `halt_run` evidence judged after encoding: a string whose `canonical_bytes` are exactly `MAX_COMMIT_BYTES` / one more; 1,500,000 control characters (below the limit by length, 9,000,002 bytes encoded) | the first writes the marker / the others `ValidationRejected`, no marker; an implementation that uses only the length bound must FAIL (R-206) |
| ST-67 | #1391 iterative `_walk_keys` against the recursive version, kept in the test as the reference: ordinary events and the golden vectors; lists and objects nested 10 to 100,000 levels through `finalize_event` and `resume_stream` (`adopt_prefix` on and off); a list that contains itself; the calls repeated with 500 and 800 extra caller frames | the same key set for every input that both walk to the end. **The same outcome** (accepted, `EventContractError`, `RecursionError`) is required for: ordinary events, vectors and nesting up to 100 levels, from every stack depth tried; nesting of 1,100 levels and more; the cyclic list (`RecursionError` from `finalize_event`, `EventContractError` from `resume_stream`, as with the recursive walk; R-253); and every depth with `adopt_prefix=False` or through `finalize_event`. **Between these, with `adopt_prefix=True`** (R-243), the outcomes may differ in one direction only: the iterative walk never refuses what the recursive one accepts, and its first refused depth is the same with 0, 500 and 800 extra frames (seen on copies: recursive 989 / 489 / 189, iterative 997 each). Mutation control: without the depth stop, a prefix event of 1,100 levels with `adopt_prefix=True` is accepted and must FAIL the test; run the cyclic case under a time limit, set again for each walk (R-254). The first refused depth is not below that of the recursive walk with 0 extra frames, and follows `sys.getrecursionlimit()` (R-256). `VALIDATOR_REF` and the vectors unchanged (R-241) |
| ST-43a | re-binding outside `REPLANNING` / a second re-binding in the same visit / `harness_manifest_ref` change / `rebinding` without a leading `plan_contract_bound` draft or the reverse | reject (commit and load) |
| ST-43b | one transaction `[plan_contract_bound(new), other event]` + `REPLANNING -> PLAN_VERIFYING` | re-binding event and every later event (incl. the trailing `state_transitioned`) carry the new binding; #1391 `validate_append` and projection accept it (dependency R-043) |
| ST-44 | caller draft of type `state_transitioned` or `state_conflict` (create and commit) | reject, zero mutation (R-039) |
| ST-44a | stored stream with a `state_transitioned` that is not the last event of its envelope, or two in one envelope | strict load reject (R-039) |
| ST-45 | terminal or non-terminal `decision_made` with `decided_in_state` = EXECUTING / REPAIRING / REPLANNING / PLAN_VERIFYING | reject (commit and load) (R-041) |
| ST-46 | stale writer's `state_conflict` recorded between building a Decision input and committing it | Decision rejected by input freshness with zero mutation (R-042 residual; rebuilding the input is #1395's) |
| ST-29 | full repository test | PASS |

## ST-32b measurement matrix (R-162 / R-165 / R-174 / R-179 / R-190 / R-191 / R-202 / R-218)

**Two groups** (Human decision 2026-12-24, R-202; definition in plan "Which shapes are judged"): **judged** shapes hold values that a contract event normally carries and must meet p95 ≤ 200 ms; **recorded** shapes do not occur in normal events and are measured and reported without a verdict. The group follows from the content, never from a measured time. This is narrower than the original request to fix the worst case and measure it.

Every shape is filled until the next event of that shape would exceed a non-terminal bound (events, bytes or nodes), leaving room only for the measured write. The fixture asserts which bound it reached, and its event, byte and node counts.

**State, steps and events of each fixture** (R-190). The fixture asserts all three, so that a history cannot sit in the reserve unnoticed. The counts are for the event bound of 1,024 (R-238), read from fixtures built on a copy; with 2,048 the shapes at the event bound had 2,046 events. Those shapes are rebuilt with more nodes and bytes per event, so that each still reaches the bounds named in the tables below:

| shapes | state / revision | `steps` before and after the measured write | events before the measured write |
|---|---|---|---|
| long string | `PLAN_VERIFYING` / 0 | 0 / 0 | 1,022 (1,023 after it) |
| Decision 256 (both) | `PR_CONVERGING` / 3, last envelope a verification | 0 / 0 | about 400 from the rounds, plus light events up to the node bound (522 and 556) |
| dense tail; events, nodes and bytes (both) | `PR_CONVERGING` / 3, last envelope a verification | 0 / 0 | 1,022 |
| all other history shapes | `PR_CONVERGING` / 3, last envelope a `worker_completed` or a verification | 0 / 0 | about 106〜147: 6 to reach the state, 100 that hold the nodes, 40 that hold the text where bytes are filled, 1 for a dense tail |
| commit shape "largest terminal Decision" | `PR_CONVERGING` / 3, last envelope a verification | 0 / the Run ends | 1,022, at the non-terminal bounds |
| commit shape "8,192 values in refs" | as the row above | 0 / 0 | 1,022, leaving 8,192 nodes free |
| commit shapes "2 MiB string" and "both limits, refs and string" | as the row above | 0 / 0 | 1,022, leaving 2 MiB free, and 8,192 nodes for the second |
| multi-draft commit on a reference-heavy history ("Further judged measurements") | `PR_CONVERGING` / 3 | 0 / 0 | 107; the commit adds 629 (736 after it) |
| recorded commit shapes | `PR_CONVERGING` / 3, last envelope a `worker_completed` or a verification | 0 / 0 | about 146, leaving 8,192 nodes and 2 MiB free |

The measured write is a `worker_completed` (or the stated large commit), never a `continue` Decision, so no shape needs the exit step.

The local estimates in the tables below are from December 2026 with an event bound of 2,048. They are kept as a record; CI results are in `evidence/st32b/README.md`.

**Judged history shapes** (11):

| shape | content | bound reached |
|---|---|---|
| long string | one long `evidence_ref` per event (the ST-32 fixture) | bytes |
| sha256 refs | `verification_recorded` with a list of sha256 refs | nodes |
| short refs | the same with refs of about 10 characters | nodes |
| small objects | `repair_attempted` with `evidence_delta` of small objects | nodes |
| Decision 256 | verifications and `decision_made` with 256 `inputs`, the rest light events | nodes |
| Decision 256, nodes and bytes | "Decision 256" with long strings in light events up to the byte bound (local estimate 113 ms) | nodes **and** bytes |
| mixed | sha256 refs, short refs and `changed_paths` in turn | nodes |
| nodes and bytes | short refs, padded with long strings to the byte bound as well | nodes **and** bytes |
| dense tail | small verifications with a few sha256 refs each; the prefix is filled first, the tail holds one event with as many short refs as stay below every tail axis (`worker_completed` events alone reach only about 20,400 nodes; about 37,000 with 2,048 events, R-218) | nodes and events |
| events, nodes and bytes | small verifications (sha256 refs and text) and `continue` Decisions with 2 `inputs` in turn (local estimate 147 ms, the heaviest judged shape) | events, nodes **and** bytes |
| events, nodes and bytes, dense tail | the same with the tail of "dense tail" (143 ms) | events, nodes **and** bytes |

**Recorded history shapes** (9; no verdict):

| shape | content | bound reached |
|---|---|---|
| empty objects | `verification_recorded` whose `evidence_refs` is a list of `{}`, padded with long strings to the byte bound | nodes **and** bytes |
| long non-ASCII keys | the same with objects of one key of about 30 non-ASCII characters | nodes **and** bytes |
| nested chains | the same with chains of single-key objects down to nesting 12, padded with escape-heavy text (local estimate 203 ms) | nodes **and** bytes |
| deep keys | one object with many keys whose values are `{}` at nesting exactly 12, per verification, padded with plain text (177 ms) | nodes **and** bytes |
| deep keys, escape-heavy text | the same, padded with text full of quotes, backslashes and newlines (206〜212 ms) | nodes **and** bytes |
| empty objects, dense tail | "empty objects" with the tail filled by them to just below every tail axis | nodes **and** bytes |
| long non-ASCII keys, dense tail | "long non-ASCII keys" with the tail filled in the same way | nodes **and** bytes |
| escape-packed non-ASCII keys | "deep keys" whose keys repeat `İ"` up to the byte bound (293〜302 ms, the heaviest prefix found; it also stands for long non-ASCII or control-character keys combined with escape-heavy text, 203〜204 ms, R-213) | nodes **and** bytes |
| escape-packed non-ASCII keys, dense tail | the same with the tail filled in the same way (301〜318 ms) | nodes **and** bytes |

**Judged commit shapes** (4), on the history "events, nodes and bytes" with a dense tail (path: the commit only). For all but the first the history uses verifications only and is filled less, because it must leave room for the commit (8,192 nodes, 2 MiB or both). The fixture asserts the node and byte count of the new envelope, for these and for the recorded ones:

| shape | content of the one commit | limit reached |
|---|---|---|
| largest terminal Decision | the ST-56b Decision with the most nodes, which also fills `MAX_DECISION_EVENT_BYTES` (101 ms) | the Decision bound |
| 8,192 values in refs | one verification whose `evidence_refs` are sha256 refs (102 ms) | 8,192 nodes |
| 2 MiB string | one long non-ASCII string (141 ms, measured on a "deep keys" history; R-220) | 2 MiB |
| both limits, refs and string | sha256 refs plus one long string (128 ms; R-220) | both |

**Further judged measurements** (R-223): the rest of the ST-32b row. They use ordinary values, so all of them are judged. "Axis" is the advance axis: envelopes and events together, bytes, nodes (3 cases). "Waits" count 200 ms each; 40 concurrent durations are 20 rounds:

| measurement | cases | waits |
|---|---|---:|
| load at the largest non-advancing tail per axis | 3 axes × 2 histories ("long string", "nodes and bytes") | 240 |
| concurrent load at the same tails | 3 × 2 | 120 |
| non-advancing commit, post-write tail one below the advance point | 3 × 2 | 240 |
| advancing commit | 3 × 2 | 240 |
| advancing conflict recording | 3 × 2 | 240 |
| load after a large `plan_contract_bound` | 1 | 40 |
| multi-draft commit on a reference-heavy history | 1 | 40 |
| tail concentrated in multi-event envelopes: load, concurrent load, non-advancing commit, conflict recording | 1 | 140 |
| **total** | | **1,300 (260 s)** |

How these fixtures reach their axis (review of `1065033d`, L-3): the multi-draft commit reaches 8,192 values with many **small** events, not with a few large ones. The tail of each axis (envelopes and events, bytes, nodes) is built from its own kind of ordinary event, and the fixture asserts which axis is reached first. The events of the "long string" history alone do not reach the byte or node axis first.

**Recorded commit shapes** (4; no verdict), on a "deep keys" history unless stated (path: the commit only; R-191):

| shape | content of the one commit | limit reached |
|---|---|---|
| nodes | keys with `{}` at nesting 12 (local estimate 142 ms) | 8,192 nodes |
| both, text | keys at nesting 12 plus one escape-heavy string (203 ms) | both |
| both, keys | long non-ASCII keys at nesting 12 (234〜246 ms) | both |
| both, keys, heavy history | long `İ` keys at nesting 12, on a "deep keys, escape-heavy text" history with a dense tail (300〜305 ms) | both |

- every sample runs the final code: prefix adoption (option B), node count and depth walk on load, value walk and round-trip check on commit
- **only the judged shapes and the further judged measurements have a verdict** (Human decision 2026-12-24, R-202, replacing "every shape has a verdict" of R-192). A judged shape that misses 200 ms on CI goes to the Human; it is not dropped, reduced or moved to the recorded group. The recorded shapes run in the same job, and their raw durations, p95 and maximum are always in the report; leaving one out fails the test. Integers with thousands of digits and a commit of about 60,000 values cannot be written any more (R-186)
- a conflict recording writes one small event, so it has no shape of its own at the per-commit limits; it is measured on every history shape (local estimate 23〜87 ms on judged and up to 162 ms on recorded shapes)
- paths per shape: `load_run`, concurrent `load_run` (two threads), a non-advancing commit, a conflict recording. The advancing and per-axis cases of the ST-32b row run on "long string" and on "nodes and bytes" and are judged ("Further judged measurements")
- samples: at least 40 per shape and path, each from a restored fixture; for concurrent load, 40 durations in total. p95 is the ceiling rank (38th of 40). Every raw duration and the maximum are recorded, so an outlier above p95 is visible
- judged only in the sequential CI run (`RUN_STORE_PERF_GATE=1`). The measure-only run may take fewer samples, because nothing is judged there
- job time: the CLI test job has a 10-minute limit, and its `main` shard already took 6 min 53 s (run 48598825956, head `4350e420`), leaving about 3 min. ST-32b alone needs up to about 922 s, before building and restoring fixtures (R-219 / R-223): judged 600 s (11 history shapes × (40 + 20 + 40 + 40) waits and 4 commit shapes × 40, each 200 ms: 340 s; further judged measurements: 260 s), recorded 322 s (9 history shapes × (40 + 40 + 40) waits of 200 ms and 20 concurrent rounds of 320 ms, and 4 commit shapes × 40 waits of 305 ms). That is **more than the whole 10-minute limit**, so in the worst case it does not fit without a separate job or a longer limit (R-185). Record the added time; if it does not fit, stop and report. Do not cut samples or shapes to fit. The workflow file is an HO path, so a longer limit or a separate job is a Human change
- **settled 2026-12-27**: the Human added a separate job with a 40-minute limit; ST-32b took 509 s and 549 s in the first two runs
- **runs and confirmation** (R-239 / R-244, proposed 2026-12-28, for the Human at C-3): which runs count, how many are made and when the values are confirmed is stated only in plan "fixing the value". Every run is reported in full with its CPU model, including runs that missed, were cancelled or did not finish

## Fault matrix invariant

For every injected crash point (including the pending-marker stages and the conflict-recording path), recovery must produce exactly one of:
- complete old snapshot
- complete new snapshot
- `RunHalted` with `DURABILITY_UNKNOWN` (the Human decides; never a silently returned snapshot of unknown durability)

Never a mixed snapshot (R-088).

## No-duplicate invariant

A request that already committed can never commit again **with the same token**: every successful commit advances `position`, so resending it carries a stale `expected_position` and is rejected by the CAS, with or without a transition. Resending with a re-read token is outside #1392's guarantee (#1395 re-derives instead, R-060).

## Concurrency invariant

The linearization point is atomic replace under the run lock.
