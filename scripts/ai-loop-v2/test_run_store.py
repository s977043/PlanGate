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

import contextlib
import errno
import copy
import fcntl
import gc
import hashlib
import json
import math
import multiprocessing
import os
import pathlib
import random
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
import time
from types import SimpleNamespace
import unittest
from unittest import mock
import weakref

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run_store as RS  # noqa: E402
from limits import MAX_DECISION_EVENT_BYTES, MAX_INPUT_REFS, MAX_REF_CHARS  # noqa: E402
from run_event import (  # noqa: E402
    VALIDATOR_REF, canonical_bytes, digest, finalize_event, validate_stream,
)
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
# A schema "4" file written by the store at run-event-validator/2 (ST-52k). It stands for the
# snapshots already stored, so it is never regenerated.
FROZEN_SNAPSHOT = HERE / "fixtures" / "snapshot_v4_frozen.json"
FROZEN_SNAPSHOT_SHA256 = "c43abbafd8780dfa1e7c641c587970f781cf2182d23d1fe84aa1ec46b8f1b362"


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


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def snapshot_bytes(transactions, tx_count=0, validator_ref=VALIDATOR_REF, *,
                   stored=lambda data: data, checkpoint=lambda value: value):
    """A schema "4" file with every hash recomputed, built without the store's encoder.

    `stored` edits the encoded transactions and `checkpoint` the metadata before hashing.
    """
    prefix = stored(canonical_bytes(transactions[:tx_count]))[1:-1]
    head = canonical_bytes({"checkpoint": checkpoint({
        "tx_count": tx_count, "prefix_len": len(prefix), "prefix_sha256": sha256(prefix),
        "validator_ref": validator_ref,
    }), "run_id": RID, "schema_version": "4"})[:-1]
    tail = b',"transactions":' + stored(canonical_bytes(transactions)) + b"}"
    return head + b',"snapshot_ref":"sha256:' + sha256(head + tail).encode() + b'"' + tail


def restream(transactions, edit):
    """`transactions` after `edit`, with fresh event_seq and event_ref (a consistent forgery)."""
    transactions = copy.deepcopy(transactions)
    edit(transactions)
    seq = 0
    for tx in transactions:
        for event in tx["events"]:
            seq += 1
            if isinstance(event, dict):
                event["event_seq"] = seq
                event["event_ref"] = digest({k: v for k, v in event.items() if k != "event_ref"})
    return transactions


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

    def full_history(self):
        """Every envelope kind, every event type the fold reads, a re-binding and an end."""
        self.to_verifying()
        with self.assertRaises(RS.StateConflict):
            RS.commit(self.root, RID, 1, 2, [wdraft(9)])
        for revision, position, drafts, target, rebinding in (
            (2, 3, [ddraft(6, ["v1"], "VERIFYING", "repair")], "DIAGNOSING", None),
            (3, 4, [vdraft("v2", "fail")], None, None),
            (3, 5, [ddraft(9, ["v2"], "DIAGNOSING", "replan")], "REPLANNING", None),
            (4, 6, [pdraft("plan:b2"), wdraft(2)], "PLAN_VERIFYING", {"plan_hash": P2}),
            (5, 7, [wdraft(3)], "EXECUTING", None),
            (6, 8, [vdraft("v3")], "VERIFYING", None),
            (7, 9, [ddraft(18, ["v3"], "VERIFYING", "stop", "BLOCKED", bound_seq=12)], None, None),
        ):
            RS.commit(self.root, RID, revision, position, drafts, target, rebinding)
        return self.stored()["transactions"]

    def stored(self):
        return json.loads(self.path(".json").read_bytes())

    def store(self, *args, **kwargs):
        self.path(".json").write_bytes(snapshot_bytes(*args, **kwargs))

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
        self.assertEqual(list(doc), ["checkpoint", "run_id", "schema_version", "snapshot_ref", "transactions"])
        self.assertEqual(self.path(".json").read_bytes(), snapshot_bytes(doc["transactions"]))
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

    def test_st54_the_same_when_the_commit_would_advance_the_checkpoint(self):
        self.create()
        with mock.patch.object(RS, "CHECKPOINT_TAIL_MAX", 2):
            for name, value in NOT_ROUND_TRIPPED.items():
                with self.subTest(value=name):
                    self.assert_refused(RS.ValidationRejected, lambda: self.commit(rdraft([value])))
                    self.assertEqual(RS.load_run(self.root, RID)["position"], 1)
            self.commit(rdraft([1.5]))
        self.assertEqual(self.stored()["checkpoint"]["tx_count"], 2)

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

                stored = self.stored()["transactions"]
                deeper = copy.deepcopy(stored)
                deeper[1]["events"][0]["payload"]["evidence_delta"] = [nested(levels + 1, innermost)]
                for tx_count in (0, len(stored)):
                    with self.subTest(tx_count=tx_count):
                        self.store(stored, tx_count)
                        RS.load_run(self.root, RID)
                        self.store(deeper, tx_count)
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
    return fill_fingerprints(value, context, last_seq + 1)


def fill_fingerprints(value, context, seq, one=False):
    """Fill a Decision draft up to MAX_DECISION_EVENT_BYTES, with one long id or many short ones."""
    room = MAX_DECISION_EVENT_BYTES + 1 - len(canonical_bytes(finalize_event(value, context, seq)))
    for item in ["x" * (room - 3)] if one else SHORT_IDS:
        room -= len(item) + 3
        if room < 0:
            break
        value["payload"]["decision"]["failure_fingerprints"].append(item)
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
        self.assertLessEqual(5349, RS.TERMINAL_RESERVE_NODES)  # ST-56b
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
            self.store(stored + [self.envelope([rdraft(delta)])])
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
                     for name_ in ("canonical_bytes", "finalize_event", "append_event")]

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

    def test_st65a_order_of_the_checks(self):
        def invalid_transition(token):
            return RS.commit(self.root, RID, *token, [wdraft(2)], "DONE")

        self.assert_refused(RS.RunNotFound, lambda: invalid_transition((0, 1)))
        self.to_verifying()
        with self.assertRaises(RS.StateConflict):  # draft values are checked after the token
            RS.commit(self.root, RID, 1, 2, [rdraft([math.nan])])
        self.assertEqual(RS.load_run(self.root, RID)["events"][-1]["event_type"], "state_conflict")
        RS.commit(self.root, RID, 2, 3, [terminal(6, ["v1"], "VERIFYING")])
        self.assert_refused(RS.ValidationRejected, lambda: invalid_transition((2, 4)))
        RS.halt_run(self.root, RID, "CALLER_STOP", None)
        self.assert_refused(RS.RunHalted, lambda: invalid_transition((2, 4)))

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
            raw.replace(b'"schema_version":"4"', b'"schema_version":"3"'),
            b"\xff" + raw,
            raw.replace(b'"revision":0', b'"revision":NaN', 1),
            raw.replace(b'"revision":0', b'"revision":Infinity', 1),
        ):
            with self.subTest(bad=bad[:40]):
                self.path(".json").write_bytes(bad)
                self.assert_invalid()

    def test_st53c_unsupported_metadata_is_not_replaced(self):
        original = self.path(".json").read_bytes()
        checkpoint = json.loads(original)["checkpoint"]
        for change in ({"schema_version": "3"}, {"schema_version": "5"}, {"schema_version": 4},
                       {"schema_version": None}, {"validator_ref": "run-event-validator/2"},
                       {"checkpoint": None}, {"checkpoint": {**checkpoint, "unknown": 1}},
                       {"checkpoint": {**checkpoint, "tx_count": 1}},
                       {"checkpoint": {**checkpoint, "validator_ref": "run-event-validator/01"}}):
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
        self.store(restream(self.stored()["transactions"], edit))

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


def set_event(tx, index, **change):
    return lambda txs: txs[tx]["events"][index].update(change)


def set_payload(tx, index, **change):
    return lambda txs: txs[tx]["events"][index]["payload"].update(change)


def set_decision(tx, **change):
    return lambda txs: txs[tx]["events"][0]["payload"]["decision"].update(change)


def new_event(value, seq, revision, **binding):
    return finalize_event(value, {"run_id": RID, "revision": revision, **BIND, **binding}, seq)


# Edits of `StoreCase.full_history`, each breaking one rule of the stream or the fold.
INVALID_STREAMS = {
    "ST-16a event run_id": ("fold", lambda txs: [
        event.update(run_id="RUN-T2") for tx in txs for event in tx["events"]]),
    "ST-28c envelope key": ("fold", lambda txs: txs[1].update(revision=1)),
    "ST-28c event key": ("per_event", set_event(1, 0, kind="commit")),
    "ST-28d binding drift": ("stream_rule", set_event(5, 0, plan_hash=P2)),
    "ST-28e unknown kind": ("fold", lambda txs: txs[1].update(kind="batch")),
    "ST-28e unhashable kind": ("fold", lambda txs: txs[1].update(kind=[])),
    "ST-28e empty envelope": ("fold", lambda txs: txs[5].update(events=[])),
    "ST-28e no create": ("fold", lambda txs: txs[0].update(kind="commit")),
    "ST-28e conflict kind": ("fold", lambda txs: txs[5].update(kind="conflict")),
    "ST-28e conflict in a commit": ("fold", lambda txs: txs[3].update(kind="commit")),
    "ST-28f event revision": ("fold", set_event(1, 0, revision=1)),
    "ST-28f conflict revision": ("fold", set_event(3, 0, revision=1)),
    "ST-28g edge": ("fold", set_payload(1, 1, to_state="REPAIRING")),
    "ST-28g from_state": ("fold", set_payload(1, 1, from_state="EXECUTING")),
    "ST-28k actual token": ("fold", set_payload(3, 0, actual_revision=1)),
    "ST-28k not stale": ("fold", set_payload(3, 0, expected_revision=2, expected_position=3)),
    "ST-33 decided_in_state": ("fold", set_decision(4, decided_in_state="PR_CONVERGING")),
    "ST-34 input_last_event_seq": ("stream_rule", set_decision(4, input_last_event_seq=5)),
    "ST-35 transition": ("fold", set_payload(4, 1, to_state="PR_CONVERGING")),
    "ST-36 edge without decision": ("fold", lambda txs: txs[4]["events"].__setitem__(
        0, new_event(wdraft(8), 7, 2))),
    "ST-37 two decisions": ("fold", lambda txs: txs.__setitem__(slice(3, None), [
        {"kind": "commit", "events": [
            new_event(ddraft(5, ["v1"], "VERIFYING", "repair"), 6, 2), new_event(vdraft("v2"), 7, 2),
            new_event(terminal(7, ["v2"], "VERIFYING"), 8, 2)]}])),
    "ST-43a second re-binding": ("fold", lambda txs: txs.__setitem__(slice(7, None), [
        {"kind": "commit", "events": [
            new_event(pdraft("plan:b2"), 12, 4, plan_hash=P2),
            new_event(pdraft("plan:b3"), 13, 4, plan_hash=P2)]}])),
    "ST-43a manifest": ("stream_rule", set_event(7, 0, harness_manifest_ref=P2)),
    "ST-44a transition not last": ("fold", lambda txs: txs[1]["events"].reverse()),
    "ST-45 decision state": ("per_event", set_decision(4, decided_in_state="EXECUTING")),
    "ST-51 action": ("fold", set_decision(4, action="replan")),
}


