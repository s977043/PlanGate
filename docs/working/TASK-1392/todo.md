# TODO — TASK-1392 / #1392

## Plan
- [x] choose single atomic snapshot first slice
- [x] remove multi-file half-commit by design
- [x] separate event semantics from persistence
- [x] define revision vs generation vs event_seq
- [x] define conflict evidence behavior
- [x] define crash matrix
- [x] reflect PR independent review R-001〜R-004 (idempotency ledger / state fold on load / conflict bound / L0 files)
- [ ] I0 plan review
- [x] fallback/external review record (C-2 round 1: R-017〜R-028)
- [x] C-2 round 2 (R-029〜R-036; not converged)
- [x] C-2 round 3 (R-037〜R-045; not converged; Human: keep idempotency and close by spec / ask #1391 for re-binding)
- [x] C-2 round 4 (R-046〜R-053; not converged; Human: remove idempotency from the first slice, CAS on revision + position, binding via API arguments)
- [x] C-2 round 5 (R-054〜R-059; not converged, all closed by specification; Human: single-writer premise for lost-response recovery)
- [x] C-2 round 6 (R-060〜R-064; not converged; Human: drop the landed-check rule, recovery moves to #1395 re-derivation)
- [x] C-2 round 7 (R-065〜R-070; not converged, all closed by specification)
- [x] C-2 round 8 (R-071〜R-076; split verdict, not converged; Human: halt marker in #1392)
- [x] C-2 round 9 (R-077〜R-083; split verdict; Human: pending marker before replace)
- [x] C-2 round 10 (R-084〜R-089; split verdict, no design change; closed by specification)
- [x] C-2 round 11 (R-090〜R-094; split verdict; Human: one directory descriptor per call)
- [x] C-2 round 12 (R-095〜R-098): **converged** — no new failure class in either lane; residual threat model recorded
- [ ] #1395 handoff also: the budget must stop a Run before the node bound, notably with many 256-input Decisions (R-164); at most two concurrent readers are within the 200 ms guarantee (R-169)
- [ ] #1395 handoff also: `SnapshotCapacityExceeded` (R-175 / R-187 / R-188). In `PLAN_VERIFYING` / `EXECUTING` / `REPAIRING` / `REPLANNING`: `halt_run(CALLER_STOP)`, no transition made only to end the Run. In `VERIFYING` / `DIAGNOSING` / `PR_CONVERGING`: #1395 may build the terminal Decision itself (`stop` / `HUMAN_ESCALATED` / `[BUDGET_EXHAUSTED]`, the reason subject to the Human's confirmation at C-3), because `decision_core.decide()` has no capacity input and raises `DecisionError` without required verifier results. It cites a ref newer than the previous Decision; in `PR_CONVERGING` right after a `continue`, one evidence event within `EXIT_STEP` (1 event / 4,096 bytes / 64 nodes) comes first; if that evidence is refused with `SnapshotCapacityExceeded`, try once more with its minimal form (at most one ref, ids of at most `MAX_REF_CHARS`) (R-216). If the terminal Decision is `ValidationRejected` only because a stale conflict was recorded after its input was built: `load_run`, rebuild the input and send it again, at most `MAX_CONFLICTS_PER_POSITION` times at one position, not a stop; the same holds for any prepared Decision (R-042 / R-222). If that evidence or anything else on this path is refused: `halt_run(CALLER_STOP)`. This path is for `commit` only: `SnapshotCapacityExceeded` from `create_run` → `halt_run(CALLER_STOP)`, no retry with the same `run_id` (R-209)
- [ ] #1395 handoff also: rebuilding a refused Decision (narrows R-222; review of `1065033d`, M-1 / L-1 / L-2). Rebuild only if `position` is unchanged, **at least one event follows `input_last_event_seq`, and all of them are `state_conflict`**; otherwise, or beyond the cap, `halt_run(CALLER_STOP)`. Zero following events is not a rebuild: the same Decision would be refused again (M-1; #1395's tests cover zero, one and mixed following events). If `position` advanced between the refusal and `load_run`, treat it as `StateConflict`: discard and re-derive, within `MAX_REDERIVE_PER_POSITION` (L-1). On the path that ends a Run, `RuntimeBusy` (retry the same call) and `StateConflict` (re-derive) keep their rows of the outcome table; they are not a refusal that halts (L-2)
- [ ] #1395 handoff also: a halted Run has no Terminal Outcome and its RunEvidence is `partial` (R-187)
- [ ] #1395 handoff also: one commit holds at most 8,192 JSON values and 2 MiB, nesting 12, integers within signed 64 bit (R-186); large evidence is split over commits or stored outside and referenced, **before** sending: a refused request is not split and resent, the Run is ended or stopped although it may have room left (R-207)
- [ ] #1395 handoff also: `runtime_root` is one fixed, valid path; an invalid type or character leaves the API as a raw exception (R-215)
- [ ] #1395 handoff also: `halt_run` evidence is small, judged by its encoded bytes; on `ValidationRejected`, call it once more with the same reason and `evidence = null`; no other result except `RuntimeBusy` is tried again (R-194 / R-206 / R-208). An event refused as `duplicate event_ref` is a stop, not a retry (R-189)
- [ ] #1395 handoff also: root must not be moved or replaced while Runs are active (R-095); one I/O error on the shared directory can halt all concurrently active Runs (R-096)
- [ ] #1395 handoff (source of truth = the outcome table in plan "Retry after a lost response"): lost response / own crash / `StateConflict` / `RunAlreadyExists` → discard, `load_run`, re-derive from the stream (≤ `MAX_REDERIVE_PER_POSITION`); `RuntimeBusy` → retry the same call (≤ `MAX_BUSY_RETRIES`); `RunNotFound` from `load_run` → `create_run` only for a run_id never successfully created or loaded, else `halt_run(RUN_MISSING)`; `RunNotFound` from `commit` → `halt_run(RUN_MISSING)`; `RunHalted` → stop; a Decision `ValidationRejected` only because of a later stale conflict → rebuild the input (R-222); `SnapshotCapacityExceeded` → the item above; everything else → `halt_run(CALLER_STOP)`; stopping completes only when `halt_run` succeeds (busy retried; other failures → Human, never auto-resume); record issued / observed run_ids and intents durably; never resend old drafts with a re-read token; Human unhalt procedure per reason (incl. pending-only and file flush of restored snapshots); `halt_run` busy bounded by `MAX_HALT_BUSY_RETRIES`, then Human; do not interrupt a commit with #1395's own timeouts or signals (a kill after the snapshot replace and before the pending marker is removed always halts the Run; before the replace, the next call removes the marker and proceeds) (R-060 / R-065〜R-067 / R-072〜R-074 / R-080〜R-082 / R-091〜R-094)
- [x] reflect Codex consultation: durability definition / size bound / CAS scope / initial state
- [x] C-3 preparation revision (R-099〜R-104): #1422 owner freeze (B-3 / B-4 / B-5), `SnapshotInvalid` stricter than INCONCLUSIVE, #1393 I-11 / PF-5 reference, #1391 status re-check, Human decisions P1〜P4 (2026-10-21)
- [x] handoff: state the accepted residual threat model (Human decision P4, R-103) (`handoff.md` §2)
- [x] handoff: state that 200 ms is judged on ordinary shapes only, with the CI times of the recorded shapes (R-202 / R-203 / R-221) (`handoff.md` §2; on CI with 1,024 events, p95 on the slower CPU: load with two readers at most 0.3453 s, commit at most 0.2538 s, the largest found and not an upper bound)
- [ ] before the first production adapter: Git common-dir resolver + primary / linked worktree same-lock-domain test (Human decision P2, R-103)
- [x] Replan B (Human 2026-12-09): prototype measured under 200 ms (CI-converted), reflected once in plan / todo / test-cases
- [x] Revised plan reviewed independently in design and adversarial lanes (two rounds, see status.md).
- [x] Simple document checks after reflection (scope, references, test IDs, fences).
- [x] Independent review before C-3 (2026-12-22) and Human choice of option A; reflected as R-162〜R-174 (2026-12-23)
- [x] Re-review of the R-162〜R-174 revision (2026-12-23): only the counterexample lane is valid; the design lane was not carried out because of a read restriction
- [x] Human choice of options A + B (2026-12-23); reflected as R-175〜R-185 (2026-12-24)
- [x] Independent re-review of the R-175〜R-185 revision, design and counterexample lanes (2026-12-24)
- [x] Human decision on the input limits and the halt policy (2026-12-24); reflected as R-186〜R-201
- [x] Obtain the text of design findings L-4 / L-5 (R-201; reflected as R-209 / R-210)
- [x] Independent re-review of the R-186〜R-201 revision, design and counterexample lanes (2026-12-24)
- [x] Human decision on the scope of the 200 ms verdict (2026-12-24); reflected with the re-review as R-202〜R-219
- [x] Independent review of `77cfa65f` (2026-12-24); its six findings reflected as R-220〜R-225
- [x] Revision 2026-12-28 after the miss of ST-32b run 2: reflected as R-238〜R-241 (documents only)
- [x] Independent review of the revision of 2026-12-28 (`303bbcd1`): major 1, minor 6, info 1; reflected as R-242〜R-249
- [x] Check of the reflection of R-242〜R-249 (`5b70a86f`) by two reviewers other than the author, with a refutation pass: critical / major 0, minor 2, info 2; reflected as R-250〜R-253
- [x] The organizer compares the wording of R-250〜R-253 with the findings (2026-12-28 about 07:22, diff of `ef9f126b`: all four as found)
- [x] 👤 **Human C-3 re-approval for the revision of 2026-12-28**: APPROVED 2026-12-28T00:04:37Z, `plan_hash` `sha256:73fb2237e2f1111cda3cea7ecc4533c904302b9b08bf4c1862b12592d0880fa2`. Items 10〜13 of plan "For the Human at C-3" are part of the approved plan; there is no record that they were confirmed one by one
- [ ] Human check of plan "For the Human at C-3" (items 1〜9): the Human approved C-3 for the previous plan on 2026-12-25 (`approvals/c3.json`, `plan_hash` `b785f5ff…`). There is no record that the 9 items were confirmed one by one. Still to be settled by the Human before the use they concern: item 5 (stop reason, before #1395 uses it) and item 9 (stored v2 data, before any non-test use)
- [x] Human C-3 re-approval for Replan B (2026-12-25, for the plan before the revision of 2026-12-28) — `approvals/c3.json` with the reflected plan's `plan_hash` (Human-issued)
- [x] Verify the Human-issued approval against the exact revised plan bytes before execution. Prior scope decisions do not substitute for this approval.

## Preflight
- [x] Human decisions R-017 (model B) / R-023 (#1402 run_state excluded) / R-029 (conflicts outside idempotency) / R-034 (Replan re-binding) / R-043 (ask #1391 for re-binding) / R-046 (no idempotency in the first slice) / R-049 (CAS on revision + position) — 2026-09-25
- [x] Before execution recheck #1391 binding, segment rebind, projection and decision limits (#1393 PF-5). The branch-local state types are integration work after C-3.
- [ ] (open: the storage inventory; the rest is done, see status.md) After C-3 integrate main and prove ST-53a–f before non-test checkpoint reuse. Decouple test version fixtures from live version. Confirm /1 → /2 in the owner and vector file, including negative controls and a storage compatibility inventory.
- [x] Incremental API landed via #1735 at e987fec8. #1391 as a whole is not declared complete.
- [x] exact base SHA: `79a03f1f7880f211c648110752ab9cc861986b5e`
- [x] #1329 M-1/M-2/M-3 before/after scope (status.md; measured once more on `10393f48`, 2026-12-27)
- [x] semantic invalidation YES
- [ ] inventory of stored data outside the repository (blocks rollout and non-test use, not the isolated tests)

## RED/GREEN
- [x] strict loader
- [x] state validator
- [x] snapshot canonical hash
- [x] flock
- [x] create_run
- [x] commit
- [x] transaction envelope (kind only) + derived position / CAS on revision + position (model B, R-049)
- [x] binding supplied by API arguments (create binding / commit rebinding)
- [x] state fold check on strict load (incl. Replan re-binding, conflict consistency)
- [x] conflict evidence
- [x] conflict evidence bound
- [x] atomic replace/fsync (platform flush table, fail closed)
- [x] size bound / terminal reserve / performance fixture — ST-32 / 32a は `10393f48` の CI で合格。ST-32b は上限 2,048 の 2 回目が不合格（R-238）、**1,024 に下げた後は 2 回とも合格**（下の「Latency replan」）
- [x] halt marker (`halt_run`, `RunHalted`, `lstat` presence, check after lock, `DURABILITY_UNKNOWN` on flush failure); the flush for an existing marker is LR-2 below
- [x] pending marker (write before replace, resolve on every operation)
- [x] fault injection
- [x] concurrency test
- [x] Replan B: snapshot schema "4" + verified-prefix checkpoint (ST-52 / 52a / 52a+ / 52b〜52k, ST-30f; R-122 / R-158), then ST-32b on the CI runner (`27adf94e`, ST-52k `c29347e3`, ST-32b on `10393f48`) — rollback: before merge, revert the B commits; after merge, rollback is a Human decision naming the `runtime_root`s in use, otherwise a v4→v3 migration (R-129 / R-142 / R-151); revert only the store, never `VALIDATOR_REF` or the vectors (R-170)
- [x] Write-then-read check and nesting limit on create / commit / conflict (ST-54〜54d, ST-57; R-166 / R-167 / R-173) (`7913646b`; ST-54 (b), a commit that would advance the checkpoint, was only tested in the supplement to 2A) — rollback: revert this commit; stored snapshots are unaffected
- [x] Lock creation race: bounded retry on `ENOENT` (ST-55 / 55a; R-168) (`3be4170e`; passed on macOS and on the Linux CI runner at `10393f48`) — rollback: revert this commit; no stored data
- [x] Node bound `MAX_SNAPSHOT_NODES` / `TERMINAL_RESERVE_NODES` on write and load (ST-56〜56e; R-162 / R-163) (`84b4aad4`) — rollback: revert this commit; removing the bound never makes a snapshot unreadable
- [x] `verified_prefix` passed as an event count, with the mutation control (ST-58; R-171) (`27adf94e`) — rollback: reverted together with Replan B
- [x] #1391 `resume_stream(adopt_prefix=)`: skip the prefix copy in `_prepare` and `StreamState._accept`, default unchanged (ST-59 / 59a, `c39a6329`); `run_store.py` passes `True` (ST-59b, `27adf94e`) (R-176 / R-177) — rollback: stop passing `True` in `run_store.py`; no stored data and no `VALIDATOR_REF` change
- [x] #1391 explicit string check before set membership, with reject vectors at /2 (ST-61; R-178) — rollback: before merge, revert this commit; after merge keep it (the vectors stay, R-170)
- [x] Per-commit limits, nesting 12 and integer range on create / commit / conflict (ST-57, ST-64〜64d; R-186 / R-205) (`7913646b`, `fcd35fd0`) — rollback: revert this commit; the per-commit limits and the integer range are write-side only, and a snapshot written under nesting 12 loads under a higher limit
- [x] Closed outcomes for `transition`, `binding`, `rebinding`, `halt_run` reason and evidence (ST-65 / 65a, ST-66〜66b; R-193 / R-194 / R-206 / R-217) (`c33f62ab`) — rollback: revert this commit; existing halt markers stay valid
- [x] Reserve until termination for events, bytes and nodes, one step in `PR_CONVERGING` only (ST-60〜60g; R-175 / R-187 / R-216 / R-222) (`1d3e325a`) — rollback: revert this commit; stored snapshots stay readable (the reserve is a write-side check)
- [x] Early stop of the value walk; no number formatting in `InvalidExpectedRevision` (ST-62〜62b; R-182 / R-183) (`fcd35fd0`, `c33f62ab`) — rollback: revert this commit; no stored data
- [x] Tail node axis `CHECKPOINT_TAIL_MAX_NODES` (ST-63; R-180) (`8d4adf71`) — rollback: revert this commit; existing checkpoints stay valid
- [x] ST-32b measurement matrix on the CI runner (judged: 11 history and 4 commit shapes, and the further measurements of the ST-32b row; recorded without a verdict: 9 history and 4 commit shapes; ≥ 40 samples each; the fixture asserts state, `steps` and event count; a missing recorded shape fails); up to about 922 s, so record the added job time and stop if it does not fit the 10-minute limit (R-165 / R-174 / R-179 / R-185 / R-190〜R-192 / R-202 / R-218〜R-220 / R-223) (code: `9c813510`〜`c240c7cf` and `adaec254`; CI job applied by the Human as a separate job with a 40-minute limit: `10393f48`; measured twice with 2,048 events: run 1 passed, run 2 missed in 2 of 84 judged groups; measured twice with 1,024 under LR-8: both passed, `evidence/st32b/`) — rollback: 不要（計測）
- [x] Q-2(b): adapter switch and fixture migration assigned to a separate #1395 PR.
- [x] Preserve 4350e420 legacy entry points and verify TA-87 / TA-93 unchanged. Run TA-122 sequentially with the performance gate enabled. (all in the CI of `10393f48`)

## Latency replan (2026-12-28, R-238〜R-249) — C-3 APPROVED 2026-12-28; LR-1〜LR-9 done

Owner: agent, unless marked 👤. In this order; LR-1 and LR-2 are RED first. No stored data is involved in any rollback, as long as no snapshot exists outside tests.

- [x] LR-1 (`7d1e1932`; the frame-independence check of ST-67 is in LR-5, because the recursive walk cannot pass it) RED (files: `test_run_store.py`, `test_incremental.py`): add ST-48m, ST-48n and ST-67, nothing else. 🚩 ST-48m (a) and (b) fail on the present code because the second `halt_run` returns success without a flush; (c) passes. ST-48n (a)〜(c) fail because the failed call removes `.halt.tmp`; (d) passes. ST-67 passes with the recursive walk as its own reference and fails for a walk without the depth stop — rollback: revert the test commit
- [x] LR-2 (`8987e649`) `halt_run` (`run_store.py`, `_write_halt`): flush the directory when `.halt` already exists; a failure is `RuntimeUnwritable` (R-240). On a failure, remove `.halt.tmp` only if this call created it (R-242). The two internal callers (`_replace`, `_resolve_pending`) keep ignoring the error. 🚩 ST-48 series green — rollback: revert this commit; existing markers stay valid
- [x] LR-3 (`0e9c00eb`) `MAX_EVENTS_PER_RUN = 1024`, together with the tests that depend on it in `test_run_store.py`: ST-32 (1,023 events, padding 3,520 → about 7,640), ST-56e (1,022 events, 16,353〜27,595 nodes) and the new ST-30g. 🚩 ST-30 (incl. ST-30g), ST-32 / 32a (measure only), ST-56 and ST-60 series green; the largest Decision event is still 27,042 bytes — rollback: **revert together with LR-6**, back to 2,048 (raising it never makes a stored Run unusable; then ST-32b misses again)
- [x] LR-4 (`77cf58c0`) `_no_duplicates` through the `dict` length, lock poll 1 ms in both waits of `_lock`. 🚩 ST-14, ST-47, ST-55 / 55a green — rollback: revert this commit
- [x] LR-5 (`ce887e20`) iterative `_walk_keys` in `run_event.py` (#1391-owned) with the depth stop. 🚩 ST-67, the golden vectors and the history check green; `VALIDATOR_REF` and `validator_vectors.json` unchanged — rollback: revert this commit; no version change is needed, because nothing #1392 can store and no golden vector is judged differently (the one difference, for direct callers with a deep stack, is in plan "Speed-ups", R-243)
- [x] LR-6 (`4874fa04`) ST-32b fixtures for the new bound (`perf_run_store.py`): the event counts written as numbers (2,045, 1,019, 2,039) become values derived from `MAX_EVENTS_PER_RUN`. 🚩 all 124 groups are built and reach the same bounds as before (event counts in test-cases "ST-32b measurement matrix"); measure-only run without errors — rollback: **revert together with LR-3**
- [x] LR-7 (all passed, status.md) local tests: `test_run_store`, `test_incremental`, `test_delivery_v2`, TA-70 / 87 / 93 / 122, one at a time — rollback: 不要（検証のみ）
- [x] LR-7a (reviewed at `93d4b86c`: critical / major 0, minor 2, info 2, R-254〜R-257; tests fixed in `953876b2`, product code unchanged) independent review of the implementation, findings closed. Before the CI runs, because a change of the code or the fixtures starts the count of runs again — rollback: 不要（レビュー）
- [x] LR-8 (run 52208219712 on `cd2266c1`: attempt 1 on an EPYC 7763 and attempt 2 on an EPYC 9V45, both without a judged miss; the values are confirmed, `evidence/st32b/`) 👤 push approved by the Human, then CI with ST-32b. Which runs count, how many and when the values are confirmed: plan "fixing the value" (at most five runs to reach the confirmation). Report every run with its CPU. **Any judged miss: stop and return to the Human, no rerun** — rollback: 不要（計測）
- [x] LR-9 (the handoff is `final` since the settings were applied) update handoff, status and evidence — rollback: 不要（文書）

## Review
- [x] full CI (`cd2266c1` and `f23c9b21`, 16 checks each). Before: `10393f48` passed, `a89434c9` failed in the ST-32b job (run 52111162811)
- [x] independent review of the implementation (`10393f48`, critical / major 0, R-226〜R-230; latency replan `93d4b86c`, critical / major 0, R-254〜R-257)
- [x] machine evidence (`evidence/st32b/`)
- [x] settings task lock: applied by the Human, `doctor --check-settings` is PASS in this worktree (2026-12-28 12:00)
- [x] 👤 integrate main and push, PR text (`f23c9b21`, with the Human's consent; ST-32b passed again, run 52212449908)
- [ ] 👤 push of the final record commit (needs the Human's consent; starts another ST-32b run)
- [ ] 👤 leaving Draft, C-4 and merge
- [ ] handoff to #1395 (written: `handoff.md` §5; the "#1395 handoff" items above stay open until #1395 takes them over)
