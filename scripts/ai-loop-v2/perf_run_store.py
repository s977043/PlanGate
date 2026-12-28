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

import sys
import traceback


def incomplete(*error):
    traceback.print_exception(*error)
    sys.exit(2)


if __name__ == "__main__":  # before the other imports: 1 means only "above the limit"
    sys.excepthook = incomplete

import argparse  # noqa: E402
import copy  # noqa: E402
import gc  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import os  # noqa: E402
import pathlib  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ThreadPoolExecutor, wait  # noqa: E402
from dataclasses import dataclass, replace  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from functools import partial  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from typing import Callable  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run_store as RS  # noqa: E402
from limits import MAX_DECISION_EVENT_BYTES, MAX_INPUT_REFS  # noqa: E402
from run_event import canonical_bytes  # noqa: E402
from test_run_store import (  # noqa: E402
    A, BIND, P, RID, SHORT_IDS, count_values, ddraft, densest_decision, draft, nested, new_event,
    pdraft, rdraft, sha256, snapshot_bytes, vdraft, wdraft,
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
    seq - 1, [history.refs[0], ref(f"verification {seq - 1}")], "PR_CONVERGING", "continue")])
DECISION_256 = Slot(lambda seq, free, pad, history: [ddraft(
    seq - 1, [*history.refs[:255], ref(f"verification {seq - 1}")], "PR_CONVERGING", "continue")])


def cost_at(seq, *drafts, revision=3, kind="commit"):
    """The cost of one envelope with `drafts` from `seq` on."""
    return cost({"kind": kind, "events": [
        new_event(value, seq + n, revision) for n, value in enumerate(drafts)]})


def dense_tail(items):
    """One event with as many values as keep the tail below every axis after one more write."""
    def make(seq, free, pad, history):
        overhead = cost_at(seq, verification(seq, items(seq, 0)))[1]
        return [verification(seq, items(seq, TAIL_LIMITS["nodes"] - 1 - history.room[1] - overhead))]
    return Slot(make)


def dense_packed(seq, free, pad, history):
    empty = cost_at(seq, verification(seq, deep_object({})))
    return [verification(seq, packed_keys(
        'İ"', TAIL_LIMITS["nodes"] - 1 - history.room[1] - empty[1],
        TAIL_LIMITS["bytes"] - history.room[2] - empty[2]))]


SMALL_WRITE = [worker("measured")]


def next_writes(events, position, revision):
    """The costs of the small measured commit and conflict recording on such a history."""
    conflict = draft("state_conflict", {
        "expected_revision": revision, "actual_revision": revision,
        "expected_position": position - 1, "actual_position": position})
    return {"commit": cost_at(events + 1, *SMALL_WRITE, revision=revision),
            "conflict": cost_at(events + 1, conflict, revision=revision, kind="conflict")}


def fill(history, slots, room=None, written=0):
    """Add `slots`, sharing what the bounds leave after `room` for the measured write."""
    total = history.used[0] + sum(slot.events for slot in slots)
    position = len(history.transactions) + len(slots)
    writes = next_writes(total, position, history.revision)
    history.room = tuple(map(max, zip(*writes.values())))
    history.after = writes["commit"] if written else (0, 0, 0)
    room = room or history.room
    sample = SimpleNamespace(refs=[ref(n) for n in range(255)], room=history.room, after=history.after)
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


