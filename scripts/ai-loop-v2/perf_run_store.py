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
# ST-32b of #1392: latency of the run store at its bounds, on every history and commit shape
# of test-cases.md "ST-32b measurement matrix". Not a unit test: it takes minutes and runs in
# its own CI job. Only that run (RUN_STORE_PERF_GATE=1, 40 samples) judges anything.
from __future__ import annotations

import copy
import json
import pathlib
import sys
from dataclasses import dataclass
from types import SimpleNamespace
from typing import Callable

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run_store as RS  # noqa: E402
from run_event import canonical_bytes  # noqa: E402
from test_run_store import (  # noqa: E402
    A, P, RID, count_values, ddraft, draft, nested, new_event, pdraft, rdraft, sha256,
    snapshot_bytes, vdraft, wdraft,
)

# What a Run that has not ended may use (`steps` = 0), in the order of `cost`.
KINDS = ("events", "nodes", "bytes")
LIMITS = (
    RS.MAX_EVENTS_PER_RUN - RS.TERMINAL_RESERVE_EVENTS,
    RS.MAX_SNAPSHOT_NODES - RS.TERMINAL_RESERVE_NODES,
    RS.MAX_SNAPSHOT_BYTES - RS.TERMINAL_RESERVE_BYTES,
)
TAIL_LIMITS = {
    "envelopes": RS.CHECKPOINT_TAIL_MAX, "events": RS.CHECKPOINT_TAIL_MAX_EVENTS,
    "bytes": RS.CHECKPOINT_TAIL_MAX_BYTES, "nodes": RS.CHECKPOINT_TAIL_MAX_NODES,
}


class FixtureError(Exception):
    """A fixture is not what the matrix says, so its durations would mean something else."""


def expect(actual, wanted, what):
    if actual != wanted:
        raise FixtureError(f"{what}: {actual!r}, expected {wanted!r}")


# --- events ------------------------------------------------------------------

def ref(name):
    return "sha256:" + sha256(str(name).encode())


def worker(seq, text=""):
    value = wdraft(seq)
    value["payload"]["evidence_ref"] = ref(f"worker {seq}") + text
    return value


def verification(seq, refs):
    value = vdraft(ref(f"verification {seq}"))
    value["payload"]["verification"]["evidence_refs"] = refs
    return value


def moved(source, target):
    return draft("state_transitioned", {"from_state": source, "to_state": target})


