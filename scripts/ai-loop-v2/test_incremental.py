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
import signal
import subprocess
import sys
import threading
import types
import unittest
from unittest.mock import patch
import run_event as re
import test_delivery_v2 as delivery
from test_delivery_v2 import merge_ready_stream, raw_event, bound_payload, context, A, B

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
            "vectors": {name: {"accepted": value, "canonical_hex": "7b7d", "digest": A}
                        for name, value in accepted.items()}}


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
            except (module.EventContractError, TypeError):  # /1 leaks TypeError (ST-61)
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

    def test_st53b_each_recorded_field_is_fixed(self):
        import validator_vectors as vectors
        base = synthetic(2, a=True, b=True)
        for field, value in (("accepted", False), ("canonical_hex", "5b5d"), ("digest", B)):
            changed = copy.deepcopy(base)
            changed["vectors"]["b"][field] = value
            for check, before in ((vectors.check_version, base), (vectors.check_history, [base])):
                with self.subTest(field=field, check=check.__name__):
                    with self.assertRaisesRegex(ValueError, "without a validator bump"):
                        check(before, changed)

    def test_st53b_damaged_encoding_is_rejected(self):
        import validator_vectors as vectors
        current = vectors.check()
        for name in ("state_transitioned", "state_conflict_legacy"):
            for field, value in (("canonical_hex", "7b7d"), ("digest", A)):
                damaged = copy.deepcopy(current)
                damaged["vectors"][name][field] = value
                with self.subTest(name=name, field=field), patch.object(vectors, "PATH") as path:
                    path.read_text.return_value = json.dumps(damaged)
                    with self.assertRaisesRegex(ValueError, "encoding drift: " + name):
                        vectors.check()

    def test_st53b_versions_are_compared_as_numbers(self):
        import validator_vectors as vectors
        vectors.check_version(synthetic(9, a=True), synthetic(10, a=False))
        with self.assertRaisesRegex(ValueError, "rollback"):
            vectors.check_version(synthetic(10, a=True), synthetic(9, a=True))


class VersionHistory(unittest.TestCase):
    """ST-53f: what may be reverted after /2 has been merged with a vector added at /2."""

    def test_st53f_reverts_after_v2(self):
        import validator_vectors as vectors
        base = synthetic(2, old=True, added=True)
        for label, current, error in (
            ("whole-PR revert", synthetic(1, old=True), "missing golden"),
            ("/1 with all vectors", synthetic(1, old=True, added=True), "rollback"),
            ("/2 with an old expectation", synthetic(2, old=True, added=False), "without a validator bump"),
            ("/3 with a vector deleted", synthetic(3, old=True), "missing golden"),
            ("/3 with an old expectation", synthetic(3, old=True, added=False), None),
            ("store-only revert", synthetic(2, old=True, added=True), None),
        ):
            for check, before in ((vectors.check_version, base), (vectors.check_history, [base])):
                with self.subTest(label=label, check=check.__name__):
                    if error is None:
                        check(before, current)
                    else:
                        with self.assertRaisesRegex(ValueError, error):
                            check(before, current)


def recorded_streams():
    """Every stream that test_delivery_v2 gives to the validator, plus the golden vectors."""
    streams = []

    def recording(fn, stream_of):
        def call(*args):
            stream = stream_of(*args)
            if isinstance(stream, list) and stream:
                streams.append(copy.deepcopy(stream))
            return fn(*args)
        return call

    with patch.multiple(
        delivery,
        validate_stream=recording(delivery.validate_stream, lambda events: events),
        validate_append=recording(delivery.validate_append, lambda events, new: [*events, new]),
        project_run_evidence=recording(delivery.project_run_evidence, lambda events, _: events),
    ):
        # defaultTestLoader would apply this run's -k filter.
        unittest.TestLoader().loadTestsFromModule(delivery).run(unittest.TestResult())
    vectors = json.loads(Path(__file__).with_name("validator_vectors.json").read_text("utf-8"))
    return streams + [[vector["event"]] for vector in vectors["vectors"].values()]