def decisions_256(long_texts):
    """125 light events register the refs, then rounds, then light events up to the node bound."""
    registering, light = [LIGHT] * 125, texts(1)[0] if long_texts else LIGHT
    # Values with the envelope: conflict 18, light event 16, verification 22, Decision 281.
    left = LIMITS[1] - 18 - started(True).used[1] - 16 * (125 + long_texts) - 22
    return [*registering, *[SMALL_VERIFICATION, DECISION_256] * (left // 303),
            *[light] * (long_texts + left % 303 // 16), SMALL_VERIFICATION]


# One-event slots after `started` that end one event below the bound, for the measured write.
FROM_CREATE, FROM_CONVERGING = (LIMITS[0] - 1 - started(state).used[0] for state in (False, True))
ALTERNATING = [REFS_AND_TEXT, *[REFS_AND_TEXT, DECISION_2] * ((FROM_CONVERGING - 2) // 2)]  # and one more slot
DENSE_REFS = dense_tail(short_refs)


@dataclass(frozen=True)
class Shape:
    """A history filled to `bounds`; `tail` envelopes in the tail, 0 for as many as stay there."""
    slots: list
    bounds: tuple
    tail: int = 0
    converging: bool = True
    deep: bool = False
    written: int = 0  # 1: the tail is sized for after the small commit


NODES_AND_BYTES = ("nodes", "bytes")
ESCAPES = 'a"\\\n'
JUDGED_HISTORIES = {
    "long string": Shape(texts(FROM_CREATE), ("bytes",), converging=False),
    "sha256 refs": Shape([listed(sha256_refs)] * 100, ("nodes",)),
    "short refs": Shape([listed(short_refs)] * 100, ("nodes",)),
    "small objects": Shape([REPAIR] * 100 + [LIGHT], ("nodes",)),
    "Decision 256": Shape(decisions_256(0), ("nodes",)),
    "Decision 256, nodes and bytes": Shape(decisions_256(40), NODES_AND_BYTES),
    "mixed": Shape(([listed(sha256_refs), listed(short_refs), CHANGED] * 34)[:100], ("nodes",)),
    "nodes and bytes": Shape([listed(short_refs)] * 100 + texts(40), NODES_AND_BYTES),
    "dense tail": Shape(
        [listed(sha256_refs)] * (FROM_CONVERGING - 1) + [DENSE_REFS], ("events", "nodes"), tail=1),
    "events, nodes and bytes": Shape(ALTERNATING + [REFS_AND_TEXT], KINDS),
    "events, nodes and bytes, dense tail": Shape(ALTERNATING + [DENSE_REFS], KINDS, tail=1),
}
RECORDED_HISTORIES = {
    "empty objects": Shape([listed(empty_objects)] * 100 + texts(40), NODES_AND_BYTES),
    "long non-ASCII keys": Shape([listed(long_key_objects)] * 100 + texts(40), NODES_AND_BYTES),
    "nested chains": Shape([listed(chains)] * 100 + texts(40, ESCAPES), NODES_AND_BYTES, deep=True),
    "deep keys": Shape([listed(deep_keys)] * 100 + texts(40), NODES_AND_BYTES, deep=True),
    "deep keys, escape-heavy text": Shape(
        [listed(deep_keys)] * 100 + texts(40, ESCAPES), NODES_AND_BYTES, deep=True),
    "empty objects, dense tail": Shape(
        [listed(empty_objects)] * 100 + texts(40) + [dense_tail(empty_objects)], NODES_AND_BYTES, tail=1),
    "long non-ASCII keys, dense tail": Shape(
        [listed(long_key_objects)] * 100 + texts(40) + [dense_tail(long_key_objects)], NODES_AND_BYTES, tail=1),
    "escape-packed non-ASCII keys": Shape([PACKED] * 100, NODES_AND_BYTES, deep=True),
    "escape-packed non-ASCII keys, dense tail": Shape(
        [PACKED] * 100 + [Slot(dense_packed)], NODES_AND_BYTES, tail=1, deep=True),
}


# --- commit shapes ---------------------------------------------------------------

@dataclass(frozen=True)
class CommitShape:
    """One large commit on `history`, which leaves `spare` values and bytes, or just the commit's."""
    history: Shape
    drafts: Callable  # of the first seq
    nodes: int | None = None  # what the new envelope must measure exactly
    bytes: int | None = None
    spare: tuple = (0, 0)
    deep: bool = False


REGISTER_SHORT_IDS = Slot(lambda seq, free, pad, history: [draft("blockers_observed", {
    "observed_artifact_ref": A, "blockers": [], "evidence_refs": SHORT_IDS[:MAX_INPUT_REFS]})])
REGISTERED_REFS = Slot(lambda seq, free, pad, history: [draft("blockers_observed", {
    "observed_artifact_ref": A, "blockers": [], "evidence_refs": sha256_refs(seq, free) or [ref(seq)]})],
    values=True)


def largest_decision(seq):
    value = densest_decision({"run_id": RID, "revision": 3, **BIND}, seq - 1, "PR_CONVERGING")
    event = new_event(value, seq, 3)
    size = len(canonical_bytes(event))
    if not MAX_DECISION_EVENT_BYTES - 5 < size <= MAX_DECISION_EVENT_BYTES:  # an id of 2 costs 5
        raise FixtureError(f"terminal Decision of {size} bytes")
    inputs = value["payload"]["decision"]["inputs"]
    expect((len(set(inputs)), max(map(len, inputs))), (MAX_INPUT_REFS, 2), "inputs and their longest ref")
    # The most values: the ids of 1 character cost 4 bytes each, then those of 2 cost 5.
    bare = copy.deepcopy(value)
    bare["payload"]["decision"]["failure_fingerprints"] = []
    bare = new_event(bare, seq, 3)
    room = MAX_DECISION_EVENT_BYTES + 1 - len(canonical_bytes(bare))
    single = sum(len(item) == 1 for item in SHORT_IDS)
    expect(count_values(event), count_values(bare) + single + (room - 4 * single) // 5,
           "values of the terminal Decision")
    return [value]


def with_text(seq, refs, unit):
    """A verification of `refs` and one text that fills the envelope to MAX_COMMIT_BYTES."""
    size = cost_at(seq, verification(seq, [*refs, ""]))[2] - 1
    return [verification(seq, [*refs, padding(unit, RS.MAX_COMMIT_BYTES - size)])]


def long_text(seq):
    size = cost_at(seq, worker(seq))[2] - 1
    return [worker(seq, padding("鍵", RS.MAX_COMMIT_BYTES - size))]


def packed_commit(unit):
    def make(seq):
        _, nodes, size = cost_at(seq, verification(seq, deep_object({})))
        return [verification(seq, packed_keys(
            unit, RS.MAX_COMMIT_NODES - nodes, RS.MAX_COMMIT_BYTES - size + 1))]
    return make


def small_drafts(seq):
    """As many light events in one commit as MAX_COMMIT_NODES admits."""
    one, two = (cost_at(seq, *[wdraft(n) for n in range(count)])[1] for count in (1, 2))
    return [wdraft(10_000 + n) for n in range(1 + (RS.MAX_COMMIT_NODES - one) // (two - one))]


VERIFICATIONS = Shape([REFS_AND_TEXT] * (FROM_CONVERGING - 1) + [DENSE_REFS], KINDS, tail=1)
DEEP = RECORDED_HISTORIES["deep keys"]
DEEP_DENSE = Shape(
    [listed(deep_keys)] * 100 + texts(40, ESCAPES) + [dense_tail(deep_keys)], NODES_AND_BYTES, tail=1, deep=True)
VERIFICATION_NODES = 21  # with its envelope and an empty list
DEEP_NODES = VERIFICATION_NODES + 7
BOTH = (RS.MAX_COMMIT_NODES, RS.MAX_COMMIT_BYTES)
JUDGED_COMMITS = {
    "largest terminal Decision": CommitShape(
        Shape(ALTERNATING[1:] + [REGISTER_SHORT_IDS, DENSE_REFS], KINDS, tail=1), largest_decision),
    "8,192 values in refs": CommitShape(
        VERIFICATIONS, lambda seq: [verification(seq, sha256_refs(seq, BOTH[0] - VERIFICATION_NODES))], nodes=BOTH[0]),
    "2 MiB string": CommitShape(VERIFICATIONS, long_text, bytes=BOTH[1]),
    "both limits, refs and string": CommitShape(
        VERIFICATIONS, lambda seq: with_text(seq, sha256_refs(seq, BOTH[0] - VERIFICATION_NODES - 1), "x"), *BOTH),
}
RECORDED_COMMITS = {
    "nodes": CommitShape(
        DEEP, lambda seq: [verification(seq, deep_keys(seq, BOTH[0] - DEEP_NODES))], nodes=BOTH[0], spare=BOTH, deep=True),
    "both, text": CommitShape(
        DEEP, lambda seq: with_text(seq, deep_keys(seq, BOTH[0] - DEEP_NODES - 1), ESCAPES), *BOTH, spare=BOTH, deep=True),
    "both, keys": CommitShape(DEEP, packed_commit("鍵"), *BOTH, spare=BOTH, deep=True),
    "both, keys, heavy history": CommitShape(DEEP_DENSE, packed_commit("İ"), *BOTH, spare=BOTH, deep=True),
}
MULTI_DRAFT = CommitShape(Shape([REGISTERED_REFS] * 100 + [LIGHT], ("nodes",)), small_drafts)


# --- further judged measurements: tails one below an advance axis ------------------

AXES = {"envelopes and events": {"envelopes", "events"}, "bytes": {"bytes"}, "nodes": {"nodes"}}


def shares(total, count):
    return [total * (n + 1) // count - total * n // count for n in range(count)]


def text_events(events, share, count):
    """An envelope of `events` light events that takes its share of a tail below the byte axis.

    The share is taken after the small commit, so the tail is at one byte less then.
    """
    def make(seq, free, pad, history):
        drafts = [worker(seq + n) for n in range(events)]
        size = shares(TAIL_LIMITS["bytes"] - history.after[2], count)[share] - cost_at(seq, *drafts)[2]
        for value, text in zip(drafts, shares(size, events)):
            value["payload"]["evidence_ref"] += "x" * text
        return drafts
    return Slot(make, events=events)


def axis_tail(axis, written):
    """Ordinary events up to one below `axis`, before (`written` 0) or after (1) a small commit."""
    if axis == "envelopes and events":
        return [LIGHT] * (TAIL_LIMITS["events"] - 1 - written)
    if axis == "bytes":
        return [text_events(1, n, 4) for n in range(4)]

    def many_refs(share):
        return Slot(lambda seq, free, pad, history: [verification(seq, short_refs(seq, shares(
            TAIL_LIMITS["nodes"] - 1 - history.after[1], 5)[share] - VERIFICATION_NODES))])
    return [many_refs(n) for n in range(5)]


def axis_history(name, axis, written):
    tail = axis_tail(axis, written)
    slots = JUDGED_HISTORIES[name].slots
    if name == "long string":
        slots = slots[len(tail):]
    return replace(JUDGED_HISTORIES[name], slots=slots + tail, tail=len(tail), written=written)


MULTI_EVENT_TAIL = replace(
    JUDGED_HISTORIES["nodes and bytes"], tail=3, written=1,
    slots=JUDGED_HISTORIES["nodes and bytes"].slots + [
        text_events(events, n, 3) for n, events in enumerate((20, 21, 21))])


# --- what a file holds, read without the store ---------------------------------

def file_facts(data):
    doc = json.loads(data)
    transactions, tx_count = doc["transactions"], doc["checkpoint"]["tx_count"]
    tail = transactions[tx_count:]
    return {
        "envelopes": len(transactions),
        "events": sum(len(tx["events"]) for tx in transactions),
        "nodes": count_values(transactions), "bytes": len(data), "tx_count": tx_count,
        "prefix_len": doc["checkpoint"]["prefix_len"],
        "tail": {
            "envelopes": len(tail), "events": sum(len(tx["events"]) for tx in tail),
            "bytes": len(canonical_bytes(tail)) - 2, "nodes": count_values(tail) - 1,
        },
    }


def state_facts(snapshot):
    """State, and whether termination still needs new evidence, from the loaded history."""
    last = next(tx for tx in reversed(snapshot["transactions"]) if tx["kind"] != "conflict")
    kind = snapshot["events"][last["last_event_seq"] - 1]["event_type"]
    waits = snapshot["lifecycle_state"] == "PR_CONVERGING" and kind == "decision_made"
    return {
        "state": snapshot["lifecycle_state"], "revision": snapshot["revision"],
        "steps": int(waits and not snapshot["terminal"]),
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


@dataclass(frozen=True)
class Write:
    kind: str  # "commit" or "conflict"
    drafts: list
    after: dict  # the facts of the file it leaves


@dataclass(frozen=True)
class Fixture:
    data: bytes
    facts: dict
    writes: dict  # path -> Write; other paths load


def planned(facts, kind, drafts, advances, axes=None):
    """The write and what it must leave: worked out here, not asked from the store."""
    if kind == "conflict":
        added = next_writes(facts["events"], facts["envelopes"], facts["revision"])[kind]
    else:
        added = cost_at(facts["events"] + 1, *drafts, revision=facts["revision"])
    before = facts["tail"]
    tail = {"envelopes": before["envelopes"] + 1, "events": before["events"] + added[0],
            "bytes": before["bytes"] + added[2] - (not before["envelopes"]), "nodes": before["nodes"] + added[1]}
    reached = reached_axes(tail)
    expect(bool(reached), advances, "the write advances the checkpoint")
    if axes is not None:
        expect(reached, axes, "the axis reached first")
    after = {"envelopes": facts["envelopes"] + 1, "events": facts["events"] + added[0],
             "nodes": facts["nodes"] + added[1], "bytes": facts["bytes"] + added[2],
             "tx_count": facts["tx_count"], "prefix_len": facts["prefix_len"], "tail": tail}
    if advances:
        # The whole array becomes the prefix; its length and count are wider in the header.
        between = 1 if facts["tx_count"] and before["envelopes"] else 0
        after.update(tx_count=after["envelopes"], tail=dict.fromkeys(tail, 0),
                     prefix_len=facts["prefix_len"] + between + before["bytes"] + added[2])
        after["bytes"] += sum(len(str(after[key])) - len(str(facts[key])) for key in ("tx_count", "prefix_len"))
    ends = kind == "commit" and drafts[0]["event_type"] == "decision_made"
    after.update(state=facts["state"], revision=facts["revision"], steps=0, terminal=ends)
    return Write(kind, drafts, after)


def build_history(root, shape, room=None):
    """The file of one history shape in `root`, accepted by the store; its bytes and facts."""
    history = started(shape.converging)
    fill(history, shape.slots, room, shape.written)
    tx_count = len(history.transactions) - (shape.tail or longest_tail(history))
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
    if shape.tail == 1:  # one dense event, also under a large commit
        conflict = next_writes(facts["events"], facts["envelopes"], facts["revision"])["conflict"]
        expect(facts["tail"]["nodes"] + conflict[1], TAIL_LIMITS["nodes"] - 1, "dense tail after a conflict")
    return data, facts


def history_fixture(root, shape):
    data, facts = build_history(root, shape)
    return Fixture(data, facts, {
        "commit": planned(facts, "commit", SMALL_WRITE, False),
        "conflict": planned(facts, "conflict", None, False)})


def commit_fixture(root, shape):
    seq = started(True).used[0] + sum(slot.events for slot in shape.history.slots) + 1
    drafts = shape.drafts(seq)
    added = cost_at(seq, *drafts)
    for wanted, actual, what in ((shape.nodes, added[1], "values"), (shape.bytes, added[2] - 1, "bytes")):
        if wanted is not None:
            expect(actual, wanted, what + " of the new envelope")
    room = None
    if drafts[0]["event_type"] != "decision_made":  # the terminal Decision has its own reserve
        room = (added[0], max(added[1], shape.spare[0]), max(added[2], shape.spare[1] + 1))
    data, facts = build_history(root, shape.history, room)
    if shape.deep:
        expect(depth(new_event(drafts[0], seq, 3)), RS.MAX_EVENT_DEPTH, "nesting of the commit")
        deeper = copy.deepcopy(drafts)
        value = deeper[0]["payload"]["verification"]
        value["evidence_refs"] = [value["evidence_refs"]]
        try:
            RS.commit(root, RID, facts["revision"], facts["envelopes"], deeper)
        except RS.ValidationRejected:
            pass
        else:
            raise FixtureError("a commit one level deeper is accepted")
    facts["new_envelope"] = {"events": added[0], "nodes": added[1], "bytes": added[2] - 1}
    return Fixture(data, facts, {"commit": planned(facts, "commit", drafts, True)})


def axis_fixture(root, name, axis, written):
    """`written` 1: the file for the non-advancing commit; 0: the one for every other path."""
    data, facts = build_history(root, axis_history(name, axis, written))
    if written:
        write = planned(facts, "commit", SMALL_WRITE, False)
        tail, writes = write.after["tail"], {"non-advancing commit": write}
    else:
        tail, writes = facts["tail"], {
            "advancing commit": planned(facts, "commit", SMALL_WRITE, True, AXES[axis]),
            "advancing conflict recording": planned(facts, "conflict", None, True, AXES[axis])}
    for key in AXES[axis]:
        expect(tail[key], TAIL_LIMITS[key] - 1, f"tail {key} one below the advance point")
    return Fixture(data, facts, writes)


def multi_event_fixture(root):
    fixture = history_fixture(root, MULTI_EVENT_TAIL)
    tail = fixture.writes["commit"].after["tail"]
    expect((tail["events"], tail["bytes"]), (TAIL_LIMITS["events"] - 1, TAIL_LIMITS["bytes"] - 1),
           "events and bytes after the commit")
    return fixture


def plan_fixture(root):
    """`create_run` with the largest plan_contract_bound one commit admits."""
    size = cost_at(1, pdraft("x"), revision=0, kind="create")[2] - 1
    RS.create_run(root, RID, dict(BIND), pdraft("x" * (RS.MAX_COMMIT_BYTES - size + 1)))
    data = path_of(root).read_bytes()
    facts = {**file_facts(data), **state_facts(RS.load_run(root, RID)), "reached": []}
    expect((facts["tx_count"], facts["tail"]), (1, dict.fromkeys(TAIL_LIMITS, 0)), "checkpoint of the create")
    expect(facts["prefix_len"], RS.MAX_COMMIT_BYTES, "bytes of the create envelope")
    expect((facts["state"], facts["revision"], facts["steps"]), ("PLAN_VERIFYING", 0, 0), "state")
    return Fixture(data, facts, {})


LOADS = ("load", "concurrent load")


def fixtures():
    """(group, shape, paths, build) in the order they are measured; `build(root)` is a Fixture."""
    for group, histories, commits in (("judged", JUDGED_HISTORIES, JUDGED_COMMITS),
                                      ("recorded", RECORDED_HISTORIES, RECORDED_COMMITS)):
        for name, shape in histories.items():
            yield group, name, (*LOADS, "commit", "conflict"), partial(history_fixture, shape=shape)
        for name, shape in commits.items():
            yield group, name, ("commit",), partial(commit_fixture, shape=shape)
        if group == "recorded":
            continue
        for name in ("long string", "nodes and bytes"):
            for axis in AXES:
                build = partial(axis_fixture, name=name, axis=axis)
                shape = f"{name}, tail at {axis}"
                yield (group, shape, (*LOADS, "advancing commit", "advancing conflict recording"),
                       partial(build, written=0))
                yield group, shape, ("non-advancing commit",), partial(build, written=1)
        yield group, "large plan_contract_bound", ("load",), plan_fixture
        yield (group, "multi-draft commit on a reference-heavy history", ("commit",),
               partial(commit_fixture, shape=MULTI_DRAFT))
        yield (group, "tail concentrated in multi-event envelopes", (*LOADS, "commit", "conflict"),
               multi_event_fixture)


# --- verdict -----------------------------------------------------------------------

SAMPLES = 40
# What must have been measured. Written out rather than taken from `fixtures`, so that a shape
# dropped there is missing here.
EXPECTED = [
    (group, shape, path)
    for group, shapes, measured_paths in (
        ("judged", (
            "long string", "sha256 refs", "short refs", "small objects", "Decision 256",
            "Decision 256, nodes and bytes", "mixed", "nodes and bytes", "dense tail",
            "events, nodes and bytes", "events, nodes and bytes, dense tail",
            "tail concentrated in multi-event envelopes",
        ), ("load", "concurrent load", "commit", "conflict")),
        ("judged", (
            "largest terminal Decision", "8,192 values in refs", "2 MiB string",
            "both limits, refs and string", "multi-draft commit on a reference-heavy history",
        ), ("commit",)),
        ("judged", (
            "long string, tail at envelopes and events", "long string, tail at bytes",
            "long string, tail at nodes", "nodes and bytes, tail at envelopes and events",
            "nodes and bytes, tail at bytes", "nodes and bytes, tail at nodes",
        ), ("load", "concurrent load", "non-advancing commit", "advancing commit",
            "advancing conflict recording")),
        ("judged", ("large plan_contract_bound",), ("load",)),
        ("recorded", (
            "empty objects", "long non-ASCII keys", "nested chains", "deep keys",
            "deep keys, escape-heavy text", "empty objects, dense tail",
            "long non-ASCII keys, dense tail", "escape-packed non-ASCII keys",
            "escape-packed non-ASCII keys, dense tail",
        ), ("load", "concurrent load", "commit", "conflict")),
        ("recorded", ("nodes", "both, text", "both, keys", "both, keys, heavy history"), ("commit",)),
    )
    for shape in shapes for path in measured_paths
]


def group_row(group, shape, path, seconds):
    """`p95` is the ceiling rank, the 38th of 40; it is not rounded, because it is compared."""
    return {"type": "group", "group": group, "shape": shape, "path": path, "n": len(seconds),
            "p95": sorted(seconds)[math.ceil(0.95 * len(seconds)) - 1], "max": max(seconds),
            "seconds": [round(value, 6) for value in seconds]}


def error_row(group, shape, path, seconds, exc):
    """A group that failed, with the durations taken until then; `path` None is its fixture."""
    return {"type": "error", "group": group, "shape": shape, "path": path, "n": len(seconds),
            "seconds": [round(value, 6) for value in seconds], "error": f"{type(exc).__name__}: {exc}"[:1000]}


def judge(rows, errors, gate):
    """Exit code and summary: 2 incomplete, 1 a judged group above the limit, 0 neither."""
    measured = [(row["group"], row["shape"], row["path"]) for row in rows]
    missing = [key for key in EXPECTED if key not in measured]
    unexpected = [key for key in measured if key not in EXPECTED or measured.count(key) > 1]
    short = [key for key, row in zip(measured, rows) if gate and row["n"] < SAMPLES]
    above = {group: [[*key, row["p95"]] for key, row in zip(measured, rows)
                     if key[0] == group and row["p95"] > RS.PERF_P95_SECONDS]
             for group in ("judged", "recorded")}
    incomplete = bool(missing or unexpected or short or errors)
    code = 2 if incomplete else int(gate and bool(above["judged"]))
    return code, {
        "type": "verdict", "result": ("not judged" if not gate and not incomplete else
                                      ("within the limit", "above the limit", "incomplete")[code]),
        "groups": len(rows), "missing": missing, "unexpected": unexpected, "too_few_samples": short,
        "errors": [[row["group"], row["shape"], row["path"], row["error"]] for row in errors],
        # The slowest of a failed group: it has no p95, but it may show that the limit is at risk.
        "errors_above_limit": [
            [row["group"], row["shape"], row["path"], max(row["seconds"])]
            for row in errors if max(row["seconds"], default=0) > RS.PERF_P95_SECONDS],
        "judged_above_limit": above["judged"], "recorded_above_limit": above["recorded"]}


# --- measurement -------------------------------------------------------------------

def restore(root, data):
    """The fixture file again, flushed here so that its writeback is not in the next sample."""
    spare = pathlib.Path(root) / "restore.tmp"
    with open(spare, "wb") as out:
        out.write(data)
        out.flush()
        RS._flush(out.fileno(), "restore")
    os.rename(spare, path_of(root))
    directory = os.open(root, os.O_RDONLY)
    try:
        RS._flush(directory, "restore")
    finally:
        os.close(directory)


def timed(call):
    """Start, end and result of one call."""
    start = time.perf_counter()
    try:
        result = call()
    except RS.StateConflict as exc:
        result = exc
    end = time.perf_counter()
    if isinstance(result, RS.StateConflict):
        # Its traceback holds this frame, and so itself: the views would stay until a collection.
        result.with_traceback(None)
    return start, end, result


def stored_checkpoint(root):
    with open(path_of(root), "rb") as stored:
        head = stored.read(512).decode("utf-8", "ignore")
    return json.JSONDecoder().raw_decode(head, len('{"checkpoint":'))[0]


def check_sample(root, result, path, write, facts):
    """The kind of result, the event count and the checkpoint of the file after one call."""
    wanted = write.after if write else facts
    if write and write.kind == "conflict":
        if not isinstance(result, RS.StateConflict) or result.conflict_evidence == "suppressed":
            raise FixtureError(f"{path}: {result!r}")
        with open(path_of(root), "rb") as stored:
            stored.seek(-1024, os.SEEK_END)  # a conflict event is about 560 bytes
            events = int(re.findall(rb'"event_seq":(\d+)', stored.read())[-1])
    elif isinstance(result, RS.StateConflict):
        raise FixtureError(f"{path}: {result!r}")
    else:
        events = len((result["snapshot"] if write else result)["events"])
    expect(events, wanted["events"], path + " events")
    checkpoint = stored_checkpoint(root)
    expect((checkpoint["tx_count"], checkpoint["prefix_len"]), (wanted["tx_count"], wanted["prefix_len"]),
           path + " checkpoint after")


def measure(root, fixture, path, samples, spent, durations):
    """Add `samples` durations of one path, each on the restored fixture and checked afterwards.

    A duration is added before its checks, so the caller has it when one of them fails.
    """
    facts, write = fixture.facts, fixture.writes.get(path)
    if write:
        stale = write.kind == "conflict"
        call = partial(RS.commit, root, RID, facts["revision"], facts["envelopes"] - stale,
                       SMALL_WRITE if stale else write.drafts)
    else:
        call = partial(RS.load_run, root, RID)
    barrier = threading.Barrier(2)

    def reader():
        barrier.wait(timeout=30)
        return timed(call)

    with ThreadPoolExecutor(max_workers=2) as pool:
        while len(durations) < samples:
            start = time.perf_counter()
            restore(root, fixture.data)
            spent["restore"] += time.perf_counter() - start
            before = stored_checkpoint(root)
            expect((before["tx_count"], before["prefix_len"]), (facts["tx_count"], facts["prefix_len"]),
                   path + " checkpoint before")
            if path == "concurrent load":
                readers = [pool.submit(reader) for _ in range(2)]
                wait(readers)
                durations += [end - start for start, end, _ in (
                    future.result() for future in readers if not future.exception())]
                results = [future.result() for future in readers]
                del readers
                if max(start for start, _, _ in results) >= min(end for _, end, _ in results):
                    raise FixtureError(f"{path}: the two calls do not overlap")
            else:
                results = [timed(call)]
                durations.append(results[0][1] - results[0][0])
            while results:  # drop each result before the next call, as its caller would
                check_sample(root, results.pop()[2], path, write, facts)
    left = path_of(root).read_bytes()
    if write:
        found = {**file_facts(left), **state_facts(RS.load_run(root, RID))}
        expect({key: found[key] for key in write.after}, write.after, path + " after the write")
    else:
        expect(left == fixture.data, True, path + " leaves the file unchanged")


def output_of(*command):
    return subprocess.run(command, cwd=HERE, capture_output=True, text=True, check=True).stdout.strip()


def cpu_model():
    if sys.platform == "darwin":
        return output_of("sysctl", "-n", "machdep.cpu.brand_string")
    found = re.search(r"^model name\s*:\s*(.+)$", pathlib.Path("/proc/cpuinfo").read_text("utf-8"), re.M)
    return found[1] if found else platform.machine()


def filesystem_type(path, mounts="/proc/mounts"):
    """The type of the filesystem that holds `path`, or None where the mounts cannot be read."""
    path, found = pathlib.Path(path).resolve(), {}
    try:
        for line in pathlib.Path(mounts).read_text("utf-8").splitlines():
            point, kind = line.split()[1:3]
            point = pathlib.Path(re.sub(r"\\([0-7]{3})", lambda code: chr(int(code[1], 8)), point))
            if path.is_relative_to(point):
                found[point] = kind  # a later mount hides an earlier one
    except (OSError, ValueError):
        return None
    return found[max(found, key=lambda point: len(point.parts))] if found else None


def meta(samples, gate):
    return {
        "type": "meta", "started": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit": output_of("git", "rev-parse", "HEAD"), "head_sha": os.environ.get("HEAD_SHA"),
        "run_id": os.environ.get("GITHUB_RUN_ID"), "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "os": platform.platform(), "cpus": os.cpu_count(), "cpu": cpu_model(),
        "python": platform.python_version(), "load_average": os.getloadavg(),
        # On tmpfs a flush costs nothing, so the durations would lack it.
        "tmpdir": tempfile.gettempdir(), "tmpdir_filesystem": filesystem_type(tempfile.gettempdir()),
        "samples": samples, "gate": gate, "limit_seconds": RS.PERF_P95_SECONDS,
        "run_store": {name: value for name, value in sorted(vars(RS).items())
                      if re.match(r"(MAX|TERMINAL|EXIT|CHECKPOINT|SNAPSHOT_SCHEMA|VALIDATOR_REF$)", name)
                      and isinstance(value, (int, str))},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="ST-32b: latency of the run store at its bounds")
    parser.add_argument("--out", required=True, help="JSON Lines file, appended to after every group")
    parser.add_argument("--samples", type=int, default=SAMPLES)
    args = parser.parse_args(argv)
    gate = os.environ.get("RUN_STORE_PERF_GATE", "1") != "0"
    if args.samples < (SAMPLES if gate else 1):
        print(f"{args.samples} samples; {SAMPLES} are needed unless RUN_STORE_PERF_GATE=0", file=sys.stderr)
        return 2
    begun, spent = time.perf_counter(), {"build": 0.0, "restore": 0.0}
    rows, errors = [], []
    with open(args.out, "a", encoding="utf-8") as out:
        def emit(row):
            line = json.dumps({**row, **({} if gate else {"mode": "[measure-only]"})}, ensure_ascii=False)
            for stream in (out, sys.stdout):
                print(line, file=stream, flush=True)

        def failed(*error):
            errors.append(error_row(*error))
            emit(errors[-1])

        emit(meta(args.samples, gate))
        for group, shape, paths_, build in fixtures():
            with tempfile.TemporaryDirectory() as root:
                try:
                    start = time.perf_counter()
                    fixture = build(root)
                    spent["build"] += time.perf_counter() - start
                except Exception as exc:
                    failed(group, shape, None, [], exc)
                    continue
                for path in paths_:
                    gc.collect()  # the objects of the build and of the last check are gone
                    seconds = []
                    try:
                        measure(root, fixture, path, args.samples, spent, seconds)
                    except Exception as exc:
                        failed(group, shape, path, seconds, exc)
                        continue
                    write = fixture.writes.get(path)
                    rows.append({**group_row(group, shape, path, seconds),
                                 "before": fixture.facts, "after": write.after if write else None})
                    emit(rows[-1])
        code, summary = judge(rows, errors, gate)
        emit({**summary, "exit_code": code, "elapsed_seconds": round(time.perf_counter() - begun, 1),
              "build_seconds": round(spent["build"], 1), "restore_seconds": round(spent["restore"], 1)})
    return code


if __name__ == "__main__":
    sys.exit(main())
