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
import unittest
from unittest.mock import patch
import run_event as re
from test_delivery_v2 import merge_ready_stream, raw_event, bound_payload, context, B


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
        base = vectors.check()
        new = copy.deepcopy(base)
        new["vectors"]["ascii"]["accepted"] = False
        with self.assertRaises(ValueError):
            vectors.check_version(base, new)
        new["validator_ref"] = "run-event-validator/2"
        vectors.check_version(base, new)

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
        base = vectors.check()
        new = copy.deepcopy(base)
        new["vectors"]["extra"] = new["vectors"]["ascii"]
        vectors.check_version(base, new)
        del new["vectors"]["ascii"]
        with self.assertRaisesRegex(ValueError, "missing golden"):
            vectors.check_version(base, new)
        newer = dict(base, validator_ref="run-event-validator/2")
        with self.assertRaisesRegex(ValueError, "rollback"):
            vectors.check_version(newer, base)

    def test_base_bump_does_not_mask_pr_change(self):
        import validator_vectors as vectors
        fork = vectors.check()
        base = dict(fork, validator_ref="run-event-validator/2")
        merged = copy.deepcopy(base)
        merged["vectors"]["limit"]["accepted"] = False
        with self.assertRaisesRegex(ValueError, "without a validator bump"):
            vectors.check_history([fork, base], merged)
        vectors.check_history([fork, base], base)
