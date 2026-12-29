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
# Cases of docs/working/TASK-1393/test-cases.md, slices S1 and S2. Test names carry the case ids.
from __future__ import annotations

import ast
import dataclasses
import hashlib
import inspect
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import decision_engine as engine  # noqa: E402
import limits  # noqa: E402
import run_event  # noqa: E402
from decision_engine import (  # noqa: E402
    FIRST_ITERATION, DecisionInputError, artifact_verdicts, assess_progress, decide,
    make_decision_input, make_failure_record, make_policy_verdict, make_pr_convergence,
    make_previous_decision, make_verification_result,
)

ENGINE_PATH = HERE / "decision_engine.py"
ESCALATED, BLOCKED, READY = "HUMAN_ESCALATED", "BLOCKED", "MERGE_READY"
UNAVAILABLE, DENIED, STUCK = "VERIFIER_UNAVAILABLE", "POLICY_DENIED", "NO_PROGRESS"


def ref(name):
    return "sha256:" + hashlib.sha256(str(name).encode()).hexdigest()


D, E = ("D", "deterministic"), ("E", "deterministic")
MODEL = ("M", "independent_model")
TREE, OLD_TREE, CONTRACT = ref("tree"), ref("old-tree"), ref("contract")
BAD_REFS = {
    "DI-44": "sha256:" + "a" * 65,
    "DI-48": "sha256:" + "a" * 63 + "é",
    "DI-49 uppercase": "sha256:" + "A" * 64,
    "DI-49 prefix": "sha512:" + "a" * 64,
    "newline": "sha256:" + "a" * 64 + "\n",
    "empty": "",
}


def result(status, seq, verifier=D, artifact=TREE, **changes):
    values = {
        "verification_ref": ref(f"verification-{seq}"),
        "verifier_id": verifier[0], "kind": verifier[1], "status": status,
        "bound_artifact_ref": artifact, "event_ref": ref(f"event-{seq}"),
        "observed_seq": seq, "evidence_refs": ["log"],
    }
    return make_verification_result(**{**values, **changes})


def failure(fail_seq, seq, repairability="repairable", fingerprint="fp", **changes):
    values = {
        "failure_ref": ref(f"failure-{seq}"),
        "verification_ref": ref(f"verification-{fail_seq}"),
        "observation": "exit 1", "fingerprint": ref(fingerprint),
        "evidence_refs": ["log"], "cause_hypothesis": "unknown",
        "repairability": repairability, "result": "open",
        "event_ref": ref(f"event-{seq}"), "observed_seq": seq,
    }
    return make_failure_record(**{**values, **changes})


def policy(verdict, seq, **changes):
    values = {"verdict": verdict, "event_ref": ref(f"event-{seq}"), "observed_seq": seq}
    return make_policy_verdict(**{**values, **changes})


def convergence(seq=65, **changes):
    values = {
        "ci": "pass", "required_reviews": "pass", "blocking_threads": 0,
        "conflict": False, "scope": "pass", "observed_artifact_ref": TREE,
        "event_ref": ref(f"event-{seq}"), "observed_seq": seq,
    }
    return make_pr_convergence(**{**values, **changes})


def decision_object(**changes):
    values = {
        "decided_in_state": "DIAGNOSING", "artifact_ref": TREE,
        "failure_fingerprints": [ref("fp")], "verdicts": {"D": "fail"},
    }
    return {**values, **changes}


def previous(seq=5, event_ref=None, **changes):
    return make_previous_decision(
        decision=decision_object(**changes),
        event_ref=event_ref or ref(f"event-{seq}"), observed_seq=seq,
    )


def progress(records, base=None, artifact=TREE, verdicts=None, resolved=(), introduced=()):
    return assess_progress(
        previous_decision=base or previous(), current_records=records,
        current_artifact_ref=artifact, current_verdicts=verdicts or {D: "fail"},
        resolved_blockers=resolved, introduced_blockers=introduced,
    )


def make_input(state, results=(), **changes):
    values = {
        "lifecycle_state": state, "current_artifact_ref": TREE,
        "loop_contract_ref": CONTRACT, "contract_bound_seq": 1,
        "required_verifiers": {D}, "verification_results": results, **changes,
    }
    if "input_last_event_seq" not in values:
        events = [*results, *values.get("failure_records", ()), *values.get("policy_verdicts", ())]
        if values.get("pr_convergence") is not None:
            events.append(values["pr_convergence"])
        values["input_last_event_seq"] = max([2, *(event.observed_seq for event in events)])
    return make_decision_input(**values)


def verifying(results=(), **changes):
    return make_input("VERIFYING", results, **changes)


def diagnosing(results, records, **changes):
    return make_input(
        "DIAGNOSING", results,
        **{"failure_records": records, "progress": FIRST_ITERATION, **changes},
    )


def converging(results, **changes):
    return make_input("PR_CONVERGING", results, **{"pr_convergence": convergence(), **changes})


def full_converging(required, status, last_seq):
    """PR_CONVERGING with MAX_INPUT_REFS input refs: 255 results and pr_convergence."""
    results = [result(status, 1001 + i, required[i % len(required)]) for i in range(255)]
    return converging(results, required_verifiers=required, contract_bound_seq=1000,
                      pr_convergence=convergence(1300), input_last_event_seq=last_seq)


def event_size_bound(decision):
    """The left side of the I-11 byte check, measured with the encoder of #1391."""
    input_part = {
        "decided_in_state": decision.decided_in_state,
        "input_last_event_seq": decision.input_last_event_seq,
        "contract_bound_seq": decision.contract_bound_seq,
        "artifact_ref": decision.current_artifact_ref,
        "verdicts": {verifier_id: verdict for (verifier_id, _), verdict in decision.verdicts},
        "failure_fingerprints": list(decision.failure_fingerprints),
        "inputs": list(decision.input_refs),
    }
    # The enclosing braces are part of ENVELOPE_OVERHEAD.
    return (len(run_event.canonical_bytes(input_part)) - 2
            + limits.DECISION_FIXED_OVERHEAD + limits.ENVELOPE_OVERHEAD)


def imports_and_escapes(source):
    """Return what `source` uses beyond the closed allowlist of the pure core (DC-09)."""
    allowed = {
        "__future__": {"annotations"}, "dataclasses": {"InitVar", "dataclass", "fields"},
        "enum": {"Enum"}, "re": {"fullmatch"},
        "limits": {
            "DECISION_FIXED_OVERHEAD", "ENVELOPE_OVERHEAD", "MAX_DECISION_EVENT_BYTES",
            "MAX_INPUT_REFS", "MAX_REF_CHARS", "MAX_REQUIRED_VERIFIERS",
        },
    }
    builtins = {
        "open", "exec", "eval", "compile", "input", "breakpoint", "globals", "locals", "vars",
    }
    found = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            names = {alias.name for alias in node.names}
            if node.level or not names <= allowed.get(node.module, set()):
                found.add(node.module or "<relative>")
        elif isinstance(node, ast.Name) and (node.id in builtins or node.id.startswith("__")):
            found.add(node.id)
        elif isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            found.add(node.attr)
    return found


