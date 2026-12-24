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
# Offline Delivery spec companion, never a verifier or decision input.
# Run python3 -m unittest test_integration_shadow in this directory.
# Git >=2.38. Use only disposable trusted clones: merge-tree writes objects.
import copy
import json
import pathlib
import re
import subprocess
import tempfile
import unittest

from delivery_runtime import run_spec_fixture


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True,
        text=True, timeout=10,
    ).stdout.strip()


def valid(binding):
    if not isinstance(binding, dict) or binding.keys() != {"base", "head", "tree", "artifact"}:
        return False
    if not all(isinstance(value, str) for value in binding.values()):
        return False
    return (bool(re.fullmatch("sha256:[0-9a-f]{64}", binding["artifact"]))
            and all(re.fullmatch("[0-9a-f]{40}", binding[k]) for k in ("base", "head", "tree")))


def snapshot(repo, base, head, delivery):
    """Trusted SHA-1 commit IDs only. Caller associates the run with its checkout."""
    try:
        artifact = delivery["events"][-1]["payload"]["decision"]["artifact_ref"]
        for oid in (base, head):
            if not re.fullmatch("[0-9a-f]{40}", oid) or git(repo, "cat-file", "-t", oid) != "commit":
                return None
        tree = git(repo, "merge-tree", "--write-tree", base, head)
        binding = dict(base=base, head=head, tree=tree, artifact=artifact)
        return binding if valid(binding) else None
    except (OSError, subprocess.SubprocessError, LookupError, TypeError, ValueError):
        return None


def observe(recorded, repo, base, head, delivery):
    """No assertion of provenance, approval or test success."""
    if not valid(recorded):
        return "unknown"
    current = snapshot(repo, base, head, delivery)
    if current is None:
        return "unknown"
    return "same" if current == recorded else "changed"


class IntegrationShadow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = pathlib.Path(tmp.name)
        git(self.repo, "init", "-q", "--object-format=sha1", "-b", "main")
        for key, value in (("user.name", "Fixture"), ("user.email", "test@example.invalid"),
                           ("commit.gpgsign", "false")):
            git(self.repo, "config", key, value)
        self.base = self.commit("config", "initial")
        git(self.repo, "switch", "-qc", "topic")
        self.head = self.commit("config", "topic")
        git(self.repo, "switch", "-q", "main")

    def commit(self, name, value):
        (self.repo / name).write_text(value)
        git(self.repo, "add", name)
        git(self.repo, "commit", "--allow-empty", "-qm", value)
        return git(self.repo, "rev-parse", "HEAD")

    def replay(self, scenario):
        root = pathlib.Path(__file__).resolve().parents[2]
        path = root / "tests/fixtures/ai-loop-v2/delivery" / (scenario + ".json")
        with tempfile.TemporaryDirectory() as tmp:
            return run_spec_fixture(json.loads(path.read_text()), tmp)

    def test_base_drift_and_conflict(self):
        result = self.replay("repair-convergence")
        original = copy.deepcopy(result)
        saved = snapshot(self.repo, self.base, self.head, result)
        def check(base):
            return observe(saved, self.repo, base, self.head, result)

        self.assertEqual(check(self.base), "same")
        empty = self.commit("config", "initial")
        self.assertEqual(snapshot(self.repo, empty, self.head, result)["tree"], saved["tree"])
        self.assertEqual(check(empty), "changed")
        updated = self.commit("other", "update")
        self.assertNotEqual(snapshot(self.repo, updated, self.head, result)["tree"], saved["tree"])
        self.assertEqual(check(updated), "changed")
        self.assertEqual(check(self.commit("config", "conflict")), "unknown")
        self.assertEqual(check("0" * 40), "unknown")
        self.assertEqual(result, original)
        self.assertEqual(result["projection"]["outcome"], "MERGE_READY")

    def test_stopped_delivery(self):
        result = self.replay("no-progress-stop")
        args = (self.repo, self.base, self.head, result)
        saved = snapshot(*args)
        self.assertEqual(observe(saved, *args), "same")
        for key in saved:
            with self.subTest(key=key):
                self.assertEqual(observe({**saved, key: ""}, *args), "unknown")
                value = saved[key][:-1] + ("1" if saved[key][-1] == "0" else "0")
                self.assertEqual(observe({**saved, key: value}, *args), "changed")
        self.assertEqual(observe(saved, *args[:-1], {}), "unknown")
        self.assertNotEqual(result["projection"]["outcome"], "MERGE_READY")
