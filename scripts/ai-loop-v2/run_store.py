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
# RunState persistence for ai-loop V2, model B (#1392, docs/working/TASK-1392/plan.md).
#
# One atomic snapshot per Run holds the accepted #1391 RunEvents grouped in
# transaction envelopes (`kind` only). RunState, revision, position and generation
# are derived by a fold on every load and never stored.
#
# Guarantee scope (plan "CAS guarantee scope"): CAS and the conflict bound hold
# only among callers that pass the same `runtime_root`. A Git common-dir resolver
# is required before the first production adapter (Human decision P2).
#
# Residual threat model (stated, not closed here): `snapshot_ref` is an unkeyed
# hash (no tamper protection against a writer of `runtime_root`); power loss is
# covered only as far as the device honours the flush; macOS and Linux < 4.13
# may consume a directory flush error reported to another Run; a halted Run
# needs the Human unhalt procedure in the plan.
from __future__ import annotations

import errno
import fcntl
import hashlib
import json
import math
import os
import re
import sys
import time

from limits import MAX_DECISION_EVENT_BYTES
from run_event import (
    VALIDATOR_REF, EventContractError, append_event, canonical_bytes, finalize_event,
    resume_stream, validate_append,
)

SNAPSHOT_SCHEMA_VERSION = "4"
MARKER_SCHEMA_VERSION = "1"
MAX_EVENTS_PER_RUN = 1024
MAX_SNAPSHOT_BYTES = 8 * 1024 * 1024
MAX_SNAPSHOT_NODES = 65536  # JSON values in `transactions`; also checked on load (R-162)
TERMINAL_RESERVE_EVENTS = 1
# The largest terminal Decision has 5,349 values with its envelope, rounded up (R-163).
TERMINAL_RESERVE_NODES = 5376
# Keep R-105's event bound separate from bytes the snapshot container adds.
TERMINAL_RESERVE_BYTES = MAX_DECISION_EVENT_BYTES + len(
    b',{"events":[],"kind":"commit"}'
)
# One evidence event, envelope and separator included, kept free on top of the reserve
# while the next Decision still needs a ref newer than the previous one (R-175 / R-187).
EXIT_STEP_EVENTS, EXIT_STEP_BYTES, EXIT_STEP_NODES = 1, 4096, 64
MAX_EVENT_DEPTH = 12  # nested containers, the RunEvent object counted as 1
INTEGER_MIN, INTEGER_MAX = -2**63, 2**63 - 1
MAX_COMMIT_NODES = 8192  # of one new envelope; checked on write only, as is the next
MAX_COMMIT_BYTES = 2 * 1024 * 1024
# The checkpoint advances when the tail after a write reaches any of these.
CHECKPOINT_TAIL_MAX = 64
CHECKPOINT_TAIL_MAX_EVENTS = 64
CHECKPOINT_TAIL_MAX_BYTES = 256 * 1024
CHECKPOINT_TAIL_MAX_NODES = 4096  # the tail is still copied, so its cost follows its values
CHECKPOINT_MAX_BYTES = len(canonical_bytes({  # every field at its maximum width (R-109)
    "tx_count": MAX_SNAPSHOT_BYTES, "prefix_len": MAX_SNAPSHOT_BYTES,
    "prefix_sha256": "0" * 64, "validator_ref": "run-event-validator/999999",
}))
MAX_CONFLICTS_PER_POSITION = 8
LOCK_WAIT_TIMEOUT = 5.0
LOCK_POLL_INTERVAL = 0.001
PERF_P95_SECONDS = 0.2

SNAPSHOT_REF_RE = re.compile(r"sha256:[0-9a-f]{64}")
PREFIX_SHA256_RE = re.compile(r"[0-9a-f]{64}")
VALIDATOR_REF_RE = re.compile(r"run-event-validator/(0|[1-9][0-9]{0,5})")  # declared by #1391
RUN_ID_RE = re.compile(r"RUN-[A-Z0-9][A-Z0-9_-]{0,63}")
HALT_REASONS = {"CALLER_STOP", "DURABILITY_UNKNOWN", "RUN_MISSING"}
KNOWN_SUFFIXES = {".lock", ".json", ".json.tmp", ".halt", ".halt.tmp", ".pending", ".pending.tmp"}
OWNER_EVENT_TYPES = {"state_transitioned", "state_conflict"}
BINDING_ARG_KEYS = {"harness_manifest_ref", "plan_hash", "source_sha"}
REBINDING_ARG_KEYS = {"harness_manifest_ref", "plan_hash", "source_sha"}

LIFECYCLE_STATES = {  # docs/ai/ai-loop-v2/taxonomy.md
    "PLANNING", "PLAN_VERIFYING", "EXECUTING", "VERIFYING", "DIAGNOSING", "REPAIRING",
    "REPLANNING", "PR_CONVERGING", "WAITING_HUMAN", "WAITING_EXTERNAL",
}
MECHANICAL_EDGES = {
    ("PLAN_VERIFYING", "EXECUTING"), ("PLAN_VERIFYING", "REPLANNING"),
    ("EXECUTING", "VERIFYING"), ("REPAIRING", "VERIFYING"),
    ("REPLANNING", "PLAN_VERIFYING"),
}
_NO_TRANSITION = object()
_REJECT = None
DECISION_TABLE = {
    ("VERIFYING", "continue"): "PR_CONVERGING",
    ("VERIFYING", "repair"): "DIAGNOSING",
    ("DIAGNOSING", "repair"): "REPAIRING",
    ("DIAGNOSING", "replan"): "REPLANNING",
    ("PR_CONVERGING", "continue"): _NO_TRANSITION,
    ("PR_CONVERGING", "repair"): "REPAIRING",
}
DECISION_EDGES = {
    (state, target) for (state, _action), target in DECISION_TABLE.items()
    if target is not _NO_TRANSITION
}
DECISION_STATES = {"VERIFYING", "DIAGNOSING", "PR_CONVERGING"}
# Everything the fold reads from an event, with the type its use relies on (hashing, set
# membership, comparison). A read outside this table fails the inventory test (R-148).
FOLD_READS = {
    "event": {"event_type": str, "event_seq": int, "revision": int, "payload": dict},
    "plan_contract_bound": {
        "harness_manifest_ref": str, "plan_hash": str, "source_sha": (str, int),
    },
    "state_transitioned": {"from_state": str, "to_state": str},
    "state_conflict": {
        "expected_revision": int, "actual_revision": int,
        "expected_position": int, "actual_position": int,
    },
    "decision_made": {"decision": dict},
    "decision": {"decided_in_state": str, "action": str, "outcome": (str, type(None))},
}