class EngineCase(unittest.TestCase):
    def rejects(self, rule, build, *args, **kwargs):
        """The error must name the rule, so that another rule cannot satisfy the case."""
        with self.assertRaisesRegex(DecisionInputError, rule):
            build(*args, **kwargs)

    def decides(self, decision_input, action, outcome=None, reasons=()):
        decision = decide(decision_input)
        self.assertEqual(
            (decision.decided_in_state, decision.action, decision.outcome, decision.stop_reasons),
            (decision_input.lifecycle_state, action, outcome, tuple(reasons)),
        )
        return decision


class DecisionInputTest(EngineCase):
    def test_DI_01_DI_02_DI_04_unsupported_states(self):
        for state in (
            "PLAN_VERIFYING", "PLANNING", "EXECUTING", "REPAIRING", "REPLANNING",
            "MERGE_READY", "UNKNOWN", None, ["VERIFYING"],
        ):
            with self.subTest(state=state):
                self.rejects("I-1:", make_input, state, [result("pass", 10)])

    def test_DI_03_waiting_states(self):
        for state in ("WAITING_HUMAN", "WAITING_EXTERNAL"):
            with self.subTest(state=state):
                self.rejects(
                    "I-1:", make_input, state, [result("fail", 10)],
                    failure_records=[failure(10, 12)], progress=FIRST_ITERATION,
                )

    def test_DI_05_empty_artifact_ref(self):
        self.rejects("I-2:", verifying, current_artifact_ref="")

    def test_DI_06_DI_07_DI_08_required_verifiers(self):
        for required in (set(), {MODEL}, {D, ("S", "specification")}, [D, D], None, "D", ["D"]):
            with self.subTest(required=required):
                self.rejects("I-3:", verifying, required_verifiers=required)

    def test_DI_09_one_kind_per_verifier(self):
        results = [result("pass", 10), result("pass", 11, ("D", "independent_model"))]
        self.rejects("I-4:", verifying, results)
        self.rejects("I-4:", verifying, results[1:])
        mixed = [result("pass", 10, ("X", kind), event_ref=ref(kind), observed_seq=seq,
                        verification_ref=ref(kind + "v"))
                 for seq, kind in ((11, "policy"), (12, "specification"))]
        self.rejects("I-4:", verifying, [result("pass", 10), *mixed])

    def test_DI_10_DI_38_DI_39_distinct_sequences(self):
        twin = result("pass", 10, verification_ref=ref("other"), event_ref=ref("other-event"))
        self.rejects("I-5:", verifying, [result("pass", 10), twin])
        self.rejects("I-5:", diagnosing, [result("fail", 20)],
                     [failure(20, 20, event_ref=ref("other-event"))])
        self.rejects("I-5:", verifying, [result("pass", 50)],
                     contract_bound_seq=50, input_last_event_seq=70)
        self.rejects("I-5:", verifying, [result("pass", 10)],
                     policy_verdicts=[policy("AUTO_APPROVED", 10, event_ref=ref("other-event"))])
        self.rejects("I-5:", converging, [result("pass", 10)],
                     pr_convergence=convergence(10, event_ref=ref("other-event")))

    def test_DI_11_empty_loop_contract_ref(self):
        self.rejects("I-8:", verifying, loop_contract_ref="")

    def test_DI_12_policy_vocabulary(self):
        for verdict in ("ALLOW", "UNKNOWN", ["DENIED"]):
            with self.subTest(verdict=verdict):
                self.rejects("I-6:", verifying, [result("pass", 10)],
                             policy_verdicts=[policy(verdict, 11)])

    def test_DI_13_DI_14_DI_28_DI_32_failure_record_target(self):
        cases = {
            "DI-13": ([result("fail", 10, artifact=OLD_TREE), result("fail", 20)],
                      [failure(10, 21), failure(20, 22)]),
            "DI-14": ([result("fail", 10, ("X", "deterministic")), result("fail", 20)],
                      [failure(10, 21), failure(20, 22)]),
            "DI-28": ([result("fail", 10), result("fail", 20)], [failure(10, 21)]),
            "DI-32": ([result("fail", 10), result("fail", 30)], [failure(10, 12)]),
            "older and latest": ([result("fail", 10), result("fail", 20)],
                                 [failure(10, 21), failure(20, 22)]),
        }
        for name, (results, records) in cases.items():
            with self.subTest(name):
                self.rejects("I-7:", diagnosing, results, records)

    def test_DI_16_DI_17_verifying_takes_no_diagnosis_or_convergence(self):
        failed = [result("fail", 10)]
        self.rejects("VERIFYING:", verifying, failed, failure_records=[failure(10, 12)])
        self.rejects("VERIFYING:", verifying, failed, progress=FIRST_ITERATION)
        self.rejects("VERIFYING:", verifying, failed, pr_convergence=convergence())

    def test_DI_18_DI_19_DI_20_diagnosing_requirements(self):
        self.rejects("DIAGNOSING:", diagnosing, [result("pass", 10)], [])
        self.rejects("DIAGNOSING:", diagnosing, [result("fail", 10)], [])
        self.rejects("DIAGNOSING:", diagnosing,
                     [result("fail", 10), result("fail", 11, E)], [failure(10, 12)],
                     required_verifiers={D, E})
        for value in (None, "first_iteration", False):
            with self.subTest(progress=value):
                self.rejects("DIAGNOSING:", diagnosing, [result("fail", 10)],
                             [failure(10, 12)], progress=value)
        self.rejects("DIAGNOSING:", diagnosing, [result("fail", 10)], [failure(10, 12)],
                     pr_convergence=convergence())

    def test_DI_21_DI_22_DI_36_stale_assessment(self):
        results, records = [result("fail", 10)], [failure(10, 12)]
        self.rejects("P-1:", diagnosing, results, records,
                     progress=progress(records, artifact=OLD_TREE))
        self.rejects("P-1:", diagnosing, results, records,
                     progress=progress([failure(10, 11)]))
        self.rejects("P-3:", diagnosing, results, records,
                     progress=progress(records, verdicts={D: "pass"}))

    def test_DI_23_DI_24_DI_25_converging_requirements(self):
        self.rejects("PR_CONVERGING:", converging, [result("pass", 10)], pr_convergence=None)
        self.rejects("PR_CONVERGING:", converging, [result("fail", 10)],
                     failure_records=[failure(10, 12)])
        self.rejects("PR_CONVERGING:", converging, [result("fail", 10)],
                     progress=FIRST_ITERATION)
        self.rejects("PR_CONVERGING:", converging, [result("pass", 10)],
                     failure_records=[failure(10, 12)])
        for value in (FIRST_ITERATION, "first_iteration"):
            with self.subTest(progress=value):
                self.rejects("PR_CONVERGING:", converging, [result("pass", 10)], progress=value)

    def test_DI_26_closed_vocabularies(self):
        self.rejects("repairability", failure, 10, 12, "maybe")
        self.rejects("result", failure, 10, 12, result="closed")
        self.rejects("kind", result, "pass", 10, ("D", "worker"))
        self.rejects("status", result, "green", 10)

    def test_DI_27_DI_41_convergence_binding(self):
        self.rejects("P-2:", converging, [result("pass", 10)],
                     pr_convergence=convergence(observed_artifact_ref=OLD_TREE))
        self.rejects("P-2:", converging, [result("pass", 60)],
                     pr_convergence=convergence(45), contract_bound_seq=50,
                     input_last_event_seq=70)

    def test_DI_29_duplicate_verification_ref(self):
        self.rejects("I-5:", verifying, [
            result("pass", 10), result("pass", 11, verification_ref=ref("verification-10")),
        ])

    def test_DI_30_DI_31_DI_42_DI_54_last_event_seq(self):
        self.rejects("I-9:", verifying, [result("pass", 10)], input_last_event_seq=9)
        self.rejects("I-9:", diagnosing, [result("fail", 10)], [failure(10, 12)],
                     input_last_event_seq=11)
        self.rejects("I-9:", verifying, [result("pass", 10)],
                     policy_verdicts=[policy("DENIED", 11)], input_last_event_seq=10)
        self.rejects("I-9:", converging, [result("pass", 10)], input_last_event_seq=64)
        records = [failure(4, 6)]
        self.rejects("I-9:", diagnosing, [result("fail", 4)], records,
                     progress=progress(records, previous(999)), input_last_event_seq=6)

    def test_DI_33_DI_34_contract_bound_seq(self):
        for bound in (70, 71, 0, -1, "1", 1.0, True, None):
            with self.subTest(bound=bound):
                self.rejects("I-10:", verifying, [result("pass", 60)],
                             contract_bound_seq=bound, input_last_event_seq=70)

    def test_DI_35_DI_37_failure_record_order(self):
        self.rejects("I-7:", diagnosing, [result("fail", 20)], [failure(20, 15)])
        self.rejects("I-7:", diagnosing, [result("fail", 40)], [failure(40, 45)],
                     contract_bound_seq=50, input_last_event_seq=70)

    def test_DI_40_required_fields(self):
        complete = {
            make_policy_verdict: {
                "verdict": "DENIED", "event_ref": ref("e"), "observed_seq": 2},
            make_pr_convergence: {
                "ci": "pass", "required_reviews": "pass", "blocking_threads": 0,
                "conflict": False, "scope": "pass", "observed_artifact_ref": TREE,
                "event_ref": ref("e"), "observed_seq": 2},
        }
        for make, values in complete.items():
            make(**values)
            for name in values:
                with self.subTest(make=make.__name__, missing=name):
                    rest = {key: value for key, value in values.items() if key != name}
                    self.assertRaises(TypeError, make, **rest)
                    self.rejects(name, make, **{**values, name: None})

    def test_DI_43_input_ref_count(self):
        def results_only(total):
            return verifying([result("pass", seq) for seq in range(2, total + 2)])

        def many_failures(total):
            required = [(f"V{index}", "deterministic") for index in range(16)]
            failed = [result("fail", 2 + i, pair) for i, pair in enumerate(required)]
            records = [
                failure(2 + i % 16, 20 + i, fingerprint=f"fp-{i % 16}")
                for i in range(total - 32)
            ]
            return diagnosing(failed, records, required_verifiers=required)

        def all_kinds(total):
            records = [failure(3, 5 + i) for i in range(total - 5)]
            return converging(
                [result("fail", 3)], failure_records=records,
                policy_verdicts=[policy("AUTO_APPROVED", 4)], pr_convergence=convergence(900),
                progress=progress(records[-1:], previous(2)),
            )

        for build in (results_only, many_failures, all_kinds):
            with self.subTest(build.__name__):
                decision = decide(build(256))
                self.assertEqual(
                    len(decision.input_refs) + len(decision.failure_fingerprints), 256)
                self.rejects("I-11: input refs", build, 257)

    def test_DI_43_counts_distinct_effective_fingerprints(self):
        failed = [result("fail", 2), result("fail", 3, E)]
        records = [failure(2, 4 + i, fingerprint=f"old-{i}") for i in range(251)]
        records += [failure(2, 300, fingerprint="same"), failure(3, 301, fingerprint="same")]
        decision = decide(diagnosing(failed, records, required_verifiers={D, E}))
        self.assertEqual(decision.failure_fingerprints, (ref("same"),))
        self.assertEqual(len(decision.input_refs), 255)

    def test_DI_44_required_verifier_count(self):
        required = [(f"V{index}", "deterministic") for index in range(17)]
        verifying(required_verifiers=required[:16])
        self.rejects("I-11: required", verifying, required_verifiers=required)

    def test_DI_44_DI_48_DI_49_DI_50_ref_form(self):
        failed, records = [result("fail", 10)], [failure(10, 12)]
        fields = {
            "current_artifact_ref": lambda bad: verifying(current_artifact_ref=bad),
            "loop_contract_ref": lambda bad: verifying(loop_contract_ref=bad),
            "result event_ref": lambda bad: verifying([result("pass", 10, event_ref=bad)]),
            "verification_ref": lambda bad: verifying([result("pass", 10, verification_ref=bad)]),
            "bound_artifact_ref": lambda bad: verifying([result("pass", 10, artifact=bad)]),
            "failure_ref": lambda bad: diagnosing(failed, [failure(10, 12, failure_ref=bad)]),
            "failure verification_ref": lambda bad: diagnosing(
                failed, [*records, failure(10, 13, verification_ref=bad)]),
            "failure event_ref": lambda bad: diagnosing(failed, [failure(10, 12, event_ref=bad)]),
            "fingerprint": lambda bad: diagnosing(
                failed, [dataclasses.replace(records[0], fingerprint=bad)]),
            "policy event_ref": lambda bad: verifying(
                policy_verdicts=[policy("DENIED", 11, event_ref=bad)]),
            "convergence event_ref": lambda bad: converging(
                [result("pass", 10)], pr_convergence=convergence(event_ref=bad)),
            "observed_artifact_ref": lambda bad: converging(
                [result("pass", 10)], pr_convergence=convergence(observed_artifact_ref=bad)),
        }
        for field, build in fields.items():
            for case, bad in BAD_REFS.items():
                with self.subTest(field=field, case=case):
                    self.rejects("I-11: ref|I-2:|I-8:", build, bad)
        for case, bad in BAD_REFS.items():
            if bad:
                with self.subTest(field="base point event_ref", case=case):
                    self.rejects("I-11: ref", diagnosing, failed, records,
                                 progress=progress(records, previous(event_ref=bad)))

    def test_DI_51_DI_52_DI_53_verifier_id_form(self):
        for bad in ("Dé", "D" * 72, ""):
            with self.subTest(verifier_id=bad):
                self.rejects("I-11: verifier_id", verifying,
                             required_verifiers={(bad, "deterministic")})
                self.rejects("I-11: verifier_id", verifying,
                             [result("pass", 10, (bad, "policy"))])
        verifying(required_verifiers={("D" * 71, "deterministic")})
        verifying(required_verifiers={D})

    def test_DI_45_byte_bound(self):
        # Unpatched constants; the seqs are above Q-2, where alone the check can fire.
        required = [(chr(code) * 71, "deterministic") for code in range(0x10, 0x20)]

        def worst_case(last_seq):
            return full_converging(required, "unavailable", last_seq)

        accepted = worst_case(9999)
        self.assertEqual(event_size_bound(decide(accepted)), 27042)
        self.assertEqual(len(decide(accepted).input_refs), 256)
        self.rejects("I-11: .*MAX_DECISION_EVENT_BYTES", worst_case, 10000)

    def test_DI_45_size_is_the_canonical_size(self):
        """Each input is accepted up to the seq that fills the bound, and not one digit more."""
        required = [(chr(code) * 71, "deterministic") for code in range(0x10, 0x20)]

        def characters_from(first):
            # A different count of each character, so that two wrong sizes do not cancel out.
            return [(chr(first + i) * (i + 1) + chr(0x10 + i) * (70 - i), "deterministic")
                    for i in range(16)]

        def converging_with(verifiers, status):
            return lambda last_seq: full_converging(verifiers, status, last_seq)

        def diagnosing_with(fingerprints):
            failed = [result("fail", 1001 + i, pair) for i, pair in enumerate(required)]
            records = [failure(1001 + i % 16, 1100 + i, fingerprint=f"fp-{i % fingerprints}")
                       for i in range(238 - fingerprints)]
            assessed = progress(records[-16:], verdicts={pair: "fail" for pair in required})
            return lambda last_seq: diagnosing(
                failed, records, required_verifiers=required, contract_bound_seq=1000,
                progress=assessed, policy_verdicts=[policy("AUTO_APPROVED", 1090)],
                input_last_event_seq=last_seq)

        def verifying_with(contract_seq):
            results = [result("unavailable", contract_seq + 1 + i, required[i % 16])
                       for i in range(256)]
            return lambda last_seq: verifying(
                results, required_verifiers=required, contract_bound_seq=contract_seq,
                input_last_event_seq=last_seq)

        cases = {f"characters from U+{first:04X}":
                 converging_with(characters_from(first), "unavailable")
                 for first in range(0, 0x80, 16)}
        cases["pass"] = converging_with(required, "pass")
        cases["one fingerprint"] = diagnosing_with(1)
        cases["16 fingerprints"] = diagnosing_with(16)
        cases["VERIFYING, contract seq of 2 digits"] = verifying_with(10)
        cases["VERIFYING, contract seq of 5 digits"] = verifying_with(10000)
        for name, build in cases.items():
            with self.subTest(name):
                digits = 5 if "5 digits" in name else 4
                decision = decide(build(10 ** digits - 1))
                self.assertEqual(
                    len(decision.input_refs) + len(decision.failure_fingerprints), 256)
                digits += 27042 - event_size_bound(decision)
                build(10 ** digits - 1)
                self.rejects("I-11: .*MAX_DECISION_EVENT_BYTES", build, 10 ** digits)

    def test_DI_45_seq_too_long_to_encode(self):
        for changes in (
            {"input_last_event_seq": 10 ** 30000},
            {"input_last_event_seq": 10 ** 30000, "contract_bound_seq": 10 ** 30000 - 1},
        ):
            self.rejects("I-11: .*MAX_DECISION_EVENT_BYTES", verifying, **changes)

    def test_DI_46_limits(self):
        self.assertEqual(
            (limits.MAX_INPUT_REFS, limits.MAX_REQUIRED_VERIFIERS, limits.MAX_REF_CHARS,
             limits.MAX_DECISION_EVENT_BYTES, limits.DECISION_FIXED_OVERHEAD,
             limits.ENVELOPE_OVERHEAD),
            (256, 16, 71, 27042, 268, 515),
        )
        self.assertEqual(len(TREE), limits.MAX_REF_CHARS)

    def test_DI_55_base_point_is_a_distinct_event(self):
        results, records = [result("fail", 10)], [failure(10, 12)]
        self.rejects("I-9: event_ref", diagnosing, results, records,
                     progress=progress(records, previous(event_ref=ref("event-10"))))
        self.rejects("I-5:", diagnosing, results, records,
                     progress=progress(records, previous(10, event_ref=ref("base"))))

    def test_sequence_and_value_types(self):
        for seq in (0, True, 10.0, "10"):
            with self.subTest(seq=seq):
                self.rejects("I-5:|I-9:", verifying,
                             [result("pass", 10, observed_seq=seq)], input_last_event_seq=20)
        for last in (None, True, 20.0):
            with self.subTest(last=last):
                self.rejects("I-9:", verifying, [result("pass", 10)], input_last_event_seq=last)
        for name in ("verification_results", "failure_records", "policy_verdicts"):
            for value in ([{}], None, "x"):
                with self.subTest(name=name, value=value):
                    self.rejects(name, make_input, "VERIFYING",
                                 input_last_event_seq=20, **{name: value})
        self.rejects("PR_CONVERGING:", converging, [result("pass", 10)],
                     pr_convergence={"ci": "pass"}, input_last_event_seq=20)


