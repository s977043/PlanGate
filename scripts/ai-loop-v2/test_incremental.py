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
import copy
import json
from pathlib import Path
import subprocess
import types
import unittest
from unittest.mock import patch
import run_event as re
from test_delivery_v2 import merge_ready_stream, raw_event, bound_payload, context, B

# The last main revision that declares run-event-validator/1.
PINNED_V1 = "79a03f1f7880f211c648110752ab9cc861986b5e"
TRANSITION = ("state_transitioned", {"from_state": "PLAN_VERIFYING", "to_state": "EXECUTING"})
CONFLICT = ("state_conflict", {"expected_revision": 0, "actual_revision": 1,
                               "expected_position": 1, "actual_position": 2})
LEGACY = ("state_conflict_recorded",
          {"expected_revision": 0, "actual_revision": 1, "evidence_ref": "c:1"})


def pinned_source(name):
    return subprocess.check_output(
        ["git", "show", f"{PINNED_V1}:./{name}"], cwd=Path(__file__).parent, text=True)


def pinned_validator():
    module = types.ModuleType("run_event_v1")
    exec(compile(pinned_source("run_event.py"), "run_event_v1", "exec"), module.__dict__)
    return module


def synthetic(version, **accepted):
    return {"validator_ref": f"run-event-validator/{version}",
            "vectors": {name: {"accepted": value} for name, value in accepted.items()}}


class ValidatorVersion(unittest.TestCase):
    """ST-53a / ST-53b: the state events are a new version, not a reinterpreted /1."""

    @classmethod
    def setUpClass(cls):
        cls.v1 = pinned_validator()

    def outcomes(self, module, *pairs):
        """Full validation, resume from zero, and append after a valid predecessor."""
        events = [raw_event("plan_contract_bound", bound_payload(), 1)]
        events += [raw_event(kind, payload, seq) for seq, (kind, payload) in enumerate(pairs, 2)]

        def append():
            _, state = module.resume_stream(events[:1], verified_prefix=1)
            for event in events[1:]:
                module.append_event(state, event)

        result = []
        for run in (lambda: module.validate_stream(events),
                    lambda: module.resume_stream(events, verified_prefix=0), append):
            try:
                run()
                result.append(True)
            except module.EventContractError:
                result.append(False)
        return result

    def test_st53a_same_events_on_both_versions(self):
        self.assertEqual(self.v1.VALIDATOR_REF, "run-event-validator/1")
        self.assertEqual(re.VALIDATOR_REF, "run-event-validator/2")
        for pair, old, new in ((TRANSITION, False, True), (CONFLICT, False, True),
                               (LEGACY, True, False)):
            with self.subTest(kind=pair[0]):
                self.assertEqual(self.outcomes(self.v1, pair), [old] * 3)
                self.assertEqual(self.outcomes(re, pair), [new] * 3)

    def test_st53a_mixed_histories(self):
        for pairs in ((LEGACY, TRANSITION), (TRANSITION, LEGACY),
                      (LEGACY, CONFLICT), (CONFLICT, LEGACY)):
            with self.subTest(kinds=[kind for kind, _ in pairs]):
                self.assertEqual(self.outcomes(self.v1, *pairs), [False] * 3)
                self.assertEqual(self.outcomes(re, *pairs), [False] * 3)

    def test_st53a_malformed_state_events(self):
        cases = []
        for kind, payload in (TRANSITION, CONFLICT):
            for key in payload:
                cases.append((kind, {k: v for k, v in payload.items() if k != key}))
                for bad in ((1, None, [], {}) if kind == TRANSITION[0] else (True, "1", None, -1)):
                    cases.append((kind, {**payload, key: bad}))
        for pair in cases:
            with self.subTest(pair=pair):
                self.assertEqual(self.outcomes(re, pair), [False] * 3)

    def test_st53b_v1_vectors_are_kept(self):
        import validator_vectors as vectors
        old = json.loads(pinned_source("validator_vectors.json"))
        current = vectors.check()
        self.assertEqual({name: current["vectors"][name] for name in old["vectors"]}, old["vectors"])
        vectors.check_history([old], current)

    def test_st53b_new_semantics_need_a_new_version(self):
        import validator_vectors as vectors
        old = json.loads(pinned_source("validator_vectors.json"))
        current = vectors.check()
        # The generic history check allows added vectors at /1, so it cannot see this.
        vectors.check_version(old, dict(current, validator_ref=old["validator_ref"]))

        def accepts(module, event):
            try:
                module.validate_stream([event])
                return True
            except module.EventContractError:
                return False

        changed = {name for name, vector in current["vectors"].items()
                   if accepts(self.v1, vector["event"]) is not vector["accepted"]}
        self.assertEqual(changed, {"state_transitioned", "state_conflict", "state_conflict_legacy"})
        self.assertNotEqual(current["validator_ref"], self.v1.VALIDATOR_REF)

    def test_st53b_constant_and_recorded_ref_move_together(self):
        import validator_vectors as vectors
        for ref in ("run-event-validator/1", "run-event-validator/3"):
            with patch.object(re, "VALIDATOR_REF", ref):
                with self.assertRaisesRegex(ValueError, "version mismatch"):
                    vectors.check()


