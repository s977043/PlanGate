# EXECUTION PLAN — TASK-1392 / #1392

## Current verdict

```text
Plan: revised 2026-12-28 after ST-32b missed 200 ms on CI; proposed for Human C-3 re-approval.
  The approval of 2026-12-25 (plan_hash b785f5ff…) does not cover this text
Implementation of the changes of 2026-12-28: BLOCKED pending Human C-3 on this revision.
  Everything else in this plan is implemented on #1672 (code head 10393f48)
ST-32b: run 1 passed on a Xeon 6973P-C, run 2 missed on an AMD EPYC 7763 (R-238). No MAX_* value
  is confirmed; the confirmation of 65,536 nodes after run 1 is withdrawn (R-239)
Latency replan (Human decision 2026-12-28, "推奨案で改訂"; the content still needs C-3):
  MAX_EVENTS_PER_RUN 1,024 (was 2,048), three speed-ups, halt_run flushes an existing marker (R-240)
  and never lifts a stop when it fails (R-242, major, an older defect),
  and a stricter rule for confirming values. 200 ms, 40 samples, the judged / recorded groups, 8 MiB,
  65,536 nodes, the input limits and the integrity checks are unchanged
Persistence model: single atomic snapshot, model B (Human decision R-017, 2026-09-25):
  stores accepted RunEvents grouped in #1392 transaction envelopes (kind only);
  RunState, generation and per-transaction results are derived on load, never stored
Idempotency: not in the first slice (Human decision R-046, 2026-09-25)
CAS token: expected_revision + expected_position (Human decision R-049), both derived
C-3 decisions P1〜P4 (Human, 2026-10-21, R-103): no WAL, single snapshot / CAS limited to
  one runtime_root, Git common-dir resolver before the first production adapter /
  MAX_* fixed by fixtures, TERMINAL_RESERVE fixed at the #1393 PF-5 agreement /
  residual threat model accepted and stated in the handoff
Replan B (Human decision 2026-12-09, after ST-32 missed 200 ms on the CI runner):
  verified-prefix checkpoint in the snapshot (schema "4"); event-level #1391 validation
  on load only for the tail after the checkpoint; stream rules and fold still over all
  events. #1735 supplies the API on main. Threshold unchanged.
Option A (Human decision 2026-12-22, R-162): one Run is also bounded by its JSON node count
  (MAX_SNAPSHOT_NODES, provisional 65,536). 200 ms and 8 MiB unchanged
Options A + B (Human decision 2026-12-23, R-176): option A stays, and the per-event copy of the
  verified prefix in #1391 is dropped (option B). This replaces "option B is not adopted" of
  2026-12-22. The run_event.py change is in the scope of #1672
Input limits and halt policy (Human decision 2026-12-24, R-186 / R-187): nesting 12 (was 32), one
  commit at most 8,192 JSON values and 2 MiB, integers within signed 64 bit; a Run that reaches a
  bound in a state that accepts no Decision is stopped with halt_run, not moved to a Decision state
Scope of the 200 ms verdict (Human decision 2026-12-24, R-202): judged only on full histories of the
  kind real Runs produce; unusual shapes are measured on CI and recorded, without a verdict. This
  narrows the original request "fix the worst case and measure it". Values and limits unchanged
```

## For the Human at C-3

**What to decide this time** (revision of 2026-12-28). None of it is implemented yet:

| # | question | recommended |
|---|---|---|
| 10 | halve the events one Run can hold: 2,048 → 1,024 | yes |
| 11 | change one more #1391 function in #1672: `_walk_keys` becomes iterative | yes |
| 12 | confirm values only after two passing CI runs, one of them on an AMD EPYC 7763 | yes |
| 13 | fix two defects of `halt_run` in this PR (R-240, R-242 major) | yes |