class VerifyingTest(EngineCase):
    def test_DV_01_pass(self):
        self.decides(verifying([result("pass", 10)]), "continue")

    def test_DV_02_DV_03_fail(self):
        self.decides(verifying([result("fail", 10)]), "repair")
        self.decides(verifying([result("fail", 10), result("pass", 11, MODEL)]), "repair")

    def test_DV_04_DV_05_DV_19_no_verdict(self):
        for statuses in (["unavailable"], ["inconclusive"], ["unavailable", "inconclusive"], []):
            with self.subTest(statuses=statuses):
                results = [result(status, 10 * n) for n, status in enumerate(statuses, 1)]
                self.decides(verifying(results), "stop", ESCALATED, [UNAVAILABLE])

    def test_DV_06_DV_07_stale(self):
        for status in ("pass", "fail"):
            with self.subTest(status=status):
                self.decides(verifying([result(status, 10, artifact=OLD_TREE)]),
                             "stop", ESCALATED, [UNAVAILABLE])

    def test_DV_08_DV_09_two_required(self):
        both = {"required_verifiers": {D, E}}
        self.decides(verifying([result("pass", 10), result("fail", 11, E, OLD_TREE)], **both),
                     "stop", ESCALATED, [UNAVAILABLE])
        self.decides(verifying([result("fail", 10)], **both), "repair")

    def test_DV_10_to_DV_15_DV_24_policy(self):
        cases = {
            "DV-10": ("pass", ["DENIED"], BLOCKED, [DENIED]),
            "DV-12": ("pass", ["HUMAN_REQUIRED", "DENIED"], BLOCKED, [DENIED]),
            "DV-13": ("fail", ["DENIED"], BLOCKED, [DENIED]),
            "DV-14": ("unavailable", ["DENIED"], BLOCKED, [UNAVAILABLE, DENIED]),
            "DV-24": ("unavailable", ["HUMAN_REQUIRED"], ESCALATED, [UNAVAILABLE]),
        }
        for name, (status, verdicts, outcome, reasons) in cases.items():
            with self.subTest(name):
                policies = [policy(verdict, 20 + n) for n, verdict in enumerate(verdicts)]
                decision = self.decides(
                    verifying([result(status, 10)], policy_verdicts=policies),
                    "stop", outcome, reasons)
                self.assertEqual(dict(decision.verdicts), {D: status})
        self.rejects("step 5", decide, verifying(
            [result("pass", 10)], policy_verdicts=[policy("HUMAN_REQUIRED", 20)]))
        self.decides(verifying(
            [result("pass", 10)], policy_verdicts=[policy("AUTO_APPROVED", 20)]), "continue")

    def test_DV_16_DV_17_DV_18_histories(self):
        for statuses, action in (
            (("fail", "fail"), "repair"), (("fail", "pass"), "repair"),
            (("pass", "unavailable"), "continue"),
        ):
            with self.subTest(statuses=statuses):
                results = [result(status, 10 * n) for n, status in enumerate(statuses, 1)]
                self.decides(verifying(results), action)
                self.decides(verifying(results[::-1]), action)

    def test_DV_20_same_tree_is_the_same_artifact(self):
        first = result("fail", 10, evidence_refs=["commit-c1"])
        second = result("pass", 20, evidence_refs=["commit-c2"])
        self.decides(verifying([first, second]), "repair")
        self.assertNotIn("source_sha", {field.name for field in dataclasses.fields(first)})

    def test_DV_21_DV_22_DV_23_contract_boundary(self):
        boundary = {"contract_bound_seq": 50, "input_last_event_seq": 70}
        self.decides(verifying([result("pass", 40)], **boundary),
                     "stop", ESCALATED, [UNAVAILABLE])
        self.decides(verifying([result("fail", 40), result("pass", 60)], **boundary), "repair")
        self.decides(verifying([result("unavailable", 40), result("pass", 60)], **boundary),
                     "continue")


