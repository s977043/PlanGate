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
- [ ] #1395 handoff also: ending a Run at a bound (R-175): after `SnapshotCapacityExceeded`, either `halt_run` or the exit path of plan "Reserve until termination"; each exit commit stays within `EXIT_STEP` (1 event / 4,096 bytes / 64 nodes); the terminal Decision cites a ref newer than the previous Decision (`decision_core.py` can return `inputs = []`)
- [ ] #1395 handoff also: outside the 200 ms guarantee: integers with thousands of digits, and one commit that writes about 60,000 values (R-181)
- [ ] #1395 handoff also: root must not be moved or replaced while Runs are active (R-095); one I/O error on the shared directory can halt all concurrently active Runs (R-096)
- [ ] #1395 handoff (source of truth = the outcome table in plan "Retry after a lost response"): lost response / own crash / `StateConflict` / `RunAlreadyExists` → discard, `load_run`, re-derive from the stream (≤ `MAX_REDERIVE_PER_POSITION`); `RuntimeBusy` → retry the same call (≤ `MAX_BUSY_RETRIES`); `RunNotFound` from `load_run` → `create_run` only for a run_id never successfully created or loaded, else `halt_run(RUN_MISSING)`; `RunNotFound` from `commit` → `halt_run(RUN_MISSING)`; `RunHalted` → stop; everything else → `halt_run(CALLER_STOP)`; stopping completes only when `halt_run` succeeds (busy retried; other failures → Human, never auto-resume); record issued / observed run_ids and intents durably; never resend old drafts with a re-read token; Human unhalt procedure per reason (incl. pending-only and file flush of restored snapshots); `halt_run` busy bounded by `MAX_HALT_BUSY_RETRIES`, then Human; do not interrupt a commit with #1395's own timeouts or signals (a kill between the pending write and step 14 always halts the Run) (R-060 / R-065〜R-067 / R-072〜R-074 / R-080〜R-082 / R-091〜R-094)
- [x] reflect Codex consultation: durability definition / size bound / CAS scope / initial state
- [x] C-3 preparation revision (R-099〜R-104): #1422 owner freeze (B-3 / B-4 / B-5), `SnapshotInvalid` stricter than INCONCLUSIVE, #1393 I-11 / PF-5 reference, #1391 status re-check, Human decisions P1〜P4 (2026-10-21)
- [ ] handoff: state the accepted residual threat model (Human decision P4, R-103)
- [ ] before the first production adapter: Git common-dir resolver + primary / linked worktree same-lock-domain test (Human decision P2, R-103)
- [x] Replan B (Human 2026-12-09): prototype measured under 200 ms (CI-converted), reflected once in plan / todo / test-cases
- [x] Revised plan reviewed independently in design and adversarial lanes (two rounds, see status.md).
- [x] Simple document checks after reflection (scope, references, test IDs, fences).
- [x] Independent review before C-3 (2026-12-22) and Human choice of option A; reflected as R-162〜R-174 (2026-12-23)
- [x] Re-review of the R-162〜R-174 revision (2026-12-23): only the counterexample lane is valid; the design lane was not carried out because of a read restriction
- [x] Human choice of options A + B (2026-12-23); reflected as R-175〜R-185 (2026-12-24)
- [ ] Independent re-review of the R-175〜R-185 revision, including the design lane that is still missing (new failure classes, not converged)
- [ ] Human check of plan "For the Human at C-3" (6 items)
- [ ] Human C-3 re-approval for Replan B — `approvals/c3.json` with the reflected plan's `plan_hash` (Human-issued)
- [ ] Verify the Human-issued approval against the exact revised plan bytes before execution. Prior scope decisions do not substitute for this approval.