class RunStoreError(RuntimeError):
    pass


class RunNotFound(RunStoreError):
    pass


class RunAlreadyExists(RunStoreError):
    pass


class RunHalted(RunStoreError):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


class RunTerminal(RunStoreError):
    pass


class StateConflict(RunStoreError):
    def __init__(self, conflict_evidence):
        super().__init__(conflict_evidence)
        self.conflict_evidence = conflict_evidence


class InvalidExpectedRevision(RunStoreError):
    pass


class SnapshotCapacityExceeded(RunStoreError):
    pass


class ValidationRejected(RunStoreError):
    pass


class SnapshotInvalid(RunStoreError):
    def __init__(self, message, reason=None):
        super().__init__(message)
        self.reason = reason


class RuntimeBusy(RunStoreError):
    pass


class RuntimeUnwritable(RunStoreError):
    pass


class RuntimePathChanged(RunStoreError):
    pass


class DurabilityUnknown(RunStoreError):
    pass


# #1395 action per outcome (plan "Retry after a lost response"); anything else stops.
OUTCOMES = {
    StateConflict: "rederive", RunAlreadyExists: "rederive",
    RuntimeBusy: "retry_same_call", RunNotFound: "create_or_halt",
    RunHalted: "stop", RunTerminal: "stop", InvalidExpectedRevision: "stop",
    SnapshotCapacityExceeded: "stop", ValidationRejected: "stop",
    SnapshotInvalid: "stop", RuntimeUnwritable: "stop",
    RuntimePathChanged: "stop", DurabilityUnknown: "stop",
}


def outcome_class(exc) -> str:
    return OUTCOMES.get(type(exc), "stop")


def _fault(label):
    """Fault-injection point (tests replace it); a no-op in production."""


def _flush(fd, label):
    if sys.platform == "darwin":
        fcntl.fcntl(fd, fcntl.F_FULLFSYNC)  # plain fsync is not accepted on macOS
    elif sys.platform.startswith("linux"):
        os.fsync(fd)
    else:
        raise OSError(errno.ENOTSUP, "no supported flush primitive on " + sys.platform)


class _FoldError(ValueError):
    pass


# --- snapshot encoding and strict loading ---------------------------------

def _frame(run_id, checkpoint, tx_bytes):
    """snapshot_ref and file bytes around the bytes of `transactions`.

    Keys sort as checkpoint < run_id < schema_version < snapshot_ref < transactions, so
    the hashed body and the file share the prefix and the transactions suffix.
    """
    prefix = canonical_bytes({
        "checkpoint": checkpoint, "run_id": run_id, "schema_version": SNAPSHOT_SCHEMA_VERSION,
    })[:-1] + b","
    tail = b'"transactions":' + tx_bytes + b"}"
    ref = "sha256:" + hashlib.sha256(prefix + tail).hexdigest()
    return ref, prefix + b'"snapshot_ref":' + canonical_bytes(ref) + b"," + tail