class DiagnosingTest(EngineCase):
    def setUp(self):
        self.failed = [result("fail", 10)]
        self.records = [failure(10, 12)]
        self.stuck = progress(self.records)

    def test_DD_01_DD_02_DD_03_repairability(self):
        self.decides(diagnosing(self.failed, self.records), "repair")
        self.decides(diagnosing(self.failed, [failure(10, 12, "replan_required")]), "replan")
        both = [*self.failed, result("fail", 11, E)]
        for first, second in (("repairable", "replan_required"), ("replan_required", "repairable")):
            with self.subTest(first=first):
                self.decides(diagnosing(
                    both, [failure(10, 12, first), failure(11, 13, second)],
                    required_verifiers={D, E}), "replan")

    def test_DD_04_DD_05_DD_06_no_progress(self):
        for verdict, outcome, reasons in (
            (None, ESCALATED, [STUCK]), ("DENIED", BLOCKED, [STUCK, DENIED]),
            ("HUMAN_REQUIRED", ESCALATED, [STUCK]),
        ):
            with self.subTest(verdict=verdict):
                policies = [policy(verdict, 20)] if verdict else []
                self.decides(diagnosing(self.failed, self.records, progress=self.stuck,
                                        policy_verdicts=policies), "stop", outcome, reasons)

    def test_DD_07_DD_08_policy_with_repairable_failure(self):
        self.decides(diagnosing(self.failed, self.records,
                                policy_verdicts=[policy("HUMAN_REQUIRED", 20)]), "repair")
        self.decides(diagnosing(self.failed, self.records,
                                policy_verdicts=[policy("DENIED", 20)]),
                     "stop", BLOCKED, [DENIED])

    def test_DD_09_progress_was_made(self):
        moved = progress(self.records, previous(artifact_ref=OLD_TREE))
        self.decides(diagnosing(self.failed, self.records, progress=moved), "repair")

    def test_DD_10_DD_13_unchanged_artifact(self):
        results = [self.failed[0], result("fail", 20)]
        records = [failure(20, 22)]
        base = previous(14)
        for given in (results, results[::-1]):
            self.decides(diagnosing(given, records, progress=progress(records, base)),
                         "stop", ESCALATED, [STUCK])
        empty_commit = [self.failed[0], result("fail", 20, evidence_refs=["commit-c2"])]
        self.decides(diagnosing(empty_commit, records, progress=progress(records, base)),
                     "stop", ESCALATED, [STUCK])

    def test_DD_11_DD_12_later_result_keeps_the_failure(self):
        for status in ("pass", "unavailable"):
            with self.subTest(status=status):
                self.decides(diagnosing([*self.failed, result(status, 30)], self.records),
                             "repair")

    def test_DD_14_DD_15_effective_failure_record(self):
        for older, newer, action in (
            ("replan_required", "repairable", "repair"),
            ("repairable", "replan_required", "replan"),
        ):
            with self.subTest(newer=newer):
                records = [failure(10, 12, older), failure(10, 14, newer)]
                self.decides(diagnosing(self.failed, records), action)
                self.decides(diagnosing(self.failed, records[::-1]), action)

    def test_DD_16_failure_crosses_the_boundary(self):
        self.decides(diagnosing([result("fail", 40)], [failure(40, 55)],
                                contract_bound_seq=50, input_last_event_seq=70), "repair")

    def test_DD_17_DD_18_composed_reasons(self):
        verdicts = {D: "fail", E: "unavailable"}
        base = previous(verdicts={"D": "fail", "E": "unavailable"})
        stuck = progress(self.records, base, verdicts=verdicts)
        values = {"required_verifiers": {D, E}, "progress": stuck}
        self.decides(diagnosing(self.failed, self.records,
                                policy_verdicts=[policy("DENIED", 20)], **values),
                     "stop", BLOCKED, [STUCK, UNAVAILABLE, DENIED])
        self.decides(diagnosing(self.failed, self.records, **values),
                     "stop", ESCALATED, [STUCK, UNAVAILABLE])

    def test_DD_19_assessment_covers_effective_records_only(self):
        records = [failure(10, 12), failure(10, 14)]
        moved = progress(records[1:], previous(failure_fingerprints=[ref("other")]))
        self.decides(diagnosing(self.failed, records, progress=moved), "repair")


