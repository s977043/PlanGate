"""Public synthetic Shadow replay only. Run python3 tests/kg_plan.py (#1769)."""

from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import intent_context_contract as contract  # noqa: E402


def fixture():
    timestamp = "2026-12-01T00:00:00Z"
    payload = {
        "schema_version": 1, "context_id": "CTX-demo", "task_id": "TASK-demo",
        "created_at": timestamp, "resolver_version": "kg-memory-dev-v1",
        "intent": {
            "summary": {"statement_id": "INT-demo", "text": "Split dispatch",
                        "source_ids": ["SRC-demo"]},
            "desired_outcomes": [], "non_goals": [],
        },
        "sources": [{
            "source_id": "SRC-demo", "kind": "issue", "ref": "demo/I1",
            "revision_ref": "v2", "authority": "authoritative",
            "authority_basis": {"kind": "artifact_contract", "ref": "demo/contract"},
            "freshness": "current",
            "freshness_basis": {"kind": "bound_revision", "ref": "v2"},
            "observed_at": timestamp,
        }],
        "constraints": [], "acceptance_inputs": [], "assumptions": [],
        "unknowns": [], "conflicts": [],
    }
    history = [
        ("d1", "v1", "approved", "legacy design", None),
        ("d2", "v2", "rejected", "legacy dispatch races", "d1"),
        ("d3", "v2", "selected", "isolate dispatch", "d2"),
    ]
    records = [
        {"id": uid, "revision": rev, "decision": state, "reason": reason,
         "supersedes": prior, "plan": "demo/P1", "scope": "demo/I1",
         "readable": True}
        for uid, rev, state, reason, prior in history
    ]
    return payload, records


def project(payload, decisions, revision):
    """Return one informational view or None (hold). Never grant approval."""
    original, allowed = fixture()
    if revision != "v2" or not isinstance(payload, dict):
        return None
    if set(payload) != set(original) or contract.validate_package(payload):
        return None
    semantic = contract.compute_context_ref(payload)
    if semantic != contract.compute_context_ref(original):
        return None
    if not isinstance(decisions, list) or not all(isinstance(d, dict) for d in decisions):
        return None
    # Only the public records are allowed, regardless of input order.
    if len(decisions) != len(allowed) or any(
        d.get("readable") is not True or d not in allowed for d in decisions
    ):
        return None
    by_id = {d["id"]: d for d in decisions}
    replaced = {d["supersedes"] for d in decisions if d["supersedes"]}
    heads = set(by_id) - replaced
    if len(heads) != 1:
        return None
    current = by_id[heads.pop()]
    seen = set()
    cursor = current["id"]
    while cursor is not None:
        if cursor in seen or cursor not in by_id:
            return None
        seen.add(cursor)
        cursor = by_id[cursor]["supersedes"]
    if len(seen) != len(decisions) or current["revision"] != revision:
        return None
    # Snapshot identifies the exact bytes of this synthetic serialization.
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return {
        **current, "context_ref": semantic,
        "snapshot_ref": contract.compute_snapshot_ref(raw),
        "issue": payload["sources"][0]["ref"], "grants_approval": False,
        "history": [dict(by_id[k]) for k in sorted(replaced)],
    }


def demo():
    payload, rows = fixture()
    assert not contract.validate_package(payload), contract.validate_package(payload)
    view = project(payload, rows, "v2")
    assert view and view["id"] == "d3" and not view["grants_approval"]
    assert [d["decision"] for d in view["history"]] == ["approved", "rejected"]
    assert project(payload, rows[::-1], "v2") == view
    assert project(payload, rows, "v1") is None
    assert project(payload, rows[:1], "v2") is None
    assert project(payload, rows[1:], "v2") is None
    for change in ({"readable": None}, {"readable": 1}, {"scope": "other"},
                   {"supersedes": "d3"}, {"supersedes": "missing"}, {"reason": ""}):
        assert project(payload, [*rows[:2], {**rows[2], **change}], "v2") is None
    changed = deepcopy(payload)
    changed["intent"]["summary"]["text"] = "Changed plan"
    assert project(changed, rows, "v2") is None
    audit = project({**payload, "created_at": "2026-12-02T00:00:00Z"}, rows, "v2")
    assert audit["context_ref"] == view["context_ref"]
    assert audit["snapshot_ref"] != view["snapshot_ref"]
    assert (payload, rows) == fixture()
    return view


if __name__ == "__main__":
    print(json.dumps(demo(), sort_keys=True))
