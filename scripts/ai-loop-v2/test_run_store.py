#!/usr/bin/env python3
""":"
# --- PG-SH-GUARD (#1169): sh / bash 誤起動ガード ---
# sh はこのファイルの module docstring を二重引用符文字列として読むため、
# docstring 内のバッククォートがコマンド置換として評価され、repo を書き換える
# 副作用が起きる。python3 以外のインタプリタでは何も評価する前にここで止める。
echo "ERROR: $0 is a Python script; do not run it with sh/bash." >&2
echo "       Use: python3 $0 [args...]" >&2
exit 2
":"""
# TASK-1392 model B RunState store (test-cases.md ST-01〜ST-51).
from __future__ import annotations

import errno
import fcntl
import json
import math
import multiprocessing
import os
import pathlib
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
import time
from types import SimpleNamespace
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run_store as RS  # noqa: E402
from limits import MAX_DECISION_EVENT_BYTES, MAX_INPUT_REFS  # noqa: E402
from run_event import canonical_bytes, digest, finalize_event, validate_stream  # noqa: E402
from run_evidence import project_run_evidence  # noqa: E402

H = "sha256:" + "1" * 64
P = "sha256:" + "2" * 64
S = "3" * 40
P2 = "sha256:" + "e" * 64
S2 = "4" * 40
A = "sha256:" + "a" * 64
L_REF = "sha256:" + "d" * 64
RID = "RUN-T1"
BIND = {"harness_manifest_ref": H, "plan_hash": P, "source_sha": S}


def draft(event_type, payload):
    return {"schema_version": "1", "event_type": event_type, "payload": payload}


def pdraft(evidence="plan:bound"):
    return draft("plan_contract_bound", {
        "loop_contract_ref": L_REF,
        "required_verifiers": ["deterministic.tests"],
        "evidence_ref": evidence,
    })


def wdraft(n):
    return draft("worker_completed", {"artifact_ref": A, "evidence_ref": f"w:{n}"})


def vdraft(vid, status="pass"):
    return draft("verification_recorded", {"verification": {
        "id": vid, "verifier_id": "deterministic.tests", "kind": "deterministic",
        "status": status, "bound_artifact_ref": A, "evidence_refs": ["evidence:" + vid],
    }})


def ddraft(last_seq, inputs, state, action, outcome=None, bound_seq=1):
    return draft("decision_made", {"decision": {
        "action": action,
        "inputs": list(inputs),
        "outcome": outcome,
        "stop_reasons": ["NO_PROGRESS"] if outcome else [],
        "input_last_event_seq": last_seq,
        "contract_bound_seq": bound_seq,
        "decided_in_state": state,
        "failure_fingerprints": [],
        "verdicts": {"deterministic.tests": "pass"},
    }})


def terminal(last_seq, inputs, state):
    return ddraft(last_seq, inputs, state, "stop", outcome="BLOCKED")


RACE_ROUNDS = 200


def race_first_lock(root, operation, barrier, results):
    """One of two processes that open the same missing lock file at the same time (ST-55)."""
    RS._flush = lambda fd, label: None
    outcomes = []
    for n in range(RACE_ROUNDS):
        run_id = f"RUN-{operation.upper()}-{n}"
        if operation == "load" and barrier.wait(timeout=30) == 0:
            RS.create_run(root, run_id, dict(BIND), pdraft())
            os.unlink(os.path.join(root, run_id + ".lock"))
        barrier.wait(timeout=30)
        try:
            if operation == "create":
                RS.create_run(root, run_id, dict(BIND), pdraft())
            else:
                RS.load_run(root, run_id)
            outcomes.append("ok")
        except RS.RunStoreError as exc:
            outcomes.append(type(exc).__name__)
    results.put(outcomes)


class Crash(BaseException):
    """A simulated process crash: no handler in the store may catch it."""


class StoreCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name

    def tearDown(self):
        os.chmod(self.root, 0o700)
        self._tmp.cleanup()

    def path(self, suffix):
        return pathlib.Path(self.root) / (RID + suffix)

    def files(self):
        return {
            name: (pathlib.Path(self.root) / name).read_bytes()
            for name in sorted(os.listdir(self.root))
            if not name.endswith(".lock")
        }

    def create(self):
        return RS.create_run(self.root, RID, dict(BIND), pdraft())["snapshot"]

    def to_verifying(self):
        snap = self.create()
        snap = RS.commit(self.root, RID, 0, 1, [wdraft(1)], "EXECUTING")["snapshot"]
        return RS.commit(self.root, RID, 1, 2, [vdraft("v1")], "VERIFYING")["snapshot"]

    def last_seq(self, snap):
        return snap["events"][-1]["event_seq"]

    def rewrite(self, mutate, *, recompute=True):
        doc = json.loads(self.path(".json").read_bytes())
        mutate(doc)
        if recompute:
            body = {key: value for key, value in doc.items() if key != "snapshot_ref"}
            doc = {**body, "snapshot_ref": digest(body)}
        data = canonical_bytes(doc)
        self.path(".json").write_bytes(data)

    def assert_unchanged(self, before):
        self.assertEqual(self.files(), before)