class ConvergingTest(EngineCase):
    def setUp(self):
        self.passed = [result("pass", 10)]
        self.diagnosed = {"failure_records": [failure(10, 12)], "progress": FIRST_ITERATION}

    def test_DP_01_DP_19_ready(self):
        self.decides(converging(self.passed), "stop", READY)

    def test_DP_02_DP_03_not_converged(self):
        for field, value in (
            ("ci", "fail"), ("ci", "pending"), ("required_reviews", "fail"),
            ("blocking_threads", 1), ("conflict", True), ("scope", "fail"),
        ):
            with self.subTest(field=field, value=value):
                self.decides(converging(
                    self.passed, pr_convergence=convergence(**{field: value})), "continue")

    def test_DP_04_DP_05_DP_06_no_verdict(self):
        cases = {
            "DP-04": ([result("pass", 10, artifact=OLD_TREE)], {D}),
            "DP-05": ([result("inconclusive", 10)], {D}),
            "DP-06": ([*self.passed, result("fail", 11, E, OLD_TREE)], {D, E}),
        }
        for name, (results, required) in cases.items():
            with self.subTest(name):
                self.decides(converging(results, required_verifiers=required),
                             "stop", ESCALATED, [UNAVAILABLE])

    def test_DP_07_DP_08_DP_17_repairability(self):
        failed = [result("fail", 10)]
        self.decides(converging(failed, **self.diagnosed), "repair")
        replan = {**self.diagnosed, "failure_records": [failure(10, 12, "replan_required")]}
        self.rejects("step 3", decide, converging(failed, **replan))
        self.decides(converging(failed, policy_verdicts=[policy("DENIED", 20)], **replan),
                     "stop", BLOCKED, [DENIED])

    def test_DP_09_non_required_failure(self):
        self.decides(converging([*self.passed, result("fail", 11, MODEL)]), "stop", READY)

    def test_DP_10_DP_11_DP_12_DP_20_DP_22_policy(self):
        for verdicts in (["DENIED"], ["HUMAN_REQUIRED", "DENIED"], ["DENIED", "AUTO_APPROVED"]):
            with self.subTest(verdicts=verdicts):
                policies = [policy(verdict, 20 + n) for n, verdict in enumerate(verdicts)]
                self.decides(converging(self.passed, policy_verdicts=policies),
                             "stop", BLOCKED, [DENIED])
        self.decides(converging(self.passed, policy_verdicts=[policy("AUTO_APPROVED", 20)]),
                     "stop", READY)
        self.rejects("step 5", decide, converging(self.passed, policy_verdicts=[
            policy("HUMAN_REQUIRED", 20), policy("AUTO_APPROVED", 21)]))

    def test_DP_13_later_failure(self):
        results = [result("pass", 9), result("fail", 10)]
        self.decides(converging(results, **self.diagnosed), "repair")

    def test_DP_14_DP_15_DP_21_contract_boundary(self):
        boundary = {"contract_bound_seq": 50, "input_last_event_seq": 70}
        self.decides(converging([result("pass", 40)], **boundary),
                     "stop", ESCALATED, [UNAVAILABLE])
        self.decides(converging(
            [result("fail", 40), result("pass", 60)], failure_records=[failure(40, 62)],
            progress=FIRST_ITERATION, **boundary), "repair")
        self.decides(converging([result("pass", 60)], policy_verdicts=[policy("DENIED", 40)],
                                **boundary), "stop", BLOCKED, [DENIED])

    def test_DP_16_convergence_domains(self):
        for field, value in (
            ("ci", "green"), ("required_reviews", "satisfied"), ("required_reviews", 2),
            ("blocking_threads", -1), ("blocking_threads", False), ("blocking_threads", 1.0),
            ("conflict", 0), ("conflict", "false"), ("scope", "ok"),
        ):
            with self.subTest(field=field, value=value):
                self.rejects("pr_convergence " + field, converging, self.passed,
                             pr_convergence=convergence(**{field: value}))

    def test_DP_18_composed_reasons(self):
        self.decides(converging(
            [result("fail", 10)], required_verifiers={D, E},
            policy_verdicts=[policy("DENIED", 20)], **self.diagnosed),
            "stop", BLOCKED, [UNAVAILABLE, DENIED])

    def test_DP_23_no_progress(self):
        records = self.diagnosed["failure_records"]
        self.decides(converging([result("fail", 10)], failure_records=records,
                                progress=progress(records)), "stop", ESCALATED, [STUCK])