def refused_streams():
    """(reason, stream, verified prefixes): refusals that must not depend on adopt_prefix."""
    ready = merge_ready_stream().events

    def ending(count, kind, payload):
        return [*ready[:count], raw_event(kind, payload, count + 1)]

    same_ref = copy.deepcopy(ready)
    same_ref[1]["event_ref"] = same_ref[0]["event_ref"]  # only a prefix skips the digest check
    listed = copy.deepcopy(ready)
    listed[2]["payload"]["verification"]["verifier_id"] = []
    listed[2] = raw_event("verification_recorded", listed[2]["payload"], 3)
    early = ending(4, "decision_made", delivery.decision_payload(5, ["late"], outcome=None))
    early.append(raw_event("worker_completed", {"artifact_ref": B, "evidence_ref": "late"}, 6))
    surrogate = copy.deepcopy(ready)
    surrogate[-1]["run_id"] = chr(0xd800)
    deep = copy.deepcopy(ready[:2])
    nested = []
    for _ in range(sys.getrecursionlimit()):
        nested = [nested]
    deep[1]["payload"]["evidence_ref"] = nested
    encoding = "invalid event encoding or depth"
    return [
        ("event after terminal", ending(5, "worker_completed", {"artifact_ref": B}), (0, 3, 6)),
        ("duplicate event_ref", same_ref, (2, 5)),
        ("duplicate/empty evidence ref",
         ending(3, "pr_convergence_recorded", delivery.convergence_payload("v1")), (0, 2, 4)),
        ("decision input missing/future: none",
         ending(4, "decision_made", delivery.decision_payload(5, ["none"])), (0, 2, 5)),
        ("decision input missing/future: late", early, (0, 3, 6)),
        ("verifier_id", listed, (0, 2, 5)),
        (encoding, surrogate, (0, 4)),  # the digest raises it, so the event must be in the tail
        (encoding, deep, (0, 1, 2)),
    ]