## Preflight
- [x] Human decisions R-017 (model B) / R-023 (#1402 run_state excluded) / R-029 (conflicts outside idempotency) / R-034 (Replan re-binding) / R-043 (ask #1391 for re-binding) / R-046 (no idempotency in the first slice) / R-049 (CAS on revision + position) — 2026-09-25
- [ ] Before execution recheck #1391 binding, segment rebind, projection and decision limits (#1393 PF-5). The branch-local state types are integration work after C-3.
- [ ] After C-3 integrate main and prove ST-53a–f before non-test checkpoint reuse. Decouple test version fixtures from live version. Confirm /1 → /2 in the owner and vector file, including negative controls and a storage compatibility inventory.
- [x] Incremental API landed via #1735 at e987fec8. #1391 as a whole is not declared complete.
- [ ] exact base SHA
- [ ] #1329 M-1/M-2/M-3 before/after scope
- [ ] semantic invalidation YES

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
- [ ] size bound / terminal reserve / performance fixture — bound と reserve は済み。performance fixture（ST-32）は CI の実測待ち
- [x] halt marker (`halt_run`, `RunHalted`, `lstat` presence, check after lock, `DURABILITY_UNKNOWN` on flush failure)
- [x] pending marker (write before replace, resolve on every operation)
- [x] fault injection
- [x] concurrency test
- [ ] Replan B: snapshot schema "4" + verified-prefix checkpoint (ST-52 / 52a / 52a+ / 52b〜52k, ST-30f; R-122 / R-158), then ST-32b on the CI runner — rollback: before merge, revert the B commits; after merge, rollback is a Human decision naming the `runtime_root`s in use, otherwise a v4→v3 migration (R-129 / R-142 / R-151); revert only the store, never `VALIDATOR_REF` or the vectors (R-170)
- [ ] Write-then-read check and nesting limit on create / commit / conflict (ST-54〜54d, ST-57; R-166 / R-167 / R-173) — rollback: revert this commit; stored snapshots are unaffected
- [ ] Lock creation race: bounded retry on `ENOENT` (ST-55 / 55a; R-168) — rollback: revert this commit; no stored data
- [ ] Node bound `MAX_SNAPSHOT_NODES` / `TERMINAL_RESERVE_NODES` on write and load (ST-56〜56e; R-162 / R-163) — rollback: revert this commit; removing the bound never makes a snapshot unreadable
- [ ] `verified_prefix` passed as an event count, with the mutation control (ST-58; R-171) — rollback: reverted together with Replan B
- [ ] #1391 `resume_stream(adopt_prefix=)`: skip the prefix copy in `_prepare` and `StreamState._accept`, default unchanged; `run_store.py` passes `True` (ST-59〜59b; R-176 / R-177) — rollback: stop passing `True` in `run_store.py`; no stored data and no `VALIDATOR_REF` change
- [ ] #1391 explicit string check before set membership, with reject vectors at /2 (ST-61; R-178) — rollback: before merge, revert this commit; after merge keep it (the vectors stay, R-170)
- [ ] Reserve until termination for events, bytes and nodes (ST-60〜60d; R-175) — rollback: revert this commit; stored snapshots stay readable (the reserve is a write-side check)
- [ ] Early stop of the value walk; no number formatting in `InvalidExpectedRevision` (ST-62〜62b; R-182 / R-183) — rollback: revert this commit; no stored data
- [ ] Tail node axis `CHECKPOINT_TAIL_MAX_NODES` (ST-63; R-180) — rollback: revert this commit; existing checkpoints stay valid
- [ ] ST-32b measurement matrix on the CI runner (13 shapes, ≥ 40 samples, plus the two recorded without a verdict); record the added job time and stop if it does not fit the 10-minute limit (R-165 / R-174 / R-179 / R-185) — rollback: 不要（計測）
- [x] Q-2(b): adapter switch and fixture migration assigned to a separate #1395 PR.
- [ ] Preserve 4350e420 legacy entry points and verify TA-87 / TA-93 unchanged. Run TA-122 sequentially with the performance gate enabled.

## Review
- [ ] full CI
- [ ] I0 runtime review
- [ ] machine evidence
- [ ] Human review/merge boundary
- [ ] handoff to #1395