class ProgressTest(EngineCase):
    def stuck(self, records=None, base=None, **changes):
        return progress(records or [failure(10, 12)], base, **changes).no_progress

    def test_PR_01_to_PR_05_deltas(self):
        self.assertTrue(self.stuck())
        self.assertTrue(self.stuck(base=previous(decided_in_state="PR_CONVERGING")))
        self.assertFalse(self.stuck(base=previous(artifact_ref=OLD_TREE)))
        self.assertFalse(self.stuck(base=previous(verdicts={"D": "pass"})))
        self.assertFalse(self.stuck(resolved={"b1"}))
        self.assertFalse(self.stuck(introduced={"b1"}))

    def test_PR_06_PR_07_PR_08_fingerprint_sets(self):
        two = previous(failure_fingerprints=[ref("f1"), ref("f2")])
        first, second = failure(10, 12, fingerprint="f1"), failure(11, 13, fingerprint="f2")
        self.assertFalse(self.stuck([first]))
        self.assertFalse(self.stuck([first], two))
        self.assertFalse(self.stuck([first, second], previous(failure_fingerprints=[ref("f1")])))
        self.assertTrue(self.stuck([second, first], two))

    def test_PR_09_PR_12_empty_values(self):
        self.rejects("failure_fingerprints", previous, failure_fingerprints=[])
        self.rejects("verdicts", previous, verdicts={})
        values = {
            "previous_decision": previous(), "current_records": [failure(10, 12)],
            "current_artifact_ref": TREE, "current_verdicts": {D: "fail"},
            "resolved_blockers": (), "introduced_blockers": (),
        }
        assess_progress(**values)
        for name, bad_values in {
            "previous_decision": [None, FIRST_ITERATION, decision_object()],
            "current_records": [[], None, [{}], [failure(10, 12, failure_ref=[])],
                                [dataclasses.replace(failure(10, 12), fingerprint=[])]],
            "current_verdicts": [{}, None, {D: "inconclusive"}, {"D": "fail"}],
            "resolved_blockers": [None, "b1"], "introduced_blockers": [None, "b1"],
        }.items():
            for bad in bad_values:
                with self.subTest(name=name, bad=bad):
                    self.rejects(name, assess_progress, **{**values, name: bad})

    def test_PR_10_PR_11_PR_13_verdict_delta(self):
        verdicts = artifact_verdicts(
            required_verifiers={D}, current_artifact_ref=TREE, contract_bound_seq=1,
            verification_results=[result("fail", 10), result("pass", 20)])
        self.assertTrue(self.stuck(verdicts=verdicts))
        self.assertFalse(self.stuck(base=previous(verdicts={"D": "unavailable"})))
        self.assertFalse(self.stuck(verdicts={D: "fail", E: "pass"}))

    def test_PR_14_PR_15_PR_16_previous_decision_domain(self):
        self.rejects("decided_in_state", previous, decided_in_state="VERIFYING")
        self.rejects("verdicts", previous, verdicts={"D": "inconclusive"})
        without = decision_object()
        del without["artifact_ref"]
        self.rejects("artifact_ref", make_previous_decision,
                     decision=without, event_ref=ref("e"), observed_seq=5)
        for empty in ("", None):
            with self.subTest(artifact_ref=empty):
                self.rejects("artifact_ref", previous, artifact_ref=empty)

    def test_PR_17_decision_object_not_its_payload(self):
        event = accepted_stream()[-1]
        origin = {"event_ref": event["event_ref"], "observed_seq": event["event_seq"]}
        base = make_previous_decision(decision=event["payload"]["decision"], **origin)
        self.assertEqual(base.previous_artifact_ref, TREE)
        self.assertEqual(base.previous_fingerprints, {ref("fp")})
        self.assertEqual(base.previous_verdicts, {(D, "fail")})
        self.assertEqual((base.event_ref, base.observed_seq), tuple(origin.values()))
        self.rejects("previous decision", make_previous_decision,
                     decision=event["payload"], **origin)

    def test_AV_01_AV_02_AV_03_contract_boundary(self):
        for results, verdict in (
            ([result("pass", 49)], "unavailable"), ([result("pass", 51)], "pass"),
            ([result("fail", 49), result("pass", 51)], "fail"),
        ):
            with self.subTest(verdict=verdict):
                self.assertEqual(artifact_verdicts(
                    required_verifiers={D}, verification_results=results,
                    current_artifact_ref=TREE, contract_bound_seq=50), {D: verdict})