class PrefixAdoption(unittest.TestCase):
    """ST-59 / ST-59a: adopt_prefix changes which objects are returned, and nothing else."""

    def observe(self, events, k, **kwargs):
        given = copy.deepcopy(events)
        result = self.outcome(given, k, **kwargs)
        self.assertEqual(repr(given), repr(events))
        return result

    def outcome(self, given, k, **kwargs):
        try:
            clean, state = re.resume_stream(given, verified_prefix=k, **kwargs)
            result = [re.canonical_bytes(clean), [re.digest(event) for event in clean]]
            last = given[-1]
            for seq in (len(given) + 1, len(given) + 9):
                new = raw_event("worker_completed", {"artifact_ref": B, "evidence_ref": "new"},
                                seq, last)
                try:
                    result.append(re.canonical_bytes(re.append_event(state, new)))
                except re.EventContractError as error:
                    result.append((str(error), error.stage))
        except re.EventContractError as error:
            result = (str(error), error.stage, type(error.__cause__))
        return result

    def test_st59_same_refusals(self):
        causes = set()
        for reason, events, prefixes in refused_streams():
            for k in prefixes:
                with self.subTest(reason=reason, k=k):
                    # One stream is too deep for the copy in observe.
                    default = self.outcome(events, k)
                    self.assertEqual(default[0], reason)
                    self.assertEqual(self.outcome(events, k, adopt_prefix=False), default)
                    self.assertEqual(self.outcome(events, k, adopt_prefix=True), default)
                    causes.add(default[2])
        self.assertEqual(causes, {type(None), UnicodeEncodeError, RecursionError})

    def test_st59_same_results(self):
        accepted = rejected = 0
        for events in recorded_streams():
            for k in sorted({0, len(events) // 2, len(events)}):
                default = self.observe(events, k)
                self.assertEqual(self.observe(events, k, adopt_prefix=False), default)
                self.assertEqual(self.observe(events, k, adopt_prefix=True), default)
                accepted += isinstance(default, list)
                rejected += isinstance(default, tuple)
        self.assertGreater(accepted, 100)
        self.assertGreater(rejected, 100)

    def test_st59a_identity(self):
        observed = {"observed_artifact_ref": B}
        events = merge_ready_stream().events[:4] + [
            raw_event("policy_verdict_recorded",
                      {**observed, "verdict": "AUTO_APPROVED", "evidence_refs": ["policy:1"]}, 5),
            raw_event("blockers_observed",
                      {**observed, "blockers": [], "evidence_refs": ["blockers:1"]}, 6),
        ]
        for kwargs in ({}, {"adopt_prefix": False}, {"adopt_prefix": True}):
            for k in range(len(events) + 1):
                with self.subTest(k=k, **kwargs):
                    clean, state = re.resume_stream(events, verified_prefix=k, **kwargs)
                    adopted = k if kwargs.get("adopt_prefix") else 0
                    held = [state._bound, *state._segment]
                    self.assertEqual([event["event_seq"] for event in held], [1, 3, 4, 5, 6])
                    for result, given in zip(clean, events, strict=True):
                        self.assert_shared(result, given, given["event_seq"] <= adopted)
                    for event in held:
                        seq = event["event_seq"]
                        self.assert_shared(event, events[seq - 1], seq <= adopted)
                        self.assert_shared(event, clean[seq - 1], seq <= adopted)
                    new = raw_event("blockers_observed",
                                    {**observed, "blockers": [], "evidence_refs": ["new"]}, 7)
                    result = re.append_event(state, new)
                    self.assert_shared(result, new, False)
                    self.assert_shared(state._segment[-1], new, False)
                    self.assert_shared(state._segment[-1], result, False)

    def assert_shared(self, left, right, shared):
        self.assertIs(left is right, shared)
        self.assertIs(left["payload"] is right["payload"], shared)


def recursive_walk(node):
    """The former _walk_keys, which shares the recursion limit with its caller: the reference."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield key
            yield from recursive_walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from recursive_walk(value)


def unbounded_walk(node):
    """An iterative walk without the depth stop (mutation control)."""
    stack = [node]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            yield from node
            stack.extend(node.values())
        elif isinstance(node, list):
            stack.extend(node)


def nested_lists(levels):
    value = []
    for _ in range(levels - 1):
        value = [value]
    return value


def nested_objects(levels):
    value = {}
    for _ in range(levels - 1):
        value = {"k": value}
    return [value]


class KeyWalk(unittest.TestCase):
    """ST-67: the outcome of the key walk against the recursive version."""

    FRAMES = (0, 500, 800)
    ADOPTED = "resume_stream, adopted"

    def outcome(self, walk, call, frames):
        def from_deeper(frames):
            return from_deeper(frames - 1) if frames else call()

        with patch.object(re, "_walk_keys", walk):
            try:
                from_deeper(frames)
            except (re.EventContractError, RecursionError) as error:
                return type(error).__name__
        return "accepted"

    def calls(self, refs):
        """`refs` in a verification: finalized, or as the last event of a verified prefix."""
        events = merge_ready_stream().events[:3]
        # A prefix event is not digested, so the old event_ref may stay.
        events[2]["payload"]["verification"]["evidence_refs"] = refs
        draft = delivery.draft("verification_recorded", events[2]["payload"])
        return {
            "finalize_event": lambda: re.finalize_event(draft, context(), 3),
            "resume_stream": lambda: re.resume_stream(events, verified_prefix=3),
            self.ADOPTED: lambda: re.resume_stream(events, verified_prefix=3, adopt_prefix=True),
        }

    def differences(self, walk):
        """(shape, levels, call, frames) where `walk` breaks the rule of ST-67."""
        found = []
        for make in (nested_lists, nested_objects):
            for levels in (10, 100, 300, 600, 900, 1_100, 10_000, 100_000):
                for name, call in self.calls(make(levels)).items():
                    for frames in self.FRAMES:
                        old, new = (self.outcome(each, call, frames) for each in (recursive_walk, walk))
                        may_accept_more = name == self.ADOPTED and 100 < levels < 1_100
                        if new != old and not (may_accept_more and new == "accepted"):
                            found.append((make.__name__, levels, name, frames))
        return found

    def test_st67_nesting(self):
        for frames in self.FRAMES:  # the shallow cases compare acceptance, not two refusals
            self.assertEqual(self.outcome(recursive_walk, self.calls(nested_lists(100))[self.ADOPTED], frames),
                             "accepted")
        self.assertEqual(self.differences(re._walk_keys), [])

    def test_st67_first_refused_depth_does_not_depend_on_the_caller(self):
        def first_refused(walk, frames):
            accepted, refused = 100, 1_100
            while refused - accepted > 1:
                levels = (accepted + refused) // 2
                call = self.calls(nested_lists(levels))[self.ADOPTED]
                if self.outcome(walk, call, frames) == "accepted":
                    accepted = levels
                else:
                    refused = levels
            return refused

        walk = re._walk_keys
        found = {first_refused(walk, frames) for frames in self.FRAMES}
        self.assertEqual(len(found), 1)
        refused = found.pop()
        reference = []  # in a new thread: the frames of the test runner would lower it
        thread = threading.Thread(target=lambda: reference.append(first_refused(recursive_walk, 0)))
        thread.start()
        thread.join()
        self.assertGreaterEqual(refused, reference[0])
        lower = sys.getrecursionlimit() - 100
        with patch.object(sys, "getrecursionlimit", return_value=lower):
            self.assertEqual(first_refused(walk, 0), refused - 100)

    def test_st67_a_walk_without_the_depth_stop_is_noticed(self):
        self.assertEqual(self.differences(unbounded_walk), [
            (shape, levels, self.ADOPTED, frames) for shape in ("nested_lists", "nested_objects")
            for levels in (1_100, 10_000, 100_000) for frames in self.FRAMES])

    def test_st67_a_list_that_contains_itself(self):
        def expired(*_):
            raise TimeoutError("the walk does not end")

        looped = []
        looped.append(looped)
        self.addCleanup(signal.signal, signal.SIGALRM, signal.signal(signal.SIGALRM, expired))
        self.addCleanup(signal.alarm, 0)
        new_walk = re._walk_keys
        for name, call in self.calls(looped).items():
            wanted = "RecursionError" if name == "finalize_event" else "EventContractError"
            for frames in self.FRAMES:
                for walk in (recursive_walk, new_walk):
                    with self.subTest(call=name, frames=frames, walk=walk.__name__):
                        signal.alarm(3)  # for each walk, so that one that does not end stops only itself
                        self.assertEqual(self.outcome(walk, call, frames), wanted)

    def test_st67_ordinary_events_and_vectors(self):
        walk, outcomes = re._walk_keys, set()
        for events in recorded_streams():
            self.assertEqual(set(walk(events)), set(recursive_walk(events)))
            last = events[-1]
            calls = []
            if isinstance(last, dict):
                draft = {key: last[key] for key in ("schema_version", "event_type", "payload") if key in last}
                calls.append(lambda: re.finalize_event(draft, context(), len(events)))
            calls += [lambda k=k, adopt=adopt: re.resume_stream(events, verified_prefix=k, adopt_prefix=adopt)
                      for k in (0, len(events)) for adopt in (False, True)]
            for call in calls:
                for frames in self.FRAMES:
                    old, new = (self.outcome(each, call, frames) for each in (recursive_walk, walk))
                    self.assertEqual(new, old)
                    outcomes.add(new)
        self.assertEqual(outcomes, {"accepted", "EventContractError"})


def enum_fields():
    """(label, event type, payload with the enum field set to a value, one valid value)."""
    def decision(**change):
        return {"decision": {
            "action": "stop", "inputs": ["v1"], "outcome": "BLOCKED",
            "stop_reasons": ["NO_PROGRESS"], "input_last_event_seq": 3, "contract_bound_seq": 1,
            "decided_in_state": "PR_CONVERGING", "failure_fingerprints": [],
            "verdicts": {"deterministic.tests": "pass"}, **change}}

    def verification(**change):
        value = delivery.verification_payload("v2")
        value["verification"].update(change)
        return value

    def convergence(**change):
        return delivery.convergence_payload(convergence={**delivery.PASSED, **change})

    def policy(value):
        return {"verdict": value, "observed_artifact_ref": B, "evidence_refs": ["policy:1"]}

    fields = [(key, "decision_made", lambda v, key=key: decision(**{key: v}), valid)
              for key, valid in (("action", "stop"), ("outcome", "BLOCKED"),
                                 ("decided_in_state", "VERIFYING"))]
    fields += [
        ("stop_reasons", "decision_made", lambda v: decision(stop_reasons=[v]), "NO_PROGRESS"),
        ("later stop_reasons", "decision_made",
         lambda v: decision(stop_reasons=["NO_PROGRESS", v]), "OSCILLATION"),
        ("verdicts", "decision_made", lambda v: decision(verdicts={"x": v}), "fail"),
        ("later verdicts", "decision_made",
         lambda v: decision(verdicts={"a": "pass", "b": v}), "fail"),
        ("kind", "verification_recorded", lambda v: verification(kind=v), "policy"),
        ("status", "verification_recorded", lambda v: verification(status=v), "fail"),
        ("policy", "policy_verdict_recorded", policy, "DENIED"),
    ]
    fields += [(key, "pr_convergence_recorded", lambda v, key=key: convergence(**{key: v}), "fail")
               for key in re.CONVERGENCE_DOMAINS]
    return fields


class EnumTypes(unittest.TestCase):
    """ST-61: an array or object as an enum value is a contract error, not a TypeError."""

    def calls(self, module, kind, payload):
        prefix = merge_ready_stream().events[:3]
        event = raw_event(kind, payload, 4)

        def append():
            _, state = module.resume_stream(prefix, verified_prefix=3)
            return module.append_event(state, event)

        return {
            "finalize_event": lambda: module.finalize_event(
                delivery.draft(kind, payload), context(), 4),
            "validate_event": lambda: module.validate_event(event),
            "append_event": append,
        }

    def cases(self, value):
        for label, kind, payload, valid in enum_fields():
            yield label, kind, payload(valid if value == "valid" else value)
        yield "event_type", "worker_completed" if value == "valid" else value, {"artifact_ref": B}

    def test_st61_containers_are_rejected(self):
        for value in ([], ["pass"], {}, {"a": 1}):
            for label, kind, payload in self.cases(value):
                for name, call in self.calls(re, kind, payload).items():
                    with self.subTest(field=label, value=value, call=name):
                        self.assertRaises(re.EventContractError, call)

    def test_st61_other_values_keep_their_outcome(self):
        def outcome(module, call):
            try:
                return call()
            except module.EventContractError as error:
                return str(error)

        before = pinned_validator()
        for value in ("valid", "unknown", None):
            for label, kind, payload in self.cases(value):
                old, new = (self.calls(module, kind, payload) for module in (before, re))
                for name in new:
                    with self.subTest(field=label, value=value, call=name):
                        result = outcome(re, new[name])
                        self.assertEqual(result, outcome(before, old[name]))
                        accepted = value == "valid" or (label == "outcome" and value is None)
                        self.assertIs(isinstance(result, dict), accepted)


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