class CreateAndCasTests(StoreCase):
    def test_st01_create_derives_initial_values(self):
        snap = self.create()
        self.assertEqual(
            (snap["lifecycle_state"], snap["revision"], snap["position"], snap["generation"]),
            ("PLAN_VERIFYING", 0, 1, 1),
        )
        self.assertEqual(snap["events"][0]["event_seq"], 1)
        doc = json.loads(self.path(".json").read_bytes())
        self.assertEqual(set(doc), {"schema_version", "run_id", "transactions", "snapshot_ref"})
        self.assertEqual(set(doc["transactions"][0]), {"kind", "events"})

    def test_st01a_load_before_create(self):
        with self.assertRaises(RS.RunNotFound):
            RS.load_run(self.root, RID)

    def test_st21p_create_binds_from_argument(self):
        event = self.create()["events"][0]
        self.assertEqual({k: event[k] for k in BIND}, BIND)
        self.assertEqual(event["revision"], 0)

    def test_st21o_st16_invalid_run_id_and_first_draft(self):
        for run_id in ("../RUN-X", "RUN-a", "run-X", "RUN-X/..", "RUN-" + "A" * 65, "RUN-X.json", ""):
            with self.subTest(run_id=run_id), self.assertRaises(RS.ValidationRejected):
                RS.create_run(self.root, run_id, dict(BIND), pdraft())
        with self.assertRaises(RS.ValidationRejected):
            RS.create_run(self.root, RID, dict(BIND), wdraft(1))
        self.assertEqual(self.files(), {})

    def test_st21n_st44_drafts_with_binding_envelope_or_owner_type(self):
        bad = [
            {**pdraft(), "plan_hash": P},
            {**pdraft(), "kind": "create"},
            draft("state_transitioned", {"from_state": "PLAN_VERIFYING", "to_state": "EXECUTING"}),
        ]
        for value in bad:
            with self.subTest(draft=value), self.assertRaises(RS.ValidationRejected):
                RS.create_run(self.root, RID, dict(BIND), value)
        self.create()
        before = self.files()
        for value in [
            {**wdraft(1), "source_sha": S},
            {**wdraft(1), "events": []},
            draft("state_transitioned", {"from_state": "PLAN_VERIFYING", "to_state": "EXECUTING"}),
            draft("state_conflict", {"expected_revision": 0, "actual_revision": 0,
                                     "expected_position": 0, "actual_position": 1}),
        ]:
            with self.subTest(draft=value), self.assertRaises(RS.ValidationRejected):
                RS.commit(self.root, RID, 0, 1, [value])
        self.assert_unchanged(before)

    def test_stale_token_with_authoritative_draft_is_rejected_without_writing(self):
        self.create()
        RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        before = self.files()
        with self.assertRaises(RS.ValidationRejected):
            RS.commit(self.root, RID, 0, 1, [{**wdraft(2), "revision": 0}])
        self.assert_unchanged(before)

    def test_st21t_binding_inside_payload_is_rejected(self):
        value = pdraft()
        value["payload"]["plan_hash"] = P2
        with self.assertRaises(RS.ValidationRejected):
            RS.create_run(self.root, RID, dict(BIND), value)

    def test_create_resent_is_run_already_exists(self):
        self.create()
        before = self.files()
        with self.assertRaises(RS.RunAlreadyExists):
            RS.create_run(self.root, RID, dict(BIND), pdraft())
        self.assert_unchanged(before)

    def test_st02_st22_st23_transition_and_events(self):
        self.create()
        result = RS.commit(self.root, RID, 0, 1, [wdraft(1), wdraft(2)], "EXECUTING")
        snap = result["snapshot"]
        self.assertEqual((snap["revision"], snap["position"], snap["generation"]), (1, 2, 2))
        events = snap["events"]
        self.assertEqual([e["event_seq"] for e in events], [1, 2, 3, 4])
        self.assertEqual([e["revision"] for e in events], [0, 0, 0, 1])
        self.assertEqual(events[-1]["event_type"], "state_transitioned")
        self.assertEqual(events[-1]["payload"], {"from_state": "PLAN_VERIFYING", "to_state": "EXECUTING"})
        self.assertEqual(result["transaction"], {
            "kind": "commit", "generation": 2, "first_event_seq": 2,
            "last_event_seq": 4, "result_revision": 1,
        })
        only_events = RS.commit(self.root, RID, 1, 2, [wdraft(3)])["snapshot"]
        self.assertEqual((only_events["revision"], only_events["position"]), (1, 3))
        self.assertEqual(RS.load_run(self.root, RID), only_events)

    def test_st59b_returned_objects_are_not_shared(self):
        """The adopt_prefix=True spy of ST-59b needs the schema "4" checkpoint."""
        def wipe(node):
            for value in list(node.values() if isinstance(node, dict) else node):
                if isinstance(value, (dict, list)):
                    wipe(value)
            node.clear()

        self.create()
        drafts = [wdraft(1), wdraft(2)]
        committed = RS.commit(self.root, RID, 0, 1, drafts, "EXECUTING")
        before, expected = self.files(), json.dumps(committed["snapshot"], sort_keys=True)
        loaded = RS.load_run(self.root, RID)
        for returned in (drafts, committed, loaded):
            wipe(returned)
            self.assertEqual(json.dumps(RS.load_run(self.root, RID), sort_keys=True), expected)
            self.assert_unchanged(before)
        with self.assertRaises(RS.StateConflict) as caught:
            RS.commit(self.root, RID, 0, 1, [wdraft(3)])
        self.assertEqual(list(vars(caught.exception)), ["conflict_evidence"])
        self.assertIsInstance(caught.exception.conflict_evidence, str)

    def test_st61_container_enum_values_are_rejected(self):
        self.to_verifying()
        before = self.files()

        def decision(**change):
            value = ddraft(5, ["v1"], "VERIFYING", "stop", outcome="BLOCKED")
            value["payload"]["decision"].update(change)
            return value

        def verification(**change):
            value = vdraft("v2")
            value["payload"]["verification"].update(change)
            return value

        def convergence(**change):
            return draft("pr_convergence_recorded", {
                "convergence": {"ci": "pass", "required_reviews": "pass", "blocking_threads": 0,
                                "conflict": False, "scope": "pass", **change},
                "observed_artifact_ref": A, "evidence_refs": ["c:1"]})

        for bad in ([], {}):
            drafts = [decision(**{key: bad}) for key in ("action", "outcome", "decided_in_state")]
            drafts += [decision(stop_reasons=[bad]), decision(verdicts={"deterministic.tests": bad})]
            drafts += [decision(stop_reasons=["NO_PROGRESS", bad]),
                       decision(verdicts={"a": "pass", "b": bad})]
            drafts += [verification(kind=bad), verification(status=bad)]
            drafts += [convergence(**{key: bad}) for key in ("ci", "required_reviews", "scope")]
            drafts += [draft(bad, {}), draft("policy_verdict_recorded", {
                "verdict": bad, "observed_artifact_ref": A, "evidence_refs": ["p:1"]})]
            for value in drafts:
                with self.subTest(draft=value), self.assertRaises(RS.ValidationRejected):
                    RS.commit(self.root, RID, 2, 3, [value])
                self.assert_unchanged(before)

    def test_st21l_empty_commit(self):
        self.create()
        before = self.files()
        with self.assertRaises(RS.ValidationRejected):
            RS.commit(self.root, RID, 0, 1, [])
        self.assert_unchanged(before)

    def test_non_integer_tokens(self):
        self.create()
        for token in ("0", None, 0.0, True, -1):
            with self.subTest(token=token), self.assertRaises(RS.ValidationRejected):
                RS.commit(self.root, RID, token, 1, [wdraft(1)])
            with self.subTest(position=token), self.assertRaises(RS.ValidationRejected):
                RS.commit(self.root, RID, 0, token, [wdraft(1)])

    def test_st04_st05_st21_stale_resend_records_conflict(self):
        self.create()
        RS.commit(self.root, RID, 0, 1, [wdraft(1)], "EXECUTING")
        with self.assertRaises(RS.StateConflict) as caught:
            RS.commit(self.root, RID, 0, 1, [wdraft(1)], "EXECUTING")
        snap = RS.load_run(self.root, RID)
        self.assertEqual((snap["revision"], snap["position"], snap["generation"]), (1, 2, 3))
        conflict = snap["events"][-1]
        self.assertEqual(caught.exception.conflict_evidence, conflict["event_ref"])
        self.assertEqual(conflict["event_type"], "state_conflict")
        self.assertEqual(conflict["revision"], 1)
        self.assertEqual(conflict["payload"], {
            "expected_revision": 0, "actual_revision": 1,
            "expected_position": 1, "actual_position": 2,
        })
        self.assertEqual(sum(e["payload"].get("evidence_ref") == "w:1" for e in snap["events"]), 1)

    def test_st21b_events_only_resend(self):
        self.create()
        RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        with self.assertRaises(RS.StateConflict):
            RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        snap = RS.load_run(self.root, RID)
        self.assertEqual(sum(e["event_type"] == "worker_completed" for e in snap["events"]), 1)

    def test_st21q_conflict_does_not_advance_position(self):
        self.create()
        RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        with self.assertRaises(RS.StateConflict):
            RS.commit(self.root, RID, 0, 1, [wdraft(9)])
        snap = RS.commit(self.root, RID, 0, 2, [wdraft(2)])["snapshot"]
        self.assertEqual(snap["position"], 3)

    def test_st21r_mixed_stale_tokens(self):
        self.create()
        RS.commit(self.root, RID, 0, 1, [wdraft(1)])          # r0 p2
        RS.commit(self.root, RID, 0, 2, [wdraft(2)], "EXECUTING")  # r1 p3
        for token in ((1, 2), (0, 3)):
            with self.subTest(token=token), self.assertRaises(RS.StateConflict):
                RS.commit(self.root, RID, *token, [wdraft(3)])

    def test_st21h_st21i_ahead_tokens(self):
        self.create()
        before = self.files()
        for token in ((1, 1), (0, 2), (1, 0), (0, 9)):
            with self.subTest(token=token), self.assertRaises(RS.InvalidExpectedRevision):
                RS.commit(self.root, RID, *token, [wdraft(1)])
        self.assert_unchanged(before)
        RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        RS.commit(self.root, RID, 0, 2, [wdraft(2)])  # the earlier ahead (0, 2) now commits
        self.assertEqual(RS.load_run(self.root, RID)["position"], 3)

    def test_st21g_st21g2_conflict_cap_per_position(self):
        self.create()
        RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        with mock.patch.object(RS, "MAX_CONFLICTS_PER_POSITION", 2):
            for _ in range(2):
                with self.assertRaises(RS.StateConflict) as caught:
                    RS.commit(self.root, RID, 0, 1, [wdraft(9)])
                self.assertNotEqual(caught.exception.conflict_evidence, "suppressed")
            before = self.files()
            with self.assertRaises(RS.StateConflict) as caught:
                RS.commit(self.root, RID, 0, 1, [wdraft(9)])
            self.assertEqual(caught.exception.conflict_evidence, "suppressed")
            self.assert_unchanged(before)
            RS.commit(self.root, RID, 0, 2, [wdraft(2)])
            with self.assertRaises(RS.StateConflict) as caught:
                RS.commit(self.root, RID, 0, 1, [wdraft(9)])
            self.assertNotEqual(caught.exception.conflict_evidence, "suppressed")

    def test_st03_two_writers_same_token(self):
        self.create()
        barrier = threading.Barrier(2)
        results = []

        def writer(n):
            barrier.wait()
            try:
                RS.commit(self.root, RID, 0, 1, [wdraft(n)], "EXECUTING")
                results.append("ok")
            except RS.StateConflict:
                results.append("conflict")

        threads = [threading.Thread(target=writer, args=(n,)) for n in (1, 2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(sorted(results), ["conflict", "ok"])
        snap = RS.load_run(self.root, RID)
        self.assertEqual((snap["revision"], snap["position"]), (1, 2))


def rdraft(delta, n=1):
    """evidence_delta items are free-form: #1391 checks only that it is a list."""
    return draft("repair_attempted", {
        "before_artifact_ref": A, "after_artifact_ref": P, "evidence_delta": delta,
        "resolved_blockers": [], "introduced_blockers": [], "evidence_ref": f"r:{n}"})


def nested(levels, innermost):
    for _ in range(levels - 1):
        innermost = [innermost]
    return innermost


NOT_ROUND_TRIPPED = {"NaN": math.nan, "Infinity": math.inf, "integer keys": {2: "a", 10: "b"}}
FREE_ITEM_LEVEL = 4  # event > payload > evidence_delta > item


class WriteCheckBase(StoreCase):
    def assert_refused(self, outcome, call):
        before = self.files()
        with self.assertRaises(outcome) as caught:
            call()
        self.assert_unchanged(before)
        return caught.exception

    def commit(self, *drafts):
        return RS.commit(self.root, RID, 0, 1, list(drafts))


class WriteCheckTests(WriteCheckBase):
    """What a write accepts is what the next load reads (R-166 / R-167 / R-173)."""

    def test_st54_values_that_do_not_round_trip(self):
        self.create()
        for name, value in NOT_ROUND_TRIPPED.items():
            with self.subTest(value=name):
                self.assert_refused(RS.ValidationRejected, lambda: self.commit(wdraft(1), rdraft([value])))
                self.assertEqual(RS.load_run(self.root, RID)["position"], 1)
        self.assertEqual(self.commit(rdraft([1.5]))["snapshot"]["position"], 2)

    def test_st54a_create_checks_values_before_1391(self):
        for name, value in NOT_ROUND_TRIPPED.items():
            plan = pdraft()
            plan["payload"]["required_verifiers"] = value
            with self.subTest(value=name), mock.patch.object(RS, "finalize_event") as finalize:
                self.assert_refused(RS.ValidationRejected,
                                    lambda: RS.create_run(self.root, RID, dict(BIND), plan))
                finalize.assert_not_called()

    def test_st54b_round_trip_check_on_every_path(self):
        real = canonical_bytes
        for name, damage in (("does not parse", lambda data: data[:-1]),
                             ("re-encodes differently", lambda data: b" " + data)):
            def refused(call, name=name, damage=damage):
                damaged = []

                def encode(value):
                    data = real(value)
                    if damaged or not (isinstance(value, dict) and "event_ref" in value):
                        return data
                    damaged.append(value)  # only the first encoding of the new event
                    return damage(data)

                with self.subTest(damage=name), mock.patch.object(RS, "canonical_bytes", side_effect=encode):
                    self.assert_refused(RS.ValidationRejected, call)

            self.tearDown()
            self.setUp()
            refused(self.create)
            self.create()
            refused(lambda: self.commit(wdraft(1)))
            self.commit(wdraft(1))
            refused(lambda: self.commit(wdraft(2)))  # the token is stale now: conflict recording

    def test_st54c_values_outside_json(self):
        self.create()
        for name, value in {
            "tuple": (1,), "set": {1}, "mixed keys": {1: 1, "a": 1}, "True key": {True: 1},
            "surrogate": chr(0xd800), "surrogate key": {chr(0xd800): 1}, "huge integer": 10**5000,
            "bytes": b"x", "str subclass": type("Text", (str,), {})("x"),
        }.items():
            with self.subTest(value=name):
                self.assert_refused(RS.ValidationRejected, lambda: self.commit(rdraft([value])))

    def test_st54d_accepted_values_are_returned_as_loaded(self):
        self.create()
        delta = [{"b": [1, {"é": "日本"}], "a": 1.5}, -0.0, 1e300, True, None, [], {}, -2**63, 2**63 - 1]
        given = rdraft(delta)
        committed = self.commit(given)["snapshot"]
        self.assertEqual(repr(committed), repr(RS.load_run(self.root, RID)))
        self.assertEqual(committed["events"][-1]["payload"]["evidence_delta"], delta)
        delta[0]["b"].append("later")
        self.assertNotIn("later", committed["events"][-1]["payload"]["evidence_delta"][0]["b"])

    def test_st57_nesting_limit(self):
        self.assertEqual(RS.MAX_EVENT_DEPTH, 12)
        levels = RS.MAX_EVENT_DEPTH - FREE_ITEM_LEVEL + 1
        for innermost in ({}, []):
            with self.subTest(innermost=innermost):
                self.tearDown()
                self.setUp()
                self.create()
                error = self.assert_refused(
                    RS.ValidationRejected,
                    lambda: self.commit(rdraft([nested(levels + 1, innermost)])))
                self.assertIn("MAX_EVENT_DEPTH", str(error))
                committed = self.commit(rdraft([nested(levels, innermost)]))["snapshot"]

                def from_deeper(frames):
                    return from_deeper(frames - 1) if frames else RS.load_run(self.root, RID)

                self.assertEqual(from_deeper(500), committed)

                def one_deeper(doc):
                    doc["transactions"][1]["events"][0]["payload"]["evidence_delta"] = [
                        nested(levels + 1, innermost)]

                self.rewrite(one_deeper)
                error = self.assert_refused(RS.SnapshotInvalid, lambda: RS.load_run(self.root, RID))
                self.assertEqual(error.reason, "encoding")

    def test_st57_very_deep_values(self):
        self.create()
        looped = []
        looped.append(looped)
        for value in (nested(100_000, []), looped):
            self.assert_refused(RS.ValidationRejected, lambda: self.commit(rdraft([value])))

    def test_st64a_integer_range(self):
        def convergence(threads):
            return draft("pr_convergence_recorded", {
                "convergence": {"ci": "pass", "required_reviews": "pass", "blocking_threads": threads,
                                "conflict": False, "scope": "pass"},
                "observed_artifact_ref": A, "evidence_refs": ["c:1"]})

        self.create()
        for value in (rdraft([2**63]), rdraft([-2**63 - 1]), convergence(2**63)):
            self.assert_refused(RS.ValidationRejected, lambda: self.commit(value))
        stored = self.commit(rdraft([2**63 - 1, -2**63, True]), convergence(2**63 - 1))["snapshot"]
        self.assertEqual(stored, RS.load_run(self.root, RID))
        self.assertIs(stored["events"][1]["payload"]["evidence_delta"][2], True)


def count_values(node):
    children = node.values() if isinstance(node, dict) else node if isinstance(node, list) else ()
    return 1 + sum(map(count_values, children))


SHORT_IDS = [chr(code) for code in range(0x20, 0x80) if chr(code) not in '"\\']
SHORT_IDS += [first + second for first in SHORT_IDS for second in SHORT_IDS]


def densest_decision(context, last_seq, state):
    """The terminal Decision draft with the most values within MAX_DECISION_EVENT_BYTES.

    `inputs` is bounded by count, `failure_fingerprints` only by the bytes, so the most
    values come from 1- and 2-character ids. The refs in `inputs` must be registered.
    """
    value = terminal(last_seq, SHORT_IDS[:MAX_INPUT_REFS], state)
    decision = value["payload"]["decision"]
    decision.update(stop_reasons=["OSCILLATION"], verdicts={})
    room = MAX_DECISION_EVENT_BYTES + 1 - len(canonical_bytes(finalize_event(value, context, last_seq + 1)))
    for item in SHORT_IDS:
        room -= len(item) + 3
        if room < 0:
            break
        decision["failure_fingerprints"].append(item)
    return value


class CommitLimitTests(WriteCheckBase):
    """Per-commit limits (R-186) and the early stop of the value walk (R-183)."""

    def envelope(self, drafts, kind="commit", first_seq=2):
        context = {"run_id": RID, "revision": 0, **BIND}
        return {"kind": kind, "events": [
            finalize_event(value, context, seq) for seq, value in enumerate(drafts, first_seq)]}

    def filled(self, events, measure, limit, fill):
        """`events` drafts whose envelope measures exactly `limit`."""
        drafts = [rdraft([], n) for n in range(events)]
        for value in drafts[:-1]:
            value["payload"]["evidence_delta"] = fill(limit // events)
        for _ in range(2):  # the second pass absorbs the change made by a non-empty list
            short = limit - measure(self.envelope(drafts))
            last = drafts[-1]["payload"]["evidence_delta"]
            size = short + (len(last[0]) if last and isinstance(last[0], str) else len(last))
            drafts[-1]["payload"]["evidence_delta"] = fill(size)
        self.assertEqual(measure(self.envelope(drafts)), limit)
        return drafts

    def test_st64_exact_limits_on_commit(self):
        self.assertEqual((RS.MAX_COMMIT_NODES, RS.MAX_COMMIT_BYTES), (8192, 2097152))
        for name, measure, limit, fill in (
            ("nodes", count_values, RS.MAX_COMMIT_NODES, lambda size: [0] * size),
            ("bytes", lambda tx: len(canonical_bytes(tx)), RS.MAX_COMMIT_BYTES, lambda size: ["x" * size]),
        ):
            for events in (1, 5):
                with self.subTest(limit=name, events=events):
                    self.tearDown()
                    self.setUp()
                    self.create()
                    over = self.filled(events, measure, limit + 1, fill)
                    self.assert_refused(RS.SnapshotCapacityExceeded, lambda: self.commit(*over))
                    committed = self.commit(*self.filled(events, measure, limit, fill))["snapshot"]
                    self.assertEqual(RS.load_run(self.root, RID), committed)

    def test_st64d_limits_on_create(self):
        def plan(size):
            return pdraft("x" * size)

        size = RS.MAX_COMMIT_BYTES + 1 - len(canonical_bytes(self.envelope([plan(1)], "create", 1)))
        self.assert_refused(RS.SnapshotCapacityExceeded,
                            lambda: RS.create_run(self.root, RID, dict(BIND), plan(size + 1)))
        many = pdraft()
        many["payload"]["required_verifiers"] = [f"v{n}" for n in range(RS.MAX_COMMIT_NODES + 1)]
        with mock.patch.object(RS, "finalize_event") as finalize:
            self.assert_refused(RS.SnapshotCapacityExceeded,
                                lambda: RS.create_run(self.root, RID, dict(BIND), many))
            finalize.assert_not_called()
        created = RS.create_run(self.root, RID, dict(BIND), plan(size))["snapshot"]
        self.assertEqual(RS.load_run(self.root, RID), created)

    def test_st64b_largest_decisions_and_known_events_fit(self):
        from fixtures.decision_event_worst_case import worst_case_event
        from test_incremental import recorded_streams

        context = {**BIND, "run_id": "RUN-A", "revision": 0, "source_sha": "3" * 7}
        densest = finalize_event(densest_decision(context, 1, "VERIFYING"), context, 2)
        self.assertEqual(count_values({"kind": "commit", "events": [densest]}), 5349)
        largest = worst_case_event("HUMAN_ESCALATED", artifact=True, input_count=MAX_INPUT_REFS)
        self.assertEqual(len(canonical_bytes(largest)), MAX_DECISION_EVENT_BYTES)
        events = [densest, largest]
        for stream in recorded_streams():
            try:
                events += validate_stream(stream)
            except (ValueError, TypeError):
                continue
        self.assertGreater(len(events), 100)
        for event in events:
            RS._check_values(event)
            RS._check_envelope({"kind": "commit", "events": [event]})

    def test_st64b_densest_decision_commits(self):
        self.to_verifying()
        snap = RS.commit(self.root, RID, 2, 3, [draft("blockers_observed", {
            "observed_artifact_ref": A, "blockers": [], "evidence_refs": SHORT_IDS[:MAX_INPUT_REFS],
        })])["snapshot"]
        context = {"run_id": RID, "revision": 2, **BIND}
        value = densest_decision(context, self.last_seq(snap), "VERIFYING")
        self.assertTrue(RS.commit(self.root, RID, 2, 4, [value])["snapshot"]["terminal"])

    def test_st64c_limits_are_not_checked_on_load(self):
        self.create()
        stored = json.loads(self.path(".json").read_bytes())["transactions"]
        for delta in ([0] * RS.MAX_COMMIT_NODES, ["x" * RS.MAX_COMMIT_BYTES]):
            self.path(".json").write_bytes(
                RS._encode_snapshot(RID, stored + [self.envelope([rdraft(delta)])]))
            self.assertEqual(RS.load_run(self.root, RID)["position"], 2)

    def test_st62a_walk_stops_early(self):
        self.create()
        shared = []
        for _ in range(RS.MAX_EVENT_DEPTH - FREE_ITEM_LEVEL):
            shared = [shared] * 8
        text = "x" * 300_000
        looped = []
        looped.append(looped)
        half = RS.MAX_COMMIT_NODES // 2
        cases = {
            "shared lists": (RS.SnapshotCapacityExceeded, [rdraft([shared])]),
            "shared text": (RS.SnapshotCapacityExceeded, [rdraft([text] * 10)]),
            "shared key": (RS.SnapshotCapacityExceeded, [rdraft([{text: 0}] * 10)]),
            "values over two drafts": (RS.SnapshotCapacityExceeded, [rdraft([0] * half, n) for n in (1, 2)]),
            "text over two drafts": (RS.SnapshotCapacityExceeded, [rdraft([text] * 4, n) for n in (1, 2)]),
            "list in itself": (RS.ValidationRejected, [rdraft([looped])]),
        }
        for name, (outcome, drafts) in cases.items():
            seen = {"values": 0, "calls": []}
            real_enter, real_members = RS._enter, RS._members
            spies = [mock.patch.object(RS, name_, side_effect=lambda *a, name_=name_, **k: seen["calls"].append(name_))
                     for name_ in ("canonical_bytes", "finalize_event", "validate_append")]

            def enter(*args, **kwargs):
                view = real_enter(*args, **kwargs)
                for spy in spies:  # the strict load itself encodes and validates
                    spy.start()
                return view

            def members(node):
                for member in real_members(node):
                    seen["values"] += 1
                    yield member

            with self.subTest(case=name), mock.patch.object(RS, "_enter", side_effect=enter), \
                    mock.patch.object(RS, "_members", side_effect=members):
                try:
                    error = self.assert_refused(outcome, lambda: self.commit(*drafts))
                finally:
                    for spy in spies:
                        spy.stop()
                self.assertEqual(seen["calls"], [])
                self.assertLessEqual(seen["values"], RS.MAX_COMMIT_NODES + 1)
                if outcome is RS.ValidationRejected:
                    self.assertIn("MAX_EVENT_DEPTH", str(error))

    def test_st62b_shared_object_within_the_limits(self):
        self.create()
        shared = {"a": [1]}
        event = self.commit(rdraft([shared, shared]))["snapshot"]["events"][-1]
        first, second = event["payload"]["evidence_delta"]
        self.assertEqual((first, second), (shared, shared))
        self.assertIsNot(first, second)


HUGE = 10**5000
LONE_SURROGATE = chr(0xd800)
STATE_NAMES = {
    "PLANNING", "PLAN_VERIFYING", "EXECUTING", "VERIFYING", "DIAGNOSING", "REPAIRING",
    "REPLANNING", "PR_CONVERGING", "WAITING_HUMAN", "WAITING_EXTERNAL",
}
INVALID_TRANSITIONS = {
    "list": ["EXECUTING"], "object": {"to": "EXECUTING"}, "integer": 1,
    "surrogate": LONE_SURROGATE, "unknown name": "DONE",
}


class ArgumentTests(WriteCheckBase):
    """Every argument value ends in a declared outcome (R-182 / R-193 / R-194)."""

    def test_st62_huge_tokens(self):
        self.create()
        for token in ((HUGE, 1), (0, HUGE), (HUGE, HUGE)):
            error = self.assert_refused(RS.InvalidExpectedRevision,
                                        lambda: RS.commit(self.root, RID, *token, [wdraft(1)]))
            self.assertNotRegex(str(error), r"\d")

    def test_st65_st65a_transition_values(self):
        self.create()
        self.commit(wdraft(1))
        for position, token in ((2, "current"), (1, "stale")):
            for name, value in INVALID_TRANSITIONS.items():
                with self.subTest(transition=name, token=token):
                    self.assert_refused(
                        RS.ValidationRejected,
                        lambda: RS.commit(self.root, RID, 0, position, [wdraft(2)], value))

    def test_st65_state_names(self):
        self.assertEqual(RS.LIFECYCLE_STATES, STATE_NAMES)
        for name in sorted(STATE_NAMES):
            with self.subTest(transition=name):
                self.tearDown()
                self.setUp()
                self.create()
                self.commit(wdraft(1))
                with self.assertRaises(RS.StateConflict):  # a known name reaches the token
                    RS.commit(self.root, RID, 0, 1, [], name)
                call = lambda: RS.commit(self.root, RID, 0, 2, [], name)
                if name in ("EXECUTING", "REPLANNING"):
                    self.assertEqual(call()["snapshot"]["lifecycle_state"], name)
                else:
                    self.assert_refused(RS.ValidationRejected, call)

    def test_st65_binding_values(self):
        invalid = {"huge integer": HUGE, "2**63": 2**63, "list": [S], "surrogate": LONE_SURROGATE}

        def create(source):
            return RS.create_run(self.root, RID, {**BIND, "source_sha": source}, pdraft())

        for name, value in invalid.items():
            with self.subTest(binding=name):
                self.assert_refused(RS.ValidationRejected, lambda: create(value))
        create(1234567)
        self.commit(wdraft(1)) and RS.commit(self.root, RID, 0, 2, [wdraft(2)], "REPLANNING")

        def rebind(source):
            return RS.commit(self.root, RID, 1, 3, [pdraft("plan:b2")], rebinding={"source_sha": source})

        for name, value in invalid.items():
            with self.subTest(rebinding=name):
                self.assert_refused(RS.ValidationRejected, lambda: rebind(value))
        rebind(7654321)
        RS.load_run(self.root, RID)

    def test_st62a_rebinding_shares_the_request_budget(self):
        self.create()
        self.commit(wdraft(1)) and RS.commit(self.root, RID, 0, 2, [wdraft(2)], "REPLANNING")
        text = "x" * (RS.MAX_COMMIT_BYTES // 2)
        with mock.patch.object(RS, "finalize_event") as finalize:
            self.assert_refused(RS.SnapshotCapacityExceeded, lambda: RS.commit(
                self.root, RID, 1, 3, [pdraft(text)], rebinding={"source_sha": text}))
            finalize.assert_not_called()

    def test_st66_halt_reason(self):
        for reason in (["CALLER_STOP"], {"reason": "CALLER_STOP"}, "UNREADABLE"):
            with self.subTest(reason=reason):
                self.assert_refused(RS.ValidationRejected,
                                    lambda: RS.halt_run(self.root, RID, reason, None))

    def halted_reason(self):
        with self.assertRaises(RS.RunHalted) as caught:
            RS.load_run(self.root, RID)
        return caught.exception.reason

    def test_st66a_halt_evidence_values(self):
        shared = []
        for _ in range(5):  # 37,449 values within nesting 6
            shared = [shared] * 8
        invalid = {
            "nesting": nested(RS.MAX_EVENT_DEPTH + 1, []), "NaN": math.nan, "surrogate": LONE_SURROGATE,
            "integer": 2**63, "set": {1}, "shared references": shared,
            "text": "x" * (RS.MAX_COMMIT_BYTES + 1),
        }
        for name, evidence in invalid.items():
            with self.subTest(evidence=name):
                self.tearDown()
                self.setUp()
                self.assert_refused(RS.ValidationRejected,
                                    lambda: RS.halt_run(self.root, RID, "RUN_MISSING", evidence))
                RS.halt_run(self.root, RID, "RUN_MISSING", None)
                self.assertEqual(self.halted_reason(), "RUN_MISSING")
        self.tearDown()
        self.setUp()
        RS.halt_run(self.root, RID, "CALLER_STOP", nested(RS.MAX_EVENT_DEPTH, []))
        self.assertEqual(self.halted_reason(), "CALLER_STOP")

    def test_st66b_halt_evidence_bytes_after_encoding(self):
        size = RS.MAX_COMMIT_BYTES - len(canonical_bytes(""))
        for evidence in ("x" * (size + 1), "\x01" * 1_500_000):
            self.assertLessEqual(len(evidence), RS.MAX_COMMIT_BYTES)
            self.assert_refused(RS.ValidationRejected,
                                lambda: RS.halt_run(self.root, RID, "CALLER_STOP", evidence))
        RS.halt_run(self.root, RID, "CALLER_STOP", "x" * size)
        self.assertEqual(self.halted_reason(), "CALLER_STOP")


class TransitionTests(StoreCase):
    def test_st27_st28_st08_10_unsupported_edges(self):
        self.create()
        before = self.files()
        for target in ("REPAIRING", "WAITING_HUMAN", "WAITING_EXTERNAL", "BLOCKED",
                       "NO_PROGRESS", "MERGE_READY", "PLANNING", "PLAN_VERIFYING", 5):
            with self.subTest(target=target), self.assertRaises(RS.ValidationRejected):
                RS.commit(self.root, RID, 0, 1, [wdraft(1)], target)
        self.assert_unchanged(before)
        RS.commit(self.root, RID, 0, 1, [wdraft(1)], "EXECUTING")
        with self.assertRaises(RS.ValidationRejected):
            RS.commit(self.root, RID, 1, 2, [wdraft(2)], "REPAIRING")  # ST-27

    def test_st36_st36a_decision_bound_edge_needs_decision(self):
        self.to_verifying()
        with self.assertRaises(RS.ValidationRejected):
            RS.commit(self.root, RID, 2, 3, [wdraft(5)], "PR_CONVERGING")

    def test_st35c_table_cells_commit(self):
        cases = [
            ("VERIFYING", "continue", "PR_CONVERGING"),
            ("VERIFYING", "repair", "DIAGNOSING"),
        ]
        for state, action, target in cases:
            with self.subTest(action=action):
                self.tearDown()
                self.setUp()
                snap = self.to_verifying()
                snap = RS.commit(self.root, RID, 2, 3,
                                 [ddraft(self.last_seq(snap), ["v1"], state, action)], target)["snapshot"]
                self.assertEqual(snap["lifecycle_state"], target)
        # DIAGNOSING -> REPAIRING / REPLANNING, PR_CONVERGING continue (no transition) / repair
        for action, target in (("repair", "REPAIRING"), ("replan", "REPLANNING")):
            with self.subTest(diagnosing=action):
                self.tearDown()
                self.setUp()
                snap = self.to_verifying()
                snap = RS.commit(self.root, RID, 2, 3, [ddraft(5, ["v1"], "VERIFYING", "repair")],
                                 "DIAGNOSING")["snapshot"]
                snap = RS.commit(self.root, RID, 3, 4, [vdraft("v2", "fail")])["snapshot"]
                snap = RS.commit(self.root, RID, 3, 5,
                                 [ddraft(self.last_seq(snap), ["v2"], "DIAGNOSING", action)],
                                 target)["snapshot"]
                self.assertEqual(snap["lifecycle_state"], target)
        for action, target in (("continue", None), ("repair", "REPAIRING")):
            with self.subTest(pr=action):
                self.tearDown()
                self.setUp()
                snap = self.to_verifying()
                RS.commit(self.root, RID, 2, 3, [ddraft(5, ["v1"], "VERIFYING", "continue")],
                          "PR_CONVERGING")
                snap = RS.commit(self.root, RID, 3, 4, [vdraft("v2")])["snapshot"]
                snap = RS.commit(self.root, RID, 3, 5,
                                 [ddraft(self.last_seq(snap), ["v2"], "PR_CONVERGING", action)],
                                 target)["snapshot"]
                self.assertEqual(snap["lifecycle_state"], target or "PR_CONVERGING")

    def test_decision_with_unrelated_trailing_event_is_rejected(self):
        snap = self.to_verifying()
        before = self.files()
        decision = ddraft(self.last_seq(snap), ["v1"], "VERIFYING", "continue")
        with self.assertRaises(RS.ValidationRejected):
            RS.commit(self.root, RID, 2, 3, [decision, wdraft(2)], "PR_CONVERGING")
        self.assert_unchanged(before)

    def test_st35_st35a_st35b_wrong_derived_transition(self):
        snap = self.to_verifying()
        before = self.files()
        cases = [
            ([ddraft(5, ["v1"], "VERIFYING", "continue")], "DIAGNOSING"),   # ST-35
            ([ddraft(5, ["v1"], "VERIFYING", "continue")], None),           # table says transition
            ([ddraft(5, ["v1"], "VERIFYING", "replan")], None),             # ST-35b
            ([ddraft(5, ["v1"], "VERIFYING", "stop")], None),               # stop must be terminal
        ]
        for drafts, target in cases:
            with self.subTest(target=target, action=drafts[0]["payload"]["decision"]["action"]):
                with self.assertRaises(RS.ValidationRejected):
                    RS.commit(self.root, RID, 2, 3, drafts, target)
        self.assert_unchanged(before)
        RS.commit(self.root, RID, 2, 3, [ddraft(5, ["v1"], "VERIFYING", "continue")], "PR_CONVERGING")
        snap = RS.commit(self.root, RID, 3, 4, [vdraft("v2")])["snapshot"]
        with self.assertRaises(RS.ValidationRejected):  # ST-35a
            RS.commit(self.root, RID, 3, 5,
                      [ddraft(self.last_seq(snap), ["v2"], "PR_CONVERGING", "continue")],
                      "REPAIRING")

    def test_st33_st45_decided_in_state(self):
        self.to_verifying()
        before = self.files()
        for state in ("DIAGNOSING", "PR_CONVERGING", "EXECUTING", "PLAN_VERIFYING"):
            for value in (ddraft(5, ["v1"], state, "repair"), terminal(5, ["v1"], state)):
                with self.subTest(state=state), self.assertRaises(RS.ValidationRejected):
                    RS.commit(self.root, RID, 2, 3, [value])
        self.assert_unchanged(before)

    def test_st45_decision_outside_decision_states(self):
        self.create()
        RS.commit(self.root, RID, 0, 1, [wdraft(1)], "EXECUTING")
        with self.assertRaises(RS.ValidationRejected):
            RS.commit(self.root, RID, 1, 2, [terminal(3, ["w:1"], "EXECUTING")])

    def test_st34_st34a_st46_input_freshness(self):
        self.to_verifying()
        before = self.files()
        with self.assertRaises(RS.ValidationRejected):  # ST-34a
            RS.commit(self.root, RID, 2, 3, [vdraft("v2", "fail"), ddraft(6, ["v2"], "VERIFYING", "repair")],
                      "DIAGNOSING")
        self.assert_unchanged(before)
        with self.assertRaises(RS.StateConflict):  # ST-46: a stale writer's conflict lands first
            RS.commit(self.root, RID, 1, 2, [wdraft(9)])
        before = self.files()
        with self.assertRaises(RS.ValidationRejected):  # ST-34
            RS.commit(self.root, RID, 2, 3, [ddraft(5, ["v1"], "VERIFYING", "repair")], "DIAGNOSING")
        self.assert_unchanged(before)

    def test_st37_two_decisions(self):
        self.to_verifying()
        with self.assertRaises(RS.ValidationRejected):
            RS.commit(self.root, RID, 2, 3, [ddraft(5, ["v1"], "VERIFYING", "repair"),
                                             terminal(6, ["v1"], "VERIFYING")])

    def test_st23a_st23b_st23c_st24_st05a_terminal(self):
        self.to_verifying()
        before = self.files()
        with self.assertRaises(RS.ValidationRejected):  # ST-23a
            RS.commit(self.root, RID, 2, 3, [terminal(5, ["v1"], "VERIFYING")], "DIAGNOSING")
        with self.assertRaises(RS.ValidationRejected):  # ST-23c
            RS.commit(self.root, RID, 2, 3, [terminal(5, ["v1"], "VERIFYING"), wdraft(7)])
        self.assert_unchanged(before)
        snap = RS.commit(self.root, RID, 2, 3, [terminal(5, ["v1"], "VERIFYING")])["snapshot"]
        self.assertEqual((snap["revision"], snap["position"], snap["terminal"]), (2, 4, True))  # ST-23b
        before = self.files()
        for token in ((2, 4), (2, 3)):  # ST-24 / ST-05a
            with self.subTest(token=token), self.assertRaises(RS.RunTerminal):
                RS.commit(self.root, RID, *token, [wdraft(8)])
        self.assert_unchanged(before)


class RebindingTests(StoreCase):
    def to_replanning(self):
        self.create()
        return RS.commit(self.root, RID, 0, 1, [wdraft(1)], "REPLANNING")["snapshot"]

    def test_st43_st43b_rebinding_in_replanning(self):
        self.to_replanning()
        new = {"plan_hash": P2, "source_sha": S2}
        snap = RS.commit(self.root, RID, 1, 2, [pdraft("plan:bound2"), wdraft(2)], "PLAN_VERIFYING",
                         rebinding=new)["snapshot"]
        tail = snap["events"][-3:]
        self.assertTrue(all((e["plan_hash"], e["source_sha"]) == (P2, S2) for e in tail))
        self.assertEqual(snap["binding"], {**BIND, **new})
        self.assertEqual(RS.load_run(self.root, RID), snap)
        validate_stream(snap["events"])
        self.assertNotEqual(project_run_evidence(snap["events"], H)["evidence_status"], "invalid")
        snap = RS.commit(self.root, RID, 2, 3, [wdraft(3)], "EXECUTING")["snapshot"]
        self.assertEqual(snap["events"][-1]["plan_hash"], P2)

    def test_st06_st07_st43a_rejections(self):
        self.create()
        before = self.files()
        with self.assertRaises(RS.ValidationRejected):  # ST-07 outside REPLANNING
            RS.commit(self.root, RID, 0, 1, [pdraft("plan:b2")], rebinding={"plan_hash": P2})
        with self.assertRaises(RS.ValidationRejected):  # plan_contract_bound without rebinding
            RS.commit(self.root, RID, 0, 1, [pdraft("plan:b2")])
        self.assert_unchanged(before)
        RS.commit(self.root, RID, 0, 1, [wdraft(1)], "REPLANNING")
        before = self.files()
        cases = [
            ([pdraft("plan:b2")], {"harness_manifest_ref": P2}),         # ST-06
            ([wdraft(2)], {"plan_hash": P2}),                              # rebinding without bound draft
            ([wdraft(2), pdraft("plan:b2")], {"plan_hash": P2}),          # bound draft not first
            ([pdraft("plan:b2")], {"plan_hash": P2, "extra": 1}),          # unknown key
            ([pdraft("plan:b2")], "nope"),
        ]
        for drafts, rebinding in cases:
            with self.subTest(rebinding=rebinding), self.assertRaises(RS.ValidationRejected):
                RS.commit(self.root, RID, 1, 2, drafts, rebinding=rebinding)
        self.assert_unchanged(before)
        RS.commit(self.root, RID, 1, 2, [pdraft("plan:b2")], rebinding={"plan_hash": P2})
        with self.assertRaises(RS.ValidationRejected):  # second re-binding in one visit
            RS.commit(self.root, RID, 1, 3, [pdraft("plan:b3")], rebinding={"plan_hash": P})

    def assert_contract_bound_at(self, snap, seq):
        """From PLAN_VERIFYING, a Decision is accepted only with contract_bound_seq == seq."""
        revision, position = snap["revision"], snap["position"]
        self.assertEqual(RS.load_run(self.root, RID), snap)
        RS.commit(self.root, RID, revision, position, [wdraft(8)], "EXECUTING")
        snap = RS.commit(self.root, RID, revision + 1, position + 1, [vdraft("v8")], "VERIFYING")["snapshot"]
        for bound_seq in (1, 4):
            value = ddraft(self.last_seq(snap), ["v8"], "VERIFYING", "stop", "BLOCKED", bound_seq)
            if bound_seq != seq:
                with self.assertRaisesRegex(RS.ValidationRejected, "contract_bound_seq"):
                    RS.commit(self.root, RID, revision + 2, position + 2, [value])
        value = ddraft(self.last_seq(snap), ["v8"], "VERIFYING", "stop", "BLOCKED", seq)
        self.assertTrue(RS.commit(self.root, RID, revision + 2, position + 2, [value])["snapshot"]["terminal"])

    def test_st53e_exit_without_a_new_bound_keeps_the_contract(self):
        self.to_replanning()
        snap = RS.commit(self.root, RID, 1, 2, [wdraft(2)], "PLAN_VERIFYING")["snapshot"]
        self.assertEqual(snap["binding"], BIND)
        self.assert_contract_bound_at(snap, 1)

    def test_st53e_empty_rebinding_starts_a_new_segment(self):
        self.to_replanning()
        before = self.files()
        for drafts in ([wdraft(2)], []):
            with self.assertRaises(RS.ValidationRejected):
                RS.commit(self.root, RID, 1, 2, drafts, "PLAN_VERIFYING", rebinding={})
        self.assert_unchanged(before)
        snap = RS.commit(self.root, RID, 1, 2, [pdraft("plan:b2")], rebinding={})["snapshot"]
        self.assertEqual(snap["binding"], BIND)
        with self.assertRaises(RS.ValidationRejected):  # the visit's one rebind is used
            RS.commit(self.root, RID, 1, 3, [pdraft("plan:b3")], rebinding={})
        snap = RS.commit(self.root, RID, 1, 3, [], "PLAN_VERIFYING")["snapshot"]
        self.assert_contract_bound_at(snap, 4)


class StrictLoadTests(StoreCase):
    def setUp(self):
        super().setUp()
        snap = self.to_verifying()
        self.snap = snap

    def assert_invalid(self):
        with self.assertRaises(RS.SnapshotInvalid):
            RS.load_run(self.root, RID)

    def test_st12_st28i_snapshot_ref_and_corruption(self):
        self.rewrite(lambda d: d["transactions"][1]["events"][0]["payload"].update(evidence_ref="w:x"),
                     recompute=False)
        self.assert_invalid()

    def test_st13_event_tamper(self):
        self.rewrite(lambda d: d["transactions"][1]["events"][0]["payload"].update(evidence_ref="w:x"))
        self.assert_invalid()

    def test_st14_st14a_st15_bytes(self):
        raw = self.path(".json").read_bytes()
        for bad in (
            raw[:-1] + b',"run_id":"RUN-T1"}',
            raw.replace(b'"schema_version":"3"', b'"schema_version":"4"'),
            b"\xff" + raw,
            raw.replace(b'"revision":0', b'"revision":NaN', 1),
            raw.replace(b'"revision":0', b'"revision":Infinity', 1),
        ):
            with self.subTest(bad=bad[:40]):
                self.path(".json").write_bytes(bad)
                self.assert_invalid()

    def test_st53c_unsupported_metadata_is_not_replaced(self):
        original = self.path(".json").read_bytes()
        for change in ({"schema_version": "2"}, {"schema_version": "4"}, {"schema_version": 3},
                       {"schema_version": None}, {"validator_ref": "run-event-validator/2"}):
            with self.subTest(change=change):
                self.rewrite(lambda doc: doc.update(change))
                before = self.files()
                self.assert_invalid()
                for revision, position in ((2, 3), (0, 1)):
                    with self.assertRaises(RS.SnapshotInvalid):
                        RS.commit(self.root, RID, revision, position, [wdraft(2)])
                self.assert_unchanged(before)
                self.path(".json").write_bytes(original)

    def test_strict_load_rejects_invalid_scalar_shapes(self):
        self.rewrite(lambda doc: doc["transactions"][0].update(kind=[]))
        self.assert_invalid()
        self.rewrite(lambda doc: doc["transactions"][0].update(kind="create"))
        self.rewrite(lambda doc: doc["transactions"][0]["events"][0].update(event_type=[]))
        self.assert_invalid()

    def test_strict_load_rejects_unpaired_unicode_surrogate(self):
        data = self.path(".json").read_bytes()
        self.path(".json").write_bytes(data.replace(b'"revision":0', b'"revision":"\\ud800"', 1))
        self.assert_invalid()

    def test_non_canonical_encoding_with_valid_ref(self):
        doc = json.loads(self.path(".json").read_bytes())
        self.path(".json").write_text(json.dumps(doc, indent=1, sort_keys=True), encoding="utf-8")
        self.assert_invalid()

    def test_st16a_run_id_mismatch(self):
        self.rewrite(lambda d: d.update(run_id="RUN-T2"))
        self.assert_invalid()

    def test_st17_snapshot_symlink(self):
        target = pathlib.Path(self.root) / "elsewhere.json"
        self.path(".json").rename(target)
        self.path(".json").symlink_to(target)
        self.assert_invalid()

    def test_st28c_st41_unknown_keys(self):
        mutations = [
            lambda d: d.update(state="EXECUTING"),
            lambda d: d.update(generation=3),
            lambda d: d["transactions"][1].update(revision=1),
            lambda d: d["transactions"][1]["events"][0].update(kind="commit"),
        ]
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                original = self.path(".json").read_bytes()
                self.rewrite(mutate)
                self.assert_invalid()
                self.path(".json").write_bytes(original)

    def test_st28e_st44a_envelope_structure(self):
        def first_not_create(d):
            d["transactions"][0]["kind"] = "commit"

        def unknown_kind(d):
            d["transactions"][1]["kind"] = "batch"

        def empty_envelope(d):
            d["transactions"].append({"kind": "commit", "events": []})

        def transition_not_last(d):
            tx = d["transactions"][1]["events"]
            tx[0], tx[1] = tx[1], tx[0]

        def merge_envelopes(d):
            tx = d["transactions"]
            tx[1]["events"] += tx[2]["events"]
            del tx[2]

        for mutate in (first_not_create, unknown_kind, empty_envelope, transition_not_last, merge_envelopes):
            with self.subTest(mutate=mutate.__name__):
                original = self.path(".json").read_bytes()
                self.rewrite(mutate)
                self.assert_invalid()
                self.path(".json").write_bytes(original)

    def _restream(self, edit):
        """Rebuild events with fresh seq/event_ref after `edit` (a consistent forgery)."""
        doc = json.loads(self.path(".json").read_bytes())
        edit(doc["transactions"])
        seq = 0
        for tx in doc["transactions"]:
            for i, event in enumerate(tx["events"]):
                seq += 1
                event["event_seq"] = seq
                body = {k: v for k, v in event.items() if k != "event_ref"}
                event["event_ref"] = digest(body)
        self.path(".json").write_bytes(RS._encode_snapshot(RID, doc["transactions"]))

    def test_st28f_st28g_st08_fold(self):
        def wrong_revision(txs):
            txs[1]["events"][0]["revision"] = 1

        def bad_edge(txs):
            txs[1]["events"][-1]["payload"]["to_state"] = "REPAIRING"

        def blocked(txs):
            txs[1]["events"][-1]["payload"]["to_state"] = "BLOCKED"

        def from_mismatch(txs):
            txs[1]["events"][-1]["payload"]["from_state"] = "EXECUTING"

        for edit in (wrong_revision, bad_edge, blocked, from_mismatch):
            with self.subTest(edit=edit.__name__):
                original = self.path(".json").read_bytes()
                self._restream(edit)
                self.assert_invalid()
                self.path(".json").write_bytes(original)

    def test_st28k_conflict_consistency(self):
        with self.assertRaises(RS.StateConflict):
            RS.commit(self.root, RID, 1, 2, [wdraft(9)])

        def payload(**kw):
            def edit(txs):
                txs[-1]["events"][0]["payload"].update(kw)
            return edit

        for edit in (payload(actual_revision=1), payload(actual_position=2),
                     payload(expected_revision=2, expected_position=3)):
            with self.subTest(edit=edit):
                original = self.path(".json").read_bytes()
                self._restream(edit)
                self.assert_invalid()
                self.path(".json").write_bytes(original)
        RS.load_run(self.root, RID)

    def test_st38_st51_decision_rechecked_on_load(self):
        RS.commit(self.root, RID, 2, 3, [ddraft(5, ["v1"], "VERIFYING", "repair")], "DIAGNOSING")

        def decided_elsewhere(txs):
            txs[-1]["events"][0]["payload"]["decision"]["decided_in_state"] = "PR_CONVERGING"

        def wrong_derived(txs):
            txs[-1]["events"][-1]["payload"]["to_state"] = "PR_CONVERGING"

        for edit in (decided_elsewhere, wrong_derived):
            with self.subTest(edit=edit.__name__):
                original = self.path(".json").read_bytes()
                self._restream(edit)
                with self.assertRaises(RS.SnapshotInvalid) as caught:
                    RS.load_run(self.root, RID)
                self.assertEqual(RS.outcome_class(caught.exception), "stop")
                self.path(".json").write_bytes(original)

    def test_st28d_binding_drift(self):
        def drift(txs):
            txs[2]["events"][0]["plan_hash"] = P2
            txs[2]["events"][1]["plan_hash"] = P2

        self._restream(drift)
        self.assert_invalid()


class MarkerTests(StoreCase):
    def test_st48_st48b_halt_blocks_everything(self):
        RS.halt_run(self.root, RID, "RUN_MISSING", "deleted")
        for call in (
            lambda: RS.create_run(self.root, RID, dict(BIND), pdraft()),
            lambda: RS.load_run(self.root, RID),
            lambda: RS.commit(self.root, RID, 0, 1, [wdraft(1)]),
        ):
            with self.assertRaises(RS.RunHalted) as caught:
                call()
            self.assertEqual(caught.exception.reason, "RUN_MISSING")
        self.assertFalse(self.path(".json").exists())

    def test_st48d_halt_keeps_first_marker(self):
        self.create()
        RS.halt_run(self.root, RID, "CALLER_STOP", "first")
        RS.halt_run(self.root, RID, "RUN_MISSING", "second")
        marker = json.loads(self.path(".halt").read_bytes())
        self.assertEqual((marker["reason"], marker["evidence"]), ("CALLER_STOP", "first"))
        self.assertEqual(set(marker), {"schema_version", "run_id", "reason", "evidence"})

    def test_st48d_concurrent_halts_keep_one_complete_marker(self):
        self.create()
        barrier = threading.Barrier(2)
        requests = (("CALLER_STOP", "first"), ("RUN_MISSING", "second"))

        def halt(request):
            barrier.wait(timeout=5)
            return RS.halt_run(self.root, RID, *request)

        with ThreadPoolExecutor(max_workers=2) as workers:
            futures = [workers.submit(halt, request) for request in requests]
            for future in futures:
                future.result(timeout=10)
        marker = json.loads(self.path(".halt").read_bytes())
        self.assertIn((marker["reason"], marker["evidence"]), requests)
        before = self.path(".halt").read_bytes()
        for request in requests:
            RS.halt_run(self.root, RID, *request)
        self.assertEqual(self.path(".halt").read_bytes(), before)

    def test_st48e_unreadable_markers(self):
        self.create()
        cases = {
            "corrupt": lambda: self.path(".halt").write_bytes(b"{"),
            "dangling": lambda: self.path(".halt").symlink_to(pathlib.Path(self.root) / "missing"),
            "tmp-only": lambda: self.path(".halt.tmp").write_bytes(b""),
        }
        for name, make in cases.items():
            with self.subTest(name=name):
                make()
                with self.assertRaises(RS.RunHalted) as caught:
                    RS.load_run(self.root, RID)
                self.assertEqual(caught.exception.reason, "UNREADABLE")
                for suffix in (".halt", ".halt.tmp"):
                    if os.path.lexists(self.path(suffix)):
                        os.unlink(self.path(suffix))

    def test_malformed_markers_fail_closed(self):
        self.create()
        deep_json = b"[" * 2000 + b"]" * 2000
        for suffix, raw, reason in (
            (".halt", b'{"reason":[]}', "UNREADABLE"),
            (".halt", deep_json, "UNREADABLE"),
            (".pending", deep_json, "DURABILITY_UNKNOWN"),
        ):
            with self.subTest(suffix=suffix, reason=reason):
                self.path(suffix).write_bytes(raw)
                with self.assertRaises(RS.RunHalted) as result:
                    RS.load_run(self.root, RID)
                self.assertEqual(result.exception.reason, reason)
                self.path(suffix).unlink()

    def test_st48g_halt_validation(self):
        with self.assertRaises(RS.ValidationRejected):
            RS.halt_run(self.root, RID, "WHATEVER", "x")
        os.chmod(self.root, 0o500)
        with self.assertRaises(RS.RuntimeUnwritable):
            RS.halt_run(self.root, RID, "CALLER_STOP", "x")

    def test_st48j_st48k_halt_with_pending(self):
        self.create()
        self.path(".pending").write_bytes(b"{}")
        RS.halt_run(self.root, RID, "CALLER_STOP", "x")
        self.assertTrue(self.path(".pending").exists())
        with self.assertRaises(RS.RunHalted) as caught:
            RS.load_run(self.root, RID)
        self.assertEqual(caught.exception.reason, "CALLER_STOP")
        self.assertTrue(self.path(".pending").exists())

    def test_st48i_st48h_unhalt_procedure(self):
        self.create()
        self.path(".pending").write_bytes(b"not json")
        with self.assertRaises(RS.RunHalted):
            RS.load_run(self.root, RID)
        os.unlink(self.path(".halt"))
        with self.assertRaises(RS.RunHalted):  # only the halt marker removed
            RS.load_run(self.root, RID)
        os.unlink(self.path(".halt"))
        os.unlink(self.path(".pending"))
        RS.load_run(self.root, RID)

    def test_st18f_pending_without_snapshot(self):
        self.path(".pending").write_bytes(canonical_bytes(
            {"run_id": RID, "old_snapshot_ref": P, "new_snapshot_ref": P2}))
        with self.assertRaises(RS.RunHalted) as caught:
            RS.load_run(self.root, RID)
        self.assertEqual(caught.exception.reason, "DURABILITY_UNKNOWN")

    def test_st19d_pending_symlink(self):
        self.create()
        self.path(".pending").symlink_to(self.path(".json"))
        with self.assertRaises(RS.RunHalted):
            RS.load_run(self.root, RID)

    def test_st40_unexpected_prefix_file(self):
        self.create()
        self.path(".json.ab12cd").write_bytes(b"")
        (pathlib.Path(self.root) / "RUN-T2.json.zz").write_bytes(b"")
        with self.assertRaises(RS.SnapshotInvalid):
            RS.load_run(self.root, RID)
        RS.halt_run(self.root, RID, "CALLER_STOP", "x")
        self.assertTrue(self.path(".halt").exists())

    def test_st20_stale_temp(self):
        self.create()
        self.path(".json.tmp").write_bytes(b"garbage")
        snap = RS.commit(self.root, RID, 0, 1, [wdraft(1)])["snapshot"]
        self.assertEqual(snap["position"], 2)
        self.assertFalse(self.path(".json.tmp").exists())


class FaultTests(StoreCase):
    def crash_at(self, label):
        def fault(name):
            if name == label:
                raise Crash(name)
        return mock.patch.object(RS, "_fault", side_effect=fault)

    def outcome(self):
        try:
            return RS.load_run(self.root, RID)["position"]
        except RS.RunHalted as exc:
            return exc.reason
        except RS.RunNotFound:
            return "not-found"

    def test_fault_matrix_commit(self):
        expected = {
            "after-temp-flush": 1, "after-pending-tmp": 1, "after-pending-replace": 1,
            "after-pending-dir-flush": 1, "before-replace": 1,
            "after-replace": "DURABILITY_UNKNOWN", "after-step14": "DURABILITY_UNKNOWN",
            "after-pending-removal": 2, "after-pending-removal-flush": 2,
        }
        for label, want in expected.items():
            with self.subTest(label=label):
                self.tearDown()
                self.setUp()
                self.create()
                with self.crash_at(label), self.assertRaises(Crash):
                    RS.commit(self.root, RID, 0, 1, [wdraft(1)])
                self.assertEqual(self.outcome(), want)
                if want == 1:
                    self.assertFalse(os.path.lexists(self.path(".pending")))
                    RS.commit(self.root, RID, 0, 1, [wdraft(1)])

    def test_st18c_st21e_fault_matrix_create(self):
        expected = {"before-replace": "not-found", "after-pending-dir-flush": "not-found",
                    "after-replace": "DURABILITY_UNKNOWN", "after-pending-removal": 1}
        for label, want in expected.items():
            with self.subTest(label=label):
                self.tearDown()
                self.setUp()
                with self.crash_at(label), self.assertRaises(Crash):
                    self.create()
                self.assertEqual(self.outcome(), want)
                if want == "not-found":
                    self.create()
                elif want == 1:
                    with self.assertRaises(RS.RunAlreadyExists):
                        self.create()

    def test_st18d_conflict_recording_crash(self):
        self.create()
        RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        with self.crash_at("after-replace"), self.assertRaises(Crash):
            RS.commit(self.root, RID, 0, 1, [wdraft(2)])
        self.assertEqual(self.outcome(), "DURABILITY_UNKNOWN")

    def flush_fails(self, label):
        real = RS._flush

        def flush(fd, name):
            if name == label:
                raise OSError(5, "injected " + name)
            return real(fd, name)
        return mock.patch.object(RS, "_flush", side_effect=flush)

    def test_st31_st30b_temp_flush_fails(self):
        self.create()
        before = self.files()
        with self.flush_fails("file:snapshot"), self.assertRaises(RS.RuntimeUnwritable):
            RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        self.assertEqual(RS.load_run(self.root, RID)["position"], 1)
        self.assertEqual({k: v for k, v in self.files().items() if not k.endswith(".tmp")}, before)

    def test_st18a_pending_write_fails(self):
        self.create()
        for label in ("file:pending", "dir:pending"):
            with self.subTest(label=label):
                with self.flush_fails(label), self.assertRaises(RS.RuntimeUnwritable):
                    RS.commit(self.root, RID, 0, 1, [wdraft(1)])
                self.assertEqual(RS.load_run(self.root, RID)["position"], 1)

    def test_st31a_st48a_dir_flush_after_replace(self):
        self.create()
        with self.flush_fails("dir:commit"), self.assertRaises(RS.DurabilityUnknown) as caught:
            RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        self.assertEqual(RS.outcome_class(caught.exception), "stop")
        with self.assertRaises(RS.RunHalted) as halted:
            RS.load_run(self.root, RID)
        self.assertEqual(halted.exception.reason, "DURABILITY_UNKNOWN")

    def test_st48c_st18e_halt_write_also_fails(self):
        self.create()
        with self.flush_fails("dir:commit"), self.flush_fails("file:halt"):
            with self.assertRaises(RS.DurabilityUnknown):
                RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        self.assertFalse(self.path(".halt").exists())
        with self.flush_fails("file:halt"):
            for _ in range(2):
                with self.assertRaises(RS.RunHalted) as caught:
                    RS.load_run(self.root, RID)
                self.assertEqual(caught.exception.reason, "DURABILITY_UNKNOWN")

    def test_st19e_pending_removal_flush_fails(self):
        self.create()
        with self.flush_fails("dir:pending-remove"):
            snap = RS.commit(self.root, RID, 0, 1, [wdraft(1)])["snapshot"]
        self.assertEqual(snap["position"], 2)

    def test_st18b_st18g_resolution_flush_fails(self):
        self.create()
        with self.crash_at("after-pending-dir-flush"), self.assertRaises(Crash):
            RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        with self.flush_fails("dir:resolve"), self.assertRaises(RS.RuntimeUnwritable):
            RS.load_run(self.root, RID)
        RS.load_run(self.root, RID)
        self.path(".pending.tmp").write_bytes(b"x")
        with self.flush_fails("dir:resolve"), self.assertRaises(RS.RuntimeUnwritable):
            RS.load_run(self.root, RID)
        RS.load_run(self.root, RID)
        self.assertFalse(os.path.lexists(self.path(".pending.tmp")))

    def test_st31_platform_without_flush_fails_closed(self):
        with mock.patch.object(sys, "platform", "win32"), self.assertRaises(RS.RuntimeUnwritable):
            self.create()
        self.assertFalse(self.path(".json").exists())


class LockTests(StoreCase):
    def test_st47_lock_busy(self):
        self.create()
        fd = os.open(self.path(".lock"), os.O_RDWR)
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            before = self.files()
            with mock.patch.object(RS, "LOCK_WAIT_TIMEOUT", 0.05):
                for call in (
                    lambda: RS.load_run(self.root, RID),
                    lambda: RS.commit(self.root, RID, 0, 1, [wdraft(1)]),
                    lambda: RS.create_run(self.root, RID, dict(BIND), pdraft()),
                    lambda: RS.halt_run(self.root, RID, "CALLER_STOP", "x"),
                ):
                    with self.assertRaises(RS.RuntimeBusy) as caught:
                        call()
                    self.assertEqual(RS.outcome_class(caught.exception), "retry_same_call")
            self.assert_unchanged(before)
        finally:
            os.close(fd)

    def test_st47a_read_only_root(self):
        os.chmod(self.root, 0o500)
        with self.assertRaises(RS.RuntimeUnwritable):
            RS.load_run(self.root, RID)

    def test_st17a_lock_symlink(self):
        self.create()
        os.unlink(self.path(".lock"))
        self.path(".lock").symlink_to(pathlib.Path(self.root) / "other.lock")
        with self.assertRaises(RS.RuntimePathChanged):
            RS.load_run(self.root, RID)

    def test_st55_first_lock_file_is_created_by_two_processes(self):
        for operation, expected in (("create", ["RunAlreadyExists", "ok"]), ("load", ["ok", "ok"])):
            with self.subTest(operation=operation):
                context = multiprocessing.get_context("spawn")
                barrier, results = context.Barrier(2), context.Queue()
                workers = [context.Process(target=race_first_lock,
                                           args=(self.root, operation, barrier, results))
                           for _ in range(2)]
                for worker in workers:
                    worker.start()
                outcomes = [results.get(timeout=60) for _ in workers]
                for worker in workers:
                    worker.join(timeout=60)
                self.assertEqual([sorted(pair) for pair in zip(*outcomes, strict=True)],
                                 [expected] * RACE_ROUNDS)

    def lock_open_fails(self, times):
        """ENOENT from the first `times` opens of the lock file, on a clock that only sleep moves."""
        real, state = os.open, SimpleNamespace(now=0.0, opens=0, sleeps=0)

        def fake_open(path, *args, **kwargs):
            if path == RID + ".lock":
                state.opens += 1
                if state.opens <= times:
                    raise FileNotFoundError(errno.ENOENT, "injected")
            return real(path, *args, **kwargs)

        def sleep(seconds):
            state.now += seconds
            state.sleeps += 1

        for patch in (mock.patch.object(RS.os, "open", side_effect=fake_open),
                      mock.patch.object(RS, "time",
                                        SimpleNamespace(monotonic=lambda: state.now, sleep=sleep))):
            patch.start()
            self.addCleanup(patch.stop)
        return state

    def test_st55a_root_removed(self):
        gone = pathlib.Path(self.root) / "gone"

        def fault(name):
            if name == "after-root-open":
                gone.rmdir()

        gone.mkdir()
        state = self.lock_open_fails(math.inf)
        with mock.patch.object(RS, "_fault", side_effect=fault), self.assertRaises(RS.RuntimeUnwritable):
            RS.load_run(str(gone), RID)
        self.assertEqual((state.opens, state.sleeps), (1, 0))

    def test_st55a_root_replaced(self):
        root, moved = (pathlib.Path(self.root) / name for name in ("root", "moved"))

        def fault(name):
            if name == "after-root-open":
                root.rename(moved)
                root.mkdir()

        root.mkdir()
        state = self.lock_open_fails(math.inf)
        with mock.patch.object(RS, "_fault", side_effect=fault), self.assertRaises(RS.RuntimePathChanged):
            RS.create_run(str(root), RID, dict(BIND), pdraft())
        self.assertEqual((state.opens, state.sleeps), (1, 0))
        self.assertEqual((os.listdir(root), os.listdir(moved)), ([], []))

    def test_st55a_open_succeeds_after_retries(self):
        state = self.lock_open_fails(3)
        self.assertEqual(self.create()["position"], 1)
        self.assertEqual((state.opens, state.sleeps), (4, 3))

    def test_st55a_missing_until_the_deadline(self):
        state = self.lock_open_fails(math.inf)
        with self.assertRaises(RS.RuntimeUnwritable):
            self.create()
        self.assertAlmostEqual(state.now, RS.LOCK_WAIT_TIMEOUT, delta=0.011)
        self.assertEqual(os.listdir(self.root), [])

    def test_st55a_open_and_flock_share_one_deadline(self):
        self.create()
        fd = os.open(self.path(".lock"), os.O_RDWR)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        state = self.lock_open_fails(400)
        with self.assertRaises(RS.RuntimeBusy):
            RS.load_run(self.root, RID)
        self.assertEqual(state.opens, 401)
        self.assertAlmostEqual(state.now, RS.LOCK_WAIT_TIMEOUT, delta=0.011)

    def test_st55a_other_errors_are_not_retried(self):
        state = self.lock_open_fails(0)
        for code, outcome in ((errno.ELOOP, RS.RuntimePathChanged), (errno.EACCES, RS.RuntimeUnwritable)):
            real = RS.os.open

            def fake_open(path, *args, real=real, code=code, **kwargs):
                if path == RID + ".lock":
                    raise OSError(code, "injected")
                return real(path, *args, **kwargs)

            with self.subTest(code=code), mock.patch.object(RS.os, "open", side_effect=fake_open):
                with self.assertRaises(outcome):
                    self.create()
        self.assertEqual(state.sleeps, 0)

    def test_st39_lock_replaced_before_flock(self):
        self.create()

        def fault(name):
            if name == "after-lock-open":
                replacement = pathlib.Path(self.root) / "new.lock"
                replacement.write_bytes(b"")
                os.replace(replacement, self.path(".lock"))

        before = self.files()
        with mock.patch.object(RS, "_fault", side_effect=fault):
            for call in (
                lambda: RS.load_run(self.root, RID),
                lambda: RS.commit(self.root, RID, 0, 1, [wdraft(1)]),
                lambda: RS.halt_run(self.root, RID, "CALLER_STOP", "x"),
            ):
                with self.assertRaises(RS.RuntimePathChanged):
                    call()
        self.assert_unchanged(before)

    def test_st39a_root_replaced(self):
        self.create()
        moved = self.root + "-moved"

        def fault(name):
            if name == "after-root-open":
                os.rename(self.root, moved)
                os.mkdir(self.root)

        try:
            with mock.patch.object(RS, "_fault", side_effect=fault), self.assertRaises(RS.RuntimePathChanged):
                RS.commit(self.root, RID, 0, 1, [wdraft(1)])
            self.assertEqual(os.listdir(self.root), [])
        finally:
            os.rmdir(self.root)
            os.rename(moved, self.root)
        self.assertEqual(RS.load_run(self.root, RID)["position"], 1)

    def test_st48f_halt_between_wait_and_commit(self):
        self.create()

        fired = []

        def fault(name):
            # another caller's halt_run takes the lock before this commit's flock
            if name == "after-lock-open" and not fired:
                fired.append(name)
                RS.halt_run(self.root, RID, "CALLER_STOP", "operator")

        with mock.patch.object(RS, "_fault", side_effect=fault), self.assertRaises(RS.RunHalted):
            RS.commit(self.root, RID, 0, 1, [wdraft(1)])
        self.assertNotIn("w:1", self.path(".json").read_text(encoding="utf-8"))

    def test_st50_one_descriptor_per_call(self):
        self.create()
        calls = []
        real = {name: getattr(os, name) for name in ("open", "rename", "unlink", "stat", "listdir")}

        def spy(name):
            def wrapper(*args, **kwargs):
                calls.append((name, args, kwargs))
                return real[name](*args, **kwargs)
            return wrapper

        patches = [mock.patch.object(RS.os, name, side_effect=spy(name)) for name in real]
        for patch in patches:
            patch.start()
        try:
            RS.commit(self.root, RID, 0, 1, [wdraft(1)])
            with self.assertRaises(RS.StateConflict):
                RS.commit(self.root, RID, 0, 1, [wdraft(2)])
            RS.load_run(self.root, RID)
            RS.halt_run(self.root, RID, "CALLER_STOP", "x")
        finally:
            for patch in patches:
                patch.stop()
        path_opens = [c for c in calls if c[0] == "open" and "dir_fd" not in c[2]]
        self.assertEqual(len(path_opens), 4)  # one root descriptor per call
        self.assertTrue(all(c[1][0] == self.root for c in path_opens))
        for name, args, kwargs in calls:
            if name in ("unlink", "stat"):
                self.assertIn("dir_fd", kwargs, name)
            if name == "rename":
                self.assertIn("src_dir_fd", kwargs)
                self.assertIn("dst_dir_fd", kwargs)
            if name == "listdir":
                self.assertIsInstance(args[0], int)


class CapacityTests(StoreCase):
    def test_st30_event_bound(self):
        self.create()
        before = self.files()
        with mock.patch.object(RS, "MAX_EVENTS_PER_RUN", 3):
            with self.assertRaises(RS.SnapshotCapacityExceeded):
                RS.commit(self.root, RID, 0, 1, [wdraft(1), wdraft(2), wdraft(3)])
            with self.assertRaises(RS.SnapshotCapacityExceeded):  # would end inside the reserve
                RS.commit(self.root, RID, 0, 1, [wdraft(1), wdraft(2)])
        self.assert_unchanged(before)

    def test_st30a_st30e_st30d_terminal_reserve(self):
        snap = self.to_verifying()
        size = len(self.path(".json").read_bytes())
        bound = size + MAX_DECISION_EVENT_BYTES + 200
        with mock.patch.object(RS, "MAX_SNAPSHOT_BYTES", bound):
            before = self.files()
            with self.assertRaises(RS.SnapshotCapacityExceeded):  # ST-30e
                RS.commit(self.root, RID, 2, 3, [vdraft("v2" + "x" * 700)])
            with self.assertRaises(RS.StateConflict) as caught:   # ST-30d
                RS.commit(self.root, RID, 1, 2, [wdraft(9)])
            self.assertEqual(caught.exception.conflict_evidence, "suppressed")
            self.assert_unchanged(before)
            done = RS.commit(self.root, RID, 2, 3, [terminal(self.last_seq(snap), ["v1"], "VERIFYING")])
            self.assertTrue(done["snapshot"]["terminal"])

    def test_terminal_reserve_contains_the_whole_snapshot_increment(self):
        snap = self.to_verifying()
        value = terminal(self.last_seq(snap), ["v1"], "VERIFYING")
        seq = self.last_seq(snap) + 1
        context = {"run_id": RID, "revision": 2, **BIND}
        value["payload"]["decision"]["failure_fingerprints"] = ["x"]
        baseline = finalize_event(value, context, seq)
        padding = MAX_DECISION_EVENT_BYTES - len(canonical_bytes(baseline))
        value["payload"]["decision"]["failure_fingerprints"] = ["x" * (padding + 1)]
        event = finalize_event(value, context, seq)
        self.assertEqual(len(canonical_bytes(event)), MAX_DECISION_EVENT_BYTES)
        before = self.path(".json").read_bytes()
        with mock.patch.object(RS, "MAX_SNAPSHOT_BYTES", len(before) + RS.TERMINAL_RESERVE_BYTES):
            result = RS.commit(self.root, RID, 2, 3, [value])
        self.assertTrue(result["snapshot"]["terminal"])
        self.assertEqual(len(self.path(".json").read_bytes()) - len(before), RS.TERMINAL_RESERVE_BYTES)

    def test_st30c_oversized_terminal_decision(self):
        snap = self.to_verifying()
        value = terminal(self.last_seq(snap), ["v1"], "VERIFYING")
        value["payload"]["decision"]["failure_fingerprints"] = [
            "f" * 60 + str(i) for i in range(MAX_DECISION_EVENT_BYTES // 60)
        ]
        with mock.patch.object(RS, "_check_capacity", side_effect=AssertionError("capacity")):
            with self.assertRaises(RS.ValidationRejected):
                RS.commit(self.root, RID, 2, 3, [value])


class OutcomeTests(unittest.TestCase):
    def test_st49_every_outcome_has_one_class(self):
        expected = {
            RS.StateConflict: "rederive", RS.RunAlreadyExists: "rederive",
            RS.RuntimeBusy: "retry_same_call", RS.RunNotFound: "create_or_halt",
            RS.RunHalted: "stop", RS.ValidationRejected: "stop",
            RS.SnapshotCapacityExceeded: "stop", RS.InvalidExpectedRevision: "stop",
            RS.RunTerminal: "stop", RS.SnapshotInvalid: "stop", RS.RuntimeUnwritable: "stop",
            RS.RuntimePathChanged: "stop", RS.DurabilityUnknown: "stop",
        }
        self.assertEqual(set(expected), set(RS.OUTCOMES))
        for cls, want in expected.items():
            self.assertEqual(RS.outcome_class(cls("x")), want, cls.__name__)
        self.assertEqual(RS.outcome_class(KeyError("unexpected")), "stop")


class PerformanceTests(StoreCase):
    def test_st32_st32a_latency_at_event_bound(self):
        for padding in (0, 3520):
            with self.subTest(evidence_padding=padding):
                self.check_bound_latency(padding)

    def check_bound_latency(self, padding):
        transactions = []
        ctx = {"run_id": RID, "revision": 0, **BIND}
        bound = finalize_event(pdraft(), ctx, 1)
        transactions.append({"kind": "create", "events": [bound]})
        samples = 20
        for seq in range(2, RS.MAX_EVENTS_PER_RUN - RS.TERMINAL_RESERVE_EVENTS - samples + 1):
            value = wdraft(seq)
            value["payload"]["evidence_ref"] += "x" * padding
            transactions.append({"kind": "commit", "events": [finalize_event(value, ctx, seq)]})
        data = RS._encode_snapshot(RID, transactions)
        if padding:
            self.assertGreaterEqual(len(data), RS.MAX_SNAPSHOT_BYTES * 0.98)
            self.assertLessEqual(len(data), RS.MAX_SNAPSHOT_BYTES - RS.TERMINAL_RESERVE_BYTES)
        self.path(".json").write_bytes(data)
        position = len(transactions)
        commits, loads = [], []
        for n in range(samples):
            start = time.perf_counter()
            RS.commit(self.root, RID, 0, position, [wdraft(10_000 + n)])
            commits.append(time.perf_counter() - start)
            position += 1
            start = time.perf_counter()
            RS.load_run(self.root, RID)
            loads.append(time.perf_counter() - start)
        self.assertEqual(RS.load_run(self.root, RID)["events"][-1]["event_seq"],
                         RS.MAX_EVENTS_PER_RUN - RS.TERMINAL_RESERVE_EVENTS)

        def p95(values):
            return sorted(values)[math.ceil(0.95 * len(values)) - 1]

        barrier = threading.Barrier(2)

        def timed_reader():
            durations = []
            for _ in range(samples // 2):
                barrier.wait(timeout=5)
                start = time.perf_counter()
                RS.load_run(self.root, RID)
                durations.append(time.perf_counter() - start)
            return durations

        with ThreadPoolExecutor(max_workers=2) as workers:
            readers = [workers.submit(timed_reader) for _ in range(2)]
            concurrent_loads = [value for reader in readers for value in reader.result(timeout=30)]

        # Q-3 (a): the gate is judged only in a sequential run; ta-61 re-runs TA-122 in
        # parallel with other children and sets RUN_STORE_PERF_GATE=0 through TA-122.
        gate = os.environ.get("RUN_STORE_PERF_GATE", "1") != "0"
        for label, times in (
            ("commit", commits), ("load", loads), ("concurrent load", concurrent_loads)
        ):
            measured = p95(times)
            self.addClassCleanup(
                print,
                f"ST-32 {label} p95={measured:.3f}s (n={len(times)}, bytes={len(data)})"
                + ("" if gate else " [measure-only]"),
                flush=True
            )
            if gate:
                with self.subTest(operation=label):
                    self.assertLessEqual(measured, RS.PERF_P95_SECONDS, times)


class StaticBoundaryTests(unittest.TestCase):
    def test_run_store_has_no_event_logic_copy(self):
        source = (HERE / "run_store.py").read_text(encoding="utf-8")
        for symbol in ("EVENT_PAYLOAD_KEYS", "_validate_payload", "_validate_decision", "def digest"):
            self.assertNotIn(symbol, source)


if __name__ == "__main__":
    unittest.main()