def accepted_stream():
    """A real #1391 stream whose last event is a DIAGNOSING decision_made on TREE."""
    context = {"run_id": "run", "harness_manifest_ref": ref("manifest"),
               "plan_hash": ref("plan"), "source_sha": "a" * 40}
    events = []

    def add(event_type, payload):
        draft = {"schema_version": "1", "event_type": event_type, "payload": payload}
        events.append(run_event.finalize_event(draft, context, len(events) + 1))

    add("plan_contract_bound", {
        "loop_contract_ref": CONTRACT, "required_verifiers": ["D"], "evidence_ref": "binding"})
    add("verification_recorded", {"verification": {
        "id": ref("verification-2"), "verifier_id": "D", "kind": "deterministic",
        "status": "fail", "bound_artifact_ref": TREE, "evidence_refs": []}})
    add("failure_recorded", {"failure": {
        "id": ref("failure-3"), "verification_ref": ref("verification-2"),
        "observation": "exit 1", "fingerprint": ref("fp"), "evidence_refs": [],
        "cause_hypothesis": "unknown", "repairability": "repairable", "result": "open"}})
    add("repair_attempted", {
        "before_artifact_ref": OLD_TREE, "after_artifact_ref": TREE, "changed_paths": [],
        "evidence_delta": [], "resolved_blockers": ["b1"], "introduced_blockers": [],
        "evidence_ref": "repair"})
    add("progress_assessed", {"id": "progress", "progress": {
        "previous_failure_fingerprint": ref("fp"), "current_failure_fingerprint": ref("fp"),
        "artifact_changed": False, "evidence_delta": [], "resolved_blockers": [],
        "introduced_blockers": [], "no_progress": True}})
    add("decision_made", {"decision": {
        "action": "repair", "outcome": None, "stop_reasons": [],
        "decided_in_state": "DIAGNOSING", "input_last_event_seq": 5, "contract_bound_seq": 1,
        "artifact_ref": TREE, "verdicts": {"D": "fail"}, "failure_fingerprints": [ref("fp")],
        "inputs": sorted(event["event_ref"] for event in events[1:3])}})
    return run_event.validate_stream(events)