class ReadRecorder(dict):
    """A mapping that records which keys are read from it."""

    def __init__(self, value, where, reads):
        super().__init__(value)
        self._where, self._reads = where, reads

    def _child(self, key, value):
        self._reads.add((self._where, key))
        if key == "payload":
            where = dict.__getitem__(self, "event_type")
        elif key == "decision":
            where = "decision"
        else:
            where = f"{self._where}.{key}"
        return record_reads(value, where, self._reads)

    def __getitem__(self, key):
        return self._child(key, super().__getitem__(key))

    def __contains__(self, key):
        self._reads.add((self._where, key))
        return super().__contains__(key)

    def get(self, key, default=None):
        return self._child(key, super().get(key, default))

    def _everything(self):
        self._reads.add((self._where, "*"))

    def __iter__(self):
        self._everything()
        return super().__iter__()

    def items(self):
        self._everything()
        return super().items()

    def values(self):
        self._everything()
        return super().values()


def record_reads(value, where, reads):
    if isinstance(value, dict):
        return ReadRecorder(value, where, reads)
    if isinstance(value, list):
        return [record_reads(item, where, reads) for item in value]
    return value


class CheckpointTests(StoreCase):
    """Schema "4" and the verified-prefix checkpoint (ST-52 series, ST-58, ST-30f)."""

    def assert_invalid(self, reason):
        before = self.files()
        with self.assertRaises(RS.SnapshotInvalid) as caught:
            RS.load_run(self.root, RID)
        self.assertEqual(caught.exception.reason, reason, caught.exception)
        with self.assertRaises(RS.SnapshotInvalid):
            RS.commit(self.root, RID, 0, 1, [wdraft(99)])
        self.assert_unchanged(before)
        return str(caught.exception)

    def checkpoint(self):
        return self.stored()["checkpoint"]

    def expected_checkpoint(self, tx_count):
        return json.loads(snapshot_bytes(self.stored()["transactions"], tx_count))["checkpoint"]

    def spy_resume(self):
        return mock.patch.object(RS, "resume_stream", side_effect=RS.resume_stream)

    def test_st52_same_result_at_every_checkpoint(self):
        transactions = self.full_history()
        expected = None
        for tx_count in range(len(transactions) + 1):
            with self.subTest(tx_count=tx_count):
                self.store(transactions, tx_count)
                snap = RS.load_run(self.root, RID)
                self.assertEqual(snap.pop("snapshot_ref"), self.stored()["snapshot_ref"])
                expected = expected or snap
                self.assertEqual(snap, expected)

    def test_st52_same_rejection_at_every_checkpoint(self):
        transactions = self.full_history()
        self.store(restream(transactions, lambda txs: None), len(transactions))
        RS.load_run(self.root, RID)
        for name, (reason, edit) in INVALID_STREAMS.items():
            invalid = restream(transactions, edit)
            for tx_count in range(len(invalid) + 1):
                with self.subTest(stream=name, tx_count=tx_count):
                    self.store(invalid, tx_count)
                    self.assert_invalid(reason)

    def test_st12_snapshot_ref_alone_and_header_order(self):
        self.to_verifying()
        data = self.path(".json").read_bytes()
        ref = b'"snapshot_ref":"' + self.stored()["snapshot_ref"].encode() + b'",'
        for name, changed in {
            "another ref": data.replace(ref, b'"snapshot_ref":"' + P.encode() + b'",'),
            "ref first": b"{" + ref + data.replace(ref, b"")[1:],
        }.items():
            with self.subTest(change=name):
                self.path(".json").write_bytes(changed)
                self.assert_invalid("encoding")

    def test_st28e_st44a_violation_in_the_last_envelope(self):
        bound = new_event(pdraft(), 1, 0)
        moved = new_event(draft("state_transitioned", {
            "from_state": "PLAN_VERIFYING", "to_state": "EXECUTING"}), 2, 1)
        for message, transactions in (
            ("state_transitioned must be the last event", [
                {"kind": "create", "events": [bound]},
                {"kind": "commit", "events": [moved, new_event(wdraft(1), 3, 0)]}]),
            ("create holds exactly plan_contract_bound", [
                {"kind": "create", "events": [bound, new_event(wdraft(1), 2, 0)]}]),
        ):
            for tx_count in range(len(transactions) + 1):
                with self.subTest(rule=message, tx_count=tx_count):
                    self.store(transactions, tx_count)
                    self.assertIn(message, self.assert_invalid("fold"))

    def test_st52g_event_ref_is_recomputed_outside_the_prefix_only(self):
        transactions = self.full_history()
        transactions[1]["events"][0]["event_ref"] = P2
        for tx_count in range(len(transactions) + 1):
            with self.subTest(tx_count=tx_count):
                self.store(transactions, tx_count, "run-event-validator/0")
                self.assert_invalid("per_event")
                self.store(transactions, tx_count)
                if tx_count < 2:
                    self.assert_invalid("per_event")
                else:
                    RS.load_run(self.root, RID)  # accepted residual (R-112)

    def test_st52a_tampered_checkpoint(self):
        transactions = self.full_history()
        everything = len(transactions)

        def length(tx_count):
            return len(canonical_bytes(transactions[:tx_count])) - 2

        def shifted(tx_count, by):
            size = length(tx_count) + by
            return {"prefix_len": size,
                    "prefix_sha256": sha256(canonical_bytes(transactions)[1:-1][:size])}

        cases = [(2, change) for change in (
            {"tx_count": -1}, {"tx_count": True}, {"tx_count": 2.0}, {"tx_count": "2"},
            {"tx_count": everything + 1}, {"tx_count": 10**30}, {"tx_count": None},
            {"prefix_len": -1}, {"prefix_len": True}, {"prefix_len": 10**30}, {"prefix_len": 0},
            {"prefix_sha256": None}, {"prefix_sha256": sha256(b"")}, {"prefix_sha256": P},
            {"prefix_sha256": "A" * 64},
            {"validator_ref": None}, {"validator_ref": ["run-event-validator/2"]},
            {"validator_ref": "run-event-validator/1234567"}, {"validator_ref": P},
            {"validator_ref": VALIDATOR_REF + "\n"}, {"validator_ref": "run-event-validator/\u0661"},
            {"validator_ref": "run-event-validator/1\u0661"},
            {"validator_ref": "run-event-validator/01"}, {"extra": 1}, shifted(2, 1), shifted(2, -1),
        )]
        cases += [(1, {"tx_count": True}), (everything - 1, {"tx_count": -1})]  # otherwise consistent
        cases += [(0, {"prefix_len": 5}), (0, {"prefix_sha256": sha256(b"x")}), (0, shifted(1, 0))]
        cases += [(everything, shifted(everything, -1)), (everything, shifted(1, 0))]
        for validator_ref in (VALIDATOR_REF, "run-event-validator/0"):  # checked even if not trusted
            for tx_count, change in cases:
                with self.subTest(validator_ref=validator_ref, tx_count=tx_count, change=change):
                    self.store(transactions, tx_count, validator_ref,
                               checkpoint=lambda value: {**value, **change})
                    self.assert_invalid("checkpoint")
        self.store(transactions, 1, checkpoint=lambda value: {**value, **shifted(2, 0)})  # ST-52j
        self.assert_invalid("checkpoint")
        self.store(transactions, 1, "run-event-validator/0",  # not trusted, so not used either
                   checkpoint=lambda value: {**value, **shifted(2, 0)})
        with self.spy_resume() as resume:
            RS.load_run(self.root, RID)
        self.assertEqual(resume.call_args.kwargs["verified_prefix"], 0)
        for replacement in ([], None, "x", {}):
            with self.subTest(checkpoint=replacement):
                self.store(transactions, 2, checkpoint=lambda value: replacement)
                self.assert_invalid("checkpoint")
        for missing in ("tx_count", "prefix_len", "prefix_sha256", "validator_ref"):
            with self.subTest(missing=missing):
                self.store(transactions, 2, checkpoint=lambda value: {
                    key: item for key, item in value.items() if key != missing})
                self.assert_invalid("checkpoint")
        original = json.loads(snapshot_bytes(transactions, 2))["checkpoint"]
        self.store(restream(transactions, set_payload(1, 0, evidence_ref="w:changed")), 2,
                   checkpoint=lambda value: original)
        self.assert_invalid("checkpoint")

    def test_st52a_non_canonical_header_and_tail(self):
        transactions = self.full_history()
        for tx_count in (0, 2):
            with self.subTest(tail_after=tx_count):
                self.store(transactions, tx_count, stored=lambda data: data.replace(b'"w:3"', b' "w:3"'))
                self.assert_invalid("encoding")
        data = snapshot_bytes(transactions, 2)
        for old, new in ((b'{"checkpoint"', b'{ "checkpoint"'), (b'"run_id":"RUN-T1","schema', b'"run_id":"RUN\\u002dT1","schema'),
                         (b',"transactions":[', b',"transactions": ['), (b"]}", b"] }"), (b"]}", b"]}\n")):
            with self.subTest(new=new):
                head, _, end = data.rpartition(old)
                changed = head + new + end if end == b"" else data.replace(old, new, 1)
                stored_ref = b'"snapshot_ref":"' + json.loads(data)["snapshot_ref"].encode() + b'",'
                body = changed.replace(stored_ref, b"")
                ref = b'"snapshot_ref":"sha256:' + sha256(body).encode() + b'",'
                self.path(".json").write_bytes(changed.replace(stored_ref, ref))
                self.assert_invalid("encoding")

    def test_st52b_validator_ref_mismatch_revalidates_and_reissues(self):
        self.to_verifying()
        transactions = self.stored()["transactions"]
        for write, count in ((lambda: RS.commit(self.root, RID, 2, 3, [wdraft(2)]), 4),
                             (lambda: RS.commit(self.root, RID, 1, 2, [wdraft(2)]), 4)):
            self.store(transactions, 2, "run-event-validator/0")
            before = self.files()
            with self.spy_resume() as resume:
                RS.load_run(self.root, RID)
            self.assertEqual(resume.call_args.kwargs["verified_prefix"], 0)
            self.assert_unchanged(before)
            try:
                write()
            except RS.StateConflict:
                pass
            self.assertEqual(self.checkpoint(), self.expected_checkpoint(count))
            with self.spy_resume() as resume:
                RS.load_run(self.root, RID)
            self.assertEqual(resume.call_args.kwargs["verified_prefix"], 6)

    def test_st52k_frozen_snapshot_loads(self):
        data = FROZEN_SNAPSHOT.read_bytes()
        self.assertEqual(sha256(data), FROZEN_SNAPSHOT_SHA256, "never regenerate this file (R-128)")
        doc = json.loads(data)
        self.assertGreater(doc["checkpoint"]["tx_count"], 0)
        self.assertFalse(doc["transactions"][0]["events"][0]["payload"]["evidence_ref"].isascii())
        self.path(".json").write_bytes(data)
        loaded = RS.load_run(self.root, RID)
        self.assertEqual((loaded["lifecycle_state"], loaded["revision"], loaded["position"],
                          loaded["generation"]), ("PLAN_VERIFYING", 5, 8, 9))
        self.assertEqual(loaded["binding"], {**BIND, "plan_hash": P2})

    def test_st52k_frozen_snapshot_under_another_validator(self):
        old_ref = "run-event-validator/0"
        self.assertNotEqual(old_ref, VALIDATOR_REF)
        self.path(".json").write_bytes(FROZEN_SNAPSHOT.read_bytes())
        expected = RS.load_run(self.root, RID)
        doc = self.stored()
        transactions, tx_count = doc["transactions"], doc["checkpoint"]["tx_count"]
        self.store(transactions, tx_count, old_ref)
        self.assertEqual(self.checkpoint(), {**doc["checkpoint"], "validator_ref": old_ref})
        with self.spy_resume() as resume:
            loaded = RS.load_run(self.root, RID)
        self.assertEqual(resume.call_args.kwargs["verified_prefix"], 0)
        self.assertEqual({**loaded, "snapshot_ref": None}, {**expected, "snapshot_ref": None})
        RS.commit(self.root, RID, 5, 8, [wdraft(9)])
        self.assertEqual(self.checkpoint(), self.expected_checkpoint(len(transactions) + 1))
        self.assertEqual(self.checkpoint()["validator_ref"], VALIDATOR_REF)
        with self.spy_resume() as resume:
            loaded = RS.load_run(self.root, RID)
        self.assertEqual(resume.call_args.kwargs["verified_prefix"], len(loaded["events"]))
        transactions[1]["events"][0]["event_ref"] = P2  # inside the prefix, ST-53c
        self.store(transactions, tx_count, old_ref)
        self.assert_invalid("per_event")

    def test_st52c_malformed_events_have_an_input_reason(self):
        transactions = self.full_history()
        surrogate = lambda data: data.replace(b'"SURROGATE"', b'"\\ud800"')  # noqa: E731
        same, plain = (lambda reason: (reason, reason)), (lambda data: data)
        cases = {
            "no payload": (same("per_event"), lambda txs: txs[1]["events"][0].pop("payload"), plain),
            "no to_state": (same("per_event"), lambda txs: txs[1]["events"][1]["payload"].pop("to_state"), plain),
            "to_state list": (same("per_event"), set_payload(1, 1, to_state=[]), plain),
            "payload list": (same("per_event"), set_event(1, 0, payload=[]), plain),
            "decision list": (same("per_event"), set_payload(4, 0, decision=[]), plain),
            "event list": (same("per_event"), lambda txs: txs[1]["events"].__setitem__(0, []), plain),
            "event_type list": (same("per_event"), set_event(1, 0, event_type=[]), plain),
            "evidence_refs integer": (same("per_event"), set_payload(2, 0, verification=5), plain),
            "conflict token list": (same("per_event"), set_payload(3, 0, actual_revision=[]), plain),
            "revision list": (same("per_event"), set_event(1, 0, revision=[]), plain),
            "revision null": (same("fold"), set_event(1, 0, revision=None), plain),
            "to_state surrogate": (("fold", "encoding"), set_payload(1, 1, to_state="SURROGATE"), surrogate),
            "run_id surrogate": (("stream_rule", "encoding"), set_event(1, 0, run_id="SURROGATE"), surrogate),
        }
        for name, ((in_prefix, in_tail), edit, stored) in cases.items():
            for tx_count, reason in ((len(transactions), in_prefix), (0, in_tail)):
                with self.subTest(shape=name, tx_count=tx_count):
                    self.store(restream(transactions, edit), tx_count, stored=stored)
                    self.assert_invalid(reason)

    def fold_nodes(self, transactions):
        """(shape, mapping) for each mapping the fold reads from the stored events."""
        for tx in transactions:
            for event in tx["events"]:
                yield "event", event
                kind = event["event_type"]
                if kind == "plan_contract_bound":
                    yield kind, event
                elif kind in RS.FOLD_READS:
                    yield kind, event["payload"]
                if kind == "decision_made":
                    yield "decision", event["payload"]["decision"]

    def test_st52c_fold_rejects_every_wrong_shape_itself(self):
        transactions = self.full_history()
        seen = set()
        for shape, _ in self.fold_nodes(transactions):
            seen.add(shape)
        self.assertEqual(seen, set(RS.FOLD_READS))
        for shape, reads in RS.FOLD_READS.items():
            for key in reads:
                for value in (None, [], {}, True, 1.5):
                    if (key, value) in (("outcome", None), ("payload", {}), ("decision", {})):
                        continue
                    with self.subTest(shape=shape, key=key, value=value):
                        bad = copy.deepcopy(transactions)
                        dict(reversed(list(self.fold_nodes(bad))))[shape][key] = value
                        with self.assertRaises(RS._FoldError):
                            RS._fold(bad)
                with self.subTest(shape=shape, missing=key):
                    bad = copy.deepcopy(transactions)
                    del dict(reversed(list(self.fold_nodes(bad))))[shape][key]
                    with self.assertRaises(RS._FoldError):
                        RS._fold(bad)

    def fold_reads(self, transactions):
        reads = set()
        RS._fold([{"kind": tx["kind"], "events": record_reads(tx["events"], "event", reads)}
                  for tx in transactions])
        return reads

    def test_st52c_fold_reads_only_the_inventory(self):
        transactions = self.full_history()
        inventory = {(shape, key) for shape, reads in RS.FOLD_READS.items() for key in reads}
        inventory |= {("event", key) for key in RS.FOLD_READS["plan_contract_bound"]}
        self.assertEqual(self.fold_reads(transactions) - inventory, set())
        real = RS._binding_of

        def one_more_read(event):
            event["payload"]["evidence_ref"]
            return real(event)

        with mock.patch.object(RS, "_binding_of", side_effect=one_more_read):
            self.assertEqual(self.fold_reads(transactions) - inventory,
                             {("plan_contract_bound", "evidence_ref")})

    def test_st52i_injected_defects_are_internal_exceptions(self):
        import run_event

        self.to_verifying()
        for owner, name in ((run_event, "_validate_payload"), (RS, "_binding_of")):
            for error in (TypeError("injected"), KeyError("injected"), ValueError("injected")):
                with self.subTest(name=name, error=error), \
                        mock.patch.object(owner, name, side_effect=error):
                    self.assert_invalid("internal_exception")
            with mock.patch.object(owner, name, side_effect=MemoryError), self.assertRaises(MemoryError):
                RS.load_run(self.root, RID)

    def test_st52d_schema_3(self):
        self.create()
        body = {"schema_version": "3", "run_id": RID, "transactions": self.stored()["transactions"]}
        self.path(".json").write_bytes(canonical_bytes({**body, "snapshot_ref": digest(body)}))
        self.assert_invalid("encoding")

    def test_checkpoint_advances_on_each_axis(self):
        self.assertEqual((RS.CHECKPOINT_TAIL_MAX, RS.CHECKPOINT_TAIL_MAX_EVENTS,
                          RS.CHECKPOINT_TAIL_MAX_BYTES, RS.TERMINAL_RESERVE_BYTES),
                         (64, 64, 262_144, 27_072))
        writes = {
            "create": (0, lambda: self.create()),
            "commit": (3, lambda: RS.commit(self.root, RID, 2, 3, [wdraft(2), wdraft(3)])),
            "conflict": (3, lambda: RS.commit(self.root, RID, 1, 2, [wdraft(2)])),
        }

        def after(name, write, start, **limits):
            self.tearDown()
            self.setUp()
            if name != "create":
                self.to_verifying()
                self.store(self.stored()["transactions"], start)
            with mock.patch.multiple(RS, **{"CHECKPOINT_TAIL_MAX": RS.CHECKPOINT_TAIL_MAX, **limits}):
                try:
                    write()
                except RS.StateConflict:
                    pass
            return self.stored()

        for name, (envelopes, write) in writes.items():
            for start in range(envelopes + 1):
                doc = after(name, write, start)
                self.assertEqual(doc["checkpoint"], self.expected_checkpoint(start))
                tail = doc["transactions"][start:]
                for axis, size in (
                    ("CHECKPOINT_TAIL_MAX", len(tail)),
                    ("CHECKPOINT_TAIL_MAX_EVENTS", sum(len(tx["events"]) for tx in tail)),
                    ("CHECKPOINT_TAIL_MAX_BYTES", len(canonical_bytes(tail)) - 2),
                    ("CHECKPOINT_TAIL_MAX_NODES", sum(map(count_values, tail))),
                ):
                    for limit, want in ((size + 1, start), (size, envelopes + 1)):
                        with self.subTest(write=name, start=start, axis=axis, limit=limit):
                            after(name, write, start, **{axis: limit})
                            self.assertEqual(self.checkpoint(), self.expected_checkpoint(want))
                            RS.load_run(self.root, RID)

    def test_st63_tail_node_axis(self):
        limit = RS.CHECKPOINT_TAIL_MAX_NODES
        self.assertEqual(limit, 4096)
        self.to_verifying()
        start = self.stored()["transactions"]
        conflict_envelope = {"kind": "conflict", "events": [new_event(SMALL_DRAFTS["state_conflict"], 7, 2)]}
        for name, token, added in (("commit", (2, 4), 16), ("conflict", (1, 2), count_values(conflict_envelope))):
            for tail, advanced in ((limit - 1, False), (limit, True)):
                with self.subTest(write=name, tail=tail):
                    transactions = with_nodes(start, count_values(start) + tail - added)
                    self.store(transactions, len(start))
                    try:
                        RS.commit(self.root, RID, *token, [wdraft(2)])
                    except RS.StateConflict:
                        pass
                    transactions = self.stored()["transactions"]
                    self.assertEqual(sum(map(count_values, transactions[len(start):])), tail)
                    self.assertEqual(self.checkpoint(),
                                     self.expected_checkpoint(len(transactions) if advanced else len(start)))
                    self.assert_same_with_full_validation()

    def test_st63_create_at_the_tail_byte_bound(self):
        limit = RS.CHECKPOINT_TAIL_MAX_BYTES
        room = limit - len(canonical_bytes({"kind": "create", "events": [new_event(pdraft("x"), 1, 0)]}))
        for size, tx_count in ((room, 0), (room + 1, 1)):
            with self.subTest(size=size):
                self.tearDown()
                self.setUp()
                RS.create_run(self.root, RID, dict(BIND), pdraft("x" * size))
                self.assertEqual(self.checkpoint(), self.expected_checkpoint(tx_count))
                self.assert_same_with_full_validation()

    def assert_same_with_full_validation(self):
        loaded = RS.load_run(self.root, RID)
        self.store(self.stored()["transactions"], 0)
        self.assertEqual({**loaded, "snapshot_ref": None},
                         {**RS.load_run(self.root, RID), "snapshot_ref": None})

    def test_st58_st59b_resume_and_append(self):
        self.to_verifying()
        transactions = self.stored()["transactions"]
        self.assertEqual([len(tx["events"]) for tx in transactions], [1, 2, 2])
        parsed, real_parse = [], RS._parse_json

        def parse(raw):
            parsed.append(real_parse(raw))
            return parsed[-1]

        calls = {
            "load": (lambda: RS.load_run(self.root, RID), 0),
            "commit": (lambda: RS.commit(self.root, RID, 2, 3, [wdraft(2), wdraft(3)], None), 2),
            "conflict": (lambda: RS.commit(self.root, RID, 1, 2, [wdraft(2)]), 1),
        }
        for tx_count, events in ((0, 0), (2, 3), (3, 5)):
            for name, (call, appended) in calls.items():
                with self.subTest(call=name, tx_count=tx_count):
                    self.store(transactions, tx_count)
                    parsed.clear()
                    with self.spy_resume() as resume, \
                            mock.patch.object(RS, "_parse_json", side_effect=parse), \
                            mock.patch.object(RS, "append_event", side_effect=RS.append_event) as append, \
                            mock.patch.object(RS, "validate_append") as whole:
                        try:
                            call()
                        except RS.StateConflict:
                            pass
                    resume.assert_called_once()
                    self.assertEqual(resume.call_args.kwargs,
                                     {"verified_prefix": events, "adopt_prefix": True})
                    mine = [event for tx in parsed[0]["transactions"] for event in tx["events"]]
                    given = resume.call_args.args[0]
                    self.assertEqual(list(map(id, given[:5])), list(map(id, mine[:5])))
                    self.assertEqual(append.call_count, appended)
                    whole.assert_not_called()
        self.assertFalse(hasattr(RS, "validate_stream"))

    def test_former_raw_type_errors_are_rejected(self):
        self.to_verifying()

        def failure(ref):
            return draft("failure_recorded", {"failure": {
                "id": "f:1", "observation": "o", "fingerprint": "fp", "evidence_refs": [ref],
                "verification_ref": "v1", "cause_hypothesis": "h", "repairability": "r", "result": "x"}})

        start = self.path(".json").read_bytes()
        for bad in ([], {}, ["v1"], {"a": 1}):
            with self.subTest(value=bad):
                self.path(".json").write_bytes(start)
                before = self.files()
                with self.assertRaises(RS.ValidationRejected):
                    RS.commit(self.root, RID, 2, 3, [failure(bad)])
                self.assert_unchanged(before)
                value = vdraft("v2")
                value["payload"]["verification"]["verifier_id"] = bad
                RS.commit(self.root, RID, 2, 3, [value])
                before = self.files()
                ready = ddraft(6, ["v2"], "VERIFYING", "stop")
                ready["payload"]["decision"].update(outcome="MERGE_READY", artifact_ref=A)
                with self.assertRaises(RS.ValidationRejected):
                    RS.commit(self.root, RID, 2, 4, [ready])
                self.assert_unchanged(before)
        self.path(".json").write_bytes(start)
        RS.commit(self.root, RID, 2, 3, [failure("v1")])

    def test_st52f_rejected_commit_keeps_the_checkpoint(self):
        self.to_verifying()
        transactions = self.stored()["transactions"]
        bad_event = wdraft(3)
        bad_event["payload"]["artifact_ref"] = "nope"
        for tx_count in (3, 0):
            for later in (bad_event, wdraft(2)):
                with self.subTest(tx_count=tx_count, later=later), \
                        mock.patch.object(RS, "CHECKPOINT_TAIL_MAX", 4):
                    self.store(transactions, tx_count)
                    before = self.files()
                    with self.assertRaises(RS.ValidationRejected):
                        RS.commit(self.root, RID, 2, 3, [wdraft(2), later])
                    self.assert_unchanged(before)
                    RS.commit(self.root, RID, 2, 3, [wdraft(2)])
                    self.assertEqual(self.checkpoint(), self.expected_checkpoint(3 if tx_count else 4))

    def test_st30f_terminal_commit_advances_at_the_byte_bound(self):
        def largest(seq):
            value = terminal(seq - 1, ["v1"], "VERIFYING")
            decision = value["payload"]["decision"]
            decision["failure_fingerprints"] = ["x"]
            room = MAX_DECISION_EVENT_BYTES - len(canonical_bytes(new_event(value, seq, 2)))
            decision["failure_fingerprints"] = ["x" * (room + 1)]
            return value

        self.to_verifying()
        transactions = self.stored()["transactions"]
        widest = "run-event-validator/999999"
        for stored_ref, current in ((VALIDATOR_REF, VALIDATOR_REF), ("run-event-validator/1", widest)):
            with self.subTest(current=current):
                self.store(transactions, 0, stored_ref)
                size = len(self.path(".json").read_bytes())
                width = len(canonical_bytes(self.checkpoint()))
                bound = size + RS.CHECKPOINT_MAX_BYTES - width + RS.TERMINAL_RESERVE_BYTES
                with mock.patch.multiple(RS, VALIDATOR_REF=current, CHECKPOINT_TAIL_MAX=4):
                    before = self.files()
                    with mock.patch.object(RS, "MAX_SNAPSHOT_BYTES", bound - 1), \
                            self.assertRaises(RS.SnapshotCapacityExceeded):
                        RS.commit(self.root, RID, 2, 3, [largest(6)])
                    self.assert_unchanged(before)
                    with mock.patch.object(RS, "MAX_SNAPSHOT_BYTES", bound):
                        with self.assertRaises(RS.SnapshotCapacityExceeded):
                            RS.commit(self.root, RID, 2, 3, [wdraft(2)])
                        done = RS.commit(self.root, RID, 2, 3, [largest(6)])["snapshot"]
                        self.assertTrue(done["terminal"])
                        self.assertEqual(RS.load_run(self.root, RID), done)
                    self.assertEqual((self.checkpoint()["tx_count"], self.checkpoint()["validator_ref"]),
                                     (4, current))
                    self.assertLessEqual(len(self.path(".json").read_bytes()), bound)
        limit = RS.MAX_SNAPSHOT_BYTES
        self.assertEqual(RS.CHECKPOINT_MAX_BYTES, len(canonical_bytes({
            "tx_count": limit, "prefix_len": limit, "prefix_sha256": "0" * 64, "validator_ref": widest})))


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

    def test_st14_duplicate_key_in_pending(self):
        self.create()
        before = self.path(".json").read_bytes()
        marker = canonical_bytes({"run_id": RID, "new_snapshot_ref": P,
                                  "old_snapshot_ref": json.loads(before)["snapshot_ref"]})
        self.path(".pending").write_bytes(marker)
        RS.load_run(self.root, RID)  # control: without the duplicate the marker is resolved
        self.assertFalse(self.path(".pending").exists())
        doubled = b'{"run_id":' + canonical_bytes(RID) + b"," + marker[1:]
        self.path(".pending").write_bytes(doubled)
        with self.assertRaises(RS.RunHalted) as caught:
            RS.load_run(self.root, RID)
        self.assertEqual(caught.exception.reason, "DURABILITY_UNKNOWN")
        self.assertEqual(self.path(".json").read_bytes(), before)
        self.assertEqual(self.path(".pending").read_bytes(), doubled)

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

    def test_st52e_fault_matrix_with_an_advancing_checkpoint(self):
        old_file, halted, new_file = "old", "halted", "new"
        expected = {
            "after-temp-flush": old_file, "after-pending-tmp": old_file, "after-pending-replace": old_file,
            "after-pending-dir-flush": old_file, "before-replace": old_file,
            "after-replace": halted, "after-step14": halted,
            "after-pending-removal": new_file, "after-pending-removal-flush": new_file,
        }
        for name, token in (("commit", (0, 2)), ("conflict", (0, 1))):
            def write():
                RS.commit(self.root, RID, *token, [wdraft(2)])

            for label, want in expected.items():
                with self.subTest(write=name, label=label), \
                        mock.patch.object(RS, "CHECKPOINT_TAIL_MAX", 3):
                    self.tearDown()
                    self.setUp()
                    self.create()
                    RS.commit(self.root, RID, 0, 1, [wdraft(1)])
                    old = self.path(".json").read_bytes()
                    try:
                        write()
                    except RS.StateConflict:
                        pass
                    new = self.path(".json").read_bytes()
                    self.assertEqual([json.loads(data)["checkpoint"]["tx_count"] for data in (old, new)],
                                     [0, 3])
                    self.path(".json").write_bytes(old)
                    with self.crash_at(label), self.assertRaises(Crash):
                        write()
                    self.assertEqual(self.path(".json").read_bytes(), old if want == old_file else new)
                    if want == halted:
                        self.assertEqual(self.outcome(), "DURABILITY_UNKNOWN")
                    else:
                        RS.load_run(self.root, RID)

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

    def halt_without_a_directory_flush(self):
        self.create()
        with self.flush_fails("dir:halt"), self.assertRaises(RS.RuntimeUnwritable):
            RS.halt_run(self.root, RID, "CALLER_STOP", "first")

    def test_st48m_a_repeated_halt_flushes_the_directory(self):
        self.halt_without_a_directory_flush()
        with mock.patch.object(RS, "_flush", wraps=RS._flush) as flush:
            RS.halt_run(self.root, RID, "RUN_MISSING", "second")
        self.assertEqual([call.args[1] for call in flush.call_args_list], ["dir:halt"])

    def test_st48m_b_repeated_halt_reports_a_failed_flush(self):
        self.halt_without_a_directory_flush()
        with self.flush_fails("dir:halt"), self.assertRaises(RS.RuntimeUnwritable):
            RS.halt_run(self.root, RID, "RUN_MISSING", "second")

    def test_st48m_c_repeated_halt_keeps_the_first_marker(self):
        self.halt_without_a_directory_flush()
        first = self.path(".halt").read_bytes()
        marker = json.loads(first)
        self.assertEqual((marker["reason"], marker["evidence"]), ("CALLER_STOP", "first"))
        with self.flush_fails("dir:halt"):
            try:
                RS.halt_run(self.root, RID, "RUN_MISSING", "second")
            except RS.RuntimeUnwritable:
                pass
        RS.halt_run(self.root, RID, "RUN_MISSING", "third")
        self.assertEqual(self.path(".halt").read_bytes(), first)

    def test_st48m_halt_over_a_leftover_temp_file(self):
        self.create()
        self.path(".halt.tmp").write_bytes(b"leftover")
        RS.halt_run(self.root, RID, "CALLER_STOP", "x")
        marker = json.loads(self.path(".halt").read_bytes())
        self.assertEqual((marker["reason"], marker["evidence"]), ("CALLER_STOP", "x"))
        self.assertFalse(os.path.lexists(self.path(".halt.tmp")))

    def check_failed_halt_keeps_the_stop(self, leave, fault, recovers):
        self.create()
        leave(self.path(".halt.tmp"))

        def assert_halted():
            for call in (lambda: RS.load_run(self.root, RID),
                         lambda: RS.commit(self.root, RID, 0, 1, [wdraft(1)])):
                self.assertRaises(RS.RunHalted, call)

        assert_halted()
        with fault, self.assertRaises(RS.RuntimeUnwritable):
            RS.halt_run(self.root, RID, "CALLER_STOP", "x")
        self.assertTrue(os.path.lexists(self.path(".halt.tmp")))
        assert_halted()
        if recovers:
            RS.halt_run(self.root, RID, "CALLER_STOP", "x")
            self.assertEqual(json.loads(self.path(".halt").read_bytes())["reason"], "CALLER_STOP")
        else:
            with self.assertRaises(RS.RuntimeUnwritable):
                RS.halt_run(self.root, RID, "CALLER_STOP", "x")
        assert_halted()

    def os_fails(self, name):
        return mock.patch.object(RS.os, name, side_effect=OSError(errno.EIO, "injected " + name))

    def test_st48n_a_write_fails(self):
        self.check_failed_halt_keeps_the_stop(pathlib.Path.touch, self.os_fails("write"), True)

    def test_st48n_a_file_flush_fails(self):
        self.check_failed_halt_keeps_the_stop(pathlib.Path.touch, self.flush_fails("file:halt"), True)

    def test_st48n_b_dangling_symlink(self):
        self.check_failed_halt_keeps_the_stop(
            lambda path: path.symlink_to(path.with_name("missing")), contextlib.nullcontext(), False)

    def test_st48n_c_rename_fails(self):
        self.check_failed_halt_keeps_the_stop(pathlib.Path.touch, self.os_fails("rename"), True)

    def test_st48n_d_no_entry_before(self):
        self.create()
        with self.flush_fails("file:halt"), self.assertRaises(RS.RuntimeUnwritable):
            RS.halt_run(self.root, RID, "CALLER_STOP", "x")
        self.assertFalse(os.path.lexists(self.path(".halt.tmp")))
        self.assertEqual(RS.load_run(self.root, RID)["position"], 1)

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

    def test_st30g_stored_run_above_the_event_bound(self):
        self.assertEqual(RS.MAX_EVENTS_PER_RUN, 1024)
        self.to_verifying()
        transactions = self.stored()["transactions"]
        first = sum(len(tx["events"]) for tx in transactions) + 1
        transactions += [{"kind": "commit", "events": [new_event(wdraft(seq), seq, 2)]}
                         for seq in range(first, 1025)]
        self.store(transactions, len(transactions))
        with mock.patch.object(RS, "MAX_EVENTS_PER_RUN", 2048):
            written = RS.commit(self.root, RID, 2, len(transactions), [wdraft(1025)])["snapshot"]
        before = self.files()
        snap = RS.load_run(self.root, RID)
        self.assertEqual(snap, written)
        self.assertEqual((len(snap["events"]), snap["lifecycle_state"]), (1025, "VERIFYING"))
        for value in (wdraft(1026), terminal(1025, ["w:1025"], "VERIFYING")):
            with self.subTest(event_type=value["event_type"]):
                with self.assertRaises(RS.SnapshotCapacityExceeded):
                    RS.commit(self.root, RID, 2, snap["position"], [value])
                self.assert_unchanged(before)
        RS.halt_run(self.root, RID, "CALLER_STOP", "x")
        with self.assertRaises(RS.RunHalted):
            RS.load_run(self.root, RID)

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
        widening = RS.CHECKPOINT_MAX_BYTES - len(canonical_bytes(self.stored()["checkpoint"]))
        with mock.patch.object(RS, "MAX_SNAPSHOT_BYTES",
                               len(before) + widening + RS.TERMINAL_RESERVE_BYTES):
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