Still open from before: item 5 (stop reason, before #1395 uses it) and item 9 (stored data, before any non-test use). Items 1〜4 and 6 are unchanged in substance and implemented. Item 7 is settled. Item 8 states what CI has shown.

1. **#1391 files changed in #1672** (`run_event.py`, `validator_vectors.json` and their tests): `VALIDATOR_REF` /2 (Preflight 2 / 3), the opt-in prefix adoption of option B (R-176 / R-177), and an explicit rejection where an array or object now raises a raw `TypeError` (R-178). The last two do not change what is accepted. The scope approval of 2026-12-23 names option B, not the `TypeError` fix
2. **The 200 ms verdict covers ordinary histories only** (decided 2026-12-24, R-202; for your confirmation, no choice left). Judged: full histories and commits made of values that an event normally carries (ref lists, sha256, changed paths, small objects, 256-input Decisions, long strings, their mixtures, a dense tail, the largest terminal Decision, one commit of 8,192 values in ordinary refs, of one 2 MiB string, or of both; R-220). Measured on CI and recorded without a verdict: unusual shapes (lists of empty objects, deep nesting or chains, long non-ASCII keys, escape-packed keys or text). **This is less than the original request to fix the worst case and measure it: 200 ms is no longer promised for every history the contract accepts.** Residual risk: an unusual history took up to 0.377 s to load (two readers) and an unusual commit up to 0.273 s on the slower CI machine (p95 of run 2, with 2,048 events; the largest found, not an upper bound). It is slower only; integrity checks and results are the same. **A judged shape can miss on CI** (R-221), and did in run 2 (R-238): that is why this revision exists. A miss comes back to you as the Replan trigger
3. **Inputs that are accepted today and will be refused** (R-186): nesting deeper than 12, one commit above 8,192 values or 2 MiB (for example one verification with more than about 8,000 evidence refs), integers outside signed 64 bit. Also values that can be committed today although they are not plain JSON: a tuple, or an object whose keys are numbers, booleans or `None` (R-211). All existing tests, golden vectors and the largest Decision fit. A Run whose request exceeds a per-commit limit is ended or stopped even when it has room left; the request is not split and resent, so #1395 must split before it sends (R-207). A Run whose Decisions each carry 256 `inputs` still stops after about 199 rounds (R-164)
4. **What the halt policy guarantees** (R-187): a Run in `VERIFYING` / `DIAGNOSING` / `PR_CONVERGING` can always end with a terminal Decision at a bound; in the other four states it can only be stopped by `halt_run`. A stopped Run has no Terminal Outcome and its RunEvidence stays `partial`. This holds only once the ST-60 series and ST-30e / ST-30f / ST-56b pass on the implementation; until then it is not claimed (R-214)
5. **Stop reason for ending at a storage bound** (R-188): #1391 accepts `BUDGET_EXHAUSTED`, but the taxonomy defines it by iteration / time / token / cost / repair round and does not name storage. Confirm that #1395 uses it here (recommended), or name another reason
6. **200 ms covers at most two concurrent readers** (R-169), two threads of one process
7. **CI job time** (R-185 / R-191 / R-219 / R-223): settled. The Human added a separate job with a 40-minute limit (`10393f48`); the measurement took 509 s in run 1 and 549 s in run 2
8. **What CI has shown** (updated 2026-12-28): the tests pass on Linux, including the lock creation race (ST-55) and the ST-60 series. The 200 ms result does **not** hold: run 1 passed, run 2 missed. No provisional value is confirmed (events, 65,536 nodes, 5,376 reserve, 8,192 values, 2 MiB, nesting 12, tail bounds). Nothing of this revision has been measured on CI
9. **No stored v2 data outside tests**: confirm that no `runtime_root` with schema "3" or legacy streams is in use outside tests (Preflight 4). There is no migration. Item 10 relies on the same premise for schema "4"
10. **One Run holds half as many events** (R-238): `MAX_EVENTS_PER_RUN` 2,048 → 1,024, so 1,023 events before the terminal Decision. A repair loop of 10 events per round gets about 100 rounds instead of about 200. Runs made of large Decisions are not affected: they already stop at the node bound (about 199 rounds, or event 620). At the bound the Run ends or is stopped as in item 4. How many events a real Run needs is unknown, because #1395's budget is not fixed. **A stored Run with more than 1,024 events could still be read and stopped, but not ended**; this is acceptable only if item 9 holds (no stored data outside tests). Estimates for the shape that missed at 0.213 s (a fit, not a measurement; each from the fitted value to 0.011 s above it, as that shape was; largest error of the fit 0.031 s): **1,024 events about 0.163〜0.175 s**; 1,536 events about 0.182〜0.194 s; 49,152 nodes instead about 0.178〜0.189 s. Only 1,024 stays below 200 ms with the largest error added (0.194 s). Another alternative is a different design (WAL, compaction)
11. **One more #1391 function changes in #1672**: `_walk_keys` in `run_event.py` becomes iterative ("Speed-ups" below). For everything #1392 can store the results stay the same: it refuses more than 12 levels first. **One difference remains** (R-243): code that calls #1391 directly with `adopt_prefix=True` can have a prefix event of hundreds of levels accepted that is refused today when the caller's own stack is deep, because today's limit shrinks with that stack and the new one does not. `VALIDATOR_REF` stays at /2 (reasons in "Speed-ups"). This adds to item 1
12. **Stricter rule for confirming values** (R-239, proposed by the organizer): one passing run is not enough, because run 1 passed on a fast CPU. See "fixing the value" in "Node bound". Cost: two to five CI runs of about 10 minutes each to reach the confirmation (two required, up to three more if none of them drew an EPYC 7763), and about 10 minutes for each later push that starts the measurement. If none is drawn, or if any run misses, also after the confirmation, it comes back to you
13. **Two defects of `halt_run` are fixed here.** (a) R-226 / R-240, until now a known issue: when a marker already exists, it flushes the directory before it returns success. A stop reported as successful is then flushed. (b) R-242, **major**, found by the review of this revision and older than it: a Run that is halted only by a leftover `.halt.tmp` starts running again when a further `halt_run` fails, because the failed call deletes that file. After the fix a failed `halt_run` never lifts an existing stop. If the leftover entry cannot be written (for example a symlink), every `halt_run` fails with `RuntimeUnwritable` and the Run stays halted until a Human removes the entry. What remains: whether a success after a failed flush also covers the earlier write depends on the OS, and power loss is not covered

## Replan B approval scope (2026-12-19 JST)

Baseline: main `e987fec8a194ed84c88395fcfc5ce229ebd828ba` (#1735), compared with the pre-plan #1672 head `4350e420a0f7487fd93d4607d8d235ba37ee876d`. This revision changes the plan only. Human selection of B and Q-2(b) does not issue C-3. Check ancestry of the pre-plan head, then recheck current main, PR head and the approved plan hash before execution. If main changes, assess the delta and repeat affected checks. A semantic plan change requires a new review and Human C-3.

Revision 2026-12-23 (R-162〜R-174, `review-external.md` "Independent review before C-3"): adds the node bound, the write-then-read check, the lock creation race and the nesting limit, and corrects the rollback, Replan-candidate and stale #1391 wording. The new rules are #1392-owned (`run_store.py` and its tests); the round-trip and lock defects also exist in the current #1672 code and are fixed in the same PR. C-3 is not issued by this revision.

Revision 2026-12-24 (R-175〜R-185, `review-external.md` "Re-review before C-3"): options A + B, a reserve for ending a Run (narrowed by the second revision below), a node axis for the tail, explicit rejections in #1391 instead of a raw `TypeError`, and an early stop of the value walk. #1391-owned changes are limited to item 1 of "For the Human at C-3" (item 11 was added on 2026-12-28). C-3 is not issued by this revision.

Second revision of 2026-12-24 (R-186〜R-201, `review-external.md` "Second re-review before C-3"): input limits, the halt policy with a one-step reserve, performance fixtures with a stated state and step count, commit shapes in ST-32b, and closed outcomes for `transition`, `binding`, `rebinding` and `halt_run`. It replaces the exit paths of R-175 for the states that accept no Decision. No further #1391 change. C-3 is not issued by this revision.

Third revision of 2026-12-24 (R-202〜R-219, `review-external.md` "Third re-review before C-3"): the 200 ms verdict is limited to ordinary shapes by the Human decision of 2026-12-24, the other shapes are recorded, and the remaining review findings are closed. No limit, threshold or #1391 change. C-3 is not issued by this revision.

Fourth revision of 2026-12-24 (R-220〜R-225, `review-external.md` "Independent review of `77cfa65f`"): large commits of ordinary values and the remaining ST-32b measurements are judged, the estimates are stated against the p95, and #1395 rebuilds a Decision that a stale conflict made outdated. No design, limit, threshold or #1391 change. C-3 is not issued by this revision.

Revision 2026-12-28 (R-238〜R-241, `review-external.md` "ST-32b run 2 and the latency replan"): documents only. ST-32b missed on its second CI run and fired the Replan trigger. The event bound is halved, three speed-ups are added ("Speed-ups"), `halt_run` flushes an existing marker, and values are confirmed under a stricter rule. The independent review of `303bbcd1` (R-242〜R-249, `review-external.md` "Independent review of `303bbcd1`") added that a failed `halt_run` must not lift a stop, and corrected the statements on `_walk_keys`, the counting of runs, the estimates and the order of the tasks. The check of that reflection (critical / major 0) made four wordings precise (R-250〜R-253). **Already implemented** on #1672 (code head `10393f48`): everything in this plan that is not named here. **To be implemented after C-3**: these changes, their tests and the rebuilt ST-32b fixtures (todo "Latency replan"). The Human's answer "推奨案で改訂" of 2026-12-28 covers this text and its push, not C-3. C-3 is not issued by this revision.

1. **Preflight.** Verify the #1735 owner API, binding/rebinding and projection, frozen decision limits (#1393 PF-5), #1329 scope and the exact integration base. The API is present on main. The #1392 state types are branch-local and their registration is part of the approved integration work, not a requirement that they already exist on main. After C-3, integrate main into #1672 preserving both sides of `scripts/ai-loop-v2/run_event.py`. Use disposable isolated roots for implementation and ST-53a–f. Require these tests and the inventory before any non-test reuse or rollout. No copying stream logic into the store.
2. **Event compatibility.** Main declares `run-event-validator/1`. It rejects `state_transitioned` and `state_conflict` and recognises `state_conflict_recorded`. The branch replaces the legacy event. An isolated combination passed 100 tests with the three original vectors unchanged at /1 despite the changed acceptance set. That result demonstrates a coverage gap. Record old and new outcomes using the same canonical inputs. In the #1391-owned validator and `validator_vectors.json`, advance together to `run-event-validator/2` before writing schema 4. If /2 is taken or the base contract changes, stop and reconcile with the owner. Never reuse a version for different semantics.
3. **Golden vectors.** Keep existing ids and bytes. Add valid transition and four-token conflict, malformed payloads and the formerly valid legacy conflict. Pin input, acceptance, canonical bytes and digest independently against the two revisions. Check ordinary streams, resume with prefix zero and candidate append. Test mixed histories with valid bindings and fresh hashes. The history check in Test compares merge-base and base tip. Adding vectors alone does not require a bump under that generic check, so add a regression explicitly rejecting the new event set at /1. Update test_incremental.py history fixtures to use synthetic /1 and /2 inputs independent of the live ref. A trial changing just the constant and vector ref to /2 breaks test_golden and test_history_guard. Preserve rollback and same-version negatives. A changed acceptance set is not permission to reinterpret old snapshots.
4. **Persistence decision (R-128).** Before any rollout, inventory known runtime roots and consumers, including development and persisted legacy streams, with owner and schema. Unknown use or data that must be preserved blocks rollout pending a separate migration decision and replay evidence. Never silently discard or rewrite. Schema 3 fails closed under schema 4 even after a validator bump. Retain the frozen v4 fixture and forced mismatch control (ST-52k). Distinguish a valid but different validator ref (full validation) from malformed metadata (reject). Apply R-129 on rollback.
5. **Q-2(b).** Freeze delivery_runtime.py and run_state.py against #1672 at 4350e420. Retain the provisional store’s existing four-token conflict emission relative to main (main emits the legacy type rejected by /2). Do not wire run_store.py into Delivery. #1395 owns a separate PR for the adapter switch, fixture changes, TA-87 / TA-93 and the P2 prerequisite before production use. Preserve current preview behaviour and run existing tests in #1672. No migration of the adapter, approval automation, graduation or merge here.
6. **Exit evidence.** ST-52 series, ST-53a–f, ST-30f, ST-30g, ST-32b, ST-48m, ST-48n and ST-54〜ST-67 are required on the integrated revision. Keep the 200 ms p95 limit for each measured path of each **judged** ST-32b shape, and for each further measurement of the ST-32b row (R-223), on the sequential CI runner. A miss of any of them triggers Replan. The **recorded** shapes must be measured in the same run and their durations reported; a missing measurement fails this evidence, a slow one does not (R-202). Neither standalone measure-only timing nor #1735 unit timing qualifies. Record head, runner, CPU model, sample counts, raw durations, maximum, outcomes and CI links. **One passing run is not enough** (R-239): the evidence is complete only when the rule of "fixing the value" (Node bound) is met. Every run is reported with its CPU, and one judged miss triggers Replan whatever the other runs show.


## Storage layout

Trusted caller supplies a runtime root. #1392 first slice does not discover repo/Git/common-dir.

```text
<runtime-root>/
  <safe-run-id>.lock
  <safe-run-id>.json
  <safe-run-id>.halt     (only when the Run is halted; see Halt marker)
  <safe-run-id>.pending  (only while a replace is in flight; see Pending marker)
```

### Halt marker (Human decision R-071)

States that must survive a restart but cannot always be written to the stream — "this Run was stopped", "durability of the last commit is unknown", "this Run existed and is now missing" — are kept in a per-Run **halt marker**, not in the caller's memory.

- `<safe-run-id>.halt` = canonical JSON `{schema_version, run_id, reason, evidence}` with `reason` ∈ `CALLER_STOP` / `DURABILITY_UNKNOWN` / `RUN_MISSING`. It is written under the run lock via `<safe-run-id>.halt.tmp`, file flush, replace and directory flush; if a marker already exists the first one is kept, and `halt_run` flushes the directory before it returns success (R-240)
- **presence** is decided by `lstat` on the entry name, never by opening or parsing it: if **any** entry named `<safe-run-id>.halt` or `<safe-run-id>.halt.tmp` exists — a regular file, a symlink (even dangling), or corrupt content — the Run is halted. The content is parsed only to report the reason; an unparseable marker is reported as reason `UNREADABLE` (R-078)
- every operation (`create_run`, `commit`, `load_run`, `halt_run`) checks for the marker **after** acquiring the run lock and before touching the snapshot; while it exists, `create_run`, `commit` and `load_run` return **`RunHalted`** and neither read nor write the snapshot (R-079)
- #1392 writes the marker itself with `DURABILITY_UNKNOWN` whenever the directory flush after a replace fails (the flush error may have been consumed, so a later success is not proof), and via the Pending marker after a crash (below); if writing the marker also fails, it still returns the error, and the pending marker (if any) keeps the Run halted on the next call
- `halt_run(runtime_root, run_id, reason, evidence)` lets #1395 persist a stop; it works even when no snapshot exists (so a missing Run cannot be silently recreated). Its outcomes: success (a marker is present and the directory was flushed in **this** call), `RuntimeBusy`, `RuntimeUnwritable`, `RuntimePathChanged`, `ValidationRejected` (unknown reason, or evidence that fails the check below) (R-080)
- **repeated `halt_run`** (R-240, fixes R-226): if `.halt` is already there, `halt_run` writes nothing, flushes the directory and returns success; if that flush fails, it returns `RuntimeUnwritable`. The first marker keeps its content. If only `.halt.tmp` is there, see the next item. Lock, outcomes and marker format do not change. Before this revision the second call returned success without a flush, so after a first call that failed in the directory flush a "successful" stop could be lost in an OS crash (reproduced on `a89434c9`). Residual: on some systems a flush error is reported only once, so a later success does not prove that the earlier write reached the disk; power loss is not covered either
- **a failed `halt_run` never lifts a stop** (R-242): under the lock and before writing, `_write_halt` records whether `.halt.tmp` already exists (`lstat`)
  - it was there: the Run is already halted by it. A regular file is overwritten **in place** (opened with `O_TRUNC` and `O_NOFOLLOW`, as today) and then renamed to `.halt`. It is never unlinked, neither before the write nor after a failure, so at every moment one of the two names exists. The overwrite loses any reason and evidence that the old `.halt.tmp` held; only `.halt` keeps the first reason (R-252). If the write, the file flush or the rename fails, the result is `RuntimeUnwritable` and the entry stays, possibly with partial content; the Run stays halted (`UNREADABLE`) and a later `halt_run` can still complete. An entry that cannot be opened (a symlink, a directory) fails every time and stays; a Human removes it with the unhalt procedure (row `UNREADABLE`; "the marker" there includes `.halt.tmp`)
  - it was not there: the call created it. On a failure before the rename it is removed as today, so a stop that was never reported as successful leaves no half-written marker. If the removal fails too, the Run stays halted
  - today the failure path removes `.halt.tmp` in both cases. Reproduced on a copy: an empty `.halt.tmp` with a failing file flush, and a dangling symlink without any injected fault; after the `RuntimeUnwritable` the Run was no longer halted (ST-48n)
- **`halt_run` arguments** (R-193 / R-194): `reason` is checked to be a string before the membership test (a list or object raises a raw `TypeError` today). `evidence` goes through the JSON value check of "Write-then-read check" with its own budget: nesting 12 counting the evidence as level 1, `MAX_COMMIT_NODES` values, `MAX_COMMIT_BYTES` bytes, integers in range. The byte limit is judged on the **encoded** evidence (its `canonical_bytes`, without the rest of the marker; exactly the limit is accepted), not only on the lower bound that lets the walk stop early: 1,500,000 control characters are below 2 MiB by length and 9,000,002 bytes when encoded (R-206). Anything else is `ValidationRejected` and no marker is written. Today `NaN` is written and the marker is later read as `UNREADABLE` (the reason is lost), 18 levels of a shared list write 1.3 MB, and whether very deep evidence passes depends on the interpreter. An existing marker keeps winning. A stop must not be lost because of its evidence, so on `ValidationRejected` #1395 calls `halt_run` once more with the same reason and `evidence = null`; if that fails too, a Human takes over ("Stopping is complete" below; handoff)
- **Human unhalt procedure** (Human-owned, outside the API; R-081): `CALLER_STOP` — confirm the cause is resolved, then remove the marker. `RUN_MISSING` — restore the snapshot from a known copy or abandon the `run_id`; never remove the marker to let #1395 recreate it. `DURABILITY_UNKNOWN` / `UNREADABLE` — verify the snapshot against an independent record (or accept the older state by restoring it), make the directory durable with a fresh flush, then remove the marker **and any `.pending` / `.pending.tmp`** (otherwise the next call resolves the leftover pending and halts again, R-084). A pending marker **without** a halt marker (the halt write failed, R-091) is handled the same way as `DURABILITY_UNKNOWN`. Any restored snapshot file is **file-flushed** before the directory flush (a restore is the only replace that does not go through a pending marker, R-093). Removing the marker is itself followed by a directory flush. This procedure is part of the #1395 / operator handoff
- the marker is not Run truth: it never changes the stream, RunState or RunEvidence

### Pending marker (Human decision R-077)

The window between a failed (or not yet attempted) directory flush after replace and a durable halt marker is closed by writing the intent **before** the replace:

Applies to **every path that replaces the snapshot**: `create_run`, `commit`, and conflict-evidence recording (R-086).

1. under the run lock, write `<safe-run-id>.pending` = `{run_id, old_snapshot_ref, new_snapshot_ref}` via `.pending.tmp`, file flush, replace, **directory flush** (if any of this fails: `RuntimeUnwritable`, zero mutation, nothing replaced)
2. replace the snapshot (commit step 13 / create step 7 / conflict recording)
3. directory flush (step 14). **Success**: the new snapshot is durable. Remove `.pending`, then flush the directory again. If this last flush fails, the call **still returns success** (the commit is durable); a crash before that removal becomes durable makes the pending marker reappear and the next call halts conservatively (ST-19c) (R-085)
4. **Failure**: write the halt marker (`DURABILITY_UNKNOWN`), then return `DurabilityUnknown`

Every operation except `halt_run`, after taking the lock and checking the halt marker, resolves a pending marker (presence by `lstat`, as for the halt marker):
- only `.pending.tmp` exists: residue from a crash before step 1 finished; nothing was replaced — remove it, flush the directory, proceed (R-087). If that flush fails, return `RuntimeUnwritable` and do not proceed (R-097)
- the current snapshot's `snapshot_ref` equals `old_snapshot_ref` (or there is no snapshot and `old_snapshot_ref` is null): the replace never happened — remove `.pending`, flush the directory, proceed. If that flush fails, return `RuntimeUnwritable` and **do not proceed** (the next call resolves again) (R-085)
- otherwise (it equals `new_snapshot_ref`, or anything else, or `.pending` is unreadable): the replace happened but its durability is unknown — write the halt marker (`DURABILITY_UNKNOWN`), leave `.pending` in place for the Human, and return `RunHalted`. If writing the halt marker fails, still return `RunHalted` (reason `DURABILITY_UNKNOWN`, from the pending marker): the leftover pending marker halts every later call in the same way (R-091)

`halt_run` does **not** resolve a pending marker: it always writes its own marker (or keeps an existing one), flushes the directory and returns success, so a stop is never blocked by a leftover pending (R-084 / R-240).

Because every replace is preceded by a durable pending marker, a writer crash after the replace is always detected; `load_run` therefore no longer flushes the directory itself (Durable read).

Consequence: a writer crash between replace and a successful step 14 always halts the Run for a Human, even when the data was in fact durable. This is deliberate (a later successful flush cannot prove durability). Cost: one extra file flush and two extra directory flushes per commit (5 flushes instead of 2); measured by the performance fixture (ST-32). If the threshold is missed, candidates for the Replan are group commit or a WAL slice.

Run ID grammar:
`RUN-[A-Z0-9][A-Z0-9_-]{0,63}`

The caller supplies `run_id` (validated against the grammar); there is no caller-supplied filename.

### CAS guarantee scope

The lock domain is the `runtime_root` the caller passes. **CAS and the conflict bound hold only among callers that pass the same `runtime_root`.** Two callers that pass different roots for the same `run_id` get independent locks and snapshots, and both commits can succeed (split-brain); this slice neither detects nor prevents that.

Consequences:
- API docs and the handoff state this limit; no document may describe this slice alone as "durable CAS for a Run" without the qualifier
- **before the first production adapter** (the first caller outside tests) consumes this API, a follow-up must add a Git common-dir resolver (as TASK-1025 plan did) and a test that the primary checkout and a linked worktree resolve to the same lock domain. That follow-up is a precondition of the adapter, not of this slice (Human decision P2, 2026-10-21, R-103)

## Snapshot

```json
{
  "checkpoint": {"tx_count": 0, "prefix_len": 0, "prefix_sha256": "...", "validator_ref": "..."},
  "schema_version": "4",
  "run_id": "RUN-...",
  "transactions": [
    {
      "kind": "create | commit | conflict",
      "events": [ { "...": "accepted #1391 RunEvent, unchanged" } ]
    }
  ],
  "snapshot_ref": "sha256:..."
}
```

`snapshot_ref` = canonical hash of the file excluding `snapshot_ref`. `checkpoint` is #1392 persistence metadata (Verified-prefix checkpoint below); it is not Run truth and adds no derived state.

**Only two kinds of data are stored** (model B, R-017; envelope reduced by R-046):

| stored | owner | meaning |
|---|---|---|
| RunEvents inside `events` | #1391 (type, payload validation, `event_ref`); `state_transitioned` / `state_conflict` payloads #1392 | the append-only event stream (canon §3). The stream is the concatenation of all envelopes' `events` in order |
| envelope `kind` | **#1392** (persistence metadata) | which events were committed together, and whether they are a create, a commit or conflict evidence |

The envelope never adds top-level keys to a RunEvent, and a RunEvent never carries envelope keys at its top level (R-021 ownership boundary; ST-41 checks top-level keys only).

**Derived on every load, never stored** (so there is no second truth to drift, removing the class behind R-002 / R-005 / R-020):

| derived value | derivation |
|---|---|
| RunState (`lifecycle_state`, `revision`, bindings, `pending_action=null`, `policy_verdict=null`) | fold over the stream (see Strict loading) |
| `generation` | number of envelopes |
| `position` (CAS token, R-049) | number of `create` / `commit` envelopes; `conflict` envelopes are **not** counted |
| per-transaction result (`first_event_seq`, `last_event_seq`, the revision it was checked against, `result_revision`, its transition) | from the envelope's events and the fold |

Canon: RunState remains the canonical mutable, revision-CAS artifact of `artifact-responsibilities.md`; model B changes only its physical representation (CAS is realised by appending a `state_transitioned` event under the lock and replacing the file atomically). The canon §4 wording is revised in the same PR.

## Commit protocol

### Binding supply (R-047)

Binding values reach #1392 only through API arguments, never inside a draft:
- `create_run(..., run_id, binding, plan_event_draft)` — `binding = {harness_manifest_ref, plan_hash, source_sha}`
- `commit(..., rebinding=None)` — the new binding for a Replan re-binding (see Replan re-binding)

#1392 passes the binding in force at each event's position to #1391 `finalize_event(draft, bound_context, event_seq)` (TASK-1391 plan T6). `bound_context` = `run_id`, the event's `revision`, and the binding values (`harness_manifest_ref`, `plan_hash`, `source_sha`); `event_seq` is passed separately (TASK-1391 plan: #1392 binds run_id / event_seq / revision / manifest / plan / source). Only the plan_contract_bound payload supplies loop_contract_ref. Reject that key in binding or rebinding (ST-21t). Binding keys live only at the RunEvent top level (never inside a payload). A draft that contains a #1391 binding key or an envelope key at its top level is rejected, so there is exactly one channel.

### Retry after a lost response (no idempotency in the first slice)

Human decision R-046 (2026-09-25): the idempotency layer (`transaction_id`, replay, request digest) produced a new failure class in every C-2 round (R1〜R4) and is removed from the first slice.

The revision changes only on a state transition, so a revision-only CAS would let an **events-only** commit be resent and applied twice (the original R-001). Human decision R-049: every commit also carries `expected_position`, and `position` (the number of `create` / `commit` envelopes) grows by exactly one with every successful commit, transition or not.

- a resent request is evaluated like any other: if it already committed, its `expected_position` is now stale, so it gets `STATE_CONFLICT` (canon §4) and **its drafts are not appended a second time**, with or without a transition. This keeps TASK-1391 plan's requirement that an exact retry does not append a second event; the mechanism is the CAS, not a replay index
- `conflict` envelopes do not count toward `position`, so a stale writer's conflict evidence does not make a concurrent legitimate writer stale
- **#1392's guarantee ends at the same token**: a resend with the same token never applies twice. #1392 has **no** rule for deciding whether a lost request landed (Human decision R-060, replacing R-054: the landed-check rule produced three new failure classes in C-2 R6 — several in-flight requests from one writer, the index across conflict envelopes, and caller crash)
- **recovery belongs to #1395** (handoff contract): after a lost response, an error, or its own crash, the caller **discards** the in-flight request, calls `load_run`, and **derives the next action deterministically from the loaded stream**. If the lost request landed, its events are in the stream and the derivation does not produce it again; if it did not land, the derivation produces it again with a fresh token. Resending the old drafts with a re-read token without re-deriving is outside the contract (it can apply the same content twice)
- **which outcomes are re-derived and which stop** (R-065 / R-072; re-deriving a deterministic request after a deterministic rejection would loop forever). #1392 returns exactly these outcomes; anything else (an unexpected exception) falls into the last row:

  | outcome | #1395 action |
  |---|---|
  | no response (lost), own crash, `StateConflict` (recorded or `suppressed`), `RunAlreadyExists` | discard, `load_run`, re-derive. At most `MAX_REDERIVE_PER_POSITION` (provisional 3) re-derivations while `position` does not advance; beyond that, `halt_run(CALLER_STOP)` |
  | `RuntimeBusy` (lock wait timeout) | wait and retry the **same call**; at most `MAX_BUSY_RETRIES` (provisional, fixture) consecutive attempts, counted per call whether or not a position has been read; beyond that, `halt_run(CALLER_STOP)` (R-074) |
  | `RunNotFound` from `load_run` | derive `create_run` **only for a `run_id` for which #1395 has never received a successful `create_run` or `load_run`**; otherwise (a deleted snapshot or a wrong `runtime_root`), `halt_run(RUN_MISSING)` (R-073 / R-082). #1395 records issued and observed run_ids durably in its own task context **before** calling `create_run` |
  | `RunNotFound` from `commit` | stop class (the Run disappeared under an active writer): `halt_run(RUN_MISSING)` (R-082) |
  | `RunHalted` | stop; do nothing until a Human removes the marker |
  | `ValidationRejected` (drafts, allowlist, Decision-bound checks, bindings; one exception below), `SnapshotCapacityExceeded` (one exception below), `InvalidExpectedRevision`, `RunTerminal` (commit after terminality), `SnapshotInvalid` (strict load), `RuntimeUnwritable` (incl. ENOSPC and failed flushes before a replace), `RuntimePathChanged`, `DurabilityUnknown`, **any other outcome** | **stop**: `halt_run(CALLER_STOP)` with the error as evidence (for `DurabilityUnknown` #1392 has already written the marker); do not re-derive |

  **One exception for `SnapshotCapacityExceeded`** (R-175, narrowed by R-187): the refused request is never retried. In a state that accepts a Decision (`VERIFYING`, `DIAGNOSING`, `PR_CONVERGING`) #1395 may end the Run with a terminal Decision instead of halting. In `PR_CONVERGING`, when the last Decision has no newer ref, it first commits one evidence event (Reserve until termination). If **that evidence commit** is refused with `SnapshotCapacityExceeded`, #1395 tries once more with the minimal form of the same evidence (one event within `EXIT_STEP`: at most one evidence ref, ids of at most `MAX_REF_CHARS`); if that is refused too, it halts (R-216). In `PLAN_VERIFYING`, `EXECUTING`, `REPAIRING` and `REPLANNING`, and whenever any other commit of this path is refused, it calls `halt_run(CALLER_STOP)`; the only refusal of this path that is not a stop is a terminal Decision made outdated by a stale conflict (next paragraph). It does not make transitions only to reach a Decision state: they would record verification or execution that did not happen. A request refused because of the per-commit limits alone gets the same treatment, although the Run may have room left: it is not split and resent. #1395 splits large content **before** it sends (R-207). This exception applies to `commit` only. When `create_run` returns `SnapshotCapacityExceeded`, no snapshot exists and there is no Run to end: #1395 calls `halt_run(CALLER_STOP)`, and does not retry the same `run_id` (R-209).

  **One exception for `ValidationRejected`** (R-042 / R-222): a prepared `decision_made` that is refused only because a stale writer's `state_conflict` was recorded after its input was built, for example between the minimal evidence and the terminal Decision. #1395 calls `load_run`; if `position` is unchanged and every event after the refused Decision's `input_last_event_seq` is a `state_conflict`, it rebuilds the input from the loaded stream and sends the new Decision. This is not a stop. It happens at most `MAX_CONFLICTS_PER_POSITION` times at one position, because further conflicts are `suppressed` and cannot make a Decision outdated; these rebuilds do not count toward `MAX_REDERIVE_PER_POSITION`. Every other `ValidationRejected` stays in the stop row.

  **The terminal Decision of this path** (R-188): #1395 builds it itself, as TASK-1393 plan already has it do for its budget limits. `decision_core.decide()` cannot supply it: it has no input for capacity and raises `DecisionError` when a required verifier has no result. It is `action = stop`, `outcome = HUMAN_ESCALATED`, `stop_reasons = [BUDGET_EXHAUSTED]`, citing the newest ref. #1391 accepts this value (`ALLOWED_STOP_REASONS`), and `HUMAN_ESCALATED` with no reason is refused. `CALLER_STOP` is a halt reason, not a Stop Reason. The taxonomy does not name storage under `BUDGET_EXHAUSTED`, so the Human confirms it at C-3.

  **Stopping is complete only when `halt_run` succeeds** (R-080). A success means that the directory was flushed in that call, also when the marker was already there (R-240). `halt_run` returning `RuntimeBusy` is retried up to `MAX_HALT_BUSY_RETRIES` (provisional, fixture); `LOCK_WAIT_TIMEOUT` bounds only the waiting side, so a lock holder that hangs (e.g. inside a flush, or stopped) can keep the lock indefinitely (R-092). `ValidationRejected` for the evidence is the only other result that is tried again: once, with the same reason and `evidence = null` (R-208). If that call fails as well, beyond the busy bound, and when `halt_run` returns `RuntimeUnwritable` / `RuntimePathChanged` / anything else, the stop is unpersisted — #1395 must not resume that Run automatically and raises it to a Human (residual, handoff). #1395 never re-enters the stop row for a failed `halt_run` (no recursion).

  Because the stop is persisted by the halt marker, a #1395 restart sees `RunHalted` and cannot resume a stopped Run, even outside a Decision state (this is how the R-033 residual is handled: the Run is stopped, not ended). The re-derivation counters live in #1395's memory; a crash resets them, so repeated crashes are bounded only by #1395's own restart policy (residual, handoff)
- external side effects that are not recorded in the stream (e.g. starting a worker before any event says so) can be repeated by re-derivation; #1395 must record intent before acting or treat such effects as idempotent (residual, handoff)
- a resent `create_run` for an existing Run gets `RunAlreadyExists` with zero mutation; the caller loads and re-derives from the stream (if the existing Run's `plan_contract_bound` binding differs from what the caller intended, that is a deterministic mismatch: stop)
- [Dependency, resolved] the TASK-1391 plan on main now says that #1392 has no idempotency and that its CAS on revision and `position` rejects an exact retry (re-checked 2026-12-23, R-172). A dedicated idempotency slice may add replay later

### create_run

Under exclusive lock:

0. validate `run_id` grammar and `binding`; reject a `plan_event_draft` that contains a #1391 binding key or an envelope key at its top level, or is not a `plan_contract_bound` draft
1. if a snapshot exists: reject `RunAlreadyExists` with zero mutation
2. the Run starts at revision 0 in `PLAN_VERIFYING` (first-slice create rule; the transition allowlist has no edge out of `PLANNING`, so a Run created in `PLANNING` could never progress). This is a fold constant, not a stored value
3. allocate event_seq=1
4. check the draft and `binding` as JSON values, then #1391 validates/finalizes the plan_contract_bound draft with `binding`, then the round-trip check (see Write-then-read check)
5. #1391 validate_append([], event) with the event the round-trip check returned
6. build the file with one envelope `kind=create`; apply the per-commit limits, then the capacity check. The per-commit limits are the smaller ones here. Only the byte limit can be reached by a valid draft (through `evidence_ref`): a `plan_contract_bound` has at most 16 verifiers, so its envelope has at most 33 values. A draft with more values than `MAX_COMMIT_NODES` is `SnapshotCapacityExceeded` from the value walk, before #1391 sees it (R-205)
7. write the pending marker (old ref null), then atomic_replace(snapshot) with the same flush and directory-flush steps as commit 11〜14, and the same Pending marker rules

### commit_events

Input:
- run_id
- expected_revision
- expected_position
- EventDrafts
- optional state transition request
- optional rebinding (Replan only)

Under exclusive lock:

1. strict load current snapshot
2. validate snapshot_ref + #1391 accepted stream (`resume_stream` with the verified prefix as an **event** count and `adopt_prefix=True`; see Verified-prefix checkpoint)
2-0. `transition` must be `None` or a string that is a canonical Lifecycle State name, checked before it is used or formatted: `ValidationRejected`. Today a lone surrogate leaves `commit` as a raw `UnicodeEncodeError` (R-193). The allowlist is applied later, as before
2a. reject an empty request (no event drafts and no transition) with zero mutation; every envelope holds at least one event
2b. reject any draft that contains a #1391 binding key or an envelope key at its top level
2c. reject any caller draft of a #1392-owned type (`state_transitioned`, `state_conflict`); only #1392 creates them (R-039)
3. compare `expected_revision` / `expected_position` with the derived current values (see Revision conflict); proceed only if both are equal
4. allocate exact next event_seq values
5. bind each event to the context the fold holds **at that event's position**: with `rebinding`, the re-binding `plan_contract_bound` and every later event in the transaction (including a trailing `state_transitioned`) carry the new binding (R-040)
6. check each draft (and `rebinding`) as a JSON value, #1391 finalize it, then the round-trip check (see Write-then-read check)
7. #1391 `append_event(state, event)` on the cursor returned by this call's `resume_stream`, once per event, with the event the round-trip check returned. Neither `validate_append` nor any full re-validation runs here (R-110 / R-172); a rejection aborts the call and discards the cursor
8. inspect finalized drafts for Terminal Outcome:
   - if any draft contains terminal `decision_made.outcome != null`, `transition` must be absent
   - terminal decision must be the final event of the transaction
8a. apply the Decision-bound checks (see Decision-bound transitions)
9. if non-terminal state transition requested:
   - validate from_state/current revision
   - increment revision exactly +1
   - append `state_transitioned` as final event of transaction
   - event-level `revision` is the **new revision**; earlier events in the same transaction retain the pre-transition revision
10. build the new file = old envelopes + one envelope `kind=commit` holding this transaction's events; apply the per-commit limits to the new envelope (Write-then-read check), then the capacity check (events, bytes, nodes; Size and cost bound)
11. write temp in same directory, at the fixed name `<safe-run-id>.json.tmp` (no random names; any other file whose name starts with `<safe-run-id>.` besides `.lock`, `.json`, `.json.tmp`, `.halt`, `.halt.tmp`, `.pending` and `.pending.tmp` is rejected, so ST-20 cleanup is deterministic; other Runs' files in the same `runtime_root` are not affected. `halt_run` is exempt from this rejection, so a stop can always be written)
12. flush + fsync temp
12a. write the pending marker (Pending marker step 1)
13. `os.replace(temp, target)`
14. fsync parent directory; on success remove the pending marker and flush the directory again; on failure write the halt marker and return `DurabilityUnknown`
15. return committed snapshot

No successful response before step 15 (parent-directory fsync complete).

### Write-then-read check (R-166 / R-167 / R-173)

Every snapshot #1392 writes must be readable by the loader of the same version. Without a check this is false: `evidence_delta` accepts arbitrary list items, so a commit holding `NaN`, `Infinity` or integer keys (`{2: …, 10: …}`) succeeds and the next `load_run` returns `SnapshotInvalid`; the Run is then unreadable (reproduced on the current code). `create_run`, `commit` and conflict recording all go through one shared function, before the capacity check and before the temp file:

1. **JSON value check** (caller drafts, `binding`, `rebinding`; before #1391 finalizes them): one iterative walk that accepts exactly `dict` with `str` keys, `list`, `str`, `int` within signed 64 bit (−2^63 to 2^63 − 1, both included), `bool`, `None` and finite `float`. Anything else (tuple, set, non-string key, non-finite number, integer out of range) is `ValidationRejected`. A draft nested so deep that its event would exceed `MAX_EVENT_DEPTH` is `ValidationRejected`. `ValueError` from encoding the checked draft (lone surrogate) is `ValidationRejected`. These inputs otherwise escape `commit` as raw `TypeError` / `UnicodeEncodeError` / `RecursionError`. This is an explicit check, not a broad `except TypeError` (R-141). **The walk stops early** (R-183): one budget covers the whole request, every occurrence of a shared object counts again, and the walk ends with `SnapshotCapacityExceeded` as soon as the values exceed `MAX_COMMIT_NODES` or a lower bound of the encoded size (string and key lengths) exceeds `MAX_COMMIT_BYTES` (both below; R-186). The walk is depth-first and checks the nesting limit when it enters a container, before it counts that container against the budget, so a list that contains only itself is `ValidationRejected` (depth) (R-210). Nothing has been encoded at that point. Without it shared references multiply at every level: with two references per level, 23 levels produced 25 MB in 0.74 s (local). The nesting limit of 12 alone does not stop this, because a level can hold many references, and the node count alone does not either, because one long string can be shared by many items
2. **Round-trip check** (only the events of the new envelope, including the ones #1392 creates; stored events are not encoded again here): encode the event with `canonical_bytes`, parse the bytes with the **same strict parser the loader uses** (UTF-8, duplicate keys, non-finite numbers), re-encode, and require equal bytes. A parse error or a difference is `ValidationRejected`
3. the parsed event, not the original object, is appended to the cursor, stored in the envelope and returned in `CommitResult`, so what a commit returns is what the next load returns

On any rejection the snapshot, its checkpoint and the directory are unchanged (no temp, no pending marker). Step 1 rejects the known inputs with a clear reason; step 2 is the guarantee, because it does not depend on a list of known bad inputs. The check covers only the new events, so its cost does not grow with the history; it is inside the ST-32b samples.

**Unhashable enum values** (R-178): an array or object in `action`, `outcome`, `decided_in_state`, `stop_reasons` items, `verdicts` values, verification `kind` / `status`, policy `verdict`, a convergence domain or `event_type` is a valid JSON value, so step 1 passes it, and #1391 then raises a raw `TypeError` from a set membership test (9 of 9 probed fields). The fix is in **#1391**: its payload validation checks that the value is a string before the membership test and raises `EventContractError`, which #1392 already maps to `ValidationRejected`. A check in #1392 would duplicate #1391's field list. `null` and unknown strings keep their present outcome. No accepted input becomes rejected and no rejected input becomes accepted: these inputs already failed, only with the wrong exception. #1392 does not catch `TypeError`.

Outcomes when a limit is exceeded (R-184):

| limit | on write | on load |
|---|---|---|
| `MAX_EVENT_DEPTH` | `ValidationRejected` | `SnapshotInvalid(encoding)` |
| integer range | `ValidationRejected` | not checked |
| `MAX_COMMIT_NODES`, `MAX_COMMIT_BYTES` | `SnapshotCapacityExceeded` | not checked |
| `MAX_SNAPSHOT_NODES`, less the reserve where it applies | `SnapshotCapacityExceeded`; conflict recording: `StateConflict` with `suppressed` | `SnapshotInvalid(capacity)`, only above `MAX_SNAPSHOT_NODES` itself; the reserve is not checked on load |
| events, bytes | as the node limit | not checked |
| `halt_run` evidence: nesting, integer range, `MAX_COMMIT_NODES`, `MAX_COMMIT_BYTES` after encoding | `ValidationRejected` for all four, no marker (R-212) | not checked; only the reason is read, an unparseable marker is `UNREADABLE` |

**Per-commit limits** (Human decision 2026-12-24, R-186): `MAX_COMMIT_NODES = 8,192` JSON values and `MAX_COMMIT_BYTES = 2 MiB` (2,097,152) canonical bytes, both provisional and fixed by the fixture.

- **measured on** the new envelope as it is stored, counted as in "Node bound"; exactly the limit is accepted. The early stop above uses the same constants on the drafts, and the exact check follows once the envelope is built, before the temp file
- **applies to** every write: `create_run`, terminal and non-terminal commits, and conflict recording. A conflict envelope is small and cannot reach them (at most 18 values and 549 bytes in the existing tests); it goes through the same function
- **the largest terminal Decision always passes**: at most 5,349 values and 27,072 bytes, envelope included, against 8,192 and 2,097,152. The fixture recomputes this from `limits.py`
- **write side only**, like the event and byte bounds: a stored envelope above them still loads, so changing the values later never makes a snapshot unreadable
- **integers**: `bool` is not an integer here. The range covers drafts, `binding`, `rebinding` and halt evidence. The CAS token is not a JSON value of the request and keeps its own outcome (Revision conflict). #1391 accepts an integer `source_sha` of 7〜40 digits through `str()`; one above 2^63 − 1 is now refused, and `10**5000` no longer leaves the call as a raw `ValueError` (R-193)
- **compatibility** (checked by running the 238 existing tests on a copy of the merged code and recording what they write): events accepted in any test have at most 474 values, 30,265 bytes, nesting 4 and integers up to 1,234,567; the three golden vectors and the largest PF-5 Decision (306 values, 27,071 bytes with its envelope) fit as well. Nothing had to be excluded. Inputs that are accepted today and will be refused are item 3 of "For the Human at C-3"

**Nesting limit**: `MAX_EVENT_DEPTH = 12` nested containers (objects and arrays; provisional, fixed by the fixture; 32 before the Human decision of 2026-12-24), counting the RunEvent object as 1. The deepest shape the #1391 contract names is 4 (event → payload → decision → inputs), so 8 levels remain for free-form items. The loader applies the same limit to every event (`SnapshotInvalid(encoding)`). Reason: without a limit the largest nesting a commit accepts depends on the interpreter stack, and a snapshot written near it fails to load from a caller only 20 frames deeper (measured: commit accepts 492 nested lists, load then raises `RecursionError`). With 32 nested lists inside `evidence_delta`, load succeeded from a caller 918 frames deep (Python 3.14, recursion limit 1000, local); 12 needs less. Residual: a caller closer than that to its own recursion limit can still fail to load; the outcome is closed (`SnapshotInvalid`), and the snapshot itself is intact.

## Revision conflict

The CAS token is the pair (`expected_revision`, `expected_position`). Because `position` only grows and every revision change happens in a counted envelope, a request is classified **in this order** (R-055): **ahead** if either component is higher than current (even if the other is lower, e.g. (R+1, P−1)); otherwise **current** if both are equal; otherwise **stale**. Checking ahead first keeps a recorded conflict always stale, so strict load's conflict check can never reject a Run because of it.

If the request is **ahead**: reject `InvalidExpectedRevision` with zero mutation and no conflict event. An ahead token cannot come from a correct caller, because `load_run` returns only durable snapshots (see Durable read); without that rule, a token read before a dir fsync could be lost by an OS crash and become ahead. If the store later reaches that token, the same request is an ordinary CAS and can commit; the error only says "not now" (R-048). The error message does not format the received numbers: an integer beyond the interpreter's digit limit (e.g. `10**5000`) otherwise leaves `commit` as a raw `ValueError` (R-182).

If the request is **stale**:
- do not apply requested drafts/state transition
- if the Run is still non-terminal and the Conflict evidence bound allows it, append a `state_conflict` evidence event in a separate atomic snapshot commit using actual current revision and next event_seq, in one envelope `kind=conflict` holding exactly that event; its payload (#1392-owned) carries `expected_revision`, `actual_revision`, `expected_position`, `actual_position`
- if the Run is already terminal, do not append after terminality; return `RunTerminal` without mutating the snapshot
- raise/return RevisionConflict (`STATE_CONFLICT`) containing the conflict `event_ref`, or `conflict_evidence="suppressed"` when not recorded
- state revision remains unchanged

This preserves conflict evidence without pretending the failed mutation committed.

### Conflict evidence bound

Unbounded conflict recording would let a looping stale writer grow the event stream and snapshot without limit.

- **terminal reserve** (R-032): a conflict is recorded only if the file **after appending it** stays outside `TERMINAL_RESERVE` and the exit step of the current state, if it has one (Reserve until termination); otherwise the answer is `suppressed` with zero mutation. Conflict evidence can never consume the space kept for ending the Run
- **per position** (R-056): at most `MAX_CONFLICTS_PER_POSITION` `state_conflict` events while `position` stays the same. Beyond the cap, return RevisionConflict with `conflict_evidence="suppressed"` and zero mutation. The cap being reached is itself visible from the recorded conflicts at that position. Counting per position (not per revision) keeps recording evidence across a long run of non-transition commits (e.g. repeated `continue` in `PR_CONVERGING`); overall growth stays bounded by `MAX_EVENTS_PER_RUN`
- the constant's value is fixed by the RED fixture (provisional: 8); it is a first-slice limit, not a canon value
- without transaction identities, a resent stale request is recorded again (up to the per-position cap)

## Crash semantics

Fault injection labels:

- after snapshot temp open / write / fsync
- after `.pending.tmp` write, after pending replace, after pending directory flush (R-088)
- before snapshot replace
- after snapshot replace
- after step 14 directory fsync
- after pending removal, before and after its directory flush
- the same points for `create_run` and conflict recording

Expected — every crash point yields exactly one of: the complete old snapshot, the complete new snapshot, or `RunHalted` (`DURABILITY_UNKNOWN`) for the Human (R-088):
- before replace: old snapshot remains authoritative; stale temp ignored/cleaned under lock; a leftover `.pending.tmp` or a pending marker matching the old ref is removed
- after replace, before a successful step 14: the pending marker does not match the old ref, so the next operation writes the halt marker and returns `RunHalted` (Human-owned recovery, R-077)
- after a successful step 14: new snapshot authoritative
- recovery never composes fields from old/new
- successful API response only after directory fsync
- a crash after a successful step 14 but before the response is observed by the caller as a lost response (see Retry after a lost response); a crash between replace and a successful step 14 halts the Run (above)

### Durable read (R-061)

`load_run` takes the run lock, returns `RunHalted` if a halt marker exists, resolves a pending marker (Pending marker), and only then reads and returns the snapshot. The guarantee is "**durable unless a halt marker says otherwise**": every replace is preceded by a durable pending marker and followed either by a successful directory flush (then the pending is removed) or by a halt marker; a writer crash in between leaves the pending marker, which the resolution turns into `RunHalted`. So `load_run` itself does not flush the directory (R-089: that flush became redundant with R-077, and its transient failure would have halted a healthy Run). If no snapshot exists it returns `RunNotFound` (R-066). The lock wait is bounded by `LOCK_WAIT_TIMEOUT` (provisional, fixed by fixture); on timeout it returns `RuntimeBusy` without reading. `load_run` creates the lock file if missing and may remove a resolved pending marker, so `runtime_root` must be writable even for reads; a read-only root fails closed (`runtime_unwritable`) (R-068). A snapshot that was replaced but whose directory entry was not yet flushed (writer crashed between steps 13 and 14) is therefore never returned: the leftover pending marker halts the Run (ST-19a / 19b).

No separate WAL is required because the whole Run (events and envelopes) is one replace unit.

## Durability definition

"fsync" in the commit protocol means the platform's strongest available flush, per platform:

| platform | file flush | directory flush | if unavailable |
|---|---|---|---|
| Linux | `os.fsync(fd)` | `os.fsync(dirfd)` | fail closed (`runtime_unwritable`) before replace |
| macOS | `fcntl(fd, F_FULLFSYNC)` | `fcntl(dirfd, F_FULLFSYNC)` | fail closed; plain `fsync` is **not** accepted as a fallback |
| other | unsupported | unsupported | fail closed at `create_run` |

Flush failure by step (R-067):

| failing step | state on disk | result |
|---|---|---|
| temp file flush (step 12), before replace | old snapshot authoritative | `runtime_unwritable`; zero mutation |
| directory flush (step 14), after replace | the new snapshot is visible but its durability is unknown | #1392 writes the halt marker (`DURABILITY_UNKNOWN`) and returns `DurabilityUnknown`. A later successful flush is **not** proof of durability (on Linux a writeback error is reported once, so a later `fsync` on a new descriptor can succeed although data was lost), so every later call gets `RunHalted` until a Human inspects the Run |
| `create_run` directory flush, after replace | same as above | same as above |
| pending-marker write (before replace) | old snapshot authoritative | `RuntimeUnwritable`; zero mutation |
| pending removal directory flush, after a successful step 14 | new snapshot durable; the removal may not be | success is returned; if a crash undoes the removal, the next call halts conservatively (R-085) |
| directory flush while resolving a pending marker that matches the old ref | old snapshot authoritative | `RuntimeUnwritable`; the call does not proceed; the next call resolves again (R-085) |
| `halt_run` directory flush, after a new marker was put in place or with one already there | the marker is visible but may not be durable; other calls already get `RunHalted` | `RuntimeUnwritable`: the stop is not complete. A later `halt_run` flushes again (R-240) |
| `halt_run` write, file flush or rename of `.halt.tmp`, no `.halt` yet | a `.halt.tmp` that was there before the call stays and keeps the Run halted; one that this call created is removed | `RuntimeUnwritable` (R-242) |

**One directory descriptor per call** (Human decision R-090): all Runs share the `runtime_root` directory inode while locks are per Run, so a directory-flush error could be reported to another Run's concurrent flush and then not to this Run (a writeback error is reported once per descriptor state; a descriptor opened later may see success). Every #1392 call therefore opens **one** directory descriptor for `runtime_root` at the **start of the call** (before taking the lock and before any mutation) and uses that same descriptor for everything in the call: opening the lock file, every open / read / write / replace / unlink relative to it (`dir_fd=` / `*at` calls; no path-based access), and every directory flush. On Linux ≥ 4.13 an error is reported to every descriptor that was open when it occurred, so this Run's step 14 observes it even if another Run consumed it first.

**Root identity** (R-095): after taking the lock, #1392 compares `lstat(runtime_root)` with `fstat(dirfd)` (`st_dev`, `st_ino`); if they differ (the root was moved or replaced), release and return `RuntimePathChanged` with zero mutation. Because every later operation goes through the same descriptor, a replacement of the root after this check cannot split two writers across two inodes within the call; such a replacement is an operator error outside the guarantee (residual, handoff; ST-39).

**Platform scope** (R-096): the per-descriptor error reporting above is **not** one of the "required semantics" that make #1392 fail closed at `create_run` (Durability definition): macOS and Linux < 4.13 are supported, and on them the cross-Run error-consumption window is a stated residual risk. A shared directory error is observed by every Run whose descriptor was open, so one I/O error can halt all concurrently active Runs (fail closed; availability residual, handoff).

What a successful response guarantees: the new snapshot survives process crash and OS crash. Power loss is covered only to the extent the storage device honours the flush above; this slice does not claim more. Fault injection (Crash semantics) covers the process-crash points; OS / power-loss behaviour is out of test scope and stated as a residual risk in the handoff.

## Size and cost bound

Every commit rewrites the whole snapshot, so write volume and latency grow with the Run's history. First-slice bounds (values provisional, fixed by RED / performance fixtures):

- `MAX_EVENTS_PER_RUN` (provisional 1,024; 2,048 before the revision of 2026-12-28, see "Event bound") and `MAX_SNAPSHOT_BYTES` (provisional 8 MiB). The `MAX_*` constants of this plan are fixed by the RED / performance fixtures (Human decision P3, R-103)
- `MAX_SNAPSHOT_NODES` (provisional 65,536; Human decision 2026-12-22, option A, R-162): see Node bound below
- a commit whose resulting snapshot would exceed any of the three bounds is rejected with `SnapshotCapacityExceeded` **before the temp file is written**, with zero mutation
- **terminal reserve**: a non-terminal commit is accepted only if the file **after appending it** stays outside `TERMINAL_RESERVE` of every bound (event count, canonical bytes and nodes), so no commit can straddle into the reserve (R-057; ST-30e). A fixed reserve alone does not prove that a terminal Decision fits, so the reserve is **derived, not guessed**: `TERMINAL_RESERVE >= 1 event and >= MAX_DECISION_EVENT_BYTES`, where `MAX_DECISION_EVENT_BYTES` is the maximum canonical encoded size of the **whole** `decision_made` event, envelope and binding keys included; #1392 adds nothing to that **event** bound (0), as agreed at #1393 PF-5 (R-105). The bytes the snapshot container adds around the event are counted separately: `TERMINAL_RESERVE_EVENTS = 1`, `TERMINAL_RESERVE_BYTES = MAX_DECISION_EVENT_BYTES + len(',{"events":[],"kind":"commit"}')` = 27,042 + 30 = 27,072, plus the checkpoint width of R-109 (R-172, matching `run_store.py`). [Dependency, R-101 / R-105] the bound comes from #1393 I-11 (TASK-1393 plan Revision 2.7: `MAX_INPUT_REFS` / `MAX_REQUIRED_VERIFIERS` / `MAX_REF_CHARS`, and the canonical encoded size of the whole `decision_made` event `<= MAX_DECISION_EVENT_BYTES`, checked on the safe side at input construction). The constants are imported from `scripts/ai-loop-v2/limits.py` (leaf module owned by #1393, PF-5-2, R-106), with provisional values fixed by fixture and `MAX_DECISION_EVENT_BYTES` computed and rounded up (PF-5-3, R-107). `TERMINAL_RESERVE` is fixed by that PF-5 agreement (Human decision P3, R-103; PF-5 agreed 2026-10-22, R-105). The guarantee "a full Run in a Decision state can always commit its terminal outcome" is claimed only once `limits.py` exists on main with the fixture-fixed values and #1392's reserve fixture derives from it. The first condition is met (`MAX_DECISION_EVENT_BYTES = 27042` on main, re-checked 2026-12-23); the second needs ST-30e / ST-30f / ST-56b / ST-60 series to pass on schema "4", and until then the guarantee is **not claimed**. A terminal Decision larger than the reserve is rejected by #1391 payload validation, not by the capacity check (ST-30c). `TERMINAL_RESERVE` holds the terminal Decision only. A terminal `decision_made` is accepted only in the Decision states (`VERIFYING` / `DIAGNOSING` / `PR_CONVERGING`, #1393 I-1) and only with new evidence: see "Reserve until termination". In the other states a full Run is stopped with `halt_run`, not ended (R-187)
- temp space: the store needs free space for one extra snapshot; ENOSPC during temp write is a pre-replace failure (old snapshot stays authoritative)
- performance fixture: commit latency at the bound on the CI runner; the threshold is fixed with the fixture (provisional p95 ≤ 200 ms) and applies to the judged shapes ("Which shapes are judged" below). Missing the threshold is a **Replan trigger** (compaction or WAL slice), not a reason to relax the bound
- the same fixture measures `load_run` at the bound, alone and with **two** concurrent readers, two threads of one process (every read takes the exclusive lock, so reads are serialised; R-068); a miss of a judged shape is also a Replan trigger. More than two concurrent readers are outside the 200 ms guarantee (R-169: with four threads the last load finished after a median of 266 ms on the lightest shape and 383 ms on a reference-heavy one, local)
- **Replan trigger fired (2026-12-08〜09)**: CI runs 48036884534 / 48104271679 measured commit p95 0.263 / 0.292 s and concurrent load p95 0.300 / 0.296 s at the bound in the sequential extras run. ~85 % of the time was CPU: the whole stream was validated twice per commit (#1391 `validate_stream` on load and again inside `validate_append`) plus a full canonical re-encode (`replan-proposal.md` §2). Human decision 2026-12-09: **Replan B** (Verified-prefix checkpoint). The threshold stays 200 ms
- **Replan trigger fired again (2026-12-27, R-238)**: ST-32b run 2 (AMD EPYC 7763) missed 200 ms in two judged groups, both concurrent loads of a history that fills events, nodes and bytes: 0.2131 s, and 0.2062 s with a dense tail. Run 1 (Xeon 6973P-C) had passed with the same code. Human decision 2026-12-28: the changes of "Event bound" and "Speed-ups" below. The threshold stays 200 ms
- **next Replan trigger**: if a **judged** shape or measurement of ST-32b misses 200 ms in **any** CI run on the code of this revision, stop and return to the Human with the measurements, even if other runs passed (R-239; no rerun after a miss, no relaxation, no smaller fixture, no silent change of `MAX_EVENTS_PER_RUN` or `MAX_SNAPSHOT_NODES`, no move of the shape to the recorded group). A slow recorded shape is reported and is not a trigger (R-202). Candidates to put to the Human: a still smaller event bound; a smaller node bound; smaller per-commit limits, with `MAX_COMMIT_NODES` never below 5,376 because the largest terminal Decision has 5,349 values (R-224); a shared read lock; compaction or a WAL slice. The iterative key walk was a candidate here and is now part of the plan. **It helps, but less at the new nesting limit** (R-199; minimum of 20 alternating rounds, local): keys at 32 levels 59 → 46 and 42 → 30 ms per load (the earlier 45 → 31 ms was such a shape), keys at 12 levels 50 → 45 and 35 → 29 ms, with escape-heavy text 62 → 56 ms. A measurement on 2026-12-24 that found no effect had timed the recursive version in both arms: its harness restored the original function before the timed section. Dropping the prefix copy is no longer a candidate, it is part of this plan (R-176). **A shared read lock does not fix a miss of the two-thread measurement** (R-169): load is CPU work under the GIL, so two threads stay almost serialised, while two processes gain. Time until both loads finish, exclusive → shared, minimum of 20 alternating rounds on the lightest and on a reference-heavy shape (local, busy machine): threads 89 → 73 and 156 → 134 ms (one load alone: 45 and 75 ms), processes 129 → 68 and 196 → 109 ms. It is a candidate only if the measured readers are separate processes, which would itself be a change of the measurement for the Human to decide
- prototype evidence (local, Apple M4, Python 3.14, 20 samples, `evidence/replan-b/`): at 8,309,361 bytes, commit p95 0.070〜0.087 s, load p95 0.030〜0.048 s, concurrent load p95 0.051〜0.061 s for `CHECKPOINT_TAIL_MAX` 16 / 64 / 256 at the worst tail (K−1); the v3 baseline on the same machine was 0.224〜0.364 / 0.087〜0.203 / 0.164〜0.373 s. With the CI factor 1.7 (CI median / local median of v3 commit) the B worst is commit 0.149 s, concurrent load 0.103 s. This is a local observation and a converted estimate, not a pass: the samples drifted off the worst tail after the first (advancing) commit (R-115); a fixed-tail measurement by the C-2 adversarial lane gave load max 0.035 s / commit max 0.076 s at tail 255. ST-32b on the CI runner is the judge. These numbers cover only the lightest history shape (one long string per event) and do not support an estimate for other shapes (R-162)

### Event bound: 2,048 → 1,024 (Human decision 2026-12-28, R-238)

**Why events.** Both groups that missed are the only judged history shapes that fill events, nodes and bytes together. A linear fit over the 18 judged concurrent loads of run 2 (p95 against events, nodes and bytes; largest error 0.031 s) gives, for a history at all three bounds:

| bounds | computed at (events / nodes / bytes) | fitted p95 of the concurrent load | plus 0.011 s |
|---|---|---:|---:|
| as measured: 2,048 events, 65,536 nodes, 8 MiB | 2,046 / 60,142 / 8,360,881 | 0.202 s | 0.213 s (the measured value) |
| **1,024 events** | 1,022 / 60,142 / 8,360,881 | **0.163 s** | **0.175 s** |
| 1,536 events | 1,534 / 60,142 / 8,360,881 | 0.182 s | 0.194 s |
| 49,152 nodes, 2,048 events | 2,046 / 43,758 / 8,360,881 | 0.178 s | 0.189 s |

This is an **unverified estimate**. The heaviest shape was measured 0.011 s above its own fitted value; the last column adds the same to every row. With the largest error of the fit (0.031 s) instead, 1,024 gives 0.194 s and the other two exceed 200 ms. ST-32b decides.

- **Effect on a Run**: at most 1,023 events before the terminal Decision (1,022 where the exit step is reserved). A repair loop of 10 events per round gets about 100 rounds instead of about 200. Histories of large Decisions stop at the node bound as before ("What fits")
- **Not checked on load**, like the byte bound: only writes compare the event count. A stored Run with more events than the new bound still loads, and `halt_run` still works, but every commit is refused, **including the terminal Decision** (checked on a copy with a 2,046-event file; ST-30g). Lowering the value is therefore a compatibility change, as for the node bound. It is acceptable only while no such data exists outside tests (item 9 of "For the Human at C-3")
- **The limits agreed with #1393 stay valid**: Q-2 allows `event_seq` and `revision` up to 2,048, and `fixtures/decision_event_worst_case.py` uses `event_seq: 2048`. The new range lies inside that. The size does not change either, because 1,024 and 2,048 both have four digits: the largest Decision event is 27,042 bytes with both. `MAX_DECISION_EVENT_BYTES` and `TERMINAL_RESERVE` keep their values, and no #1393 document changes
- **The ST-32b fixtures** that end at the event bound are rebuilt with more nodes and bytes per event, so that each reaches the same set of bounds as before. All 43 fixtures (124 groups) were built on a copy with the new bound, without timing them: every one reached its bounds. The largest one that is not meant to reach the event bound is the multi-draft commit, with 736 events after its write

### Speed-ups (2026-12-28, R-238 / R-241)

None of them changes what #1392 accepts, stores or returns (one difference for direct #1391 callers: item 2). Together they are not enough without the event bound: on a busy local machine they cut the CPU time of one load of the two shapes that missed by 7〜10 % in the median and by about 2 % in the minimum, while the event bound and the speed-ups together cut it by 24〜31 % (25 alternating rounds, copies of the code; summary values in `evidence/latency-replan/summary.md`, the single durations were not kept).

1. **`_no_duplicates`** (`run_store.py`): build the `dict` from the pairs first and refuse the object if it is shorter than the list of pairs. Same rule and same error, one set less per object
2. **`_walk_keys`** (`run_event.py`, #1391-owned): an explicit stack instead of a recursive generator. Both callers (`_reject_private`, `_reject_binding_keys`) build a set and sort it, so the order of the keys does not matter. `VALIDATOR_REF` stays at /2.
   **The new walk must keep a depth stop** (R-241): beyond `sys.getrecursionlimit()` levels it raises `RecursionError`, as the recursive version does today. Without the stop the result changes in two cases (checked on a copy): with `adopt_prefix=True`, a prefix event nested 1,100 levels is accepted instead of refused, and a list that contains itself never ends. With the stop, called from a shallow stack, all 18 cases tried (lists and objects, 9 depths from 10 to 100,000 levels, default limit 1,000) and the cyclic list give the same outcome as today.
   **From a deep stack the outcome differs** (R-243). The recursive walk shares the interpreter's limit with its caller; the new one counts only the nesting. First refused nesting of a list with `adopt_prefix=True`, recursive → iterative (Python 3.14.7, copies, `evidence/latency-replan/summary.md`): 989 → 997 levels with no extra caller frames, 489 → 997 with 500, 189 → 997 with 800. So the new walk accepts some adopted prefix events that are refused today; no case was found the other way round. With `adopt_prefix=False` and in `finalize_event` nothing changes (493 / 243 / 93 levels before and after), because another recursion stops first.
   #1392 is not affected: it refuses more than 12 levels before #1391 sees the event. `VALIDATOR_REF` stays at /2: whether such an event passes depends today on the caller's stack and not on the event, so it was never a rule of the validator; no golden vector and nothing #1392 can store is judged differently, so no stored checkpoint loses its meaning; and an adopted prefix is by contract already validated by its caller (ST-67)
3. **Lock poll 10 ms → 1 ms** (`_lock`, both waits): a waiting reader notices a released lock sooner, which counts directly in the concurrent load. `LOCK_WAIT_TIMEOUT` and the exclusion are unchanged. Cost: a waiter polls up to about ten times as often for at most 5 s (local: 84 → 703 tries per second, 0.2 % → 1.1 % of one CPU)

**Commit margin.** The slowest judged commit of run 2 is "both limits, refs and string" with 0.1847 s, 8 % below the limit. The per-commit limits stay. A commit contains one load, so the event bound should save about 0.02 s (the fit of the single loads of run 2 gives 0.020 s per 1,024 events), which gives about 0.165 s (unverified). ST-32b decides; a miss is the Replan trigger.

### Reserve until termination (R-175, narrowed by the Human decision of 2026-12-24, R-187)

**Defect** (reproduced on the current code): in `PR_CONVERGING` a `continue` Decision has no transition. #1391 requires the next Decision to cite a ref registered after the previous Decision. If the `continue` lands on the last non-terminal slot, no terminal Decision is valid (no newer ref) and no evidence can be written (reserve). The Run can never end. The existing event bound has the same defect, and so do bytes and nodes. In the states that accept no Decision (R-033) the Run cannot end either; there it is **stopped** with `halt_run`, and no space is reserved for transitions.

**Rule**: after every accepted non-terminal write (`create_run`, commit, conflict recording), each of the three bounds must still have room for the terminal Decision **and**, in the one case that needs it, for one evidence event:

```text
remaining(bound) >= TERMINAL_RESERVE(bound) + steps × EXIT_STEP(bound)      for events, bytes and nodes
```

`steps` is derived from the state the write produces (never stored):

| state after the write | at a bound | steps |
|---|---|---:|
| `VERIFYING`, `DIAGNOSING` | terminal Decision (the transition into the state is newer than the last Decision) | 0 |
| `PR_CONVERGING`, a `commit` envelope after the last Decision's envelope, or that envelope ends with the transition | terminal Decision | 0 |
| `PR_CONVERGING`, the last `create` / `commit` envelope ends with a `decision_made` | one evidence event, then the terminal Decision | 1 |
| `PLAN_VERIFYING`, `EXECUTING`, `REPAIRING`, `REPLANNING` | `halt_run(CALLER_STOP)` | 0 |

- `conflict` envelopes are ignored when `steps` is derived, so recording a conflict never lowers it
- `EXIT_STEP` = 1 event, 4,096 bytes, 64 nodes, envelope and separator included (provisional). With ids of `MAX_REF_CHARS` (71), a `verification_recorded` with one evidence ref needs at most 1,165 bytes and 22 nodes. #1391 does not bound the length of these ids, so keeping the evidence commit within `EXIT_STEP` is #1395's part (handoff). Evidence above `EXIT_STEP` may be refused; the refusal changes nothing, so the reserved step is still free for the one retry with the minimal form. The reserve calculation is therefore unchanged (R-216; checked on the prototype for all three bounds, with a stale conflict tried in between)
- resulting non-terminal bounds for steps 0 / 1: events 1,023 / 1,022; nodes 60,160 / 60,096; bytes 4,096 less for the step. A Run in `PLAN_VERIFYING` can therefore hold 1,023 non-terminal events, which the ST-32 fixture needs: confirmed on a copy with the new bound (ST-32 ends at event 1,023). With the bound of 2,048 the same rule gave 2,047 / 2,046 (R-190)

**Why it is enough**: at `steps = 1` the evidence commit uses at most one `EXIT_STEP` and leads to `steps = 0`, so it is accepted. At `steps = 0` in a Decision state the terminal Decision has its full reserve and a ref newer than the previous Decision (the `event_ref` of a transition counts). `halt_run` writes no snapshot, so no bound can refuse it. A stale conflict between the evidence and the terminal Decision can only be recorded in the part of `EXIT_STEP` that the evidence left unused, never in the terminal reserve; it makes the prepared Decision outdated, and #1395 rebuilds it (R-222).

**Why the Run cannot get stuck again**: after the evidence event, another `continue` would need `steps = 1` again. If the reserve is used up, that `continue` is refused, and the terminal Decision, which is judged against the full bound, is still accepted.

**Why a flat extra reserve is not enough**: raising the reserve by one evidence event for every write only moves the edge. The extra space is then itself reserved, so the evidence event is refused in the same way. The space must be released by the step that uses it.

Checked with a prototype of the rule on the merged #1392 code (local; random histories, 300 for events and 40 each for bytes and nodes, the exit or the halt tried on a copy after every operation): of 8,337 attempts, 4,046 ended and 4,291 were halted, none failed. With the terminal reserve alone, 693 attempts failed, all in `PR_CONVERGING`.

**What is guaranteed, exactly** (R-187): at a bound, a Run in a state that accepts a Decision can **end**, and a Run in any other state can be **stopped**. It is not "every Run can end". A stopped Run has no Terminal Outcome: `project_run_evidence` reports `partial`, only the halt marker holds the reason, and a Human decides what follows. Neither path promises `MERGE_READY`. `decision_core.py` can return a Decision with `inputs = []`; #1391 refuses it after an earlier Decision, so #1395 must cite the new ref (handoff).

**Refs registered in advance** (R-189): a writer that knows the exact content of a future event can store that event's `event_ref` beforehand as an evidence ref, and the event is then refused as `duplicate event_ref`. Reproduced: `EXECUTING → VERIFYING` is refused this way, and so is a terminal Decision with one exact content. This no longer blocks a stop: `halt_run` succeeds in the first case, and in the second a Decision that cites another ref (tried: the newest event's `event_ref`) commits. What remains is that such a writer can turn an ordinary transition into `ValidationRejected`, which is the stop class. It needs write access through the API, which is inside the trust boundary; residual, handoff.

### Node bound (option A, Human decision 2026-12-22, R-162〜R-165)

Load and commit time follows the number of JSON values in the history more than its size: at 8 MiB a history can hold more than ten times as many values as the ST-32 fixture, and such histories missed 200 ms in the local prototype. One Run is therefore bounded by its node count as well.

- **definition**: the number of JSON values in the `transactions` value of the snapshot. Every object, array and scalar (string, number, boolean, null) counts 1, including the `transactions` array itself, the envelopes and their `events` arrays. Object keys do not count. The header and the checkpoint do not count. Example: a `worker_completed` event with an `evidence_ref` is 13, its envelope adds 3, so 16
- **bounds**: `MAX_SNAPSHOT_NODES = 65,536` (provisional) for a terminal commit; `MAX_SNAPSHOT_NODES − TERMINAL_RESERVE_NODES = 60,160` for a non-terminal commit and conflict recording, judged after appending, less 64 when the resulting state needs the one exit step (Reserve until termination). `create_run` goes through the same check but cannot reach it, nor `MAX_COMMIT_NODES`: its envelope has at most 33 values (R-205 / R-224)
- **outcome**: the same as the existing bounds: `SnapshotCapacityExceeded` before the temp file, zero mutation (stop class in the #1395 table); for conflict recording, `StateConflict` with `conflict_evidence="suppressed"`
- **`TERMINAL_RESERVE_NODES = 5,376`** (provisional, derived; R-163): the largest terminal `decision_made` that #1391 accepts within `MAX_DECISION_EVENT_BYTES` has 5,349 nodes including its envelope, rounded up to a multiple of 256. #1391 bounds `inputs` by count (256) but `failure_fingerprints` only through the event bytes, so the worst case is many 1〜2 character fingerprints, not the PF-5 fixture (306 nodes). A reserve of 306 would let an accepted terminal Decision fail at the bound. The fixture recomputes the maximum from `limits.py` and fails if it exceeds the reserve
- **on load**: checked. The loader counts once per call, iteratively, after the header and `snapshot_ref` checks and before the tail re-encode, together with the depth check, and stops at the first excess: `SnapshotInvalid(capacity)`. The commit reuses that count and adds the new envelope; the count is never stored (model B). A snapshot #1392 wrote always passes. Consequence: once a snapshot exists outside tests, lowering the constant can make it unreadable, so lowering is a compatibility change for the Human (as R-128); raising is not. The event and byte bounds stay write-side checks as today
- **fixing the value** (65,536 nodes, 1,024 events and the other provisional values; stricter since 2026-12-28, R-239 / R-244): ST-32b on the CI runner. This is the only statement of the rule; other places refer to it
  - **which runs count**: every completed run with the event bound of 1,024 on a head with the same code and fixtures, also one started automatically by a push of documents only. A change of the code or the fixtures starts the count again. A cancelled or incomplete run is reported and does not count towards the confirmation, but a judged group that was fully measured in it and is above 200 ms is a judged miss like any other (R-250; `judged_above_limit` is filled for an incomplete run too). A run with the event bound of 2,048 never counts, whatever its head, including the run that the push of this revision starts
  - **confirmed** when at least two counted runs have every **judged** group within p95 200 ms and every recorded group measured, and at least one of them ran on an AMD EPYC 7763. One passing run confirms nothing: run 1 passed on a faster CPU and run 2 missed with the same code (median ratio of all p95 values 1.42)
  - **any** judged miss after the implementation: return to the Human (next Replan trigger above), even if other runs passed and also after the values were confirmed. No rerun after a miss; the implementer does not pick another value
  - **number of runs**: two, and if neither ran on an EPYC 7763 at most three more, one at a time and only while every run passes. So at most five, about 10 minutes each. Still no EPYC 7763: return to the Human. The five are the counted runs made to reach the confirmation (R-251): before it, a run started by a push of documents only is one of them; after it, runs started by a push are outside the five, and they are still reported and a judged miss still returns to the Human
  - every run is reported with its CPU. The confirmation says nothing about the recorded shapes
  - the confirmation of 65,536 after run 1 is withdrawn

What fits (computed with the #1391 validator; event-bound rows recomputed for 1,024 on 2026-12-28. `evidence/node-bound/summary.md` keeps the figures for 2,048). **This table judges the node count only** (R-190): a row says that the node bound does not stop such a history, not that every such history is a valid stream or fits the byte bound. The single-type rows are arithmetic; the event count assumes `steps = 0`:

| history | nodes | non-terminal bound 60,160 |
|---|---:|---|
| 1,022 `worker_completed` events, one per envelope (the ST-32 shape) | 16,353 | fits |
| 1,022 small events of any single type except `plan_contract_bound`, one per envelope | 16,353〜27,595 | fits (the largest is `decision_made` with 2 inputs) |
| 1,022 events of a repair loop (10 events per round, 20.6 nodes per event; about 100 rounds) | about 21,000 | fits; the event bound stops it |
| one `decision_made` with 256 `inputs`, envelope included | 281 (PF-5 maximum: 297 non-terminal, 306 terminal) | fits |
| verification + 256-input Decision, repeated | 302 per round | **stops after at most 199 rounds** (about 400 events) |
| the same with inputs growing to 256 from the start of the Run | about 120,600 at 1,022 events | **stops at event 620, after 307 Decisions** (unchanged, below the new event bound) |

- a Run with 1,022 events may average 58.9 nodes per event, envelope included
- **histories the bound newly excludes** (R-164, for the Human): a long run of Decisions that each carry the full 256 `inputs` is valid under the event and 8 MiB bounds (427 such Decisions with sha256 inputs fit in 8 MiB; with one evidence event each they stay below 1,023 events) and is now stopped at about 200. The value is not widened here. The Run stops with `SnapshotCapacityExceeded` and, being in a Decision state, can still end with a terminal Decision (R-175). The exit reserve does not change the round counts above (recomputed). How often a real Run gets there is unknown: `#1395`'s budget is not fixed, and it must stop a Run before this bound as it must before the others (handoff)

> **All measured and estimated times from here to the end of "Which shapes are judged" were taken in December 2026 with an event bound of 2,048**, before the CI runs. They are kept as the record of how the limits were chosen and are not estimates for 1,024 events. CI results: `evidence/st32b/README.md`.

**What the local measurement does and does not show** (R-165, rewritten for A + B; R-177 / R-179 / R-180): an accepted history can fill nodes **and** bytes, and at the same node count the shape decides the cost. Every shape below fills both (about 60,000 nodes, 8.3 MB). The estimate is the minimum CPU time of one load × 2 (two serialised loads) × the CI factor 1.7, in ms; node count and depth walk included (`evidence/node-bound/summary.md` §5):

| shape | copy as today | `_prepare` copy dropped only | option B as planned |
|---|---:|---:|---:|
| short refs | 105 | — | 89 |
| empty objects | 254 | 192 | 132 |
| long non-ASCII keys | 232 | 182 | 141 |
| many keys at a deep position | 198 | 176 | 153 |
| chains of nested objects | 329 | — | 182 |
| empty objects, 57,000 of them in the tail | 282〜313 | 276 | **213〜291** |

- with option B every shape **of this table** whose nodes are in the prefix is below 200 ms, the worst with about 9 % margin (heavier ones: next table). Nodes concentrated in the tail are not helped by option B, because the tail is still copied; that is why the tail gets a node axis (Tail bound)
- a commit, including the value walk and the round-trip check before writing, is estimated at 54〜101 ms on the shapes above with option B, and at about 147〜159 ms for the concentrated tail
- the machine was busy (load average 6〜13), and a p95 is higher than a minimum. These are estimates from a prototype, not CI measurements: **65,536 may pass, and is not shown to pass**. ST-32b on CI decides, and a miss of a judged shape goes back to the Human. The estimates of 2026-12-23 (208〜241 ms) assumed today's copy and are replaced by this table
- **the two shapes that R-181 left outside the guarantee can no longer be written**: 4,200-digit integers (estimate 441 ms) are out of range, and the same history filled with 64-bit integers is estimated at 91 ms; one commit of about 60,000 values (306〜323 ms) is above `MAX_COMMIT_NODES`

**With the limits of 2026-12-24** (R-191 / R-192): option B, 20 samples each, one shape at a time, load average 3.6〜5.8, same conversion (load: minimum CPU × 2 × 1.7; commit and conflict recording: minimum CPU × 1.7), in ms. "Depth 12" was checked to be exactly the limit: one level more is refused. Full histories hold about 59,900 nodes **and** 8.32 MB; the commits write onto a history that leaves exactly that room (`evidence/node-bound/summary.md` §8):

| load of a full history | plain text | escape-heavy text |
|---|---:|---:|
| many keys at depth 12 | 177 | **206 / 212** |
| the same with long non-ASCII keys | 189 | **203** |
| the same with control-character keys | 189 | **204** |
| chains of nested objects to depth 12 | 171 | **203** |
| empty objects / 64-bit integers / short refs | 147 / 91 / 88 | — |

| one commit | estimate |
|---|---:|
| 8,192 values: many keys at depth 12 / chains / 629 small events / empty objects / 64-bit integers | 142 / 140 / 131 / 118 / 100 |
| 2 MiB: one non-ASCII string / one escape-heavy string | 141 / 137 |
| **both limits**: keys at depth 12 plus an escape-heavy string | **203** |
| **both limits**: long non-ASCII keys / control-character keys | **234〜246** / 168 |
| conflict recording on the full histories above (it writes one small event) | 56〜116 |

- **so the limits remove the two known shapes but do not bring every shape below 200 ms**. The re-review found heavier ones inside the limits (R-203): keys packed with `İ"` at depth 12, load 293〜302 and with a dense tail 301〜318; one commit with long `İ` keys at both limits, on a history of deep keys, escape-heavy text and a dense tail, 300〜305. With smaller limits that commit is still at 242〜252 (8,192 values, 1 MiB) and 216 (4,096 values, 1 MiB), so the smaller limits considered before do not solve it
- the Human therefore limited the verdict (R-202), as follows

**Which shapes are judged** (Human decision 2026-12-24, R-202). The question put to the Human was whether the 200 ms verdict may be limited to histories of the kind actually used; the answer was "限定してよい". The groups are defined by **content, never by a measured time**:

| group | content | effect |
|---|---|---|
| **judged** | full histories and commits made of values that an event of the contract normally carries: ref lists, sha256, `changed_paths`, small objects, Decisions with 256 `inputs`, long strings, mixtures of these, histories that also fill the bytes, a dense tail; commits: the largest terminal Decision, one commit that reaches 8,192 values with ordinary refs, one that reaches 2 MiB with one long string, and one that reaches both limits with sha256 refs and a long string (R-220) | p95 ≤ 200 ms per path; a miss is the Replan trigger |
| **recorded** | forms that do not occur in normal events: lists of empty objects, deep nesting or chains, long non-ASCII keys, keys or strings packed with escapes; and commits built from these forms | measured on CI in the same run, always reported, no verdict |

- the further measurements that the ST-32b row names (advancing commit and advancing conflict recording, the largest tail per axis, load after a large `plan_contract_bound`, a multi-draft commit on a reference-heavy history, a tail concentrated in multi-event envelopes) use ordinary values and are **all judged** (R-223; list and times in test-cases "Further judged measurements")
- a judged shape that turns out slow stays judged. Moving a shape between the groups, or dropping one, is a Human decision
- **this is narrower than the original request**, which was to fix the worst case and measure it. The worst case is still measured, but no longer has to meet 200 ms. Unchanged: 200 ms itself, 8 MiB, the integrity checks, and the input limits (nesting 12, 8,192 values and 2 MiB per commit, 64-bit integers, 65,536 values per Run)
- **residual risk**: for unusual shapes, run 2 on CI measured up to 0.377 s for a load with two readers and 0.273 s for a commit (p95, event bound 2,048; the local estimates had been about 320 and 305 ms). These are the largest values found, not an upper bound: heavier shapes may exist. Such a call is slower and holds the run lock longer; what is accepted, stored and returned does not change. Stated in the handoff

Judged shapes with the limits of 2026-12-24 (R-218; option B, 20 samples each, one at a time, load average 5.4〜7.5, same conversion, in ms; `evidence/node-bound/summary.md` §11):

| history | load, two readers | small commit | conflict recording |
|---|---:|---:|---:|
| long string | 103 | 67 | 66 |
| sha256 refs / short refs / small objects / changed paths / mixed | 63 / 41 / 77 / 63 / 62 | 23〜42 | 23〜41 |
| Decisions with 256 `inputs` / the same with text to the byte bound | 87 / 113 | 52 / 71 | 51 / 69 |
| nodes and bytes | 88 | 56 | 56 |
| dense tail / mixed, bytes and dense tail | 94 / 100 | 54 / 62 | 54 / 61 |
| events, nodes and bytes / the same with a dense tail | **147** / 143 | 87 / 87 | 87 / 87 |

| one commit | estimate |
|---|---:|
| largest terminal Decision (5,300 values, 27,069 bytes) on "events, nodes and bytes" with a dense tail | 101 |
| 8,192 values as sha256 refs / as short refs | 102 / 91 |
| 2 MiB: one long string (measured on a "deep keys" history, `summary.md` §8) | 141 |
| both limits: sha256 refs and a long string | 128 |

- every judged shape is below 200 ms in this estimate, the highest at 147. **The estimate converts the minimum of 20 samples, while the verdict uses the p95** (R-221). The machine was not idle, and the p95 was up to 2.4 times the minimum. With the same conversion, the load p95 of the three shapes that fill events, nodes and bytes (83.2 / 78.6 / 88.8 ms) is about 283 / 267 / 302 ms, and the commit p95 at both limits (144.9 ms) is about 246 ms. A judged shape may therefore miss on CI; this is not a pass, and ST-32b on CI decides (it did miss in run 2: R-238)

### Verified-prefix checkpoint (Replan B, Human decision 2026-12-09)

Every event is validated by #1391 at commit time, under the lock, before it is stored. The checkpoint records how much of the stored transactions have already passed that validation, so `load_run` does not re-run the per-event validation on them every time.

- `checkpoint = {tx_count, prefix_len, prefix_sha256, validator_ref}`: the first `tx_count` envelopes are the verified prefix; `prefix_len` is the byte length of their canonical encoding inside the `transactions` array (between `[` and the separator after the `tx_count`-th envelope); `prefix_sha256` is the SHA-256 of those bytes; `validator_ref` is the #1391 validator identity (the constant `VALIDATOR_REF` declared by #1391; R-144) under which the prefix was validated. `tx_count = 0` means no verified prefix (`prefix_len = 0`)
- **load** (strict, still all-or-nothing): parse the whole file (UTF-8, duplicate keys, NaN as before); the header (`checkpoint`, `run_id`, `schema_version`, `snapshot_ref`) must be canonical; `snapshot_ref` must equal the hash of the file bytes without it; `0 <= tx_count <= len(transactions)` and integer types; the byte at `prefix_len` must be the separator that ends envelope `tx_count`; `prefix_sha256` must match; the tail (envelopes `tx_count..`) must be canonically encoded (re-encoded and compared, only the tail); if `validator_ref` differs from the current #1391 validator, the checkpoint is ignored (`tx_count` treated as 0, full validation). Any failure → `SnapshotInvalid`
- **what still runs over the whole stream on every load**: #1391 stream rules (contiguous `event_seq`, binding / segment drift, duplicate refs, event after terminal, failure / decision input references, `input_last_event_seq`, `contract_bound_seq`, input freshness, MERGE_READY conditions) through the #1391 incremental API, and the whole #1392 fold (envelope structure, allowlist, Decision-bound checks B-3 / B-4 / B-5, conflict consistency). So ST-33〜38 / 44a / 45 / 51 keep rejecting on load wherever the violating event sits
- **tail only when the ref matches**: full validate_event and canonical re-encode. The #1735 prefix path still runs _checked_shape and _validate_payload; with prefix adoption (below) it no longer copies the event
- **prefix adoption** (option B, R-176 / R-177; #1391-owned change in `run_event.py`): `resume_stream(events, *, verified_prefix, adopt_prefix=False)`
  - **opt-in**: the default keeps today's behaviour (every returned event is a copy), so other callers are unaffected. #1392 is the only caller that passes `True`
  - with `True`, an event below `verified_prefix` is not copied anywhere: `resume_stream` returns the caller's object, and the cursor keeps that same object. **Both** places must skip the copy: `_prepare`, and `StreamState._accept`, which copies `plan_contract_bound`, `verification_recorded`, `pr_convergence_recorded`, `policy_verdict_recorded` and `blockers_observed` a second time for its segment. Skipping only the first gives about half of the saving on histories made of verifications (table in "Node bound")
  - the **tail** and every `append_event` candidate are copied as today, in both places
  - **precondition, stated in the #1391 docstring** (R-196): from the call until the cursor is discarded, nobody changes the events. Other references may exist and may read them; what matters is that no one writes. #1392 meets it: the events come from the parse of this call, under the lock, the fold and the Snapshot under construction only read them, and the caller gets the Snapshot after the cursor's last use. When `verified_prefix` is 0 (ref mismatch) nothing is adopted
  - every check still runs: accepted inputs, results, stages, `canonical_bytes` and digests are the same with and without adoption, and the function does not change its input. It is therefore not a `VALIDATOR_REF` change by itself. **Limit of this statement** (R-198): it holds for events that `copy.deepcopy` can copy. An event nested near the interpreter's recursion limit fails in the copy without adoption and can pass with it. #1392 never gets there, because the loader refuses more than 12 levels before `resume_stream`
  - **if a caller of #1392 changes a returned Snapshot**: nothing else sees it. The cursor and the parsed document end with the call, there is no cache, the file bytes were written before the return, and the next call parses the file again (Returned objects). The public Snapshot never shares an object with a later call, with another caller's Snapshot or with the caller's drafts (a commit returns the events parsed by the round-trip check). A conflict returns no Snapshot at all: `StateConflict` carries only `conflict_evidence` (R-195)
- **commit**: after the strict load, each new event gets #1391 per-event validation plus one incremental stream step (no full re-validation); the fold runs over all envelopes; if the tail after this commit has `>= CHECKPOINT_TAIL_MAX` envelopes (provisional 64, fixed by the performance fixture like the other `MAX_*`), the checkpoint advances to the whole new `transactions` (tail 0). The checkpoint is written in the same atomic snapshot replace, so crash semantics, the pending marker and the fault matrix are unchanged (old-or-new snapshot, each with its own consistent checkpoint)
- capacity (R-109): the checkpoint has a **fixed width** — `tx_count` and `prefix_len` are integers in `0..MAX_SNAPSHOT_BYTES` and are budgeted at their maximum digit count; `prefix_sha256` is 64 lowercase hex; `validator_ref` follows the grammar #1391 declares for `VALIDATOR_REF`, `run-event-validator/(0|[1-9][0-9]{0,5})` matched with `re.fullmatch` (no `\d`, no `$`, no leading zeros; at most 26 bytes; `/0` is reserved for synthetic test data and never declared by #1391 — R-155 / R-156), and is budgeted at that maximum; the load checks this exact grammar, so the value the current writer stores always passes it (R-144 / R-145, replacing the `sha256:` + 64 hex form of the derived identity). The capacity check adds `CHECKPOINT_MAX_BYTES − current checkpoint bytes` to the file length, so advancing the checkpoint can never push a terminal Decision out of the reserve (ST-30e is re-run on schema "4" with an advancing terminal commit)
- **every writer** (R-110, R-139): `create_run` applies the advance rule after its event (normally `tx_count = 0`; `tx_count = 1` with an empty tail when the first event alone reaches a tail bound); commit and conflict recording both validate their new event(s) with the #1391 incremental API (`append_event`, never a full re-validation; commit step 7) and apply the same advance rule; the conflict path is timed by ST-32b and covered by ST-52e
- **framing** (R-116): `tx_count = 0` ⇔ `prefix_len = 0` and `prefix_sha256` = SHA-256 of the empty string; for `0 < tx_count < len`, the byte after the prefix is `,`; for `tx_count = len`, it is `]`; offsets count from the byte after `[`. `checkpoint` must be an object with exactly the four keys and the types above. The prefix's canonical form is established once, at write time: the round-trip check (Write-then-read check) proves for every event that its stored bytes parse under the load parser and re-encode to themselves, and the envelope around it is built by #1392 from fixed keys. It is a checked fact, not an assumption about the writer (R-166); `snapshot_ref` is computed by the writer over the canonical file bytes it writes and checked by the reader over the stored bytes, which are equal for every snapshot #1392 wrote
- **validator identity** (R-111): `VALIDATOR_REF` identifies the #1391 validation behaviour (how: "validator identity, declared" below). On a mismatch the load validates everything; the next successful write (commit or conflict) re-issues the checkpoint under the current validator with `tx_count` = all envelopes. Residual cost (accepted): a terminal Run cannot be written again, so after a #1391 change its loads stay at full-validation cost; this is outside ST-32 (fresh Runs) and stated in the handoff
- **closed outcomes on load** (R-113): any `Exception` raised while decoding, checking the checkpoint, running stream rules or folding is mapped to `SnapshotInvalid` (never `BaseException`), because prefix events reach the fold without a per-event check in this load (e.g. lone surrogate, list instead of object, int instead of list)
- **returned objects** (R-118, revised by R-123): every call parses the file afresh and #1392 keeps no cache, so returned objects are never shared between calls; the store adds no copy. Include the #1391 payload checks and the remaining copies (tail, appended events) in every timing sample
- **tail bound** (R-120): the checkpoint advances when the tail after a write has `>= CHECKPOINT_TAIL_MAX` envelopes **or** `>= CHECKPOINT_TAIL_MAX_EVENTS` events (provisional 64) **or** `>= CHECKPOINT_TAIL_MAX_BYTES` bytes (provisional 256 KiB) **or** `>= CHECKPOINT_TAIL_MAX_NODES` nodes (provisional 4,096; R-180), so multi-event envelopes cannot concentrate unbounded per-event work in the tail. The node axis is needed because 256 KiB hold about 57,000 empty objects, and the tail is the part that is still copied. It uses the node count the call already has and changes neither what is accepted nor what is returned
- **no copy of the incremental state** (R-121, revised by R-137): the state built by this call's load is used only by this call, so the write appends to it directly; a rejection aborts the call and the state is discarded with it. No per-event or per-transaction copy of the history
- **stored representation is a #1391 compatibility contract** (R-128): a #1391 change that alters `canonical_bytes`, `digest` or the accepted form of already stored events is not a `VALIDATOR_REF` change but a snapshot schema change (new schema with a migration in a separate PBI); `VALIDATOR_REF` changes are for validation code whose old-accepted events remain valid. If full validation after a ref change rejects an old snapshot, the result is `SnapshotInvalid` (stop), and this is stated as the consequence of breaking that contract
- **rollback** (R-129, R-142): reverting B is possible only while no `runtime_root` outside tests holds a schema "4" snapshot; #1392 cannot observe that (there is no inventory of roots, and development callers may create non-test roots before any production adapter), so once B is merged every rollback is a **Human decision** that names the roots in use; otherwise a v4→v3 migration is required. **What it goes back to** (R-197): main has no `run_store.py` (checked at `36889bbf`), so there is no older store on main to return to. Before the merge, rollback means the branch state at `4350e420` (schema "3"). After the merge, it means removing the store from main, or a forward fix. **What is reverted after merge** (R-170): only the store (`run_store.py`, its tests and fixtures). `VALIDATOR_REF` and `validator_vectors.json` stay at /2. Reverting the whole PR fails the #1391 history check in CI, because it returns to /1 and drops the vectors added at /2 (`check_version`: `missing golden vector`, and `validator version rollback` even if the vectors are kept). If the #1391 acceptance behaviour must also go back, that is a forward change to `run-event-validator/3` which keeps every existing vector id and updates the expectations (keeping /2 with changed expectations, or deleting a vector, fails the same check) (ST-53f)
- **reason on `SnapshotInvalid`** (R-124): `SnapshotInvalid` carries a reason code (`encoding`, `capacity`, `checkpoint`, `stream_rule`, `per_event`, `fold`, `internal_exception`; `capacity` is the node bound on load, R-162). Only `Exception` subclasses raised inside decode / checkpoint check / per-event validation (tail, or everything on a ref mismatch) / stream rules / fold are mapped (R-131); the stage comes from the #1391 error (request §8), not from guessing, and an exception not raised by a check is `internal_exception`; `MemoryError` is not mapped (it propagates and #1395 treats it as the default stop row, ST-49), read errors keep their existing outcomes. Negative tests assert the reason. Known malformed shapes are rejected by **explicit shape checks**, never by a broad `except TypeError` (R-141): #1391 checks the shapes its validation reads (request §8), and the #1392 fold checks the shapes it reads and raises `_FoldError` (`fold`). The claim is bounded by an inventory (R-148): every key / index the fold reads has a shape check that also states the type / value precondition of each operation on the value (hashing, set membership, comparison; e.g. `to_state = []`), and a test records the fold's actual accesses through instrumented mapping / sequence proxies over a representative stream, asserts they are a subset of the inventory, and has a mutation control (an added read must FAIL). Fold-level negatives assert `_FoldError` (R-157). Within that inventory, malformed input yields an input reason (`per_event` / `stream_rule` / `fold`), and `internal_exception` appears only for an injected defect; a read outside the inventory would surface as `internal_exception` (still closed). The shape checks run on the prefix on every load, so their cost is in ST-32b on the final implementation, not in the prototype evidence (R-149) (ST-52i, injected both in a #1391 check and in the fold)
- **validator identity, declared** (R-140, replaces the derived identity of R-125 / R-134): three rounds produced a new class each from deriving the identity automatically (source bytes: stale under `.pyc`; code objects: depend on install path and refcounts, and can fail at import). The model is changed instead of patched again: `VALIDATOR_REF` is a **constant declared in #1391** (e.g. `"run-event-validator/<n>"`), bumped by #1391 whenever validation behaviour changes. It is enforced by a **golden vector test in #1391**: a fixed set of accepted and rejected events (incl. non-ASCII and boundary payloads) with their expected outcome, `canonical_bytes` and `digest`; a change in a covered result fails that test until the vectors and `VALIDATOR_REF` are updated together. The value is a plain constant, so it is identical across processes, install paths and interpreters and needs no I/O. The golden vector file records the `VALIDATOR_REF` it was produced under; the #1391 test asserts constant == recorded ref unconditionally, and a **CI check against both the merge-base and base tip** fails when the expected outcome / `canonical_bytes` / `digest` of an existing vector changed while the recorded ref did not (adding vectors needs no bump). The guarantor of the bump is that CI diff check, not the in-tree test, which cannot see an expectation regenerated in the same change (R-146, R-154). Residual (stated): a behaviour change that no golden vector exercises and that #1391 ships without a bump, and two #1391 branches that each bump to the same number with different behaviour, keep old checkpoints trusted; guarantor = #1391 review + golden vectors. The writer reuses stored prefix bytes only when `validator_ref` matches; otherwise it re-encodes the whole file
- **compatibility contract, detected** (R-143): #1392 keeps a committed golden schema "4" snapshot (non-ASCII `evidence_ref`), **frozen: never regenerated** (it carries the ref current at freeze time), plus a derived variant with the reserved synthetic ref `run-event-validator/0` (never equal to a declared constant; the test asserts the inequality and, through a spy, that the full-validation path ran with verified prefix 0 — R-155) and `snapshot_ref` recomputed, so the full-validation path runs on every #1391 upgrade whatever the current constant is (R-147); every #1391 upgrade must load both; the #1391 golden `canonical_bytes` / `digest` vectors detect representation changes before release (R-128)
- **mixed versions** (R-126, residual): writers with different `VALIDATOR_REF` on one `runtime_root` (rolling upgrade of #1391) re-issue each other's checkpoints, and the first load / commit of every active Run after an upgrade pays full validation (about v3 cost). Writing one `runtime_root` with mixed versions is outside the guarantee; stated in the handoff
- the tail is compared starting exactly at the byte after `prefix_len`, so a `tx_count` / `prefix_len` pair pointing at a different envelope boundary fails (R-127)
- no in-place migration: schema "3" is `SnapshotInvalid`. Apply the inventory and separate migration gate above before rollout.
- **strict load guarantee, narrowed (Human decision 2026-12-09)**: a prefix event is checked by #1391 per-event validation once, at its commit, under the validator recorded in `validator_ref`, and afterwards by stream rules, the fold and retained shape/payload checks. A digest-only prefix change that passes those checks is detected through `prefix_sha256` and `snapshot_ref`, i.e. accidental corruption is detected, deliberate tampering with recomputed hashes is not (already outside the guarantee by the Trust limit, R-031). If the fold or a stream rule meets a malformed prefix event, the result is `SnapshotInvalid` (stop class), never another exception
- checks omitted for a verified prefix (notably event_ref digest recomputation) are detected only in the tail or on a validator mismatch; rules of the stream and the fold (ST-28 series, ST-33〜38, 43a, 44a, 45, 51) are detected wherever the event sits (R-112)
- [Dependency, Preflight] #1735 delivers the #1391 API. Create via `validate_append([], first_event)`. Only after byte framing, hashes and validator checks may #1392 convert whole prefix envelopes to an event count for `resume_stream`: `verified_prefix` = the sum of `len(events)` over the first `tx_count` envelopes, never `tx_count` itself. Passing `tx_count` returns the same Snapshot on a valid history and only validates more events than needed, so no result-based test can see it (R-171, ST-58). Use zero on a valid version mismatch. Append via `append_event` and discard the cursor on rejection. Do not reuse it across calls.

## Strict loading

- UTF-8
- duplicate JSON keys reject
- NaN / Infinity reject
- an event nested deeper than `MAX_EVENT_DEPTH` or more than `MAX_SNAPSHOT_NODES` nodes reject (Write-then-read check; Node bound)
- unknown keys reject
- symlink target/lock reject where platform supports no-follow checks
- snapshot_ref mismatch reject
- file `run_id` / event run binding mismatch reject
- event stream (concatenation of envelopes' `events`) invalid by #1391 => snapshot invalid: stream rules over the whole stream, per-event validation over the tail after the verified-prefix checkpoint (Replan B, see "Verified-prefix checkpoint")
- checkpoint inconsistent (types, range, separator, `prefix_sha256`, tail not canonical) => snapshot invalid
- **envelope structure**: at least one envelope; the first is `kind=create` holding exactly the `plan_contract_bound` event; every envelope holds at least one event; a `conflict` envelope holds exactly one `state_conflict` event and nothing else, and a `state_conflict` appears only in a `conflict` envelope; a `state_transitioned` appears **only** as the last event of a `commit` envelope and at most once per envelope (R-039)
- **conflict consistency** (R-030 / R-049): `actual_revision == folded revision`, `actual_position == folded position`, the recorded token is stale (`expected_revision <= actual_revision` and `expected_position <= actual_position`, at least one strictly lower)
- **fold** (the only source of RunState): start from the create rule (`PLAN_VERIFYING`, revision 0, bindings from the first `plan_contract_bound`); every non-transition event and `state_conflict` must carry `revision == running`; `state_transitioned` must carry `running+1`, have `from_state == running state`, and be an edge of the First-slice transition allowlist (re-checked on every load, not only at commit time); bound context changes only as allowed by Replan re-binding (below), otherwise it must not change
- **Decision-bound re-check**: every `decision_made` in the stored stream passes the Decision-bound checks against the folded state at its position, so a stream that was valid only because a check was skipped at commit time is rejected on load
- **`SnapshotInvalid` is stricter than INCONCLUSIVE** (R-100): #1422 (Human ruling 2026-10-21) lets an audit whose history cannot be reconstructed report INCONCLUSIVE, never PASS. A #1392 strict-load failure (including a failed B-3 / B-4 / B-5 re-check) is not an INCONCLUSIVE: `load_run` returns `SnapshotInvalid`, no Snapshot or RunState is returned, #1395 stops (stop class), and nothing derived from that snapshot may be reported as PASS

Payload ownership: #1392 owns `state_transitioned` (from_state, to_state) and `state_conflict` (expected_revision, actual_revision, expected_position, actual_position). Revision is not a transition payload key. #1391 owns type registration and stream rules. #1392 owns the state fold and retains ST-25.

Trust limit (R-031): `snapshot_ref` is an unkeyed hash. It detects accidental corruption, not tampering by an actor who can write `runtime_root` and recompute it. This is the same limit as pbi-input "Trust limit".

## Locking

POSIX first slice:
- per-run lock file, opened no-follow from a `runtime_root` dirfd
- `fcntl.flock(LOCK_EX)`
- after acquiring the lock, re-open the lock path from the same dirfd and compare `(st_dev, st_ino)` with the locked fd; on mismatch release and fail closed (`runtime_path_changed`), as TASK-1025 plan did. Without this, a lock file replaced between open and flock lets two writers hold locks on different inodes and both pass CAS (ST-39)
- lock held across load -> validate -> build -> replace -> dir fsync
- `load_run` also takes the lock (it may resolve a pending marker; Durable read)
- every lock acquisition (`create_run`, `commit`, `load_run`, `halt_run`) re-checks the lock inode as above and waits at most `LOCK_WAIT_TIMEOUT` and otherwise returns `RuntimeBusy` with zero mutation (R-068)
- lock file is not Run truth
- **lock file creation race** (R-168): when the lock file does not exist yet and two callers open it with `O_CREAT` at the same time, the loser's open can fail with `ENOENT` although the root is intact (macOS, two processes: 180 and 81 of 200 trials in two runs; 0 of 200 when the lock file already exists; Linux not measured). Without handling, the loser of two concurrent `create_run` calls gets `RuntimeUnwritable` (stop class) instead of `RunAlreadyExists` (re-derive). On `ENOENT` from the lock open:
  1. compare `lstat(runtime_root)` with `fstat(dirfd)` as in Root identity. The root path is gone: `RuntimeUnwritable`, as today. It is a different directory: `RuntimePathChanged`
  2. the same directory: wait as in the lock wait loop and open again. One deadline of `LOCK_WAIT_TIMEOUT`, taken before the first open, covers both the open retries and the `flock` wait, so the total stays within the existing bound (over by at most one poll interval: 1 ms, 10 ms before the revision of 2026-12-28). If the open succeeds only at the deadline, `flock` is tried once without waiting
  3. still `ENOENT` at the deadline: `RuntimeUnwritable`

  Other errors of the lock open keep their results (`ELOOP` → `RuntimePathChanged`, everything else → `RuntimeUnwritable`) and are not retried. The inode check after `flock` is unchanged

If runtime platform lacks required locking/fsync semantics (`flock`, the flush primitives of Durability definition, `*at` calls with `dir_fd`), fail closed rather than silently weakening. Per-descriptor error reporting is not in this list (Platform scope, R-096).

## Integration API

Proposed:

```python
create_run(runtime_root, run_id, binding, plan_event_draft) -> CommitResult
load_run(runtime_root, run_id) -> Snapshot
halt_run(runtime_root, run_id, reason, evidence) -> None
commit(
    runtime_root,
    run_id,
    expected_revision,
    expected_position,
    event_drafts,
    transition=None,
    rebinding=None,
) -> CommitResult
```

`Snapshot` is the loaded view: the derived RunState, the event stream and the derived per-transaction results. `Snapshot` exposes the derived `revision` and `position` that the caller passes back as its CAS token. `CommitResult = {snapshot, transaction}` where `transaction` is the derived result of the envelope this call wrote (`generation`, `first_event_seq`, `last_event_seq`, `result_revision`).

Outcomes (closed set, R-072; the snake_case codes used elsewhere in this plan are the same outcomes): success, `RunNotFound`, `RunAlreadyExists`, `RunHalted`, `RunTerminal`, `StateConflict` (`STATE_CONFLICT`, with `conflict_evidence` recorded or `suppressed`; no Snapshot, so the caller calls `load_run`), `InvalidExpectedRevision`, `SnapshotCapacityExceeded`, `ValidationRejected`, `SnapshotInvalid`, `RuntimeBusy`, `RuntimeUnwritable` (`runtime_unwritable`, incl. ENOSPC), `RuntimePathChanged` (`runtime_path_changed`), `DurabilityUnknown`. Every outcome is mapped in the #1395 table above; an unexpected exception is treated as the stop class. `halt_run`'s own outcomes are listed in Halt marker and handled by the stop-completion rule (R-080).

`runtime_root` is an argument of the trusted caller, not data from a request, so its type and characters are **not** checked: `None`, a list, a NUL character or a lone surrogate leave every operation as a raw `TypeError` / `ValueError` / `UnicodeEncodeError`, before anything is opened or written. This is outside the closed outcome set. #1395 passes one fixed, valid root (R-215, handoff).

No CLI in this slice.

## Implementation placement and static coverage

- TA-122 is allocated on #1672. Recheck collisions against the integration base.
- R-023 remains the target ownership. Q-2(b) defers the #1402 adapter switch and any legacy removal to a separate #1395 PR.
- Q-1(a): keep the dedicated TA-93 ST-25 / ST-26 scan of the owner files including run_store.py. Check its actual coverage after integration. No HO path changes.
- a positive control is required for ST-25 / ST-26: inject a forbidden symbol and confirm the check fails

## Tests

- CAS concurrent two writers
- stale token; resent request after a lost response (events-only and with transition) gets STATE_CONFLICT and appends no drafts
- conflict event recorded without state revision change; conflict evidence bound (per position / terminal reserve)
- binding supplied only by arguments; drafts with binding or envelope keys rejected (create and commit)
- no stored RunState / generation / aggregates (a stored `state` key is an unknown key)
- Replan re-binding
- envelope structure / tamper
- envelope keys never appear at RunEvent top level and vice versa
- harness/plan/source drift forbidden outside re-binding
- state enum forbidden values
- crash matrix old-or-new
- temp residue recovery
- snapshot tamper
- duplicate JSON
- symlink/path traversal
- no merge/promotion symbols
- #1391 contract reuse; no event logic copy
- verified-prefix checkpoint: equivalence with full validation, checkpoint tamper, validator change, advance under crash (ST-52 series)
- everything written can be read back (ST-54); lock file creation race (ST-55); node bound (ST-56); nesting limit (ST-57); prefix passed as an event count (ST-58)
- prefix adoption changes no result (ST-59 series); at every bound a Run in a Decision state can end and any other can be stopped (ST-60 series); no raw exception for unhashable enum values (ST-61); early stop of the value walk and huge tokens (ST-62 series); tail node axis (ST-63)
- per-commit limits and integer range (ST-64 series); closed outcomes for `transition`, `binding`, `rebinding` (ST-65) and for `halt_run` reason and evidence (ST-66 series)
- `halt_run` flushes the directory when a marker already exists (ST-48m, RED first: cases (a) and (b) fail on the present code), and a failed `halt_run` keeps a stop that rests on `.halt.tmp` alone (ST-48n, RED first); the iterative key walk gives the same results as the recursive one within the scope stated in ST-67; a stored Run above the event bound loads and can be stopped, not ended (ST-30g)


## Terminal transaction rule

Terminal Outcome belongs to the event/evidence axis, not RunState.

A transaction that commits terminal `decision_made`:
- does not increment RunState revision solely to represent terminality
- does not append a `state_transitioned` event after it
- leaves the last non-terminal Lifecycle State as historical state, while terminal Outcome is derived from event stream/RunEvidence
- is final for the Run; later `commit` calls are rejected by #1391 terminality validation


## First-slice transition allowlist

Do not infer an unrestricted transition graph from the Lifecycle State enum.

For this slice:

```text
PLAN_VERIFYING -> EXECUTING | REPLANNING
EXECUTING      -> VERIFYING
VERIFYING      -> DIAGNOSING | PR_CONVERGING
DIAGNOSING     -> REPAIRING | REPLANNING
REPAIRING      -> VERIFYING
REPLANNING     -> PLAN_VERIFYING
PR_CONVERGING  -> REPAIRING
```

A terminal Decision does not transition to a terminal state.

WAITING_HUMAN / WAITING_EXTERNAL remain canonical Lifecycle State values, but this first slice does not create or resume them because the pending-action contract is not implemented. Transition requests to/from WAITING_* are rejected rather than guessed.

### Decision-bound transitions

Requested by #1393 (PR #1407 comments, 2026-09-25; adversarial reviews R3 / Rev2-R1〜R3). Owner frozen by the Human ruling on #1422 (2026-10-21, issuecomment-6308427967; R-099/R-102): B-3 seq adjacency = #1392 commit/load check (#1391 semantic audit), B-4 decided state and B-5 transition = #1392 commit + historical replay; unreconstructable history is INCONCLUSIVE, never PASS (for #1392's own load see R-100 in Strict loading). Checks 1 / 2 / 3 below are #1392's implementation of B-4 / B-3 / B-5. The allowlist alone accepts any listed edge, so a Decision of `DIAGNOSING` could be followed by a commit of `VERIFYING -> PR_CONVERGING`. By Human decision #1393 does not carry `next_state`; **#1392 derives the transition from `(lifecycle_state, action)` and checks it.** #1392 reads four `decision_made` payload keys — `decided_in_state`, `action`, `outcome`, `input_last_event_seq` — and contains no Decision logic.

Decision-bound edges (action values per `artifact-responsibilities.md`: continue / repair / replan / stop; `stop` is terminal and follows the Terminal transaction rule):

| from_state | continue | repair | replan |
|---|---|---|---|
| VERIFYING | PR_CONVERGING | DIAGNOSING | — (reject) |
| DIAGNOSING | — (reject) | REPAIRING | REPLANNING |
| PR_CONVERGING | no transition | REPAIRING | — (reject) |

Mechanical edges (no `decision_made`, unchanged): `PLAN_VERIFYING -> EXECUTING | REPLANNING`, `EXECUTING -> VERIFYING`, `REPAIRING -> VERIFYING`, `REPLANNING -> PLAN_VERIFYING`. First-slice Decisions are not accepted in `PLAN_VERIFYING` (#1393 I-1).

`commit()` rejects with zero mutation when:

1. **state binding**: any `decision_made` (terminal or not) has `decided_in_state` different from the folded `lifecycle_state` at its position. `decide()` is pure and cannot read RunState, so `decided_in_state` is the caller's claim; without this check a Run in `DIAGNOSING` could be decided as `VERIFYING` and skip DIAGNOSING's FailureRecord / replan / NO_PROGRESS rules
2. **input freshness**: a `decision_made` is assigned `event_seq != payload.input_last_event_seq + 1`. No event of any kind — from another writer or earlier in the same transaction — may sit between the input and the Decision. `verification_recorded` does not change the revision, so the revision CAS alone cannot catch a FAIL recorded after the input was built. Consequence: a `decision_made` is the first event of its transaction, followed only by its `state_transitioned` if any
3. **derived transition**: a transaction with a non-terminal `decision_made` requests a `transition` other than the table's result for `(decided_in_state, action)`, including a transition where the table says "no transition", or the table says "reject"
4. **bare decision-bound edge**: a `transition` on a Decision-bound edge without a `decision_made` in the same transaction
5. **one Decision per transaction**: more than one `decision_made` in a transaction
6. **Decision states** (R-041): any `decision_made` (terminal or not) whose `decided_in_state` is not `VERIFYING` / `DIAGNOSING` / `PR_CONVERGING` (#1393 I-1). With check 1 this also rejects a Decision while the Run is in `EXECUTING`, `REPAIRING`, `REPLANNING` or `PLAN_VERIFYING`

All six are re-checked on load (Strict loading).

Residual (R-042): a stale writer's `state_conflict` recorded between building a Decision input and committing the Decision breaks check 2, so the legitimate Decision is `ValidationRejected` and #1395 must load again and rebuild the input; this is the one `ValidationRejected` that is not a stop ("One exception for `ValidationRejected`", R-222). This is the intended strictness of input freshness (no event of any kind in between); it is bounded by `MAX_CONFLICTS_PER_POSITION` and stated in the handoff.

[Dependency, available] The `decision_made` payload keys are owned by #1391. `run_event.py` on main requires all four keys #1392 reads (`DECISION_REQUIRED_KEYS`), checks `input_last_event_seq == event_seq − 1` as a stream rule, and applies `MAX_INPUT_REFS` / `MAX_DECISION_EVENT_BYTES` on append (re-checked 2026-12-23, R-172; replaces the 2026-10-22 status of R-104). Issue #1391 as a whole is not declared complete here.

### Replan re-binding

Human decision R-034 (2026-09-25). The first slice allows `REPLANNING -> PLAN_VERIFYING`, and a Replan produces a new Plan (canon: LoopContract gets a new revision on Replan), so the binding must be able to change there — otherwise the new Plan is rejected by the bound-context check.

- `commit(..., rebinding=B)` is accepted only while the folded state is `REPLANNING`, only once per `REPLANNING` visit, and only when `event_drafts[0]` is a `plan_contract_bound` draft; `rebinding` is non-null **if and only if** such a draft is present
- `B` sets new `plan_hash` / `source_sha` (omitted fields retain their values); `harness_manifest_ref` cannot change (a different Harness is a new Run)
- the re-binding event carries the current revision like any non-transition event and the new binding; every later event carries the new binding (commit step 5); the transaction may end with `REPLANNING -> PLAN_VERIFYING`
- outside `REPLANNING`, a `plan_contract_bound` event after the first is rejected; a second re-binding in the same `REPLANNING` visit is rejected
- the fold switches the bindings at that event, and strict load re-checks all of the above. Preserve the 4350e420 mechanical edge for unchanged-contract re-verification without a bound event. An empty rebinding object requires a leading bound event and consumes the one permitted rebind. A changed plan must never use the unchanged-contract path. This records existing storage behaviour for Human review and grants no approval
- [Dependency, Human decision R-043, available] #1391 on main treats a re-binding `plan_contract_bound` as a binding segment boundary: `StreamState` switches `plan_hash` / `source_sha` at that event, keeps `harness_manifest_ref` fixed, and `project_run_evidence` uses the same stream validation, so a Replanned Run's RunEvidence is not invalid for that reason (re-checked 2026-12-23, R-172; ST-43b confirms it on the integrated revision). #1391 has no Lifecycle State, so the state condition ("only while `REPLANNING`", once per visit) is checked by #1392 alone

### Initial state and PLANNING

`create_run` takes no initial-state input and always starts at `PLAN_VERIFYING` (a fold constant): its first event is `plan_contract_bound`, so a Plan already exists (taxonomy: PLANNING = Plan being written, PLAN_VERIFYING = initial Plan under verification). `PLANNING` stays a canonical Lifecycle State value and is **not** removed from canon. A later slice that owns durable planning (planning-time events, incomplete Plan, binding updates) adds `PLANNING -> PLAN_VERIFYING` and a create path starting at `PLANNING`; until then there is no way to request it (the API has no initial-state input). Residual limit: a Run cannot be resumed from the middle of Plan writing.


## pending_action scope

The RunState field exists in canon, but the first owner-backed Delivery paths do not need Human/External waiting.

For this slice:
- persisted `pending_action` must be null
- non-null pending_action is rejected as unsupported
- WAITING_* transitions are unsupported

A later dedicated waiting/resume slice must define pending_action shape and transition evidence before enabling these states.
