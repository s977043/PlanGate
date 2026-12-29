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

__doc__ = """test_pre_pr_check.py — pre_pr_check.py（TASK-1733 PR-3）の unittest。

実行: python3 scripts/ai-loop/test_pre_pr_check.py

git は `gh_exec.run_git` を差し替える。実際の git での確認は
tests/extras/ta-126-ai-loop-pre-pr-check.sh が行う。
"""

import contextlib
import io
import json
import os
import pathlib
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import arbiter  # noqa: E402
import gh_exec  # noqa: E402
import pre_pr_check  # noqa: E402

BASE = "b" * 40
HEAD = "a" * 40
OLD = "c" * 40
LOCAL = "d" * 40  # 未 push の commit があるローカルの main
LOCAL_REFS = ("main", "heads/main", "refs/heads/main", LOCAL[:10])


def quoted(names):
    """core.quotePath=true の git と同じ形で一覧を返す。"""
    lines = []
    for name in names:
        raw = "".join(chr(b) if 32 <= b < 127 and b not in (34, 92) else f"\\{b:03o}"
                      for b in name.encode("utf-8"))
        lines.append((raw if raw == name else f'"{raw}"') + "\n")
    return "".join(lines)


class FakeGit:
    """run_git の代わり。実物と同じ allowlist を通してから、決めた値を返す。"""

    def __init__(self):
        self.inside = "true"
        self.merge_base = BASE
        self.changed = ["src/a.py"]
        self.since = {}
        self.status = ""
        self.fail = None

    def __call__(self, args, *, cwd=None):
        gh_exec.authorize_git(args)
        out = self._answer(list(args))
        if out is None or self.fail == args[0]:
            return types.SimpleNamespace(returncode=128, stdout="", stderr="fatal: fake")
        return types.SimpleNamespace(returncode=0, stdout=out, stderr="")

    def _answer(self, args):
        if args == ["rev-parse", "--is-inside-work-tree"]:
            return self.inside + "\n"
        if args == ["rev-parse", "--verify", "HEAD"]:
            return HEAD + "\n"
        if args == ["rev-parse", "--verify", "refs/remotes/origin/main"]:
            return OLD + "\n"
        if args[:2] == ["rev-parse", "--verify"] and args[2] in LOCAL_REFS:
            return LOCAL + "\n"
        if args == ["merge-base", OLD, HEAD]:
            return self.merge_base + "\n"
        if args == ["merge-base", LOCAL, HEAD]:
            return LOCAL + "\n"
        if args[:2] == ["diff", "--name-only"] and args[2] in (self.merge_base, LOCAL):
            return quoted(self.changed)
        if args[:2] == ["diff", "--name-only"] and args[3:] == [HEAD]:
            names = self.since.get(args[2])
            return None if names is None else quoted(names)
        if args == ["status", "--porcelain"]:
            return self.status
        return None


class PrePrCheckTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.root = pathlib.Path(tmp.name) / "repo"
        (self.root / ".git").mkdir(parents=True)
        (self.root / "plan.md").write_text("plan", encoding="utf-8")
        os.chdir(self.root)

        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        self.git = FakeGit()
        patcher = mock.patch.object(gh_exec, "run_git", self.git)
        patcher.start()
        self.addCleanup(patcher.stop)

        entry = {"reason": "理由", "source": "plan.md"}
        self.record = {
            "decision": "AUTO_APPROVED",
            "policy_ref": "auto-approve-lite-clean@v5",
            "target_sha": BASE[:7],
            "changed_files": ["src/a.py"],
            "declarations": {
                "no_new_design": dict(entry),
                "follows_pattern": dict(entry),
                "reversible": dict(entry),
                "c1": dict(entry),
                "sensitive_change": False,
            },
        }
        self.grader = f"head_sha: {HEAD}\nverdict: pass\nfailed_criteria: なし\n"
        self.review = f"head_sha: {HEAD}\nverdict: PASS\n"

    def run_check(self, *extra):
        outside = self.root.parent
        (outside / "record.json").write_text(json.dumps(self.record), encoding="utf-8")
        for name, text in (("grader.md", self.grader), ("review.md", self.review)):
            if text is not None:
                (outside / name).write_text(text, encoding="utf-8")
        return self.run_main(
            "--record", str(outside / "record.json"),
            "--grader", str(outside / "grader.md"),
            "--self-review", str(outside / "review.md"), *extra)

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = pre_pr_check.main(list(argv))
            except SystemExit as exc:
                rc = exc.code
        return rc, out.getvalue(), err.getvalue()

    def assert_ok(self, *extra):
        rc, out, err = self.run_check(*extra)
        self.assertEqual(rc, 0, err)
        return out

    def assert_unmet(self, *needles, extra=()):
        rc, _out, err = self.run_check(*extra)
        self.assertEqual(rc, 2, err)
        for needle in needles:
            self.assertIn(needle, err)
        return err

    def assert_error(self, needle, *extra):
        rc, _out, err = self.run_check(*extra)
        self.assertEqual(rc, 1, err)
        self.assertIn(needle, err)


class HappyPathTests(PrePrCheckTestCase):
    def test_all_conditions_met(self):
        self.assert_ok()

    def test_records_are_excluded_and_listed(self):
        records = [
            "docs/working/TASK-0001/evidence/grader-1.md",
            "docs/working/TASK-0001/evidence/記録.md",
            "docs/working/ai-loop-runs/20260101T000000Z-aaaaaaa.json",
            *(f"docs/working/TASK-0001/evidence/log.{suffix}"
              for suffix in ("jsonl", "txt", "log", "csv", "patch", "diff", "png", "jpg")),
        ]
        self.git.changed += records
        out = self.assert_ok()
        for path in records:
            self.assertIn(path, out)
        self.assertNotIn("src/a.py", out)

    def test_undeclared_task_documents_are_listed_separately(self):
        documents = [f"docs/working/TASK-0001/{name}"
                     for name in ("plan.md", "Pbi-Input.md", "todo.md", "test-cases.md")]
        self.git.changed += [*documents, "docs/working/TASK-0001/status.md"]
        records, _, listed = self.assert_ok().partition("宣言外の TASK 文書: 4 件")
        self.assertIn("status.md", records)
        for path in documents:
            self.assertIn(path, listed)
            self.assertNotIn(path, records)
        self.git.changed = ["src/a.py", "work/plan.md"]
        self.assertIn("宣言外の TASK 文書: 1 件", self.assert_ok("--records", "work"))

    def test_evidence_followed_by_record_only_commit(self):
        self.grader = self.grader.replace(HEAD, OLD)
        self.review = self.review.replace(HEAD, OLD)
        self.git.since[OLD] = ["docs/working/ai-loop-runs/grader.md"]
        self.assert_ok()

    def test_same_content_without_diff_is_not_stale(self):
        self.grader = self.grader.replace(HEAD, OLD)
        self.git.since[OLD] = []
        self.assert_ok()

    def test_quoted_file_names(self):
        for name in ("docs/設計 メモ.md", 'docs/a"b.md', "docs/a\\101.md", "docs/a\tb.md"):
            with self.subTest(name=name):
                self.git.changed = [name]
                self.record["changed_files"] = [f"./{name}"]
                self.assert_ok()

    def test_unquote_named_escapes(self):
        self.assertEqual(pre_pr_check.unquote(r'"a\tb\"\\c\n"'), 'a\tb"\\c\n')

    def test_base_forms(self):
        for base in ("origin/main", "refs/remotes/origin/main", OLD):
            with self.subTest(base=base):
                self.assert_ok("--base", base)

    def test_additional_records_path(self):
        self.git.changed.append("work/runs/grader.md")
        self.assert_unmet("work/runs/grader.md")
        self.assert_ok("--records", "work/runs/")
        self.assert_ok("--records", "work/runs/grader.md")
        self.assert_unmet("work/runs/grader.md", extra=("--records", "work/run"))

    def test_untracked_files_do_not_block(self):
        self.git.status = "?? note.md\n"
        self.assert_ok()

    def test_record_only_diff_is_reported(self):
        self.assertNotIn("注意", self.assert_ok())
        self.git.changed = ["docs/working/ai-loop-runs/grader.md", "docs/working/TASK-0001/plan.md"]
        self.assertIn("実装の commit 漏れ", self.assert_ok())

    def test_git_config_is_pinned_and_appended(self):
        os.environ["GIT_CONFIG_COUNT"] = "1"
        os.environ["GIT_CONFIG_KEY_0"] = "safe.directory"
        os.environ["GIT_CONFIG_VALUE_0"] = "*"
        os.environ["GIT_CONFIG_PARAMETERS"] = "'diff.renames'='true'"
        (self.root / ".gitmodules").write_text(
            '\ufeff[submodule "libs/a b"]\n\tpath = x\n\tignore = all\n'
            '[Submodule  "q\\"x"] # "]\n\tpath = y\n', encoding="utf-8")
        self.assert_ok()
        self.assertNotIn("GIT_CONFIG_PARAMETERS", os.environ)
        count = int(os.environ["GIT_CONFIG_COUNT"])
        config = {os.environ[f"GIT_CONFIG_KEY_{i}"]: os.environ[f"GIT_CONFIG_VALUE_{i}"]
                  for i in range(count)}
        self.assertEqual(config, {
            "safe.directory": "*",
            "diff.renames": "false",
            "core.quotePath": "true",
            "diff.ignoreSubmodules": "untracked",
            "submodule.libs/a b.ignore": "untracked",
            'submodule.q"x.ignore': "untracked",
        })

    def test_unreadable_submodule_section(self):
        (self.root / ".gitmodules").write_text("[submodule.lib]\n\tignore = all\n", encoding="utf-8")
        self.assert_error(".gitmodules")