class DecisionTest(EngineCase):
    def construct(self, state="DIAGNOSING", action="repair", outcome=None, reasons=()):
        return engine.Decision(
            engine._FACTORY, decided_in_state=state, action=action, outcome=outcome,
            stop_reasons=reasons, policy_verdicts=(), loop_contract_ref=CONTRACT,
            required_verifiers=frozenset({D}), input_last_event_seq=10, contract_bound_seq=1,
            current_artifact_ref=TREE, verdicts=frozenset({(D, "fail")}),
            failure_fingerprints=(), input_refs=(),
        )

    def test_DC_01_to_DC_05_constructor_rules(self):
        self.construct(action="stop", outcome=ESCALATED, reasons=("HUMAN_REJECTED",))
        for state, action, outcome, reasons in (
            ("DIAGNOSING", "stop", "HUMAN_REJECTED", ("HUMAN_REJECTED",)),
            ("DIAGNOSING", "repair", ESCALATED, (STUCK,)),
            ("DIAGNOSING", "stop", None, ()),
            ("DIAGNOSING", "continue", None, ()),
            ("VERIFYING", "replan", None, ()),
            ("PR_CONVERGING", "replan", None, ()),
            ("EXECUTING", "stop", ESCALATED, (STUCK,)),
            ("PR_CONVERGING", "stop", READY, (STUCK,)),
            ("PR_CONVERGING", "stop", ESCALATED, ()),
            ("PR_CONVERGING", "stop", BLOCKED, ()),
            ("PR_CONVERGING", "stop", BLOCKED, ("UNKNOWN",)),
        ):
            with self.subTest(state=state, action=action, outcome=outcome):
                self.rejects("Decision:", self.construct, state, action, outcome, reasons)

    def test_DC_07_no_self_report_parameter(self):
        public = (
            make_verification_result, make_failure_record, make_policy_verdict,
            make_pr_convergence, make_previous_decision, artifact_verdicts, assess_progress,
            make_decision_input, decide,
        )
        self_reports = {
            "done", "outcome", "action", "no_progress", "artifact_changed", "evidence_delta",
            "next_state", "scope_ok", "changed_paths",
        }
        for function in public:
            with self.subTest(function.__name__):
                parameters = inspect.signature(function).parameters
                self.assertTrue(self_reports.isdisjoint(parameters))
                self.assertNotIn(inspect.Parameter.VAR_KEYWORD,
                                 {item.kind for item in parameters.values()})

    def test_DC_07_factory_only_types(self):
        records = [failure(10, 12)]
        assessed = progress(records)
        decision_input = diagnosing([result("fail", 10)], records, progress=assessed)
        for value in (assessed, decision_input, decide(decision_input)):
            with self.subTest(type(value).__name__):
                values = {field.name: getattr(value, field.name)
                          for field in dataclasses.fields(value)}
                self.assertRaises(TypeError, type(value), **values)
                self.assertRaises(TypeError, type(value), object(), **values)
                self.assertRaises((TypeError, ValueError), dataclasses.replace, value)
                with self.assertRaises(dataclasses.FrozenInstanceError):
                    setattr(value, next(iter(values)), None)

    def test_values_do_not_share_caller_collections(self):
        evidence, results = ["log"], [result("pass", 10)]
        self.assertEqual(result("pass", 10, evidence_refs=evidence).evidence_refs, ("log",))
        decision_input = verifying(results)
        results.append(result("fail", 11))
        self.decides(decision_input, "continue")
        for bad in ("log", None, [["log"]]):
            with self.subTest(evidence_refs=bad):
                self.rejects("evidence_refs", result, "pass", 10, evidence_refs=bad)

    def test_DC_08_decide_accepts_only_a_decision_input(self):
        for value in (None, {}, "VERIFYING", decide(verifying([result("pass", 10)]))):
            with self.subTest(type(value).__name__):
                self.assertRaises(TypeError, decide, value)

    def test_DC_09_DC_12_import_allowlist(self):
        source = ENGINE_PATH.read_text(encoding="utf-8")
        self.assertEqual(imports_and_escapes(source), set())
        self.assertEqual(imports_and_escapes((HERE / "limits.py").read_text("utf-8")), set())
        for planted, found in {
            "import subprocess": "subprocess", "import socket": "socket", "import time": "time",
            "from pathlib import Path": "pathlib", "DATA = open('x')": "open",
            "import os": "os", "from run_state import DurableRunStore": "run_state",
            "import gh_exec": "gh_exec", "from dataclasses import sys": "dataclasses",
            "from . import run_store": "<relative>", "OS = __import__('os')": "__import__",
            "BASES = ().__class__": "__class__",
        }.items():
            with self.subTest(planted):
                self.assertEqual(imports_and_escapes(f"{source}\n{planted}\n"), {found})

    def test_DC_11_recorded_progress_is_not_read(self):
        events = accepted_stream()
        self.assertIs(events[4]["payload"]["progress"]["no_progress"], True)
        verification = events[1]["payload"]["verification"]
        recorded = events[2]["payload"]["failure"]
        failed = make_verification_result(
            verification_ref=verification["id"], event_ref=events[1]["event_ref"],
            observed_seq=events[1]["event_seq"],
            **{key: value for key, value in verification.items() if key != "id"})
        record = make_failure_record(
            failure_ref=recorded["id"], event_ref=events[2]["event_ref"],
            observed_seq=events[2]["event_seq"],
            **{key: value for key, value in recorded.items() if key != "id"})
        moved = progress([record], previous(9, artifact_ref=OLD_TREE))
        self.assertFalse(moved.no_progress)
        self.decides(diagnosing([failed], [record], progress=moved,
                                input_last_event_seq=9), "repair")

    def test_DC_21_input_refs(self):
        failed, record = result("fail", 10), failure(10, 12)
        moved = progress([record], previous(artifact_ref=OLD_TREE))
        extra, verdict, observed = result("pass", 11, MODEL), policy("AUTO_APPROVED", 20), convergence()
        base = ref("event-5")
        cases = {
            "assessed": (diagnosing([failed], [record], progress=moved),
                         {failed.event_ref, record.event_ref, base}),
            "first iteration": (diagnosing([failed], [record]),
                                {failed.event_ref, record.event_ref}),
            "converging": (
                converging([failed, extra], failure_records=[record], progress=moved,
                           policy_verdicts=[verdict], pr_convergence=observed),
                {failed.event_ref, extra.event_ref, record.event_ref, base,
                 verdict.event_ref, observed.event_ref}),
        }
        for name, (decision_input, expected) in cases.items():
            with self.subTest(name):
                refs = decide(decision_input).input_refs
                self.assertEqual(set(refs), expected)
                self.assertEqual(len(refs), len(expected))

    def test_DC_22_superseded_failure_record(self):
        records = [failure(10, 12, fingerprint="old"), failure(10, 14, fingerprint="new")]
        decision = decide(diagnosing([result("fail", 10)], records))
        self.assertEqual(decision.failure_fingerprints, (ref("new"),))
        self.assertLessEqual({record.event_ref for record in records}, set(decision.input_refs))

    def test_decision_copies_the_input(self):
        verdict = policy("AUTO_APPROVED", 60)
        decision_input = verifying([result("pass", 55)], policy_verdicts=[verdict],
                                   contract_bound_seq=50, input_last_event_seq=70)
        decision = decide(decision_input)
        for name in ("loop_contract_ref", "required_verifiers", "input_last_event_seq",
                     "contract_bound_seq", "current_artifact_ref"):
            with self.subTest(name):
                self.assertEqual(getattr(decision, name), getattr(decision_input, name))
        self.assertEqual(decision.policy_verdicts, (verdict,))
        self.assertEqual(decision.verdicts, {(D, "pass")})

    def test_vocabularies_match_the_event_contract(self):
        self.assertEqual(engine.KINDS, run_event.ALLOWED_KINDS)
        self.assertEqual(engine.STATUSES, run_event.ALLOWED_VERIFICATION)
        self.assertEqual(engine.VERDICTS, run_event.ALLOWED_DECISION_VERDICTS)
        self.assertEqual(engine.POLICY_VERDICTS, run_event.ALLOWED_POLICY_VERDICTS)
        self.assertEqual(engine.STATES, run_event.ALLOWED_DECIDED_IN_STATES)
        self.assertEqual(engine.OUTCOMES, run_event.ALLOWED_OUTCOMES)
        self.assertEqual(engine.STOP_REASONS, run_event.ALLOWED_STOP_REASONS)
        self.assertEqual(engine.CONVERGENCE_DOMAINS, run_event.CONVERGENCE_DOMAINS)


if __name__ == "__main__":
    unittest.main()