def _no_duplicates(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("duplicate JSON key")
    return value


def _reject_constant(name):
    raise ValueError("non-finite number " + name)


def _parse_json(raw: bytes):
    return json.loads(
        raw.decode("utf-8"), object_pairs_hook=_no_duplicates, parse_constant=_reject_constant
    )


def _count_values(value, level, limit=math.inf):
    """JSON values in the parsed `value`, itself included; object keys do not count.

    Containers nested beyond MAX_EVENT_DEPTH are refused; `value` itself is at `level`.
    The walk ends as soon as the count is above `limit`.
    """
    count, layer = 0, [value]
    while layer:
        count += len(layer)
        if count > limit:
            raise SnapshotInvalid("snapshot above MAX_SNAPSHOT_NODES", "capacity")
        containers = [node for node in layer if type(node) in (dict, list)]
        if containers and level > MAX_EVENT_DEPTH:
            raise SnapshotInvalid("event nested beyond MAX_EVENT_DEPTH", "encoding")
        layer = [child for node in containers
                 for child in (node.values() if type(node) is dict else node)]
        level += 1
    return count


def _issue_checkpoint(tx_count, tx_bytes):
    """The checkpoint that declares the first `tx_count` envelopes, all of `tx_bytes`, verified."""
    prefix = memoryview(tx_bytes)[1:-1]
    return {
        "tx_count": tx_count, "prefix_len": len(prefix),
        "prefix_sha256": hashlib.sha256(prefix).hexdigest(), "validator_ref": VALIDATOR_REF,
    }


def _tail_offset(checkpoint):
    """Where the tail starts in the transactions bytes: after `[`, the prefix and its `,`."""
    return checkpoint["prefix_len"] + 2 if checkpoint["tx_count"] else 1


def _next_checkpoint(checkpoint, transactions, tx_bytes, tail_nodes):
    """The checkpoint to store with `transactions`; the same rule for every writer (R-110)."""
    tail = transactions[checkpoint["tx_count"]:]
    if (
        checkpoint["validator_ref"] != VALIDATOR_REF
        or len(tail) >= CHECKPOINT_TAIL_MAX
        or sum(len(tx["events"]) for tx in tail) >= CHECKPOINT_TAIL_MAX_EVENTS
        or len(tx_bytes) - 1 - _tail_offset(checkpoint) >= CHECKPOINT_TAIL_MAX_BYTES
        or tail_nodes >= CHECKPOINT_TAIL_MAX_NODES
    ):
        return _issue_checkpoint(len(transactions), tx_bytes)
    return checkpoint


def _check_checkpoint(checkpoint):
    if not isinstance(checkpoint, dict) or set(checkpoint) != {
        "tx_count", "prefix_len", "prefix_sha256", "validator_ref",
    }:
        raise SnapshotInvalid("checkpoint keys", "checkpoint")
    for key in ("tx_count", "prefix_len"):
        if type(checkpoint[key]) is not int or checkpoint[key] < 0:
            raise SnapshotInvalid("checkpoint " + key, "checkpoint")
    for key, grammar in (("prefix_sha256", PREFIX_SHA256_RE), ("validator_ref", VALIDATOR_REF_RE)):
        if not isinstance(checkpoint[key], str) or grammar.fullmatch(checkpoint[key]) is None:
            raise SnapshotInvalid("checkpoint " + key, "checkpoint")


def _check_framing(checkpoint, transactions, tx_bytes):
    """The prefix ends where envelope `tx_count` ends, as far as bytes show it (R-116)."""
    tx_count, prefix_len = checkpoint["tx_count"], checkpoint["prefix_len"]
    if tx_count > len(transactions) or prefix_len > len(tx_bytes) - 2:
        raise SnapshotInvalid("checkpoint out of range", "checkpoint")
    if (tx_count == 0) != (prefix_len == 0):
        raise SnapshotInvalid("checkpoint tx_count / prefix_len", "checkpoint")
    end = b"]" if tx_count == len(transactions) else b","
    if tx_count and tx_bytes[prefix_len + 1:prefix_len + 2] != end:
        raise SnapshotInvalid("checkpoint separator", "checkpoint")
    prefix = memoryview(tx_bytes)[1:prefix_len + 1]
    if hashlib.sha256(prefix).hexdigest() != checkpoint["prefix_sha256"]:
        raise SnapshotInvalid("checkpoint prefix_sha256", "checkpoint")


def _check_tail(checkpoint, transactions, tx_bytes, verified):
    """Envelopes from `verified` on are canonically encoded, starting right after the prefix."""
    start = _tail_offset(checkpoint) if verified else 1
    try:
        if tx_bytes[start:-1] == canonical_bytes(transactions[verified:])[1:-1]:
            return
        misplaced = verified and (
            len(canonical_bytes(transactions[:verified])) - 2 != checkpoint["prefix_len"])
    except (UnicodeEncodeError, RecursionError) as exc:
        raise SnapshotInvalid(f"snapshot encoding: {exc}", "encoding") from None
    if misplaced:
        raise SnapshotInvalid("checkpoint prefix_len is another envelope boundary", "checkpoint")
    raise SnapshotInvalid("snapshot is not canonically encoded", "encoding")


def _decode_snapshot(raw: bytes, run_id):
    """Strict load. Every `Exception` becomes `SnapshotInvalid` with a reason (R-113 / R-124)."""
    try:
        return _load_view(raw, run_id)
    except (SnapshotInvalid, MemoryError):
        raise
    except EventContractError as exc:
        raise SnapshotInvalid(str(exc), exc.stage) from None
    except _FoldError as exc:
        raise SnapshotInvalid(str(exc), "fold") from None
    except Exception as exc:
        raise SnapshotInvalid(f"{type(exc).__name__}: {exc}", "internal_exception") from exc


def _load_view(raw, run_id):
    try:
        doc = _parse_json(raw)
    except (ValueError, RecursionError) as exc:
        raise SnapshotInvalid(f"snapshot encoding: {exc}", "encoding") from None
    if not isinstance(doc, dict) or set(doc) != {
        "checkpoint", "run_id", "schema_version", "snapshot_ref", "transactions",
    }:
        raise SnapshotInvalid("snapshot keys", "encoding")
    if doc["schema_version"] != SNAPSHOT_SCHEMA_VERSION or doc["run_id"] != run_id:
        raise SnapshotInvalid("snapshot schema_version / run_id", "encoding")
    checkpoint, transactions = doc["checkpoint"], doc["transactions"]
    _check_checkpoint(checkpoint)
    tx_bytes = raw[len(_frame(run_id, checkpoint, b"")[1]) - 1:-1]
    ref, canonical_file = _frame(run_id, checkpoint, tx_bytes)
    if doc["snapshot_ref"] != ref:
        raise SnapshotInvalid("snapshot_ref mismatch", "encoding")
    if raw != canonical_file or tx_bytes[:1] != b"[" or tx_bytes[-1:] != b"]":
        raise SnapshotInvalid("snapshot is not canonically encoded", "encoding")
    # transactions > envelope > events > event at level 1. Counted once, in two slices; each
    # slice counts as an array, and only one of them stands for `transactions`.
    nodes = _count_values(transactions[:checkpoint["tx_count"]], -2, MAX_SNAPSHOT_NODES)
    tail_nodes = _count_values(
        transactions[checkpoint["tx_count"]:], -2, MAX_SNAPSHOT_NODES - nodes + 1) - 1
    _check_framing(checkpoint, transactions, tx_bytes)
    # A prefix verified under another validator is not trusted: validate everything.
    verified = checkpoint["tx_count"] if checkpoint["validator_ref"] == VALIDATOR_REF else 0
    _check_tail(checkpoint, transactions, tx_bytes, verified)
    events = _stream_of(transactions)
    # #1391 counts events, not envelopes (R-171).
    events, cursor = resume_stream(
        events, verified_prefix=sum(len(tx["events"]) for tx in transactions[:verified]),
        adopt_prefix=True)
    if events[0]["run_id"] != run_id:
        raise _FoldError("event run_id")
    return {**_derive(run_id, transactions, events, checkpoint, tx_bytes, ref),
            "_cursor": cursor, "_nodes": nodes + tail_nodes, "_tail_nodes": tail_nodes}


def _stream_of(transactions):
    """The events of all envelopes in order, once the envelopes have the stored shape."""
    if not transactions:
        raise _FoldError("no transactions")
    events = []
    for tx in transactions:
        if not isinstance(tx, dict) or set(tx) != {"kind", "events"}:
            raise _FoldError("envelope keys")
        if tx["kind"] not in ("create", "commit", "conflict"):
            raise _FoldError("envelope kind")
        if not isinstance(tx["events"], list) or not tx["events"]:
            raise _FoldError("empty envelope")
        events.extend(tx["events"])
    return events


def _derive(run_id, transactions, events, checkpoint, tx_bytes, ref):
    """The view of `transactions`, whose `events` #1391 has accepted; runs the #1392 fold."""
    fold = _fold(transactions)
    return {
        "run_id": run_id,
        "lifecycle_state": fold["state"],
        "revision": fold["revision"],
        "position": fold["position"],
        "generation": len(transactions),
        "binding": fold["binding"],
        "terminal": fold["terminal"],
        "events": events,
        "transactions": fold["results"],
        "snapshot_ref": ref,
        "_conflicts_at_position": fold["conflicts_at_position"],
        "_stored": transactions,
        "_tx_bytes": tx_bytes,
        "_checkpoint": checkpoint,
    }


def _binding_of(event):
    return {key: event[key] for key in BINDING_ARG_KEYS}


def _check_reads(node, shape):
    for key, types in FOLD_READS[shape].items():
        if key not in node or not isinstance(node[key], types) or isinstance(node[key], bool):
            raise _FoldError(f"{shape} {key}")


def _check_fold_shape(event):
    if not isinstance(event, dict):
        raise _FoldError("event")
    _check_reads(event, "event")
    kind = event["event_type"]
    if kind == "plan_contract_bound":
        _check_reads(event, kind)
    elif kind in ("state_transitioned", "state_conflict", "decision_made"):
        _check_reads(event["payload"], kind)
    if kind == "decision_made":
        _check_reads(event["payload"]["decision"], "decision")


def _fold(transactions):
    state, revision, position, terminal = "PLAN_VERIFYING", 0, 0, False
    rebound_in_visit = False
    conflicts_at_position = 0
    binding = None
    results = []
    for generation, tx in enumerate(transactions, start=1):
        kind, events = tx["kind"], tx["events"]
        for event in events:
            _check_fold_shape(event)
        types = [event["event_type"] for event in events]
        if (generation == 1) != (kind == "create"):
            raise _FoldError("create must be the first envelope only")
        if kind == "create" and types != ["plan_contract_bound"]:
            raise _FoldError("create holds exactly plan_contract_bound")
        if generation == 1:
            binding = _binding_of(events[0])
        if kind == "conflict":
            if types != ["state_conflict"]:
                raise _FoldError("conflict envelope holds exactly one state_conflict")
            event = events[0]
            payload = event["payload"]
            if event["revision"] != revision:
                raise _FoldError("state_conflict revision")
            if (payload["actual_revision"], payload["actual_position"]) != (revision, position):
                raise _FoldError("state_conflict actual token")
            expected = (payload["expected_revision"], payload["expected_position"])
            if not (expected[0] <= revision and expected[1] <= position and expected != (revision, position)):
                raise _FoldError("state_conflict token is not stale")
            conflicts_at_position += 1
            results.append(_result(kind, generation, events, revision))
            continue
        if "state_conflict" in types:
            raise _FoldError("state_conflict outside a conflict envelope")
        if "state_transitioned" in types[:-1]:
            raise _FoldError("state_transitioned must be the last event of its envelope")
        decisions = [i for i, kind_ in enumerate(types) if kind_ == "decision_made"]
        if len(decisions) > 1:
            raise _FoldError("one decision per transaction")
        for index, event in enumerate(events):
            if event["event_type"] == "plan_contract_bound" and generation > 1:
                if index != 0 or state != "REPLANNING" or rebound_in_visit:
                    raise _FoldError("plan_contract_bound only as a REPLANNING re-binding")
                rebound_in_visit = True
                binding = _binding_of(event)
            if event["event_type"] != "state_transitioned" and event["revision"] != revision:
                raise _FoldError("event revision differs from the fold")
        decision = events[decisions[0]]["payload"]["decision"] if decisions else None
        tx_terminal = False
        if decision is not None:
            if decisions[0] != 0 or types[1:] not in ([], ["state_transitioned"]):
                raise _FoldError("decision may only be followed by its state_transitioned event")
            if decision["decided_in_state"] != state or state not in DECISION_STATES:
                raise _FoldError("decided_in_state differs from the folded state")
            tx_terminal = decision["outcome"] is not None
            if tx_terminal and decisions[0] != len(events) - 1:
                raise _FoldError("terminal decision must be the final event")
        transition = events[-1] if types[-1] == "state_transitioned" else None
        target = None
        if transition is not None:
            payload = transition["payload"]
            target = payload["to_state"]
            if payload["from_state"] != state or transition["revision"] != revision + 1:
                raise _FoldError("state_transitioned from_state / revision")
            if (state, target) not in MECHANICAL_EDGES | DECISION_EDGES:
                raise _FoldError(f"transition outside the allowlist: {state} -> {target}")
            if (state, target) in DECISION_EDGES and decision is None:
                raise _FoldError("decision-bound edge without decision_made")
        if decision is not None and not tx_terminal:
            required = DECISION_TABLE.get((state, decision["action"]), _REJECT)
            if required is _REJECT:
                raise _FoldError("decision action rejected in this state")
            if (required is _NO_TRANSITION) != (transition is None) or (
                transition is not None and required != target
            ):
                raise _FoldError("transition differs from the decision table")
        if transition is not None:
            if target == "REPLANNING":
                rebound_in_visit = False
            state, revision = target, revision + 1
        position += 1
        conflicts_at_position = 0
        terminal = terminal or tx_terminal
        results.append(_result(kind, generation, events, revision))
    return {
        "state": state, "revision": revision, "position": position,
        "terminal": terminal, "binding": binding, "results": results,
        "conflicts_at_position": conflicts_at_position,
    }


def _result(kind, generation, events, result_revision):
    return {
        "kind": kind, "generation": generation,
        "first_event_seq": events[0]["event_seq"],
        "last_event_seq": events[-1]["event_seq"],
        "result_revision": result_revision,
    }


def _public(view):
    return {key: value for key, value in view.items() if not key.startswith("_")}


# --- one directory descriptor per call ------------------------------------

class _Call:
    """Everything in one call goes through the descriptor opened here (R-090)."""

    def __init__(self, runtime_root, run_id):
        self.root = runtime_root
        self.run_id = run_id
        self.dirfd = None
        self.lockfd = None

    def name(self, suffix):
        return self.run_id + suffix

    def __enter__(self):
        try:
            self.dirfd = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        except OSError as exc:
            raise RuntimeUnwritable(f"runtime_root: {exc}") from None
        try:
            _fault("after-root-open")
            self._lock()
            _fault("after-lock")
        except BaseException:
            self._close()
            raise
        return self

    def __exit__(self, *exc):
        self._close()
        return False

    def _close(self):
        for fd in (self.lockfd, self.dirfd):
            if fd is not None:
                os.close(fd)
        self.lockfd = self.dirfd = None

    def _root_stat(self):
        """lstat of the root path, or None if it is gone; another directory is an error."""
        try:
            root = os.lstat(self.root)
        except OSError:
            return None
        held = os.fstat(self.dirfd)
        if (root.st_dev, root.st_ino) != (held.st_dev, held.st_ino):
            raise RuntimePathChanged("runtime_root replaced")
        return root

    def _lock(self):
        deadline = time.monotonic() + LOCK_WAIT_TIMEOUT
        while True:
            try:
                self.lockfd = os.open(
                    self.name(".lock"), os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC,
                    0o600, dir_fd=self.dirfd,
                )
                break
            except OSError as exc:
                if exc.errno == errno.ELOOP:
                    raise RuntimePathChanged("lock file is a symlink") from None
                # Two first callers can race on O_CREAT; the loser gets ENOENT (R-168).
                if (exc.errno != errno.ENOENT or self._root_stat() is None
                        or time.monotonic() >= deadline):
                    raise RuntimeUnwritable(f"lock: {exc}") from None
                time.sleep(LOCK_POLL_INTERVAL)
        _fault("after-lock-open")
        while True:
            try:
                fcntl.flock(self.lockfd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise RuntimeBusy("lock wait timeout") from None
                time.sleep(LOCK_POLL_INTERVAL)
        current = self.lstat(".lock")
        locked = os.fstat(self.lockfd)
        if current is None or (current.st_dev, current.st_ino) != (locked.st_dev, locked.st_ino):
            raise RuntimePathChanged("lock file replaced")
        if self._root_stat() is None:
            raise RuntimePathChanged("runtime_root replaced")

    def lstat(self, suffix):
        try:
            return os.stat(self.name(suffix), dir_fd=self.dirfd, follow_symlinks=False)
        except FileNotFoundError:
            return None

    def read(self, suffix):
        fd = os.open(self.name(suffix), os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=self.dirfd)
        try:
            chunks = []
            while chunk := os.read(fd, 1 << 20):
                chunks.append(chunk)
            return b"".join(chunks)
        finally:
            os.close(fd)

    def write(self, suffix, data, label):
        fd = os.open(
            self.name(suffix),
            os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW | os.O_CLOEXEC,
            0o600, dir_fd=self.dirfd,
        )
        try:
            view = memoryview(data)
            while view:
                view = view[os.write(fd, view):]
            _flush(fd, label)
        finally:
            os.close(fd)

    def rename(self, src, dst):
        os.rename(self.name(src), self.name(dst), src_dir_fd=self.dirfd, dst_dir_fd=self.dirfd)

    def unlink(self, suffix):
        os.unlink(self.name(suffix), dir_fd=self.dirfd)

    def flush_dir(self, label):
        _flush(self.dirfd, label)

    def listdir(self):
        return os.listdir(self.dirfd)


# --- markers ---------------------------------------------------------------

def _check_halt(call):
    if call.lstat(".halt") is None and call.lstat(".halt.tmp") is None:
        return
    reason = "UNREADABLE"
    try:
        marker = _parse_json(call.read(".halt"))
        candidate = marker.get("reason") if isinstance(marker, dict) else None
        if isinstance(candidate, str) and candidate in HALT_REASONS:
            reason = candidate
    except (OSError, ValueError, RecursionError):
        pass
    raise RunHalted(reason)


def _write_halt(call, reason, evidence):
    if call.lstat(".halt") is not None:
        call.flush_dir("dir:halt")  # the call that wrote it may have failed in this flush (R-240)
        return
    # An entry that was there already halts the Run, so a failure must not remove it (R-242).
    created = call.lstat(".halt.tmp") is None
    marker = canonical_bytes({
        "schema_version": MARKER_SCHEMA_VERSION, "run_id": call.run_id,
        "reason": reason, "evidence": evidence,
    })
    try:
        call.write(".halt.tmp", marker, "file:halt")
        call.rename(".halt.tmp", ".halt")
        call.flush_dir("dir:halt")
    except OSError:
        if created and call.lstat(".halt") is None and call.lstat(".halt.tmp") is not None:
            try:
                call.unlink(".halt.tmp")
            except OSError:
                pass
        raise


def _check_unexpected(call):
    prefix = call.run_id + "."
    for name in call.listdir():
        if name.startswith(prefix) and name[len(call.run_id):] not in KNOWN_SUFFIXES:
            raise SnapshotInvalid("unexpected file for this Run: " + name)


def _is_snapshot_ref(value):
    return isinstance(value, str) and SNAPSHOT_REF_RE.fullmatch(value) is not None


def _current_ref(call):
    if call.lstat(".json") is None:
        return None
    try:
        doc = _parse_json(call.read(".json"))
        ref = doc.get("snapshot_ref") if isinstance(doc, dict) else None
        return ref if _is_snapshot_ref(ref) else False
    except (OSError, ValueError, RecursionError):
        return False


def _resolve_pending(call):
    has_pending = call.lstat(".pending") is not None
    has_tmp = call.lstat(".pending.tmp") is not None
    if not has_pending and not has_tmp:
        return
    matches_old = False
    if has_pending:
        try:
            marker = _parse_json(call.read(".pending"))
            matches_old = (
                isinstance(marker, dict)
                and set(marker) == {"run_id", "old_snapshot_ref", "new_snapshot_ref"}
                and marker["run_id"] == call.run_id
                and _is_snapshot_ref(marker["new_snapshot_ref"])
                and (marker["old_snapshot_ref"] is None or _is_snapshot_ref(marker["old_snapshot_ref"]))
                and marker["old_snapshot_ref"] == _current_ref(call)
            )
        except (OSError, ValueError, RecursionError):
            matches_old = False
        if not matches_old:
            try:
                _write_halt(call, "DURABILITY_UNKNOWN", "pending marker after replace")
            except OSError:
                pass
            raise RunHalted("DURABILITY_UNKNOWN")
    try:
        for suffix in (".pending", ".pending.tmp"):
            if call.lstat(suffix) is not None:
                call.unlink(suffix)
        call.flush_dir("dir:resolve")
    except OSError as exc:
        raise RuntimeUnwritable(f"pending resolution: {exc}") from None


def _enter(call, *, need_snapshot):
    _check_halt(call)
    _check_unexpected(call)
    _resolve_pending(call)
    if call.lstat(".json") is None:
        if need_snapshot:
            raise RunNotFound(call.run_id)
        return None
    try:
        raw = call.read(".json")
    except OSError as exc:
        raise SnapshotInvalid(f"snapshot read: {exc}") from None
    return _decode_snapshot(raw, call.run_id)


# --- replace protocol ------------------------------------------------------

def _replace(call, old_ref, data, new_ref):
    try:
        call.write(".json.tmp", data, "file:snapshot")
    except OSError as exc:
        raise RuntimeUnwritable(f"snapshot temp: {exc}") from None
    _fault("after-temp-flush")
    pending = canonical_bytes({
        "run_id": call.run_id, "old_snapshot_ref": old_ref, "new_snapshot_ref": new_ref,
    })
    try:
        call.write(".pending.tmp", pending, "file:pending")
        _fault("after-pending-tmp")
        call.rename(".pending.tmp", ".pending")
        _fault("after-pending-replace")
        call.flush_dir("dir:pending")
        _fault("after-pending-dir-flush")
    except OSError as exc:
        raise RuntimeUnwritable(f"pending marker: {exc}") from None
    _fault("before-replace")
    try:
        call.rename(".json.tmp", ".json")
    except OSError as exc:
        raise RuntimeUnwritable(f"snapshot replace: {exc}") from None
    _fault("after-replace")
    try:
        call.flush_dir("dir:commit")
    except OSError as exc:
        try:
            _write_halt(call, "DURABILITY_UNKNOWN", f"directory flush after replace: {exc}")
        except OSError:
            pass
        raise DurabilityUnknown(str(exc)) from None
    _fault("after-step14")
    try:
        call.unlink(".pending")
        _fault("after-pending-removal")
        call.flush_dir("dir:pending-remove")
        _fault("after-pending-removal-flush")
    except OSError:
        pass  # the commit is durable; a resurrected pending halts conservatively (R-085)


def _exit_steps(state, transactions):
    """Evidence events still needed before a terminal Decision is valid: 0 or 1 (R-187).

    #1391 wants a ref newer than the previous Decision; a transition registers one.
    """
    if state != "PR_CONVERGING":
        return 0
    last = next(tx for tx in reversed(transactions) if tx["kind"] != "conflict")
    return int(last["events"][-1]["event_type"] == "decision_made")


def _check_capacity(events, size, nodes, terminal, steps):
    for used, bound, reserve, step in (
        (events, MAX_EVENTS_PER_RUN, TERMINAL_RESERVE_EVENTS, EXIT_STEP_EVENTS),
        (size, MAX_SNAPSHOT_BYTES, TERMINAL_RESERVE_BYTES, EXIT_STEP_BYTES),
        (nodes, MAX_SNAPSHOT_NODES, TERMINAL_RESERVE_NODES, EXIT_STEP_NODES),
    ):
        if used > bound - (0 if terminal else reserve + steps * step):
            raise SnapshotCapacityExceeded(f"{events} events / {size} bytes / {nodes} values")


def _check_envelope(envelope):
    """Per-commit limits on the new envelope as it is stored (R-186); its bytes and values."""
    data = canonical_bytes(envelope)
    count = _count_values(envelope, -1)
    if count > MAX_COMMIT_NODES or len(data) > MAX_COMMIT_BYTES:
        raise SnapshotCapacityExceeded(f"one commit: {count} values / {len(data)} bytes")
    return data, count


def _write_transactions(call, old_view, envelope):
    """Append `envelope`, whose events #1391 has already accepted after the stored ones."""
    envelope_bytes, added = _check_envelope(envelope)
    if old_view is None:
        transactions, events = [envelope], envelope["events"]
        nodes, tail_nodes = 1 + added, added  # 1: the `transactions` array itself
        tx_bytes = b"[" + envelope_bytes + b"]"
        checkpoint = _issue_checkpoint(0, b"[]")
    else:
        transactions = [*old_view["_stored"], envelope]
        events = [*old_view["events"], *envelope["events"]]
        nodes, tail_nodes = old_view["_nodes"] + added, old_view["_tail_nodes"] + added
        tx_bytes = old_view["_tx_bytes"][:-1] + b"," + envelope_bytes + b"]"
        checkpoint = old_view["_checkpoint"]
    checkpoint = _next_checkpoint(checkpoint, transactions, tx_bytes, tail_nodes)
    ref, data = _frame(call.run_id, checkpoint, tx_bytes)
    try:
        view = _derive(call.run_id, transactions, events, checkpoint, tx_bytes, ref)
    except _FoldError as exc:
        raise ValidationRejected(str(exc)) from None
    # Counted at its maximum width, so advancing the checkpoint never uses up the reserve.
    widening = CHECKPOINT_MAX_BYTES - len(canonical_bytes(checkpoint))
    _check_capacity(len(events), len(data) + widening, nodes, view["terminal"],
                    _exit_steps(view["lifecycle_state"], transactions))
    _replace(call, old_view["snapshot_ref"] if old_view else None, data, view["snapshot_ref"])
    return view


# --- validation of arguments ----------------------------------------------

def _check_run_id(run_id):
    if not isinstance(run_id, str) or RUN_ID_RE.fullmatch(run_id) is None:
        raise ValidationRejected("run_id grammar")


def _check_token(value, label):
    if type(value) is not int or value < 0:
        raise ValidationRejected(label)


def _check_drafts(drafts):
    if not isinstance(drafts, list) or not all(isinstance(item, dict) for item in drafts):
        raise ValidationRejected("event_drafts")
    for item in drafts:
        if set(item) - {"schema_version", "event_type", "payload"}:
            raise ValidationRejected("draft contains authoritative/unknown keys")
        kind = item.get("event_type")
        if not isinstance(kind, str):
            raise ValidationRejected("event_type")
        if kind in OWNER_EVENT_TYPES:
            raise ValidationRejected("state event types are produced by #1392")


def _members(node):
    if type(node) is dict:
        yield from node.items()
    else:
        for value in node:
            yield "", value


def _check_values(*values):
    """Accept only what JSON can hold and read back; each value is at nesting level 1.

    Exact types: bool is not an integer here, and a tuple is not a list. One budget
    covers all `values`, and a shared object counts at every occurrence. `size` is a
    lower bound of the encoded bytes, so nothing has to be encoded to stop early.
    Depth-first, and a container is checked for depth on entry, before it is counted,
    so a list in itself is a depth error (R-183 / R-210).
    """
    count = size = 0
    stack = [_members(values)]
    while stack:
        for key, node in stack[-1]:
            if type(key) is not str:
                raise ValidationRejected("object key is not a string")
            kind = type(node)
            is_container = kind is dict or kind is list
            if is_container and len(stack) > MAX_EVENT_DEPTH:
                raise ValidationRejected("nested beyond MAX_EVENT_DEPTH")
            count += 1
            size += len(key) + (len(node) if kind is str else 0)
            if count > MAX_COMMIT_NODES or size > MAX_COMMIT_BYTES:
                raise SnapshotCapacityExceeded("request above MAX_COMMIT_NODES / MAX_COMMIT_BYTES")
            if is_container:
                stack.append(_members(node))
                break
            if kind is int:
                if not INTEGER_MIN <= node <= INTEGER_MAX:
                    raise ValidationRejected("integer out of range")
            elif kind is float:
                if not math.isfinite(node):
                    raise ValidationRejected("non-finite number")
            elif kind is not str and kind is not bool and node is not None:
                raise ValidationRejected("not a JSON value: " + kind.__name__)
        else:
            stack.pop()


def _finalize(draft, context, seq):
    """The accepted event in the form the loader will read back.

    Every write path takes its events from here, so the bytes it stores parse under
    the loader and re-encode to themselves (R-166).
    """
    try:
        data = canonical_bytes(finalize_event(draft, context, seq))
        event = _parse_json(data)
        if canonical_bytes(event) != data:
            raise ValidationRejected("event does not round-trip")
    except ValueError as exc:  # EventContractError, a lone surrogate, or unparseable bytes
        raise ValidationRejected(str(exc)) from None
    return event


def _append(cursor, event):
    try:
        append_event(cursor, event)
    except EventContractError as exc:
        raise ValidationRejected(str(exc)) from None


# --- API -------------------------------------------------------------------

def create_run(runtime_root, run_id, binding, plan_event_draft):
    _check_run_id(run_id)
    if not isinstance(binding, dict) or set(binding) != BINDING_ARG_KEYS:
        raise ValidationRejected("binding keys")
    _check_drafts([plan_event_draft])
    if plan_event_draft.get("event_type") != "plan_contract_bound":
        raise ValidationRejected("create needs a plan_contract_bound draft")
    with _Call(runtime_root, run_id) as call:
        if _enter(call, need_snapshot=False) is not None:
            raise RunAlreadyExists(run_id)
        _check_values(binding, plan_event_draft)
        event = _finalize(plan_event_draft, {"run_id": run_id, "revision": 0, **binding}, 1)
        try:
            validate_append([], event)
        except EventContractError as exc:
            raise ValidationRejected(str(exc)) from None
        view = _write_transactions(call, None, {"kind": "create", "events": [event]})
        return {"snapshot": _public(view), "transaction": view["transactions"][-1]}


def load_run(runtime_root, run_id):
    _check_run_id(run_id)
    with _Call(runtime_root, run_id) as call:
        return _public(_enter(call, need_snapshot=True))


def halt_run(runtime_root, run_id, reason, evidence):
    _check_run_id(run_id)
    if not isinstance(reason, str) or reason not in HALT_REASONS:
        raise ValidationRejected("halt reason")
    try:
        _check_values(evidence)
        oversized = len(canonical_bytes(evidence)) > MAX_COMMIT_BYTES
    except (SnapshotCapacityExceeded, UnicodeEncodeError) as exc:
        raise ValidationRejected(f"halt evidence: {exc}") from None
    if oversized:
        raise ValidationRejected("halt evidence above MAX_COMMIT_BYTES")
    with _Call(runtime_root, run_id) as call:
        try:
            _write_halt(call, reason, evidence)
        except OSError as exc:
            raise RuntimeUnwritable(f"halt marker: {exc}") from None


def commit(runtime_root, run_id, expected_revision, expected_position, event_drafts,
           transition=None, rebinding=None):
    _check_run_id(run_id)
    _check_token(expected_revision, "expected_revision")
    _check_token(expected_position, "expected_position")
    _check_drafts(event_drafts)
    with _Call(runtime_root, run_id) as call:
        view = _enter(call, need_snapshot=True)
        if transition is not None and (
            not isinstance(transition, str) or transition not in LIFECYCLE_STATES
        ):
            raise ValidationRejected("transition is not a Lifecycle State")
        if not event_drafts and transition is None:
            raise ValidationRejected("empty commit")
        if view["terminal"]:
            raise RunTerminal(run_id)
        revision, position = view["revision"], view["position"]
        if expected_revision > revision or expected_position > position:
            raise InvalidExpectedRevision("the expected token is ahead")
        if (expected_revision, expected_position) != (revision, position):
            _record_conflict(call, view, expected_revision, expected_position)
        binding = dict(view["binding"])
        rebinds = bool(event_drafts) and event_drafts[0].get("event_type") == "plan_contract_bound"
        if (rebinding is not None) != rebinds:
            raise ValidationRejected("rebinding requires a leading plan_contract_bound draft")
        if rebinding is not None:
            if not isinstance(rebinding, dict) or not set(rebinding) <= REBINDING_ARG_KEYS:
                raise ValidationRejected("rebinding keys")
            if rebinding.get("harness_manifest_ref", binding["harness_manifest_ref"]) != binding[
                "harness_manifest_ref"
            ]:
                raise ValidationRejected("harness_manifest_ref cannot change")
            binding.update(rebinding)
        _check_values(rebinding, *event_drafts)
        events = []
        context = {"run_id": run_id, "revision": revision, **binding}
        drafts = list(event_drafts)
        if transition is not None:
            drafts.append({"schema_version": "1", "event_type": "state_transitioned",
                           "payload": {"from_state": view["lifecycle_state"], "to_state": transition}})
        for index, value in enumerate(drafts):
            if transition is not None and index == len(drafts) - 1:
                context = {**context, "revision": revision + 1}
            event = _finalize(value, context, len(view["events"]) + len(events) + 1)
            _append(view["_cursor"], event)
            events.append(event)
        new_view = _write_transactions(call, view, {"kind": "commit", "events": events})
        return {"snapshot": _public(new_view), "transaction": new_view["transactions"][-1]}


def _record_conflict(call, view, expected_revision, expected_position):
    if view["_conflicts_at_position"] >= MAX_CONFLICTS_PER_POSITION:
        raise StateConflict("suppressed")
    event = _finalize({
        "schema_version": "1", "event_type": "state_conflict",
        "payload": {
            "expected_revision": expected_revision, "actual_revision": view["revision"],
            "expected_position": expected_position, "actual_position": view["position"],
        },
    }, {"run_id": call.run_id, "revision": view["revision"], **view["binding"]},
        len(view["events"]) + 1)
    _append(view["_cursor"], event)
    try:
        _write_transactions(call, view, {"kind": "conflict", "events": [event]})
    except SnapshotCapacityExceeded:
        raise StateConflict("suppressed") from None
    raise StateConflict(event["event_ref"])