def with_nodes(transactions, nodes):
    """`transactions` and one evidence envelope, together exactly `nodes` JSON values."""
    last = transactions[-1]["events"][-1]

    def envelope(size):
        return {"kind": "commit", "events": [
            new_event(rdraft([0] * size, "fill"), last["event_seq"] + 1, last["revision"])]}

    free = nodes - count_values(transactions) - count_values(envelope(0))
    return [*transactions, envelope(free)]


SMALL_DRAFTS = {
    "worker_completed": wdraft(1),
    "verification_recorded": vdraft("v1"),
    "failure_recorded": draft("failure_recorded", {"failure": {
        "id": "f:1", "observation": "o", "fingerprint": "fp", "evidence_refs": ["v1"],
        "verification_ref": "v1", "cause_hypothesis": "h", "repairability": "r", "result": "x"}}),
    "artifact_changed": draft("artifact_changed", {
        "before_artifact_ref": A, "after_artifact_ref": P, "changed_paths": ["a.py"], "evidence_ref": "a:1"}),
    "repair_attempted": rdraft(["e:1"]),
    "progress_assessed": draft("progress_assessed", {"progress": {
        "previous_failure_fingerprint": None, "current_failure_fingerprint": "fp", "artifact_changed": True,
        "evidence_delta": [], "resolved_blockers": [], "introduced_blockers": [], "no_progress": False}}),
    "pr_convergence_recorded": draft("pr_convergence_recorded", {
        "convergence": {"ci": "pass", "required_reviews": "pass", "blocking_threads": 0,
                        "conflict": False, "scope": "pass"},
        "observed_artifact_ref": A, "evidence_refs": ["c:1"]}),
    "policy_verdict_recorded": draft("policy_verdict_recorded", {
        "verdict": "AUTO_APPROVED", "observed_artifact_ref": A, "evidence_refs": ["p:1"]}),
    "blockers_observed": draft("blockers_observed", {
        "observed_artifact_ref": A, "blockers": [], "evidence_refs": ["b:1"]}),
    "decision_made": ddraft(1, ["v1", "v2"], "VERIFYING", "repair"),
    "state_transitioned": draft("state_transitioned", {"from_state": "PLAN_VERIFYING", "to_state": "EXECUTING"}),
    "state_conflict": draft("state_conflict", {"expected_revision": 0, "actual_revision": 0,
                                               "expected_position": 1, "actual_position": 2}),
}