class RecordTests(PrePrCheckTestCase):
    def test_constants_match_arbiter(self):
        self.assertEqual(pre_pr_check.POLICY_REF, arbiter.POLICY_REF)
        self.assertEqual(pre_pr_check.DECLARATION_KEYS, arbiter.DECLARATION_ITEMS)

    def test_decision(self):
        for decision in ("HUMAN_ESCALATED", "BLOCKED", None):
            with self.subTest(decision=decision):
                self.record["decision"] = decision
                self.assert_unmet("decision")

    def test_policy_ref(self):
        for ref in ("auto-approve-lite-clean@v4", None):
            with self.subTest(ref=ref):
                self.record["policy_ref"] = ref
                self.assert_unmet("policy_ref")

    def test_target_sha(self):
        for sha in (OLD, BASE[:6], HEAD, BASE + "b", "", None, 1234567):
            with self.subTest(sha=sha):
                self.record["target_sha"] = sha
                self.assert_unmet("target_sha")

    def test_base_was_merged_after_arbitration(self):
        self.git.merge_base = "d" * 40
        self.assert_unmet("target_sha")

    def test_changed_files_shape(self):
        for value in ([], None, "src/a.py", [1], [""]):
            with self.subTest(value=value):
                self.record["changed_files"] = value
                self.assert_unmet("changed_files")

    def test_empty_changed_files_with_record_only_diff(self):
        self.git.changed = ["docs/working/ai-loop-runs/grader.md"]
        self.record["changed_files"] = []
        self.assert_unmet("changed_files")

    def test_source(self):
        (self.root.parent / "outside.md").write_text("x", encoding="utf-8")
        outside = str(self.root.parent / "outside.md")
        for source in ("missing.md", "../outside.md", outside, ".", "", None, "a\0b", "x" * 5000):
            with self.subTest(source=source):
                self.record["declarations"]["c1"]["source"] = source
                self.assert_unmet("declarations.c1.source")

    def test_source_symlink_to_outside(self):
        (self.root.parent / "outside.md").write_text("x", encoding="utf-8")
        (self.root / "link.md").symlink_to(self.root.parent / "outside.md")
        self.record["declarations"]["c1"]["source"] = "link.md"
        self.assert_unmet("declarations.c1.source")

    def test_every_declaration_is_checked(self):
        for name in ("no_new_design", "follows_pattern", "reversible", "c1"):
            with self.subTest(name=name):
                saved = self.record["declarations"].pop(name)
                self.assert_unmet(f"declarations.{name}.source")
                self.record["declarations"][name] = saved
        self.record["declarations"] = None
        self.assert_unmet("declarations.c1.source")


