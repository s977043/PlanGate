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
# Shadow replay of synthetic policy events. No approval is issued.
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from run_event import EventContractError, resume_stream, validate_stream  # noqa: E402
from test_delivery_v2 import A, B, decision_payload, merge_ready_prefix  # noqa: E402


class PolicyResumeShadow(unittest.TestCase):
    def test_policy_history(self):
        wait = ("HUMAN_REQUIRED", B)
        approved = ("AUTO_APPROVED", B)
        for history, error in [
            ([("AUTO_APPROVED", A), wait, approved], None),
            ([wait], "policy HUMAN_REQUIRED"),
            ([wait, wait], "policy HUMAN_REQUIRED"),
            ([wait, approved], None),
            ([approved, wait], "policy HUMAN_REQUIRED"),
            ([approved, ("DENIED", B)], "policy DENIED"),
            ([("AUTO_APPROVED", A)], "observed_artifact_ref mismatch"),
        ]:
            with self.subTest(history=history):
                stream = merge_ready_prefix()
                for verdict, artifact in history:
                    stream.add("policy_verdict_recorded", {
                        "verdict": verdict,
                        "observed_artifact_ref": artifact,
                        "evidence_refs": [f"policy:{stream.next_seq}"],
                    })
                prefix = validate_stream(stream.events)
                stream.add("decision_made", decision_payload(stream.next_seq, ["v1", "pr:conv"]))
                for boundary in (None, 0, len(prefix) - 1, len(prefix)):
                    def replay():
                        if boundary is None:
                            return validate_stream(stream.events)
                        return resume_stream(stream.events, verified_prefix=boundary)[0]

                    if error:
                        reason = "with " + error if error.startswith("policy") else error
                        with self.assertRaisesRegex(EventContractError, "MERGE_READY " + reason):
                            replay()
                    else:
                        self.assertEqual(replay(), stream.events)


if __name__ == "__main__":
    unittest.main()