class NodeBoundTests(WriteCheckBase):
    """At most MAX_SNAPSHOT_NODES JSON values in one Run (ST-56 series, ST-30e)."""

    def setUp(self):
        super().setUp()
        self.to_verifying()
        self.start = self.stored()["transactions"]
        self.bound = RS.MAX_SNAPSHOT_NODES - RS.TERMINAL_RESERVE_NODES

    def store_nodes(self, nodes, start=None):
        transactions = with_nodes(start or self.start, nodes)
        self.assertEqual(count_values(transactions), nodes)
        self.store(transactions, len(transactions))

    def nodes(self):
        return count_values(self.stored()["transactions"])

    def test_st56_non_terminal_commit(self):
        self.assertEqual((RS.MAX_SNAPSHOT_NODES, RS.TERMINAL_RESERVE_NODES), (65_536, 5_376))
        commit = lambda: RS.commit(self.root, RID, 2, 4, [wdraft(2)])  # noqa: E731
        self.store_nodes(self.bound - 16 + 1)
        self.assert_refused(RS.SnapshotCapacityExceeded, commit)
        self.store_nodes(self.bound - 16)
        commit()
        self.assertEqual(self.nodes(), self.bound)
        self.assertEqual(RS.load_run(self.root, RID)["position"], 5)

    def test_st56a_conflict_recording(self):
        def conflict():
            with self.assertRaises(RS.StateConflict) as caught:
                RS.commit(self.root, RID, 1, 2, [wdraft(2)])
            return caught.exception.conflict_evidence

        size = count_values({"kind": "conflict", "events": [
            new_event(SMALL_DRAFTS["state_conflict"], 7, 2)]})
        self.store_nodes(self.bound - size + 1)
        before = self.files()
        self.assertEqual(conflict(), "suppressed")
        self.assert_unchanged(before)
        self.store_nodes(self.bound - size)
        self.assertNotEqual(conflict(), "suppressed")
        self.assertEqual(self.nodes(), self.bound)

    def test_st56b_st30e_largest_terminal_decisions_at_the_bound(self):
        from fixtures.decision_event_worst_case import worst_case_event

        def pf5(last_seq):
            decision = worst_case_event(
                "HUMAN_ESCALATED", artifact=True, input_count=MAX_INPUT_REFS)["payload"]["decision"]
            return draft("decision_made", {"decision": {
                **decision, "input_last_event_seq": last_seq, "contract_bound_seq": 1,
                "decided_in_state": "VERIFYING"}})

        context = {"run_id": RID, "revision": 2, **BIND}
        for name, value in (("most values", densest_decision(context, 7, "VERIFYING")), ("PF-5", pf5(7))):
            with self.subTest(decision=name):
                refs = draft("blockers_observed", {
                    "observed_artifact_ref": A, "blockers": [],
                    "evidence_refs": value["payload"]["decision"]["inputs"]})
                self.store_nodes(self.bound, [*self.start, {"kind": "commit", "events": [new_event(refs, 6, 2)]}])
                self.assert_refused(RS.SnapshotCapacityExceeded,
                                    lambda: RS.commit(self.root, RID, 2, 5, [wdraft(2)]))
                done = RS.commit(self.root, RID, 2, 5, [value])["snapshot"]
                self.assertTrue(done["terminal"])
                self.assertLessEqual(self.nodes() - self.bound, RS.TERMINAL_RESERVE_NODES)
                self.assertEqual(RS.load_run(self.root, RID), done)

    def test_st56c_stored_history(self):
        limit = RS.MAX_SNAPSHOT_NODES
        plain, spaced = (lambda data: data), (lambda data: data.replace(b'"r:fill"', b' "r:fill"'))
        everything = len(self.start) + 1
        for tx_count in (0, everything - 1, everything):
            for nodes, stored, reason in ((limit, plain, None), (limit + 1, plain, "capacity"),
                                          (limit, spaced, "encoding"), (limit + 1, spaced, "capacity")):
                if tx_count == everything and stored is spaced:
                    continue  # the prefix is not encoded again
                with self.subTest(nodes=nodes, tx_count=tx_count, reason=reason):
                    transactions = with_nodes(self.start, nodes)
                    self.store(transactions, tx_count, stored=stored)
                    if reason is None:
                        RS.load_run(self.root, RID)
                        continue
                    error = self.assert_refused(RS.SnapshotInvalid, lambda: RS.load_run(self.root, RID))
                    self.assertEqual(error.reason, reason)

    def test_st56d_counting_rule(self):
        counted = []
        real = RS._check_capacity

        def check(events, size, nodes, *rest):
            counted.append(nodes)
            return real(events, size, nodes, *rest)

        with mock.patch.object(RS, "_check_capacity", side_effect=check):
            self.path(".json").unlink()
            self.create()
            self.assertEqual((counted[-1], self.nodes()), (19, 19))
            self.commit(rdraft([1, 1.5, "x", True, None, [], {}, {"key": [1]}]))
            self.assertEqual((counted[-1], self.nodes()), (49, 49))
            self.commit_conflict()
            self.assertEqual((counted[-1], self.nodes()), (67, 67))
            RS.commit(self.root, RID, 0, 2, [wdraft(1), vdraft("v1")], "EXECUTING")
            self.assertEqual(counted[-1], self.nodes())

    def commit_conflict(self):
        with self.assertRaises(RS.StateConflict):
            self.commit(wdraft(1))

    def test_st56e_what_fits(self):
        from run_event import EVENT_PAYLOAD_KEYS

        self.assertEqual({*SMALL_DRAFTS, "plan_contract_bound"}, set(EVENT_PAYLOAD_KEYS))
        full = {name: 1 + 1022 * count_values({"kind": "commit", "events": [new_event(value, 2, 0)]})
                for name, value in SMALL_DRAFTS.items()}
        self.assertEqual((min(full.values()), max(full.values())), (16_353, 27_595))
        self.assertLessEqual(max(full.values()), self.bound)
        decision = ddraft(1, SHORT_IDS[:MAX_INPUT_REFS], "VERIFYING", "repair")
        self.assertEqual(count_values({"kind": "commit", "events": [new_event(decision, 2, 0)]}), 281)