def padding(unit, size):
    """Repeats of `unit` that take exactly `size` bytes once encoded."""
    encoded = len(canonical_bytes(unit)) - 2
    return unit * (size // encoded) + "x" * (size % encoded)


# Lists of at most `free` JSON values; `seq` makes them differ between events.
def sha256_refs(seq, free):
    return [ref(f"{seq}.{n}") for n in range(free)]


def short_refs(seq, free):
    return [f"e:{seq:04d}{n:04d}" for n in range(free)]


def small_objects(seq, free):
    return [{"id": f"e:{seq}", "n": n} for n in range(free // 3)]


def paths(seq, free):
    return [f"src/module_{seq:04d}/component/feature/file_{n:04d}.py" for n in range(free)]


def empty_objects(seq, free):
    return [{} for _ in range(free)]


def long_key_objects(seq, free):
    return [{"鍵" * 26 + f"{n:04d}": n} for n in range(free // 2)]


CHAIN = 8  # an item of evidence_refs is at nesting 5


def chains(seq, free):
    result = []
    for _ in range(free // CHAIN):
        item = {}
        for _ in range(CHAIN - 1):
            item = {"k": item}
        result.append(item)
    return result


def deep_object(members):
    """`members` as an object at nesting 11, so its values are at exactly 12."""
    return [nested(7, members)]


def deep_keys(seq, free):
    return deep_object({f"k{n}": {} for n in range(free)})


def packed_keys(unit, free, size):
    """`free` keys of repeated `unit` with `{}` values that add exactly `size` bytes."""
    room = size + 1 - 6 * free  # "":{}, per key, one comma less
    members = {}
    for n in range(free):
        length = room // (free - n)
        members[f"{n:05d}" + padding(unit, length - 5)] = {}
        room -= length
    return deep_object(members)


# --- histories ---------------------------------------------------------------

def cost(envelope):
    """What one envelope adds: events, JSON values, bytes with its separator."""
    return len(envelope["events"]), count_values(envelope), len(canonical_bytes(envelope)) + 1


class History:
    """Envelopes and what `_check_capacity` counts for them, kept without the store."""

    def __init__(self):
        empty = snapshot_bytes([])
        stored = len(canonical_bytes(json.loads(empty)["checkpoint"]))
        self.transactions, self.costs, self.revision, self.refs = [], [], 0, []
        # The checkpoint counts at its maximum width; the first envelope has no separator.
        self.used = (0, 1, len(empty) - stored + RS.CHECKPOINT_MAX_BYTES - 1)

    def envelope(self, drafts, seq=None, kind="commit"):
        revision, events = self.revision, []
        for seq, value in enumerate(drafts, seq or self.used[0] + 1):
            revision += value["event_type"] == "state_transitioned"
            events.append(new_event(value, seq, revision))
        return {"kind": kind, "events": events}

    def add(self, drafts, kind="commit"):
        envelope = self.envelope(drafts, kind=kind)
        self.transactions.append(envelope)
        self.costs.append(cost(envelope))
        self.used = tuple(map(sum, zip(self.used, self.costs[-1])))
        self.revision = envelope["events"][-1]["revision"]
        for event in envelope["events"]:
            self.refs.append(event["event_ref"])
            if event["event_type"] == "worker_completed":
                self.refs.append(event["payload"]["evidence_ref"])


def started(converging):
    history = History()
    history.add([pdraft()], "create")
    if converging:
        history.add([moved("PLAN_VERIFYING", "EXECUTING")])
        history.add([vdraft("v:start"), moved("EXECUTING", "VERIFYING")])
        history.add([ddraft(4, ["v:start"], "VERIFYING", "continue"), moved("VERIFYING", "PR_CONVERGING")])
    return history


@dataclass(frozen=True)
class Slot:
    """One envelope to add. `make(seq, free, pad, history)` returns its drafts.

    `values`: its list takes up to `free` JSON values, a share of what is left.
    `text`: it takes exactly `pad` more bytes, a share of what is left. `unit` is the size of
    one listed value, so that the text leaves room for the lists still to come.
    """
    make: Callable
    values: bool = False
    text: bool = False
    unit: int = 0
    events: int = 1


def listed(items):
    return Slot(lambda seq, free, pad, history: [verification(seq, items(seq, free))], values=True)


def texts(count, unit="x"):
    return [Slot(lambda seq, free, pad, history: [worker(seq, padding(unit, pad))], text=True)] * count


LIGHT = Slot(lambda seq, free, pad, history: [worker(seq)])
SMALL_VERIFICATION = Slot(lambda seq, free, pad, history: [verification(seq, [ref(seq)])])
REPAIR = Slot(lambda seq, free, pad, history: [rdraft(small_objects(seq, free), seq)], values=True)
CHANGED = Slot(lambda seq, free, pad, history: [draft("artifact_changed", {
    "before_artifact_ref": A, "after_artifact_ref": P, "changed_paths": paths(seq, free),
    "evidence_ref": ref(f"changed {seq}")})], values=True)
REFS_AND_TEXT = Slot(lambda seq, free, pad, history: [
    verification(seq, sha256_refs(seq, free) + [padding("x", pad)])], values=True, text=True, unit=74)
PACKED = Slot(lambda seq, free, pad, history: [
    verification(seq, packed_keys('İ"', free, pad) if free else deep_object({}))], values=True, text=True)
DECISION_2 = Slot(lambda seq, free, pad, history: [ddraft(
    seq - 1, [ref("verification 7"), ref(f"verification {seq - 1}")], "PR_CONVERGING", "continue")])
DECISION_256 = Slot(lambda seq, free, pad, history: [ddraft(
    seq - 1, [*history.refs[:255], ref(f"verification {seq - 1}")], "PR_CONVERGING", "continue")])


def dense_tail(items):
    """One event with as many values as keep the tail below every axis after one more write."""
    def make(seq, free, pad, history):
        overhead = count_values({"kind": "commit", "events": [new_event(verification(seq, items(seq, 0)), seq, 3)]})
        return [verification(seq, items(seq, TAIL_LIMITS["nodes"] - 1 - history.room[1] - overhead))]
    return Slot(make)


def dense_packed(seq, free, pad, history):
    empty = cost({"kind": "commit", "events": [new_event(verification(seq, deep_object({})), seq, 3)]})
    return [verification(seq, packed_keys(
        'İ"', TAIL_LIMITS["nodes"] - 1 - history.room[1] - empty[1],
        TAIL_LIMITS["bytes"] - history.room[2] - empty[2]))]


def measured_drafts():
    return [worker("measured")]


def next_writes(events, position, revision):
    """The envelopes of the measured commit and conflict recording on such a history."""
    conflict = draft("state_conflict", {
        "expected_revision": revision, "actual_revision": revision,
        "expected_position": position - 1, "actual_position": position})
    return {kind: {"kind": kind, "events": [new_event(value, events + 1, revision)]}
            for kind, value in (("commit", measured_drafts()[0]), ("conflict", conflict))}


def fill(history, slots, room=None):
    """Add `slots`, sharing what the bounds leave after `room` for the measured write."""
    total = history.used[0] + sum(slot.events for slot in slots)
    position = len(history.transactions) + len(slots)
    writes = [cost(tx) for tx in next_writes(total, position, history.revision).values()]
    history.room = tuple(map(max, zip(*writes)))
    room = room or history.room
    sample = SimpleNamespace(refs=[ref(n) for n in range(255)], room=history.room)
    base = {slot: cost(history.envelope(slot.make(total, 0, 0, sample), total)) for slot in set(slots)}
    left = [limit - used - reserved - sum(base[slot][kind] for slot in slots)
            for kind, (limit, used, reserved) in enumerate(zip(LIMITS, history.used, room))]
    lists, padded = sum(slot.values for slot in slots), sum(slot.text for slot in slots)
    for slot in slots:
        free = left[1] // lists if slot.values else 0
        pad = (left[2] - left[1] * slot.unit) // padded if slot.text else 0
        if min(left) < 0 or pad < 0:
            raise FixtureError(f"does not fit: {left} left at envelope {len(history.transactions)}")
        history.add(slot.make(history.used[0] + 1, free, pad, history))
        left = [have - used + least for have, used, least in zip(left, history.costs[-1], base[slot])]
        lists, padded = lists - slot.values, padded - slot.text
    history.reached = {
        name for name, limit, used, reserved, least in zip(
            KINDS, LIMITS, history.used, room, map(min, zip(*base.values())))
        if used + reserved + least > limit}


def longest_tail(history):
    """Envelopes that can stay in the tail when the measured write must not advance it."""
    envelopes, (events, nodes, size) = 1, history.room
    for count, added in enumerate(reversed(history.costs)):
        envelopes, events, nodes, size = (
            envelopes + 1, events + added[0], nodes + added[1], size + added[2])
        if (envelopes >= TAIL_LIMITS["envelopes"] or events >= TAIL_LIMITS["events"]
                or nodes >= TAIL_LIMITS["nodes"] or size - 1 >= TAIL_LIMITS["bytes"]):
            return count
    return len(history.costs)


def decisions_256(history, long_texts):
    """125 light events register the refs, then rounds, then light events up to the node bound."""
    registering, light = [LIGHT] * 125, texts(1)[0] if long_texts else LIGHT
    # Values with the envelope: conflict 18, light event 16, verification 22, Decision 281.
    left = LIMITS[1] - 18 - history.used[1] - 16 * (125 + long_texts) - 22
    return [*registering, *[SMALL_VERIFICATION, DECISION_256] * (left // 303),
            *[light] * (long_texts + left % 303 // 16), SMALL_VERIFICATION]


ALTERNATING = [REFS_AND_TEXT, *[REFS_AND_TEXT, DECISION_2] * 1019]
DENSE_REFS = dense_tail(short_refs)


@dataclass(frozen=True)
class Shape:
    slots: Callable
    bounds: tuple
    dense: bool = False
    converging: bool = True
    deep: bool = False


HISTORIES = {
    "long string": Shape(lambda h: texts(2045), ("bytes",), converging=False),
    "sha256 refs": Shape(lambda h: [listed(sha256_refs)] * 100, ("nodes",)),
    "short refs": Shape(lambda h: [listed(short_refs)] * 100, ("nodes",)),
    "small objects": Shape(lambda h: [REPAIR] * 100 + [LIGHT], ("nodes",)),
    "Decision 256": Shape(lambda h: decisions_256(h, 0), ("nodes",)),
    "Decision 256, nodes and bytes": Shape(lambda h: decisions_256(h, 40), ("nodes", "bytes")),
    "mixed": Shape(lambda h: ([listed(sha256_refs), listed(short_refs), CHANGED] * 34)[:100], ("nodes",)),
    "nodes and bytes": Shape(lambda h: [listed(short_refs)] * 100 + texts(40), ("nodes", "bytes")),
    "dense tail": Shape(lambda h: [listed(sha256_refs)] * 2039 + [DENSE_REFS], ("events", "nodes"), dense=True),
    "events, nodes and bytes": Shape(lambda h: ALTERNATING + [REFS_AND_TEXT], KINDS),
    "events, nodes and bytes, dense tail": Shape(lambda h: ALTERNATING + [DENSE_REFS], KINDS, dense=True),
    "empty objects": Shape(lambda h: [listed(empty_objects)] * 100 + texts(40), ("nodes", "bytes")),
    "long non-ASCII keys": Shape(lambda h: [listed(long_key_objects)] * 100 + texts(40), ("nodes", "bytes")),
    "nested chains": Shape(
        lambda h: [listed(chains)] * 100 + texts(40, 'a"\\\n'), ("nodes", "bytes"), deep=True),
    "deep keys": Shape(lambda h: [listed(deep_keys)] * 100 + texts(40), ("nodes", "bytes"), deep=True),
    "deep keys, escape-heavy text": Shape(
        lambda h: [listed(deep_keys)] * 100 + texts(40, 'a"\\\n'), ("nodes", "bytes"), deep=True),
    "empty objects, dense tail": Shape(
        lambda h: [listed(empty_objects)] * 100 + texts(40) + [dense_tail(empty_objects)],
        ("nodes", "bytes"), dense=True),
    "long non-ASCII keys, dense tail": Shape(
        lambda h: [listed(long_key_objects)] * 100 + texts(40) + [dense_tail(long_key_objects)],
        ("nodes", "bytes"), dense=True),
    "escape-packed non-ASCII keys": Shape(lambda h: [PACKED] * 100, ("nodes", "bytes"), deep=True),
    "escape-packed non-ASCII keys, dense tail": Shape(
        lambda h: [PACKED] * 100 + [Slot(dense_packed)], ("nodes", "bytes"), dense=True, deep=True),
}


# --- what a file holds, read without the store ---------------------------------

def file_facts(data):
    doc = json.loads(data)
    transactions, tx_count = doc["transactions"], doc["checkpoint"]["tx_count"]
    tail = transactions[tx_count:]
    return {
        "envelopes": len(transactions),
        "events": sum(len(tx["events"]) for tx in transactions),
        "nodes": count_values(transactions), "bytes": len(data), "tx_count": tx_count,
        "tail": {
            "envelopes": len(tail), "events": sum(len(tx["events"]) for tx in tail),
            "bytes": len(canonical_bytes(tail)) - 2, "nodes": count_values(tail) - 1,
        },
    }


def state_facts(snapshot):
    """State, and whether termination still needs new evidence, from the loaded history."""
    last = next(tx for tx in reversed(snapshot["transactions"]) if tx["kind"] != "conflict")
    kind = snapshot["events"][last["last_event_seq"] - 1]["event_type"]
    return {
        "state": snapshot["lifecycle_state"], "revision": snapshot["revision"],
        "steps": int(snapshot["lifecycle_state"] == "PR_CONVERGING" and kind == "decision_made"),
        "terminal": snapshot["terminal"], "last_event": kind,
    }


def depth(node):
    children = node.values() if isinstance(node, dict) else node if isinstance(node, list) else ()
    return isinstance(node, (dict, list)) + max(map(depth, children), default=0)


def reached_axes(tail):
    return {axis for axis, limit in TAIL_LIMITS.items() if tail[axis] >= limit}


def path_of(root):
    return pathlib.Path(root) / (RID + ".json")


def check_depth(root, transactions, tx_count):
    """The deepest event is at exactly MAX_EVENT_DEPTH, and the store refuses one level more."""
    index, tx = max(enumerate(transactions), key=lambda item: depth(item[1]["events"][0]))
    expect(depth(tx["events"][0]), RS.MAX_EVENT_DEPTH, "nesting")
    deeper = copy.deepcopy(tx)
    value = deeper["events"][0]["payload"]["verification"]
    value["evidence_refs"] = [value["evidence_refs"]]
    path_of(root).write_bytes(snapshot_bytes([*transactions[:index], deeper, *transactions[index + 1:]], tx_count))
    try:
        RS.load_run(root, RID)
    except RS.SnapshotInvalid as exc:
        expect(exc.reason, "encoding", "one level deeper")
    else:
        raise FixtureError("one level deeper is accepted")


def build_history(root, name, slots=None, room=None):
    """The file of one history shape in `root`, accepted by the store; its bytes and facts."""
    shape = HISTORIES[name]
    history = started(shape.converging)
    fill(history, slots(history) if slots else shape.slots(history), room)
    tail = 1 if shape.dense else longest_tail(history)
    tx_count = len(history.transactions) - tail
    if shape.deep:
        check_depth(root, history.transactions, tx_count)
    data = snapshot_bytes(history.transactions, tx_count)
    path_of(root).write_bytes(data)
    facts = {**file_facts(data), **state_facts(RS.load_run(root, RID)), "reached": sorted(history.reached)}
    expect((facts["events"], facts["nodes"]), history.used[:2], "events and nodes")
    if not set(shape.bounds) <= history.reached:
        raise FixtureError(f"reaches {sorted(history.reached)}, not {shape.bounds}")
    state = ("PR_CONVERGING", 3) if shape.converging else ("PLAN_VERIFYING", 0)
    expect((facts["state"], facts["revision"], facts["steps"], facts["terminal"]), (*state, 0, False), "state")
    if facts["last_event"] not in ("worker_completed", "verification_recorded"):
        raise FixtureError("last event is " + facts["last_event"])
    if "events" in shape.bounds or not shape.converging:
        expect(facts["events"], LIMITS[0] - 1, "events before the write")
    expect(reached_axes(facts["tail"]), set(), "tail axes before the write")
    return data, facts