class DiffTests(PrePrCheckTestCase):
    def test_empty_diff(self):
        self.git.changed = []
        self.assert_unmet("差分が空")

    def test_undeclared_file(self):
        self.git.changed.append("src/b.py")
        self.assert_unmet("src/b.py")

    def test_files_that_are_not_records(self):
        for path in (
            "docs/plan.md",
            "docs/working/TASK-0001/approvals/plan.md",
            "docs/working/TASK-0001/approvals/c3.json",
            "docs/working/TASK-0001/evidence/approvals/c3.json",
            "docs/working/TASK-0001/evidence/check.py",
            "docs/working/TASK-0001/evidence/run.sh",
            "docs/working/ai-loop-runs/config.yml",
            "docs/working/ai-loop-runs/Makefile",
            "docs/working/README.md",
            "docs/working/templates/handoff.md",
            "x/docs/working/ai-loop-runs/a.md",
        ):
            with self.subTest(path=path):
                self.git.changed = ["src/a.py", path]
                self.assert_unmet(path)

    def test_same_limits_apply_to_additional_records(self):
        for path in ("work/approvals/c3.json", "work/a.py"):
            with self.subTest(path=path):
                self.git.changed = ["src/a.py", path]
                self.assert_unmet(path, extra=("--records", "work"))

    def test_uncommitted_tracked_change(self):
        for status in (" M src/a.py\n", "M  src/a.py\n", "?? x\n D src/a.py\n"):
            with self.subTest(status=status):
                self.git.status = status
                self.assert_unmet("未 commit", "src/a.py")

    def test_all_reasons_are_printed(self):
        self.record["decision"] = "BLOCKED"
        self.record["target_sha"] = OLD
        self.git.changed = []
        self.grader = None
        self.review = self.review.replace("PASS", "FAIL")
        self.assert_unmet("decision", "target_sha", "差分が空", "grader", "セルフレビュー")


