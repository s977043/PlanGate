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
from __future__ import annotations

import argparse
import json
import sys
import tempfile
import traceback
from pathlib import Path

CLONE_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CLONE_ROOT / "scripts" / "ai-loop-v2"))

from delivery_runtime import run_spec_fixture  # noqa: E402

BANNER = "NON-AUTHORITATIVE PREVIEW（非正式）"
BANNER_FIRST = (
    BANNER + ": ai-loop v2 暫定 runtime / fixture 専用。"
    "Production runtime / Decision Engine ではない"
)
FEEDBACK_URL = (
    "https://github.com/s977043/plangate/issues/new"
    "?template=ai-loop-v2-preview-feedback.yml"
)
FIXTURE_DIR = CLONE_ROOT / "tests" / "fixtures" / "ai-loop-v2" / "delivery"
FORBIDDEN_TYPES = ("merge_executed", "auto_merge", "production_promotion")
ORACLE_TYPES = ("decision_made", "progress_assessed")

# Expectations for the bundled scenarios. Fixed here on purpose: they are not
# read from the fixture, so a rewritten fixture cannot change the verdict.
EXPECTED = {
    "repair-convergence": {
        "outcome": "MERGE_READY",
        "stop_reasons": [],
        "types": [
            "plan_contract_bound", "verification_recorded", "worker_completed",
            "verification_recorded", "verification_recorded", "failure_recorded",
            "decision_made", "artifact_changed", "verification_recorded",
            "pr_convergence_recorded", "decision_made",
        ],
    },
    "no-progress-stop": {
        "outcome": "HUMAN_ESCALATED",
        "stop_reasons": ["NO_PROGRESS"],
        "types": [
            "plan_contract_bound", "verification_recorded", "worker_completed",
            "verification_recorded", "failure_recorded", "decision_made",
            "repair_attempted", "verification_recorded", "failure_recorded",
            "progress_assessed", "decision_made",
        ],
    },
}


class PreviewError(Exception):
    pass


def load_fixture(path):
    if not path.is_file():
        raise PreviewError("fixture not found: %s" % path)
    try:
        with open(path, encoding="utf-8") as fh:
            trace = json.load(fh)
    except (OSError, ValueError) as exc:
        raise PreviewError("cannot read fixture %s: %s" % (path, exc)) from exc
    validate_input(trace, path)
    return trace


def validate_input(trace, path):
    if not isinstance(trace, dict):
        raise PreviewError("%s: top level must be an object" % path)
    if trace.get("authoritative") is not False:
        raise PreviewError("%s: authoritative must be false" % path)
    if trace.get("kind") != "ai_loop_v2_delivery_e2e_trace":
        raise PreviewError("%s: unsupported kind: %r" % (path, trace.get("kind")))
    if trace.get("schema_version") != "spec-1":
        raise PreviewError(
            "%s: unsupported schema_version: %r" % (path, trace.get("schema_version"))
        )
    events = trace.get("events")
    binding = trace.get("run_binding")
    if not isinstance(events, list) or not events or not isinstance(binding, dict):
        raise PreviewError("%s: events / run_binding missing" % path)
    harness = trace.get("harness_manifest_ref")
    refs = [binding.get("harness_manifest_ref")]
    for event in events:
        if not isinstance(event, dict):
            raise PreviewError("%s: event must be an object" % path)
        if event.get("type") in FORBIDDEN_TYPES:
            raise PreviewError("%s: forbidden event type: %s" % (path, event["type"]))
        refs.append(event.get("harness_manifest_ref"))
    if any(ref != harness for ref in refs):
        raise PreviewError("%s: harness_manifest_ref mismatch" % path)


def temporary_parent():
    parent = Path(tempfile.gettempdir()).resolve()
    if parent == CLONE_ROOT or CLONE_ROOT in parent.parents:
        raise PreviewError("temporary root is inside the clone: %s" % parent)
    return parent


def run_scenario(trace, label):
    parent = temporary_parent()
    with tempfile.TemporaryDirectory(dir=str(parent)) as tmp:
        try:
            result = run_spec_fixture(trace, tmp)
        except Exception as exc:
            raise PreviewError("%s: runtime rejected the fixture: %s: %s"
                               % (label, type(exc).__name__, exc)) from exc
    events = result["events"]
    stimuli = [e for e in trace["events"] if e.get("type") not in ORACLE_TYPES]
    consumed = [e for e in events if e["event_type"] not in ORACLE_TYPES]
    if len(consumed) < len(stimuli):
        raise PreviewError(
            "%s: unconsumed input events after terminal decision: %d"
            % (label, len(stimuli) - len(consumed))
        )
    return events, result["projection"]


def format_event(event):
    line = "%2d %s" % (event["event_seq"], event["event_type"])
    payload = event["payload"]
    if event["event_type"] == "verification_recorded":
        v = payload["verification"]
        line += " %s=%s" % (v["verifier_id"], v["status"])
    elif event["event_type"] == "decision_made":
        d = payload["decision"]
        line += " action=%s outcome=%s stop=%s" % (
            d["action"], d.get("outcome"), list(d.get("stop_reasons", [])))
    return line


def check_expected(label, events, projection):
    expected = EXPECTED[label]
    problems = []
    if projection.get("outcome") != expected["outcome"]:
        problems.append("expected=%s actual=%s"
                        % (expected["outcome"], projection.get("outcome")))
    if list(projection.get("stop_reasons", [])) != expected["stop_reasons"]:
        problems.append("expected stop=%s actual stop=%s"
                        % (expected["stop_reasons"], projection.get("stop_reasons")))
    types = [e["event_type"] for e in events]
    if types != expected["types"]:
        problems.append("event types differ: %s" % types)
    return problems


def main(argv):
    parser = argparse.ArgumentParser(
        description="ai-loop v2 preview: run the bundled delivery scenarios "
                    "(non-authoritative, fixture only)")
    parser.add_argument("--fixture", help="run a copy of a delivery fixture "
                                          "(no expectation check)")
    parser.add_argument("--debug", action="store_true",
                        help="print a traceback on error")
    args = parser.parse_args(argv)

    if args.fixture:
        path = Path(args.fixture)
        scenarios = [(None, path)]
    else:
        scenarios = [(name, FIXTURE_DIR / (name + ".json")) for name in EXPECTED]

    try:
        traces = [(name, path, load_fixture(path)) for name, path in scenarios]
        temporary_parent()
        print(BANNER_FIRST)
        failures = []
        for name, path, trace in traces:
            label = name or trace.get("scenario") or path.stem
            events, projection = run_scenario(trace, label)
            print("[%s]" % label)
            for event in events:
                print(format_event(event))
            print(" => outcome=%s evidence_status=%s"
                  % (projection.get("outcome"), projection.get("evidence_status")))
            if name is not None:
                for problem in check_expected(name, events, projection):
                    failures.append("[%s] %s" % (name, problem))
    except Exception as exc:
        if args.debug:
            traceback.print_exc()
        if not isinstance(exc, PreviewError):
            exc = "unexpected %s: %s" % (type(exc).__name__, exc)
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1

    if args.fixture:
        print("RESULT: SHOWN (--fixture: no expectation check)")
    elif failures:
        for failure in failures:
            print("MISMATCH %s" % failure)
        print("RESULT: NG (%d/%d scenarios matched)"
              % (len(EXPECTED) - len({f.split("]")[0] for f in failures}), len(EXPECTED)))
    else:
        print("RESULT: OK (%d/%d scenarios matched)" % (len(EXPECTED), len(EXPECTED)))
    print("FEEDBACK: %s" % FEEDBACK_URL)
    print(BANNER)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