class ExitReserveTests(WriteCheckBase):
    """At a bound, a Run in a Decision state can end and any other can be halted (ST-60 series)."""

    def setUp(self):
        super().setUp()
        patcher = mock.patch.object(RS, "_flush")
        patcher.start()
        self.addCleanup(patcher.stop)

    def reset(self):
        for name in os.listdir(self.root):
            os.unlink(os.path.join(self.root, name))
        return self.create()

    # --- writes on the current state ---
    def write(self, drafts, to=None):
        snap = RS.load_run(self.root, RID)
        return RS.commit(self.root, RID, snap["revision"], snap["position"], drafts, to)["snapshot"]

    def decision(self, action, outcome=None, cite=None):
        snap = RS.load_run(self.root, RID)
        last = snap["events"][-1]
        value = ddraft(last["event_seq"], [cite or last["event_ref"]], snap["lifecycle_state"], action, outcome)
        if outcome:
            value["payload"]["decision"]["stop_reasons"] = ["BUDGET_EXHAUSTED"]
        return value

    def note(self):
        return self.write([wdraft(f"n{self.last_seq(RS.load_run(self.root, RID))}")])

    def execute(self):
        return self.write([], "EXECUTING")

    def verify(self):
        return self.write([], "VERIFYING")

    def diagnose(self):
        return self.write([self.decision("repair")], "DIAGNOSING")

    def repair(self):
        return self.write([self.decision("repair")], "REPAIRING")

    def replan(self):
        return self.write([self.decision("replan")], "REPLANNING")

    def converge(self):
        return self.write([self.decision("continue")], "PR_CONVERGING")

    def stay(self):
        return self.write([self.decision("continue")])

    def conflict(self):
        snap = RS.load_run(self.root, RID)
        with self.assertRaises(RS.StateConflict) as caught:
            RS.commit(self.root, RID, snap["revision"], snap["position"] - 1, [wdraft("stale")])
        return caught.exception.conflict_evidence

    # Each row of plan "Reserve until termination": the writes that lead to it, and its steps.
    ROWS = {
        "PLAN_VERIFYING": (("note",), 0),
        "EXECUTING": (("execute",), 0),
        "REPAIRING": (("execute", "verify", "diagnose", "repair"), 0),
        "REPLANNING": (("execute", "verify", "diagnose", "replan"), 0),
        "VERIFYING": (("execute", "verify"), 0),
        "DIAGNOSING": (("execute", "verify", "diagnose"), 0),
        "PR_CONVERGING, entered": (("execute", "verify", "converge"), 0),
        "PR_CONVERGING, continue": (("execute", "verify", "converge", "stay"), 1),
        "PR_CONVERGING, evidence": (("execute", "verify", "converge", "stay", "note"), 0),
    }
    STOPPED = ("PLAN_VERIFYING", "EXECUTING", "REPAIRING", "REPLANNING")
    BOUNDS = ("MAX_EVENTS_PER_RUN", "MAX_SNAPSHOT_BYTES", "MAX_SNAPSHOT_NODES")

    def used(self, bound):
        doc = self.stored()
        if bound == "MAX_EVENTS_PER_RUN":
            return sum(len(tx["events"]) for tx in doc["transactions"])
        if bound == "MAX_SNAPSHOT_NODES":
            return count_values(doc["transactions"])
        return (len(self.path(".json").read_bytes()) + RS.CHECKPOINT_MAX_BYTES
                - len(canonical_bytes(doc["checkpoint"])))

    def left(self, bound, steps):
        reserve, step = {
            "MAX_EVENTS_PER_RUN": (1, 1), "MAX_SNAPSHOT_BYTES": (27_072, 4_096),
            "MAX_SNAPSHOT_NODES": (5_376, 64)}[bound]
        return reserve + steps * step

    def at_each_bound(self, rows, then):
        """`then(row, bound)` after the last write of a row left exactly the reserve of a bound."""
        for row in rows:
            writes, steps = self.ROWS[row]
            for bound in self.BOUNDS:
                with self.subTest(row=row, bound=bound):
                    self.reset()
                    for name in writes[:-1]:
                        getattr(self, name)()
                    before = self.path(".json").read_bytes()
                    last = getattr(self, writes[-1])
                    last()
                    accepted = self.path(".json").read_bytes()
                    limit = self.used(bound) + self.left(bound, steps)
                    self.path(".json").write_bytes(before)
                    with mock.patch.object(RS, bound, limit - 1):
                        self.assert_refused(RS.SnapshotCapacityExceeded, last)
                    with mock.patch.object(RS, bound, limit):
                        last()
                        self.assertEqual(self.path(".json").read_bytes(), accepted)
                        then(row, bound)

    # --- events of an exact size ---
    def exact_evidence(self, nodes, size):
        """An evidence draft whose envelope and separator hold `nodes` values in `size` bytes."""
        snap = RS.load_run(self.root, RID)
        seq = self.last_seq(snap) + 1

        def envelope(delta):
            value = rdraft(delta, seq)
            return value, {"kind": "commit", "events": [new_event(value, seq, snap["revision"])]}

        delta = [0] * (nodes - count_values(envelope([""])[1])) + [""]
        delta[-1] = "x" * (size - 1 - len(canonical_bytes(envelope(delta)[1])))
        value, measured = envelope(delta)
        self.assertEqual((count_values(measured), len(canonical_bytes(measured)) + 1), (nodes, size))
        return value

    def terminal_decisions(self):
        """The terminal Decisions with the most bytes and with the most values, citing the newest ref."""
        snap = RS.load_run(self.root, RID)
        seq = self.last_seq(snap) + 1
        for most in ("bytes", "values"):
            value = self.decision("stop", "HUMAN_ESCALATED")
            fill_fingerprints(value, {"run_id": RID, "revision": snap["revision"], **BIND}, seq,
                              one=most == "bytes")
            size = len(canonical_bytes(new_event(value, seq, snap["revision"])))
            self.assertLessEqual(MAX_DECISION_EVENT_BYTES - size, 0 if most == "bytes" else 5)
            yield value

    def assert_can_end(self):
        raw = self.path(".json").read_bytes()
        for value in list(self.terminal_decisions()):
            self.path(".json").write_bytes(raw)
            self.assertTrue(self.write([value])["terminal"])
            self.assertTrue(RS.load_run(self.root, RID)["terminal"])
        self.path(".json").write_bytes(raw)

    def test_st60_st60a_st60b_decision_states_can_end(self):
        self.assertEqual((RS.EXIT_STEP_EVENTS, RS.EXIT_STEP_BYTES, RS.EXIT_STEP_NODES), (1, 4096, 64))

        def end(row, bound):
            if self.ROWS[row][1]:
                self.write([self.exact_evidence(64, 4096)])
                self.assert_refused(RS.SnapshotCapacityExceeded, self.stay)  # ST-60b
            self.assert_can_end()

        self.at_each_bound([row for row in self.ROWS if row not in self.STOPPED], end)

    def test_st60_st60e_other_states_can_be_halted(self):
        def halt(row, bound):
            self.assert_refused(RS.SnapshotCapacityExceeded, self.note)
            raw = self.path(".json").read_bytes()
            events = RS.load_run(self.root, RID)["events"]
            RS.halt_run(self.root, RID, "CALLER_STOP", {"bound": bound})
            with self.assertRaises(RS.RunHalted) as caught:
                RS.load_run(self.root, RID)
            self.assertEqual(caught.exception.reason, "CALLER_STOP")
            self.assertEqual(self.path(".json").read_bytes(), raw)
            evidence = project_run_evidence(events, H)
            self.assertEqual((evidence["evidence_status"], evidence["outcome"]), ("partial", None))

        self.at_each_bound(self.STOPPED, halt)

    def test_st60c_conflicts_do_not_use_the_exit_step(self):
        for bound in self.BOUNDS:
            with self.subTest(bound=bound):
                self.reset()
                for name in self.ROWS["PR_CONVERGING, continue"][0]:
                    getattr(self, name)()
                before = self.path(".json").read_bytes()
                self.conflict()
                limit = self.used(bound) + self.left(bound, 1)
                self.path(".json").write_bytes(before)
                with mock.patch.object(RS, bound, limit):
                    self.assertNotEqual(self.conflict(), "suppressed")
                    self.assertEqual(self.stored()["transactions"][-1]["kind"], "conflict")
                    self.assertEqual(self.conflict(), "suppressed")
                    self.assert_can_end()
                    self.write([self.exact_evidence(64, 4096)])
                    self.assertEqual(self.conflict(), "suppressed")
                    self.assert_can_end()

    def test_st60g_larger_evidence_is_refused_then_the_minimal_form_ends_the_run(self):
        def long_id(prefix):
            return prefix + "x" * (MAX_REF_CHARS - len(prefix))

        def minimal():
            return draft("verification_recorded", {"verification": {
                "id": long_id("id"), "verifier_id": long_id("by"), "kind": "deterministic", "status": "pass",
                "bound_artifact_ref": A, "evidence_refs": [long_id("ref")]}})

        def then(row, bound):
            start = self.path(".json").read_bytes()
            for conflict_at in (None, "before the minimal evidence", "after the Decision was built"):
                with self.subTest(conflict=conflict_at):
                    self.path(".json").write_bytes(start)
                    larger = {
                        "MAX_EVENTS_PER_RUN": lambda: [wdraft("a"), wdraft("b")],
                        "MAX_SNAPSHOT_BYTES": lambda: [self.exact_evidence(64, 4097)],
                        "MAX_SNAPSHOT_NODES": lambda: [self.exact_evidence(65, 4096)],
                    }[bound]()
                    self.assert_refused(RS.SnapshotCapacityExceeded, lambda: self.write(larger))
                    if conflict_at == "before the minimal evidence":
                        self.assertEqual(self.conflict(), "suppressed")
                        self.assertEqual(self.path(".json").read_bytes(), start)
                    self.write([minimal()])
                    added = self.stored()["transactions"][-1]
                    self.assertEqual(count_values(added), 22)
                    self.assertLessEqual(len(canonical_bytes(added)) + 1, 1165)
                    prepared = next(self.terminal_decisions())
                    if conflict_at == "after the Decision was built":
                        recorded = self.conflict() != "suppressed"
                        self.assertEqual(recorded, bound != "MAX_EVENTS_PER_RUN")
                        if recorded:
                            self.assert_refused(RS.ValidationRejected, lambda: self.write([prepared]))
                            prepared = next(self.terminal_decisions())
                    self.assertTrue(self.write([prepared])["terminal"])

        self.at_each_bound(["PR_CONVERGING, continue"], then)

    def test_st60f_refs_registered_in_advance(self):
        def register(ref):
            self.write([draft("blockers_observed", {
                "observed_artifact_ref": A, "blockers": [], "evidence_refs": [ref]})])

        self.reset()
        snap = self.execute()
        register(new_event(draft("state_transitioned", {"from_state": "EXECUTING", "to_state": "VERIFYING"}),
                           self.last_seq(snap) + 2, snap["revision"] + 1)["event_ref"])
        error = self.assert_refused(RS.ValidationRejected, self.verify)
        self.assertIn("duplicate event_ref", str(error))
        RS.halt_run(self.root, RID, "CALLER_STOP", None)
        with self.assertRaises(RS.RunHalted):
            RS.load_run(self.root, RID)

        self.reset()
        self.execute()
        snap = self.verify()
        exact = self.decision("stop", "HUMAN_ESCALATED")
        exact["payload"]["decision"]["input_last_event_seq"] += 1
        register(new_event(exact, self.last_seq(snap) + 2, snap["revision"])["event_ref"])
        error = self.assert_refused(RS.ValidationRejected, lambda: self.write([exact]))
        self.assertIn("duplicate event_ref", str(error))
        self.assertTrue(self.write([self.decision("stop", "HUMAN_ESCALATED")])["terminal"])

    def random_write(self, rng, bound):
        snap = RS.load_run(self.root, RID)
        state, draw = snap["lifecycle_state"], rng.random()
        if draw < 0.15 and snap["position"] > 1:
            return self.conflict()
        if draw < 0.7:
            often = rng.random() < 0.85
            return {
                "PLAN_VERIFYING": self.execute, "EXECUTING": self.verify, "REPAIRING": self.verify,
                "REPLANNING": self.note, "VERIFYING": self.converge if often else self.diagnose,
                "DIAGNOSING": self.repair if often else self.replan,
                "PR_CONVERGING": self.stay if often else self.repair,
            }[state]()
        if bound == "MAX_EVENTS_PER_RUN":
            return self.write([wdraft(f"{n}-{self.last_seq(snap)}") for n in range(rng.randint(1, 2))])
        return self.write([self.exact_evidence(rng.randint(21, 70), rng.randint(900, 4500))])

    def end_or_halt(self, bound):
        snap = RS.load_run(self.root, RID)
        raw = self.path(".json").read_bytes()
        if snap["lifecycle_state"] not in RS.DECISION_STATES:
            RS.halt_run(self.root, RID, "CALLER_STOP", None)
            self.path(".halt").unlink()
            return
        last = [tx for tx in snap["transactions"] if tx["kind"] != "conflict"][-1]
        if snap["events"][last["last_event_seq"] - 1]["event_type"] == "decision_made":
            self.write([self.exact_evidence(64, 4096)])
        if bound == "MAX_EVENTS_PER_RUN":
            self.write([self.decision("stop", "HUMAN_ESCALATED")])
        else:
            self.assert_can_end()
        self.path(".json").write_bytes(raw)

    def random_histories(self, bound, histories, room):
        for seed in range(histories):
            rng = random.Random(f"{bound} {seed}")
            self.reset()
            limit = self.used(bound) + self.left(bound, 0) + rng.randint(*room)
            with self.subTest(seed=seed), mock.patch.object(RS, bound, limit):
                for _ in range(20):
                    before = self.path(".json").read_bytes()
                    try:
                        self.random_write(rng, bound)
                    except (RS.SnapshotCapacityExceeded, RS.ValidationRejected) as exc:
                        self.assertEqual(self.path(".json").read_bytes(), before)
                        if isinstance(exc, RS.ValidationRejected):  # only a Decision without a newer ref
                            self.assertIn("predate the previous decision", str(exc))
                    if self.path(".json").read_bytes() != before:
                        self.end_or_halt(bound)

    def test_st60d_random_histories_events(self):
        self.random_histories("MAX_EVENTS_PER_RUN", 300, (5, 14))

    def test_st60d_random_histories_bytes(self):
        self.random_histories("MAX_SNAPSHOT_BYTES", 40, (6_000, 20_000))

    def test_st60d_random_histories_nodes(self):
        self.random_histories("MAX_SNAPSHOT_NODES", 40, (100, 350))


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
        for padding in (0, 7640):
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
        # The checkpoint a writer of one-event commits leaves behind.
        data = snapshot_bytes(transactions, len(transactions) - len(transactions) % RS.CHECKPOINT_TAIL_MAX)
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