class EvidenceTests(PrePrCheckTestCase):
    def assert_both_unmet(self, transform, *needles):
        grader, review = self.grader, self.review
        self.grader = transform(grader)
        self.assert_unmet("grader", *needles)
        self.grader, self.review = grader, transform(review)
        self.assert_unmet("セルフレビュー", *needles)
        self.review = review

    def test_missing_file(self):
        self.grader = None
        self.assert_unmet("grader の証跡を読めない")

    def test_missing_self_review(self):
        self.review = None
        self.assert_unmet("セルフレビューの証跡を読めない")

    def test_unrelated_file(self):
        self.assert_both_unmet(lambda _t: "# README\n", "head_sha", "verdict")

    def test_binary_file(self):
        self.run_check()
        grader = self.root.parent / "grader.md"
        grader.write_bytes(b"\xff\xfe\x00")
        self.grader = None
        self.assert_unmet("grader")

    def test_stale_sha(self):
        self.git.since[OLD] = ["docs/working/ai-loop-runs/a.md", "src/a.py"]
        self.assert_both_unmet(lambda t: t.replace(HEAD, OLD), "src/a.py")

    def test_task_document_changed_after_evidence(self):
        for name in ("plan.md", "pbi-input.md", "todo.md", "test-cases.md"):
            with self.subTest(name=name):
                self.git.since[OLD] = [f"docs/working/TASK-0001/{name}"]
                self.assert_both_unmet(lambda t: t.replace(HEAD, OLD), name)

    def test_declared_file_is_not_a_record(self):
        target = "docs/working/ai-loop-runs/target.md"
        self.git.changed = [target]
        self.record["changed_files"] = [target]
        self.assertNotIn(target, self.assert_ok())
        self.git.since[OLD] = [target]
        self.assert_both_unmet(lambda t: t.replace(HEAD, OLD), target)

    def test_unknown_sha(self):
        self.assert_both_unmet(lambda t: t.replace(HEAD, "e" * 40), "e" * 40)

    def test_short_or_duplicated_sha(self):
        self.git.since[HEAD[:7]] = []
        self.assert_both_unmet(lambda t: t.replace(HEAD, HEAD[:7]), "head_sha")
        self.assert_both_unmet(lambda t: t + f"head_sha: {OLD}\n", "head_sha")

    def test_wrong_verdict(self):
        self.grader = self.grader.replace("pass", "fail")
        self.assert_unmet("grader", "verdict")
        self.grader = self.grader.replace("fail", "pass | fail")
        self.assert_unmet("grader", "verdict")

    def test_verdicts_are_not_interchangeable(self):
        self.grader, self.review = self.review, self.grader
        self.assert_unmet("grader", "セルフレビュー")

    def test_two_verdicts(self):
        self.assert_both_unmet(lambda t: t + "verdict: fail\n", "verdict")
        self.assert_both_unmet(lambda t: t + "  Verdict : FAIL\n", "verdict")

    def test_quoted_verdict_is_not_counted(self):
        self.grader += "> verdict: fail\n+verdict: fail\n"
        self.assert_ok()

    def test_crlf_and_bom(self):
        self.grader = "\ufeff" + self.grader.replace("\n", "\r\n")
        self.assert_ok()


class ErrorTests(PrePrCheckTestCase):
    def test_record_is_not_json(self):
        record = self.root.parent / "broken.json"
        for data in (b"not json", b"\xff\xfe", b"[]"):
            with self.subTest(data=data):
                record.write_bytes(data)
                self.assert_error("record", "--record", str(record))
        self.assert_error("record", "--record", str(self.root / "missing.json"))

    def test_not_at_repository_root(self):
        (self.root / "sub").mkdir()
        os.chdir(self.root / "sub")
        self.assert_error("直下")

    def test_inside_git_directory(self):
        self.git.inside = "false"
        self.assert_error("直下")

    def test_git_failure(self):
        for command in ("rev-parse", "merge-base", "diff", "status"):
            with self.subTest(command=command):
                self.git.fail = command
                self.assert_error("git")

    def test_git_cannot_run(self):
        for exc in (OSError("no git"), UnicodeDecodeError("utf-8", b"\xff", 0, 1, "x")):
            with self.subTest(exc=exc), mock.patch.object(gh_exec, "run_git", side_effect=exc):
                self.assert_error("git")

    def test_local_base_is_rejected(self):
        self.record["target_sha"] = LOCAL
        for base in LOCAL_REFS:
            with self.subTest(base=base):
                self.assert_error("追跡枝", "--base", base)

    def test_base_is_rejected_by_allowlist(self):
        for base in ("--output=x", "origin/v2+next"):
            with self.subTest(base=base):
                self.assert_error("40 桁の SHA", f"--base={base}")

    def test_unsafe_records_path(self):
        for path in (".", "", "/", "..", "docs/..", "../x", str(self.root)):
            with self.subTest(path=path):
                self.assert_error("--records", f"--records={path}")

    def test_usage_error_is_exit_1(self):
        for argv in ((), ("--record", "x"), ("--unknown",),
                     ("--record", "x", "--grad", "x", "--self-review", "x")):
            with self.subTest(argv=argv):
                rc, _out, err = self.run_main(*argv)
                self.assertEqual(rc, 1)
                self.assertIn("使い方の誤り", err)


if __name__ == "__main__":
    unittest.main()
