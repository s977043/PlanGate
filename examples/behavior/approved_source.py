"""Read a pinned historical C-3 example. Never issue approval or infer identity."""

import hashlib
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from plan_hash_util import current_plan_hash_prefixed

TASK = "TASK-0147"
RECORD = "466ddd21289bfa4743ca5e41d76da1e443b3397a6b64d6b31ba127740a7786e4"


def read_source(directory):
    plan = directory / "plan.md"
    raw = (directory / "approvals/c3.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != RECORD:
        raise ValueError("unexpected C-3 record")
    record = json.loads(raw)
    schema = json.loads((ROOT / "schemas/c3-approval.schema.json").read_bytes())
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
    if (record["task_id"] != TASK or record["c3_status"] != "APPROVED"
            or not record["approved_by"].strip()
            or current_plan_hash_prefixed(plan) != record["plan_hash"]):
        raise ValueError("unmatched approval")
    content = plan.read_bytes()
    if "sha256:" + hashlib.sha256(content).hexdigest() != record["plan_hash"]:
        raise ValueError("plan changed")
    goal = content.decode().split("## Goal\n", 1)[1].split("\n## ", 1)[0].strip()
    return dict(task=TASK, record=RECORD, plan=record["plan_hash"],
                section="Goal", expected=goal, identityVerified=False)


if __name__ == "__main__":
    print(json.dumps(read_source(ROOT / "docs/working" / TASK), ensure_ascii=False))
