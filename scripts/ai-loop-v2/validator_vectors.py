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
# Check version drift against the merge base and current base tip.
import json
from pathlib import Path
import re as regex
import subprocess
import sys

import run_event as re

PATH = Path(__file__).with_name("validator_vectors.json")


def check_version(base, current):
    before = base["vectors"]
    after = current["vectors"]
    if before.keys() - after.keys():
        raise ValueError("missing golden vector")
    previous = int(base["validator_ref"].split("/")[1])
    version = int(current["validator_ref"].split("/")[1])
    if version < previous:
        raise ValueError("validator version rollback")
    if version == previous:
        if any(after[k] != v for k, v in before.items()):
            raise ValueError("changed golden vector without a validator bump")


def check():
    current = json.loads(PATH.read_text(encoding="utf-8"))
    if not regex.fullmatch(r"run-event-validator/[1-9][0-9]{0,5}", re.VALIDATOR_REF):
        raise ValueError("invalid validator version")
    if not current["vectors"]:
        raise ValueError("empty golden suite")
    if current["validator_ref"] != re.VALIDATOR_REF:
        raise ValueError("validator version mismatch")
    for name, vector in current["vectors"].items():
        event = vector["event"]
        if (re.canonical_bytes(event).hex() != vector["canonical_hex"]
                or re.digest(event) != vector["digest"]):
            raise ValueError("encoding drift: " + name)
        for fn in (re.validate_stream, lambda items: re.resume_stream(items, verified_prefix=0)):
            try:
                fn([event])
                accepted = True
            except re.EventContractError:
                accepted = False
            if accepted is not vector["accepted"]:
                raise ValueError("acceptance drift: " + name)
    return current


def historical_vectors(commit):
    if not regex.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError("expected full merge-base SHA")
    # ls-tree succeeds with no output only for a missing path. Git errors must fail CI.
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=PATH.parent)

    if git("ls-tree", commit, "--", PATH.name):
        return json.loads(git("show", f"{commit}:./{PATH.name}"))
    if b"VALIDATOR_REF" in git("show", f"{commit}:./run_event.py"):
        raise ValueError("missing historical vectors for an existing validator")
    return None


def check_history(history, current):
    # A merge commit inherits the base branch's validator bump. Check that
    # branch as well, so its bump cannot mask a change introduced by the PR.
    if history:
        for previous in history:
            check_version(previous, current)
    elif current["validator_ref"] != "run-event-validator/1":
        raise ValueError("initial vector set must start at version 1")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("expected a merge-base commit")
    history = [historical_vectors(sha) for sha in dict.fromkeys(sys.argv[1:])]
    check_history([item for item in history if item is not None], check())