class Incremental(unittest.TestCase):
    def setUp(self):
        self.events = merge_ready_stream().events

    def test_split(self):
        for k in range(6):
            with patch.object(re, "validate_event", wraps=re.validate_event) as check:
                clean, state = re.resume_stream(self.events, verified_prefix=k)
                self.assertEqual(check.call_count, 5-k)
            self.assertEqual(clean, re.validate_stream(self.events))
            self.assertEqual(state.event_count, 5)

    def test_append_retry_and_terminal(self):
        events = self.events
        for k in range(1, 5):
            _, state = re.resume_stream(events[:k], verified_prefix=k)
            for i in range(k, 5):
                candidate = copy.deepcopy(events[i])
                result = re.append_event(state, candidate)
                self.assertEqual(result, re.validate_append(events[:i], candidate)[-1])
                result.clear()
                candidate.clear()
                self.assertEqual(state.event_count, i+1)
            with self.assertRaisesRegex(re.EventContractError, "terminal"):
                re.append_event(state, raw_event("worker_completed", {"artifact_ref": B}, 6))
        _, fresh = re.resume_stream(events[:4], verified_prefix=3)
        self.assertEqual(re.append_event(fresh, events[4]), events[4])

    def test_bad_shape(self):
        for k in (0, 2, 5):
            for key, value in (("event_type", []), ("payload", []), ("event_ref", {})):
                events = copy.deepcopy(self.events)
                events[0][key] = value
                with self.assertRaises(re.EventContractError) as caught:
                    re.resume_stream(events, verified_prefix=k)
                self.assertEqual(caught.exception.stage, "per_event")

    def test_missing_and_invalid_prefix(self):
        for k in (True, -1, 6, "1"):
            with self.assertRaises(re.EventContractError):
                re.resume_stream(self.events, verified_prefix=k)
        with self.assertRaises(re.EventContractError):
            re.resume_stream([], verified_prefix=0)
        del self.events[1]["payload"]
        for k in (0, 5):
            with self.assertRaises(re.EventContractError):
                re.resume_stream(self.events, verified_prefix=k)

    def test_append_limits(self):
        for name in ("MAX_INPUT_REFS", "MAX_DECISION_EVENT_BYTES"):
            _, state = re.resume_stream(self.events[:-1], verified_prefix=4)
            with patch.object(re, name, 1), self.assertRaises(re.EventContractError):
                re.append_event(state, self.events[-1])

    def test_rebind_and_future_ref(self):
        ctx = dict(context(), plan_hash="sha256:" + "b"*64)
        second = raw_event("plan_contract_bound", bound_payload(evidence="new"), 2, ctx)
        _, state = re.resume_stream(self.events[:1], verified_prefix=1)
        re.append_event(state, second)
        with self.assertRaisesRegex(re.EventContractError, "binding drift"):
            re.append_event(state, self.events[2])
        decision = self.events[-1]["payload"]
        decision["decision"]["inputs"] = ["future"]
        bad = raw_event("decision_made", decision, 5)
        for k in (0, 3, 5):
            with self.assertRaises(re.EventContractError) as caught:
                re.resume_stream(self.events[:4]+[bad], verified_prefix=k)
            self.assertEqual(caught.exception.stage, "stream_rule")

    def test_isolation(self):
        for k in (0, 4):
            original = copy.deepcopy(self.events[:4])
            clean, state = re.resume_stream(original, verified_prefix=k)
            clean[0]["run_id"] = "other"
            clean[2]["payload"]["verification"].clear()
            self.assertEqual(original, self.events[:4])
            original[3]["payload"].clear()
            self.assertEqual(re.append_event(state, self.events[-1]), self.events[-1])

    def test_unicode(self):
        self.events[0]["run_id"] = chr(0xd800)
        with self.assertRaises(re.EventContractError):
            re.resume_stream(self.events, verified_prefix=0)

    def test_golden(self):
        import validator_vectors as vectors
        self.assertRegex(re.VALIDATOR_REF, r"^run-event-validator/[1-9][0-9]{0,5}\Z")
        vectors.check()
        base = synthetic(1, a=True)
        with self.assertRaisesRegex(ValueError, "without a validator bump"):
            vectors.check_version(base, synthetic(1, a=False))
        vectors.check_version(base, synthetic(2, a=False))

    def test_verifier_id_deferred(self):
        events = self.events
        events[2]["payload"]["verification"]["verifier_id"] = []
        events[2] = raw_event("verification_recorded", events[2]["payload"], 3)
        for k in (0, 3):
            self.assertEqual(re.resume_stream(events[:3], verified_prefix=k)[0],
                             re.validate_stream(events[:3]))
            with self.assertRaises(re.EventContractError):
                re.resume_stream(events, verified_prefix=k)

    def test_prefix_is_a_trust_boundary(self):
        self.events[0]["event_ref"] = "sha256:" + "0"*64
        with self.assertRaises(re.EventContractError):
            re.resume_stream(self.events, verified_prefix=0)
        # A caller may skip digest validation ONLY after authenticating the prefix.
        re.resume_stream(self.events, verified_prefix=1)

    def test_numeric_source_sha_legacy(self):
        ctx = dict(context(), source_sha=1234567)
        first = raw_event("plan_contract_bound", bound_payload(), 1, ctx)
        second = raw_event("worker_completed", {"artifact_ref": B}, 2, ctx)
        for k in (0, 1):
            clean, state = re.resume_stream([first], verified_prefix=k)
            clean.append(re.append_event(state, second))
            self.assertEqual(clean, re.validate_stream([first, second]))

    def test_history_guard(self):
        import validator_vectors as vectors
        base = synthetic(1, a=True)
        vectors.check_version(base, synthetic(1, a=True, extra=True))
        with self.assertRaisesRegex(ValueError, "missing golden"):
            vectors.check_version(base, synthetic(1, extra=True))
        with self.assertRaisesRegex(ValueError, "rollback"):
            vectors.check_version(synthetic(2, a=True), base)

    def test_base_bump_does_not_mask_pr_change(self):
        import validator_vectors as vectors
        fork, base, merged = synthetic(1, a=True), synthetic(2, a=True), synthetic(2, a=False)
        with self.assertRaisesRegex(ValueError, "without a validator bump"):
            vectors.check_history([fork, base], merged)
        vectors.check_history([fork, base], base)