class LatencyVerdictTests(unittest.TestCase):
    """The verdict of perf_run_store.py (ST-32b) on made-up durations; nothing is measured here."""

    def setUp(self):
        import perf_run_store

        self.perf = perf_run_store
        self.durations = {key: [0.1] * 40 for key in perf_run_store.EXPECTED}
        self.judged = next(key for key in perf_run_store.EXPECTED if key[0] == "judged")
        self.recorded = next(key for key in perf_run_store.EXPECTED if key[0] == "recorded")

    def code(self, errors=(), gate=True):
        rows = [self.perf.group_row(*key, seconds) for key, seconds in self.durations.items()]
        return self.perf.judge(rows, errors, gate)[0]

    def run_main(self, gate="1", error_after=None):
        """`main` with `durations` in place of measurements; its code and the rows it wrote.

        The group `error_after` fails once its durations have been taken.
        """
        def fixtures():
            for group, shape, path in self.perf.EXPECTED:
                yield group, shape, (path,), lambda root, key=(group, shape): SimpleNamespace(
                    key=key, facts={}, writes={})

        def measure(root, fixture, path, samples, spent, seconds):
            seconds += self.durations[(*fixture.key, path)]
            if (*fixture.key, path) == error_after:
                raise self.perf.FixtureError("made up")

        with tempfile.TemporaryDirectory() as root, mock.patch("sys.stdout"), \
                mock.patch.dict(os.environ, {"RUN_STORE_PERF_GATE": gate}), \
                mock.patch.multiple(self.perf, fixtures=fixtures, measure=measure, gc=mock.DEFAULT,
                                    meta=lambda samples, gate: {"type": "meta", "gate": gate}):
            out = pathlib.Path(root) / "out.jsonl"
            code = self.perf.main(["--out", str(out)])
            rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
        self.assertEqual((rows[0]["type"], rows[-1]["type"]), ("meta", "verdict"))
        self.assertEqual(rows[-1]["exit_code"], code)
        return code, rows

    def test_main_reports_every_group_and_the_verdict(self):
        code, rows = self.run_main()
        self.assertEqual(code, 0)
        self.assertEqual([(row["group"], row["shape"], row["path"]) for row in rows[1:-1]], self.perf.EXPECTED)
        self.assertEqual({(row["type"], row["n"]) for row in rows[1:-1]}, {("group", 40)})

    def test_main_judges_unless_the_gate_is_0(self):
        self.durations[self.judged] = [0.3] * 40
        for gate, code in (("1", 1), ("true", 1), ("", 1), ("0", 0)):
            with self.subTest(gate=gate):
                actual, rows = self.run_main(gate)
                self.assertEqual((actual, rows[0]["gate"]), (code, gate != "0"))

    def test_main_keeps_the_durations_of_a_failed_group(self):
        self.durations[self.judged] = [0.1, 0.3]
        code, rows = self.run_main(error_after=self.judged)
        self.assertEqual(code, 2)
        errors = [row for row in rows if row["type"] == "error"]
        self.assertEqual(errors, [{
            "type": "error", **dict(zip(("group", "shape", "path"), self.judged)), "n": 2,
            "seconds": [0.1, 0.3], "error": "FixtureError: made up"}])
        self.assertEqual(rows[-1]["missing"], [list(self.judged)])
        self.assertEqual(rows[-1]["errors_above_limit"], [[*self.judged, 0.3]])

    def test_a_failed_import_is_not_above_the_limit(self):
        script = "import runpy, sys; sys.modules[sys.argv[1]] = None; runpy.run_path(sys.argv[2], run_name='__main__')"
        for module in ("run_store", "test_run_store"):
            with self.subTest(module=module):
                done = subprocess.run([sys.executable, "-B", "-c", script, module, self.perf.__file__],
                                      capture_output=True, text=True)
                self.assertEqual(done.returncode, 2)
                self.assertIn("Traceback", done.stderr)

    def measure_loads(self, load, pool=ThreadPoolExecutor):
        """Two samples of the real `measure` on a small Run, with `load` in place of the store's."""
        seconds = []
        with tempfile.TemporaryDirectory() as root:
            snapshot = RS.create_run(root, RID, dict(BIND), pdraft())["snapshot"]
            data = self.perf.path_of(root).read_bytes()
            fixture = self.perf.Fixture(
                data, {**self.perf.file_facts(data), **self.perf.state_facts(snapshot)}, {})
            with mock.patch.object(RS, "load_run", lambda *_: load() or snapshot), \
                    mock.patch.object(self.perf, "ThreadPoolExecutor", pool):
                try:
                    self.perf.measure(root, fixture, "concurrent load", 2, {"restore": 0.0}, seconds)
                except self.perf.FixtureError as exc:
                    return seconds, str(exc)
        return seconds, None

    def test_concurrent_loads_run_together_and_are_both_recorded(self):
        together = threading.Barrier(2)  # broken unless both calls are inside the store at once
        seconds, error = self.measure_loads(lambda: together.wait(timeout=2) and None)
        self.assertIsNone(error)
        self.assertEqual((len(seconds), len(set(seconds))), (2, 2))

    def test_concurrent_loads_start_together(self):
        entered, early = threading.Event(), []
        together = threading.Barrier(2)

        class SlowPool(ThreadPoolExecutor):
            """Hands over the second reader only after the first had time to go ahead alone."""
            def submit(self, *args):
                early.append(bool(self._threads) and entered.wait(0.05))
                return super().submit(*args)

        def load():
            entered.set()
            together.wait(timeout=2)

        self.assertIsNone(self.measure_loads(load, SlowPool)[1])
        self.assertEqual(early, [False, False])

    def test_concurrent_loads_that_do_not_overlap_are_an_error(self):
        doc = {"events": [None]}
        for spans, wanted in ((((0, 1), (2, 4)), "overlap"), (((2, 4), (0, 1)), "overlap"),
                              (((0, 2), (1, 3)), None)):
            with self.subTest(spans=spans), mock.patch.object(
                    self.perf, "timed", side_effect=[(*span, doc) for span in spans]):
                seconds, error = self.measure_loads(None)
                self.assertEqual(sorted(seconds), sorted(end - start for start, end in spans))
                self.assertEqual(wanted in error if wanted else error, True if wanted else None)

    def test_a_timed_conflict_is_freed_with_its_last_reference(self):
        with tempfile.TemporaryDirectory() as root:
            RS.create_run(root, RID, dict(BIND), pdraft())
            gc.disable()
            try:
                result = self.perf.timed(lambda: RS.commit(root, RID, 0, 0, [wdraft(1)]))[2]
                self.assertIsInstance(result, RS.StateConflict)
                alive = weakref.ref(result)
                del result
                self.assertIsNone(alive())
            finally:
                gc.enable()

    def test_filesystem_type(self):
        with tempfile.TemporaryDirectory() as root:
            root = pathlib.Path(root).resolve()
            mounts = root / "mounts"
            mounts.write_text(
                f"/dev/a / ext4 rw 0 0\ntmpfs {root}/a\\040b tmpfs rw 0 0\nx {root}/a xfs rw 0 0\n", "utf-8")
            for path, wanted in ((root / "a b" / "c", "tmpfs"), (root / "a", "xfs"), (root / "ab", "ext4")):
                with self.subTest(path=path.name):
                    self.assertEqual(self.perf.filesystem_type(path, mounts), wanted)
            self.assertIsNone(self.perf.filesystem_type(root, root / "missing"))

    def test_expected_groups(self):
        groups = [key[0] for key in self.perf.EXPECTED]
        self.assertEqual((groups.count("judged"), groups.count("recorded")), (84, 40))
        self.assertEqual(len(set(self.perf.EXPECTED)), 124)
        self.assertEqual(self.code(), 0)

    def test_a_missing_or_failed_group_is_incomplete(self):
        for key in (self.judged, self.recorded):
            with self.subTest(group=key[0]):
                seconds = self.durations.pop(key)
                self.assertEqual(self.code(), 2)
                self.assertEqual(self.code(gate=False), 2)
                self.durations[key] = seconds
        failed = self.perf.error_row(*self.judged[:2], None, [], ValueError("fixture"))
        self.assertEqual(self.code(errors=[failed]), 2)
        self.durations["judged", "another shape", "load"] = [0.1] * 40
        self.assertEqual(self.code(), 2)

    def test_only_judged_groups_have_a_limit(self):
        self.durations[self.judged] = [0.2] * 40
        self.assertEqual(self.code(), 0)
        self.durations[self.judged] = [0.2000001] * 40
        self.assertEqual(self.code(), 1)
        self.assertEqual(self.code(gate=False), 0)
        del self.durations[self.recorded]
        self.assertEqual(self.code(), 2)
        self.durations[self.judged], self.durations[self.recorded] = [0.1] * 40, [0.9] * 40
        self.assertEqual(self.code(), 0)

    def test_the_38th_of_40_decides(self):
        self.durations[self.judged] = [0.9, 0.8] + [0.1] * 38
        self.assertEqual(self.code(), 0)
        row = self.perf.group_row(*self.judged, self.durations[self.judged])
        self.assertEqual((row["n"], row["p95"], row["max"]), (40, 0.1, 0.9))
        self.durations[self.judged] = [0.9, 0.8, 0.7] + [0.1] * 37
        self.assertEqual(self.code(), 1)

    def test_forty_samples_when_judged(self):
        self.durations[self.recorded] = [0.1] * 39
        self.assertEqual(self.code(), 2)
        self.assertEqual(self.code(gate=False), 0)
        for gate in ({"RUN_STORE_PERF_GATE": "1"}, {}):
            with self.subTest(gate=gate), mock.patch.dict(os.environ, gate), \
                    mock.patch.object(self.perf, "fixtures") as fixtures, mock.patch("sys.stderr"):
                if not gate:
                    os.environ.pop("RUN_STORE_PERF_GATE", None)
                self.assertEqual(self.perf.main(["--samples", "39", "--out", os.devnull]), 2)
                fixtures.assert_not_called()


class StaticBoundaryTests(unittest.TestCase):
    def test_run_store_has_no_event_logic_copy(self):
        source = (HERE / "run_store.py").read_text(encoding="utf-8")
        for symbol in ("EVENT_PAYLOAD_KEYS", "_validate_payload", "_validate_decision", "def digest"):
            self.assertNotIn(symbol, source)


if __name__ == "__main__":
    unittest.main()
