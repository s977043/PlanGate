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

__doc__ = """test_arbiter.py — arbiter.py の unittest カバレッジ（外部依存なし）。

実行: python3 scripts/ai-loop/test_arbiter.py
"""

import contextlib
import fnmatch
import io
import json
import os
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import arbiter  # noqa: E402

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
# ho-paths.md の配置は「リポジトリ本体（docs/ai/ai-loop/）」「配布 skill の
# bundled resources（scripts/ の隣の references/）」の 2 通りがある（issue #771
# rework）。候補を順に探索し、最初に存在したものを使う。
_HO_PATHS_CANDIDATES = (
    REPO_ROOT / "docs" / "ai" / "ai-loop" / "ho-paths.md",
    pathlib.Path(__file__).resolve().parent.parent / "references" / "ho-paths.md",
)
HO_PATHS_MD = next((p for p in _HO_PATHS_CANDIDATES if p.exists()), _HO_PATHS_CANDIDATES[0])


def _valid_declarations():
    items = ("no_new_design", "follows_pattern", "reversible", "c1")
    declarations = {
        item: {"reason": f"{item} の理由", "source": "docs/working/TASK-9999/plan.md"} for item in items
    }
    declarations["sensitive_change"] = False
    return declarations


def _base_input(**overrides):
    data = {
        "changed_files": ["docs/workflows/ai-loop/decision-table.md"],
        "allowed_paths": ["docs/workflows/ai-loop/**"],
        "lite": {
            "size_ok": True,
            "no_new_design": True,
            "follows_pattern": True,
            "reversible": True,
        },
        "class": "no-merge",
        "verdicts": {
            "model_a": "approve",
            "model_b": "approve",
            "reject_category": None,
            "model_c": None,
            "model_d": None,
        },
        "target_sha": "abc1234",
        # #780 Slice B: priority 1.7（plan-quality gate）を既定で満たしておく。
        # これにより priority 2 以降の裁定を検証する既存 characterization test
        # 群は、gates 未対応時代の裁定と同一の結果を維持する（gates 完備は
        # escalate を追加しないための前提条件・後方互換のための既定値）。
        "gates": {"c1": "PASS", "breakdown": "pass"},
        "declarations": _valid_declarations(),
    }
    data.update(overrides)
    return data


class BoundaryCheckTests(unittest.TestCase):
    """docs/ai/ai-loop/ho-paths.md の 28 パターンの判定ケース。"""

    def test_bin_plangate(self):
        boundary, matched = arbiter.boundary_check(["bin/plangate"])
        self.assertEqual(boundary, "touches-HO")
        self.assertEqual(matched[0]["classification"], "HO-core")

    def test_scripts_hooks(self):
        boundary, _ = arbiter.boundary_check(["scripts/hooks/check-plan-hash.sh"])
        self.assertEqual(boundary, "touches-HO")

    def test_scripts_hooks_nested(self):
        boundary, _ = arbiter.boundary_check(["scripts/hooks/sub/nested.sh"])
        self.assertEqual(boundary, "touches-HO")

    def test_schemas(self):
        boundary, _ = arbiter.boundary_check(["schemas/plan.schema.json"])
        self.assertEqual(boundary, "touches-HO")

    def test_claude_rules_md(self):
        boundary, _ = arbiter.boundary_check([".claude/rules/mode-classification.md"])
        self.assertEqual(boundary, "touches-HO")

    def test_claude_settings_star_json(self):
        boundary, _ = arbiter.boundary_check([".claude/settings.json"])
        self.assertEqual(boundary, "touches-HO")

    def test_claude_settings_local_json(self):
        boundary, _ = arbiter.boundary_check([".claude/settings.local.json"])
        self.assertEqual(boundary, "touches-HO")

    def test_claude_md(self):
        boundary, _ = arbiter.boundary_check(["CLAUDE.md"])
        self.assertEqual(boundary, "touches-HO")

    def test_agents_md(self):
        boundary, _ = arbiter.boundary_check(["AGENTS.md"])
        self.assertEqual(boundary, "touches-HO")

    def test_core_contract_md(self):
        boundary, _ = arbiter.boundary_check(["docs/ai/core-contract.md"])
        self.assertEqual(boundary, "touches-HO")

    def test_docs_ai_top_level_md(self):
        boundary, _ = arbiter.boundary_check(["docs/ai/metrics.md"])
        self.assertEqual(boundary, "touches-HO")

    def test_docs_ai_ai_loop_excluded(self):
        """docs/ai/ai-loop/ 配下は docs/ai/*.md（トップレベル）の対象外。"""
        boundary, _ = arbiter.boundary_check(["docs/ai/ai-loop/concept.md"])
        self.assertEqual(boundary, "clean")

    def test_ho_paths_md_itself(self):
        """HO 境界定義ファイル自体の変更は touches-HO（自己改変防止 / #808 consensus）。"""
        boundary, matched = arbiter.boundary_check(["docs/ai/ai-loop/ho-paths.md"])
        self.assertEqual(boundary, "touches-HO")
        self.assertEqual(matched[0]["classification"], "HO-contract")

    def test_github_workflows_yml(self):
        boundary, _ = arbiter.boundary_check([".github/workflows/ci.yml"])
        self.assertEqual(boundary, "touches-HO")

    def test_approvals_json_deep_path(self):
        """**/approvals/*.json は深いネストのパスにもマッチする（正本の既知バグ修正確認）。"""
        boundary, _ = arbiter.boundary_check(["docs/working/TASK-0123/approvals/c3.json"])
        self.assertEqual(boundary, "touches-HO")

    def test_claude_commands_md(self):
        boundary, _ = arbiter.boundary_check([".claude/commands/plan.md"])
        self.assertEqual(boundary, "touches-HO")

    def test_claude_agents_md(self):
        boundary, _ = arbiter.boundary_check([".claude/agents/orchestrator.md"])
        self.assertEqual(boundary, "touches-HO")

    def test_claude_settings_example_json(self):
        boundary, _ = arbiter.boundary_check([".claude/settings.example.json"])
        self.assertEqual(boundary, "touches-HO")

    def test_github_workflows_yaml(self):
        boundary, _ = arbiter.boundary_check([".github/workflows/ci.yaml"])
        self.assertEqual(boundary, "touches-HO")

    def test_plugin_plangate(self):
        # #842 B'案: plugin/plangate/** は 2 分される。同期元を持たない独自実体
        # （scripts/** / hooks/** / **/agents/*.yaml / .claude-plugin/**）は
        # HO-plugin-dist として touches-HO。sync が生成する派生成果物は clean
        # （正規 sync を阻害しない。整合は sync-plugin-plangate.yml の
        # PR drift check → 同期 PR → C-4 で担保）。
        for dist_path in [
            "plugin/plangate/scripts/install-plangate-skills.sh",
            "plugin/plangate/hooks/hook.sh",
            "plugin/plangate/skills/x/agents/openai.yaml",
            "plugin/plangate/.claude-plugin/plugin.json",
        ]:
            boundary, _ = arbiter.boundary_check([dist_path])
            self.assertEqual(boundary, "touches-HO", dist_path)
        for derived_path in [
            "plugin/plangate/index.js",
            "plugin/plangate/skills/ai-loop-cycle/references/ho-paths.md",
        ]:
            boundary, matched = arbiter.boundary_check([derived_path])
            self.assertEqual(boundary, "clean", derived_path)
            self.assertEqual(matched, [])

    def test_clean_path(self):
        boundary, matched = arbiter.boundary_check(["scripts/ai-loop/arbiter.py"])
        self.assertEqual(boundary, "clean")
        self.assertEqual(matched, [])

    # #1722: #1226 で EH-3 の HO 対象に加えた 5 パターン（TC-01〜TC-05）
    def _assert_ho(self, path, classification):
        boundary, matched = arbiter.boundary_check([path])
        self.assertEqual(boundary, "touches-HO", path)
        self.assertEqual(matched[0]["classification"], classification, path)

    def test_tc01_codex_hooks_json(self):
        self._assert_ho(".codex/hooks.json", "HO-settings")

    def test_tc02_cursor_hooks_json(self):
        self._assert_ho(".cursor/hooks.json", "HO-settings")

    def test_tc03_codex_hooks_sh(self):
        self._assert_ho(".codex/hooks/eh-bridge.sh", "HO-hook")

    def test_tc04_cursor_hooks_sh(self):
        self._assert_ho(".cursor/hooks/plangate-eh1-plan.sh", "HO-hook")

    def test_tc05_check_approval_token_write(self):
        self._assert_ho("scripts/check-approval-token-write.sh", "HO-hook")

    def test_tc07_nested_paths_match_like_eh3(self):
        # EH-3 の case の `*` は `/` をまたぐ。arbiter 側は `**/*` で同じ範囲を表す
        for path in [
            ".codex/hooks/a/b.sh",
            ".cursor/hooks/a/b/c.sh",
            ".claude/commands/a/x.md",
            ".claude/agents/a/b/x.md",
        ]:
            boundary, _ = arbiter.boundary_check([path])
            self.assertEqual(boundary, "touches-HO", path)

    def test_tc08_neighbours_stay_clean(self):
        for path in [
            ".codex/agents/x.toml",
            ".codex/config.toml",
            ".codex/hooks/x.py",
            "scripts/check-approval-token-write.sh.bak",
            "scripts/ai-loop/arbiter.py",
        ]:
            boundary, matched = arbiter.boundary_check([path])
            self.assertEqual(boundary, "clean", path)
            self.assertEqual(matched, [], path)

    def test_dot_slash_prefix_matches_new_pattern(self):
        boundary, matched = arbiter.boundary_check(["./.codex/hooks/eh-bridge.sh"])
        self.assertEqual(boundary, "touches-HO")
        self.assertEqual(matched[0]["pattern"], ".codex/hooks/**/*.sh")
        self.assertEqual(matched[0]["classification"], "HO-hook")

    def test_dotdot_is_unsafe_path_regardless_of_patterns(self):
        boundary, matched = arbiter.boundary_check([".codex/hooks/../hooks/eh-bridge.sh"])
        self.assertEqual(boundary, "touches-HO")
        self.assertTrue(matched[0]["classification"].startswith("unsafe-path"))

    def test_ho_pattern_drift_against_source_of_truth(self):
        """実行時パースされた全パターンが ho-paths.md 本文に存在することを検証する（#809）。

        #809 により HO_PATTERNS ハードコード定数は廃止され、ho-paths.md 本文を
        実行時にパースする方式へ変更された。ドリフトは構造的に発生しなくなるが、
        パーサの抽出内容が本文の記述と食い違っていないこと（例: 注釈括弧の
        誤混入）を継続して検証する。
        """
        self.assertTrue(HO_PATHS_MD.exists(), f"正本ファイルが見つかりません: {HO_PATHS_MD}")
        content = HO_PATHS_MD.read_text(encoding="utf-8")
        patterns, source, _searched = arbiter.resolve_ho_patterns()
        self.assertIsNotNone(source, "ho-paths.md の実行時解決に失敗しました")
        self.assertGreaterEqual(len(patterns), 28, f"パース件数が想定を下回ります: {len(patterns)}")
        missing = [pattern for pattern, _classification in patterns if pattern not in content]
        self.assertEqual(
            missing,
            [],
            f"パースされたパターンが ho-paths.md 本文に見当たりません: {missing}",
        )


class LiteCheckTests(unittest.TestCase):
    def test_all_true(self):
        self.assertTrue(
            arbiter.lite_check(
                {"size_ok": True, "no_new_design": True, "follows_pattern": True, "reversible": True}
            )
        )

    def test_one_false(self):
        self.assertFalse(
            arbiter.lite_check(
                {"size_ok": True, "no_new_design": True, "follows_pattern": True, "reversible": False}
            )
        )

    def test_missing_key(self):
        """AC-8 安全側: キー欠落は false。"""
        self.assertFalse(arbiter.lite_check({"size_ok": True, "no_new_design": True, "follows_pattern": True}))

    def test_null_value(self):
        """AC-8 安全側: null は false。"""
        self.assertFalse(
            arbiter.lite_check(
                {"size_ok": True, "no_new_design": True, "follows_pattern": True, "reversible": None}
            )
        )

    def test_non_bool_value(self):
        """AC-8 安全側: 非 bool（例: 1）は false。"""
        self.assertFalse(
            arbiter.lite_check({"size_ok": True, "no_new_design": True, "follows_pattern": True, "reversible": 1})
        )

    def test_not_a_dict(self):
        self.assertFalse(arbiter.lite_check(None))
        self.assertFalse(arbiter.lite_check("not-a-dict"))


class SeverityClassificationTests(unittest.TestCase):
    def test_critical_categories(self):
        for category in ("ho_path_contact", "permission", "irreversible", "security_break"):
            with self.subTest(category=category):
                self.assertEqual(arbiter.classify_severity(category), "critical")

    def test_major_categories(self):
        for category in ("public_api", "data_integrity", "migration", "auth_change"):
            with self.subTest(category=category):
                self.assertEqual(arbiter.classify_severity(category), "major")

    def test_minor_categories(self):
        for category in ("logic", "performance", "test_shortage"):
            with self.subTest(category=category):
                self.assertEqual(arbiter.classify_severity(category), "minor")

    def test_low_categories(self):
        for category in ("documentation", "format", "naming"):
            with self.subTest(category=category):
                self.assertEqual(arbiter.classify_severity(category), "low")

    def test_unknown_category_defaults_to_critical(self):
        self.assertEqual(arbiter.classify_severity("some_unrecognized_category"), "critical")

    def test_null_category_defaults_to_critical(self):
        self.assertEqual(arbiter.classify_severity(None), "critical")


class DecisionTablePriorityTests(unittest.TestCase):
    """decision-table.md §3 priority 1〜6 の全行をカバーする。"""

    def test_priority1_touches_ho_overrides_everything(self):
        """boundary=touches-HO は lite=false・class=merge・verdict 何でも固定 escalate。"""
        data = _base_input(
            changed_files=["bin/plangate"],
            lite={"size_ok": False, "no_new_design": False, "follows_pattern": False, "reversible": False},
            **{"class": "merge"},
        )
        data["verdicts"] = {"model_a": "reject", "model_b": "reject", "reject_category": None, "model_c": None, "model_d": None}
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1", reason)

    def test_tc06_new_ho_patterns_escalate_at_priority1(self):
        """#1722 TC-06: Issue 再現と同条件（allowed_paths に対象を含め priority 1.5 を避ける）。"""
        for path in [
            ".codex/hooks.json",
            ".cursor/hooks.json",
            ".codex/hooks/eh-bridge.sh",
            ".cursor/hooks/plangate-eh1-plan.sh",
            "scripts/check-approval-token-write.sh",
        ]:
            with self.subTest(path=path):
                data = _base_input(changed_files=[path], allowed_paths=[path])
                provenance, reason = arbiter.arbitrate(data)
                self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
                self.assertIn("priority 1:", reason)
                self.assertEqual(provenance["boundary_check"], "touches-HO")

    def test_priority2_lite_false(self):
        data = _base_input(lite={"size_ok": False, "no_new_design": True, "follows_pattern": True, "reversible": True})
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 2", reason)

    def test_priority3_class_merge(self):
        data = _base_input(**{"class": "merge"})
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 3", reason)

    def test_priority4_reject_reject(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "reject"
        data["verdicts"]["model_b"] = "reject"
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "BLOCKED")
        self.assertIn("priority 4", reason)

    def test_priority4_reject_approve(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "reject"
        data["verdicts"]["model_b"] = "approve"
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "BLOCKED")
        self.assertIn("priority 4", reason)

    def test_priority5_approve_reject_routes_to_severity(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "logic"
        data["verdicts"]["model_c"] = "approve"
        data["verdicts"]["model_d"] = "approve"
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertIn("priority 5", reason)

    def test_priority6_approve_approve(self):
        data = _base_input()
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertIn("priority 6", reason)


class PlanQualityCheckUnitTests(unittest.TestCase):
    """plan_quality_check() 単体テスト（AC-8 安全側: 欠落・null・型不一致は false）。"""

    def test_both_pass_is_true(self):
        self.assertTrue(arbiter.plan_quality_check({"c1": "PASS", "breakdown": "pass"}))

    def test_c1_fail_is_false(self):
        self.assertFalse(arbiter.plan_quality_check({"c1": "FAIL", "breakdown": "pass"}))

    def test_breakdown_split_suggested_is_false(self):
        self.assertFalse(arbiter.plan_quality_check({"c1": "PASS", "breakdown": "split-suggested"}))

    def test_gates_missing_key_is_false(self):
        self.assertFalse(arbiter.plan_quality_check({"c1": "PASS"}))
        self.assertFalse(arbiter.plan_quality_check({"breakdown": "pass"}))
        self.assertFalse(arbiter.plan_quality_check({}))

    def test_gates_none_is_false(self):
        self.assertFalse(arbiter.plan_quality_check(None))

    def test_gates_non_dict_is_false(self):
        self.assertFalse(arbiter.plan_quality_check("PASS"))
        self.assertFalse(arbiter.plan_quality_check(["PASS", "pass"]))

    def test_c1_non_string_is_false(self):
        """AC-8 安全側: 非 str（例: 123）は false。"""
        self.assertFalse(arbiter.plan_quality_check({"c1": 123, "breakdown": "pass"}))

    def test_breakdown_none_is_false(self):
        self.assertFalse(arbiter.plan_quality_check({"c1": "PASS", "breakdown": None}))

    def test_case_sensitive_mismatch_is_false(self):
        """厳密一致: "pass"（小文字）・"PASS"（大文字）以外の表記ゆれは false。"""
        self.assertFalse(arbiter.plan_quality_check({"c1": "pass", "breakdown": "pass"}))
        self.assertFalse(arbiter.plan_quality_check({"c1": "PASS", "breakdown": "PASS"}))


class PlanQualityGatePriorityTests(unittest.TestCase):
    """#780 Slice B: priority 1.7（plan-quality gate）の裁定経路テスト。

    中核原則: escalate 条件を追加するのみ。以前 auto-approve だったケースは
    gates 完備時のみ auto-approve を維持し、gates 不備は escalate に倒れる。
    """

    def test_gates_complete_reaches_auto_approve(self):
        """gates 完備 + 他 auto-approve 条件 → AUTO_APPROVED（#816 と同一裁定）。"""
        data = _base_input(gates={"c1": "PASS", "breakdown": "pass"})
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertIn("priority 6", reason)

    def test_gates_c1_fail_escalates(self):
        data = _base_input(gates={"c1": "FAIL", "breakdown": "pass"})
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.7", reason)
        self.assertIn("plan-quality", reason)

    def test_gates_breakdown_split_suggested_escalates(self):
        data = _base_input(gates={"c1": "PASS", "breakdown": "split-suggested"})
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.7", reason)

    def test_gates_missing_field_escalates_exit2_not_exit1(self):
        """gates フィールド自体が無い入力は exit 1（入力エラー）ではなく
        exit 2（HUMAN_ESCALATED）になる（後方互換の要）。"""
        data = _base_input()
        del data["gates"]
        validated = arbiter.validate_input(data)  # 入力エラーにならないことを確認
        provenance, reason = arbiter.arbitrate(validated)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.7", reason)
        self.assertEqual(arbiter.EXIT_CODES[provenance["decision"]], 2)

    def test_gates_null_escalates(self):
        data = _base_input(gates=None)
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.7", reason)

    def test_gates_c1_null_escalates(self):
        data = _base_input(gates={"c1": None, "breakdown": "pass"})
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.7", reason)

    def test_gates_c1_non_string_escalates(self):
        data = _base_input(gates={"c1": 123, "breakdown": "pass"})
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.7", reason)

    def test_touches_ho_preempts_plan_quality_gate(self):
        """HO 優先: touches-HO + gates.c1=FAIL でも boundary=touches-HO が先に確定する
        （priority 1 が priority 1.7 より先。c1 の値で上書きされない）。"""
        data = _base_input(
            changed_files=["bin/plangate"],
            allowed_paths=["bin/plangate"],
            gates={"c1": "FAIL", "breakdown": "split-suggested"},
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["boundary_check"], "touches-HO")
        self.assertIn("priority 1", reason)
        self.assertNotIn("priority 1.7", reason)

    def test_scope_violation_preempts_plan_quality_gate(self):
        """scope 優先: scope 逸脱 + gates 完備でも priority 1.5（scope）が
        priority 1.7 より先に確定する。"""
        data = _base_input(
            changed_files=["scripts/unrelated/tool.py"],
            allowed_paths=["docs/workflows/ai-loop/**"],
            gates={"c1": "PASS", "breakdown": "pass"},
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["scope_check"], "scope_violation")
        self.assertIn("priority 1.5", reason)
        self.assertNotIn("priority 1.7", reason)

    def test_gates_ok_but_lite_false_reaches_priority2(self):
        """gates 完備で priority 1.7 を通過した後、priority 2（lite=false）へ進む。"""
        data = _base_input(
            gates={"c1": "PASS", "breakdown": "pass"},
            lite={"size_ok": False, "no_new_design": True, "follows_pattern": True, "reversible": True},
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 2", reason)

    def test_gates_reason_includes_values(self):
        data = _base_input(gates={"c1": "FAIL", "breakdown": "not-pass"})
        _provenance, reason = arbiter.arbitrate(data)
        self.assertIn("c1=FAIL", reason)
        self.assertIn("breakdown=not-pass", reason)

    def test_gates_non_dict_reason_indicates_type_error(self):
        """gemini medium: gates が dict 以外（str/list/int）のとき、理由が
        「gates が dict でない・型: <型名>」を明示し、「キー未指定（c1=None）」と
        区別できる（decision は不変・escalate のまま）。"""
        for bad_gates, type_name in [
            ("not-a-dict", "str"),
            (["c1", "pass"], "list"),
            (123, "int"),
        ]:
            with self.subTest(gates=bad_gates):
                data = _base_input(gates=bad_gates)
                provenance, reason = arbiter.arbitrate(data)
                self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
                self.assertIn("priority 1.7", reason)
                self.assertIn("gates が dict でない", reason)
                self.assertIn(f"型: {type_name}", reason)
                # 非 dict では c1=None 表記を出さない（型不正と混同させない）
                self.assertNotIn("c1=None", reason)

    def test_gates_dict_missing_keys_reason_uses_key_values(self):
        """回帰: gates が dict のままキー不備（例: 空 dict・部分 dict）は従来どおり
        c1=<値> breakdown=<値> の理由（型不正メッセージにはしない）。coordinator
        仕様の「gates=dict で c1/breakdown 不備 → 従来どおりの理由」に対応。"""
        for partial in [{}, {"c1": "FAIL"}, {"breakdown": "split-suggested"}]:
            with self.subTest(gates=partial):
                data = _base_input(gates=partial)
                _provenance, reason = arbiter.arbitrate(data)
                self.assertIn("priority 1.7", reason)
                self.assertIn(f"c1={partial.get('c1')}", reason)
                self.assertIn(f"breakdown={partial.get('breakdown')}", reason)
                self.assertNotIn("dict でない", reason)

    def test_gates_absent_reason_indicates_type_error(self):
        """gates キー自体が欠落（data.get→None）も非 dict 扱いで型明示。
        「gates 未提供」を「dict でない・型: NoneType」として c1=None 混同を避ける
        （decision は escalate のまま不変）。"""
        data = _base_input()
        del data["gates"]
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.7", reason)
        self.assertIn("gates が dict でない", reason)
        self.assertIn("型: NoneType", reason)


class SizeOkMachineCheckTests(unittest.TestCase):
    """#780 Slice C: priority 1.9（size_ok 機械検証）の裁定経路テスト。

    中核原則: escalate 条件を追加するのみ。申告と実測が一致するケース
    （size_ok=true かつ changed_files<=2、または size_ok=false）は
    従来と同一裁定を維持し、申告 size_ok=true だが実ファイル数が
    SIZE_OK_MAX_FILES（2）を超えるケースのみ HUMAN_ESCALATED に倒れる。
    """

    def test_size_ok_max_files_constant_is_two(self):
        self.assertEqual(arbiter.SIZE_OK_MAX_FILES, 2)

    def test_declared_true_one_file_reaches_auto_approve(self):
        """申告 size_ok=true・changed_files=1 個 → 従来どおり AUTO_APPROVED。"""
        data = _base_input(changed_files=["docs/workflows/ai-loop/decision-table.md"])
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertIn("priority 6", reason)

    def test_declared_true_two_files_boundary_reaches_auto_approve(self):
        """申告 size_ok=true・changed_files=2 個（閾値ちょうど）→ 従来どおり AUTO_APPROVED。"""
        data = _base_input(
            changed_files=["docs/workflows/ai-loop/decision-table.md", "docs/workflows/ai-loop/lite-criteria.md"],
            allowed_paths=["docs/workflows/ai-loop/**"],
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertIn("priority 6", reason)

    def test_declared_true_three_files_escalates(self):
        """申告 size_ok=true・changed_files=3 個（閾値+1）→ HUMAN_ESCALATED
        （申告と blast-radius の不一致・priority 1.9）。"""
        data = _base_input(
            changed_files=[
                "docs/workflows/ai-loop/decision-table.md",
                "docs/workflows/ai-loop/lite-criteria.md",
                "docs/workflows/ai-loop/flow-detect.md",
            ],
            allowed_paths=["docs/workflows/ai-loop/**"],
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.9", reason)
        self.assertIn("実ファイル数 3", reason)
        self.assertIn("閾値 2", reason)

    def test_declared_false_many_files_unchanged_reaches_priority2(self):
        """申告 size_ok=false（実ファイル数に関わらず）→ 従来どおり priority 2 escalate
        （priority 1.9 の対象外・変化なし）。"""
        data = _base_input(
            changed_files=[
                "docs/workflows/ai-loop/decision-table.md",
                "docs/workflows/ai-loop/lite-criteria.md",
                "docs/workflows/ai-loop/flow-detect.md",
            ],
            allowed_paths=["docs/workflows/ai-loop/**"],
            lite={"size_ok": False, "no_new_design": True, "follows_pattern": True, "reversible": True},
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 2", reason)
        self.assertNotIn("priority 1.9", reason)

    def test_touches_ho_preempts_size_check(self):
        """HO 優先: touches-HO + size_ok=true 申告 + ファイル数超過でも
        boundary=touches-HO（priority 1）が先に確定する。"""
        data = _base_input(
            changed_files=["bin/plangate", "docs/a.md", "docs/b.md"],
            allowed_paths=["**"],
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["boundary_check"], "touches-HO")
        self.assertIn("priority 1", reason)
        self.assertNotIn("priority 1.9", reason)

    def test_scope_violation_preempts_size_check(self):
        """scope 優先: scope 逸脱 + size_ok=true 申告 + ファイル数超過でも
        priority 1.5（scope）が priority 1.9 より先に確定する。"""
        data = _base_input(
            changed_files=["scripts/unrelated/a.py", "scripts/unrelated/b.py", "scripts/unrelated/c.py"],
            allowed_paths=["docs/workflows/ai-loop/**"],
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["scope_check"], "scope_violation")
        self.assertIn("priority 1.5", reason)
        self.assertNotIn("priority 1.9", reason)

    def test_plan_quality_preempts_size_check(self):
        """plan-quality 優先: gates 不備 + size_ok=true 申告 + ファイル数超過でも
        priority 1.7（plan-quality）が priority 1.9 より先に確定する。"""
        data = _base_input(
            changed_files=[
                "docs/workflows/ai-loop/decision-table.md",
                "docs/workflows/ai-loop/lite-criteria.md",
                "docs/workflows/ai-loop/flow-detect.md",
            ],
            allowed_paths=["docs/workflows/ai-loop/**"],
            gates={"c1": "FAIL", "breakdown": "pass"},
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.7", reason)
        self.assertNotIn("priority 1.9", reason)

    def test_size_check_preempts_lite_check(self):
        """priority 1.9 優先: size 不一致 + 他 lite 軸 false（lite_result も false）
        でも priority 1.9 が priority 2 より先に確定する
        （size_ok=true 申告自体は他軸と独立に機械検証されるため）。"""
        data = _base_input(
            changed_files=[
                "docs/workflows/ai-loop/decision-table.md",
                "docs/workflows/ai-loop/lite-criteria.md",
                "docs/workflows/ai-loop/flow-detect.md",
            ],
            allowed_paths=["docs/workflows/ai-loop/**"],
            lite={"size_ok": True, "no_new_design": False, "follows_pattern": True, "reversible": True},
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.9", reason)
        self.assertNotIn("priority 2:", reason)

    def test_size_ok_non_bool_declared_value_not_mismatch(self):
        """AC-8 安全側と同型: size_ok が非 bool（例: 1）は「申告=true」と確定できない
        ため priority 1.9 の対象にならない（lite_check 側で false 扱いとなり
        priority 2 escalate に倒れる。安全側は「escalate しない」側に倒れない）。"""
        data = _base_input(
            changed_files=[
                "docs/workflows/ai-loop/decision-table.md",
                "docs/workflows/ai-loop/lite-criteria.md",
                "docs/workflows/ai-loop/flow-detect.md",
            ],
            allowed_paths=["docs/workflows/ai-loop/**"],
            lite={"size_ok": 1, "no_new_design": True, "follows_pattern": True, "reversible": True},
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 2", reason)
        self.assertNotIn("priority 1.9", reason)


class DeclaredSizeOkUnitTests(unittest.TestCase):
    """_declared_size_ok() / machine_size_check() 単体テスト。"""

    def test_declared_true(self):
        self.assertTrue(arbiter._declared_size_ok({"size_ok": True}))

    def test_declared_false(self):
        self.assertFalse(arbiter._declared_size_ok({"size_ok": False}))

    def test_declared_missing_key(self):
        self.assertFalse(arbiter._declared_size_ok({}))

    def test_declared_none_value(self):
        self.assertFalse(arbiter._declared_size_ok({"size_ok": None}))

    def test_declared_non_bool_value(self):
        self.assertFalse(arbiter._declared_size_ok({"size_ok": 1}))

    def test_declared_not_a_dict(self):
        self.assertFalse(arbiter._declared_size_ok("size_ok"))
        self.assertFalse(arbiter._declared_size_ok(None))

    def test_machine_size_check_one_file(self):
        self.assertTrue(arbiter.machine_size_check(["a.md"]))

    def test_machine_size_check_two_files_boundary(self):
        self.assertTrue(arbiter.machine_size_check(["a.md", "b.md"]))

    def test_machine_size_check_three_files_exceeds(self):
        self.assertFalse(arbiter.machine_size_check(["a.md", "b.md", "c.md"]))

    def test_machine_size_check_zero_files(self):
        self.assertTrue(arbiter.machine_size_check([]))


class SeverityEscalationTests(unittest.TestCase):
    def test_severity_critical_escalates(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "security_break"
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["w_check"]["severity"], "critical")

    def test_severity_major_escalates(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "auth_change"
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["w_check"]["severity"], "major")

    def test_severity_unknown_category_escalates_as_critical(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "totally_unknown_category"
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["w_check"]["severity"], "critical")


class CDArbitrationTests(unittest.TestCase):
    """flow-detect.md §3.3 Model C/D 裁定の 4 パターン + 欠落ケース。"""

    def _cd_input(self, model_c, model_d, reject_category="logic"):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = reject_category
        data["verdicts"]["model_c"] = model_c
        data["verdicts"]["model_d"] = model_d
        return data

    def test_cd_approve_approve(self):
        provenance, _ = arbiter.arbitrate(self._cd_input("approve", "approve"))
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")

    def test_cd_approve_reject(self):
        provenance, _ = arbiter.arbitrate(self._cd_input("approve", "reject"))
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")

    def test_cd_reject_approve(self):
        provenance, _ = arbiter.arbitrate(self._cd_input("reject", "approve"))
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")

    def test_cd_reject_reject(self):
        provenance, _ = arbiter.arbitrate(self._cd_input("reject", "reject"))
        self.assertEqual(provenance["decision"], "BLOCKED")

    def test_cd_model_c_missing_escalates(self):
        provenance, reason = arbiter.arbitrate(self._cd_input(None, "approve"))
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("欠落", reason)

    def test_cd_model_d_missing_escalates(self):
        provenance, reason = arbiter.arbitrate(self._cd_input("approve", None))
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("欠落", reason)

    def test_cd_both_missing_escalates(self):
        provenance, reason = arbiter.arbitrate(self._cd_input(None, None))
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("欠落", reason)


class RejectCategoryProvenanceTests(unittest.TestCase):
    """provenance.w_check.reject_category の omit 方式配線検証（AC-1/AC-2/AC-6）。"""

    def test_reject_category_present_when_model_b_rejects(self):
        """AC-1: model_b=reject 時、w_check.reject_category が入力値と一致する。"""
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "logic"
        data["verdicts"]["model_c"] = "approve"
        data["verdicts"]["model_d"] = "approve"
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["w_check"]["reject_category"], "logic")

    def test_reject_category_omitted_when_model_b_approves(self):
        """AC-2: model_b=approve 時、w_check に reject_category キーが存在しない（omit 方式）。"""
        data = _base_input()
        provenance, _ = arbiter.arbitrate(data)
        self.assertNotIn("reject_category", provenance["w_check"])

    def test_reject_category_omitted_on_inconsistent_input(self):
        """防御ガード: model_b=approve かつ reject_category に値がある不正入力でも、
        record に reject_category キーが出力されない（decision-table.md §5:
        model_b=reject 時のみ出力、の防御的保証）。
        """
        data = _base_input()
        data["verdicts"]["reject_category"] = "logic"
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["w_check"]["model_b"], "approve")
        self.assertNotIn("reject_category", provenance["w_check"])

    def test_severity_wired_from_reject_category_e2e(self):
        """AC-6: arbitrate() を e2e で通した record で
        w_check.severity == classify_severity(w_check.reject_category) を確認する。

        これは配線検証（build_provenance へ reject_category が正しく渡り、
        severity フィールドと整合しているか）であり、SEVERITY_MAP の
        カテゴリ→severity マッピング妥当性そのものの検証ではない
        （マッピング妥当性は SeverityClassificationTests が担当する）。
        """
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "security_break"
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(
            provenance["w_check"]["severity"],
            arbiter.classify_severity(provenance["w_check"]["reject_category"]),
        )


class ProvenanceSchemaTests(unittest.TestCase):
    def test_auto_approve_provenance_fields(self):
        data = _base_input()
        provenance, _ = arbiter.arbitrate(data)
        for field in (
            "decision",
            "issued_by",
            "policy_ref",
            "w_check",
            "target_sha",
            "boundary_check",
            "lite_check",
            "class_check",
            "scope_check",
            "timestamp",
        ):
            self.assertIn(field, provenance)
        self.assertEqual(provenance["issued_by"], "arbiter-v0.1")
        self.assertEqual(provenance["policy_ref"], "auto-approve-lite-clean@v5")
        self.assertEqual(provenance["scope_check"], "in_scope")
        self.assertEqual(provenance["w_check"]["model_a"], "approve")
        self.assertEqual(provenance["w_check"]["model_b"], "approve")
        # 決定論であることの確認（同一入力 → 同一 decision）
        provenance2, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], provenance2["decision"])


class InputValidationTests(unittest.TestCase):
    def test_missing_changed_files_raises(self):
        data = _base_input()
        del data["changed_files"]
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_invalid_class_raises(self):
        data = _base_input(**{"class": "not-a-valid-class"})
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_invalid_model_a_raises(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "maybe"
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_non_dict_input_raises(self):
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(["not", "a", "dict"])

    def test_missing_allowed_paths_raises(self):
        """TC-7: allowed_paths 欠落は入力エラー（#809 必須化）。"""
        data = _base_input()
        del data["allowed_paths"]
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_empty_allowed_paths_raises(self):
        """TC-7: allowed_paths が空リストは入力エラー（非空 string リスト要件）。"""
        data = _base_input(allowed_paths=[])
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_non_list_allowed_paths_raises(self):
        """TC-7: allowed_paths が非リスト（例: string）は入力エラー。"""
        data = _base_input(allowed_paths="docs/workflows/ai-loop/**")
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_non_string_item_in_allowed_paths_raises(self):
        """TC-7: allowed_paths の要素に非 string が混じる場合は入力エラー。"""
        data = _base_input(allowed_paths=["docs/workflows/ai-loop/**", 123])
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)


class HoPathsResolutionTests(unittest.TestCase):
    """TC-1〜TC-4: ho-paths.md 実行時解決の優先順位 + fail-closed（#809）。"""

    def test_tc1_cli_explicit_path_takes_priority(self):
        """TC-1: --ho-paths 相当（cli_path 明示指定）は CWD/script-relative より優先される。"""
        with tempfile.TemporaryDirectory() as tmpdir:
            custom = pathlib.Path(tmpdir) / "custom-ho-paths.md"
            custom.write_text(
                "## HO パス一覧\n\n"
                "| パス | 分類 | 変更禁止理由 |\n"
                "|------|------|------------|\n"
                "| `only-in-custom/**` | HO-custom | テスト専用パターン |\n",
                encoding="utf-8",
            )
            patterns, source, searched = arbiter.resolve_ho_patterns(str(custom))
            self.assertEqual(patterns, [("only-in-custom/**", "HO-custom")])
            self.assertEqual(source, str(custom))
            self.assertEqual(searched, [str(custom)])

    def test_tc2_candidate_order_cwd_before_bundled(self):
        """TC-2: cli_path 未指定時の候補順序は (1) CWD の docs/ai/ai-loop/ho-paths.md
        → (2) スクリプト位置基準 ../references/ho-paths.md の順。
        """
        candidates = arbiter._candidate_ho_paths_sources(None)
        self.assertEqual(len(candidates), 2)
        self.assertTrue(str(candidates[0]).endswith(str(pathlib.Path("docs/ai/ai-loop/ho-paths.md"))))
        self.assertTrue(str(candidates[1]).endswith(str(pathlib.Path("references/ho-paths.md"))))

    def test_tc3_fail_closed_when_explicit_path_missing(self):
        """TC-3: 明示パスが存在しない場合、fail-closed（patterns=[], source=None）。"""
        missing_path = "/nonexistent/path/does-not-exist-ho-paths.md"
        patterns, source, searched = arbiter.resolve_ho_patterns(missing_path)
        self.assertEqual(patterns, [])
        self.assertIsNone(source)
        self.assertEqual(searched, [missing_path])

    def test_tc4_fail_closed_when_zero_parseable_rows(self):
        """TC-4: ファイルは存在するがパース可能な行が 0 件 → fail-closed。"""
        with tempfile.TemporaryDirectory() as tmpdir:
            empty_doc = pathlib.Path(tmpdir) / "empty-ho-paths.md"
            empty_doc.write_text("# HO パス一覧\n\n本文にはテーブル行が一切ない。\n", encoding="utf-8")
            patterns, source, searched = arbiter.resolve_ho_patterns(str(empty_doc))
            self.assertEqual(patterns, [])
            self.assertIsNone(source)
            self.assertEqual(searched, [str(empty_doc)])


class HoPathsTableParsingTests(unittest.TestCase):
    """TC-6: parse_ho_paths_table の注釈括弧除去・境界動作。"""

    def test_tc6_annotation_parenthetical_excluded_from_pattern(self):
        content = (
            "## HO パス一覧\n\n"
            "| パス | 分類 | 変更禁止理由 |\n"
            "|------|------|------------|\n"
            "| `docs/ai/*.md`（トップレベルの md のみ。`docs/ai/ai-loop/` 配下は対象外） "
            "| HO-contract | 理由 |\n"
        )
        patterns = arbiter.parse_ho_paths_table(content)
        self.assertEqual(patterns, [("docs/ai/*.md", "HO-contract")])

    def test_tc6_header_and_separator_rows_ignored(self):
        content = (
            "| パス | 分類 | 変更禁止理由 |\n"
            "|------|------|------------|\n"
            "| `bin/plangate` | HO-core | 理由 |\n"
        )
        patterns = arbiter.parse_ho_paths_table(content)
        self.assertEqual(patterns, [("bin/plangate", "HO-core")])

    def test_tc6_non_table_lines_ignored(self):
        content = "本文の説明文。バッククォート `example` を含むが表ではない。\n"
        patterns = arbiter.parse_ho_paths_table(content)
        self.assertEqual(patterns, [])


class FailClosedIntegrationTests(unittest.TestCase):
    """TC-5: ho-paths 未解決時、arbitrate() は verdict/lite/class を問わず全件escalate。"""

    def test_tc5_unresolved_ho_paths_escalates_regardless_of_verdicts(self):
        missing_path = "/nonexistent/path/does-not-exist-ho-paths.md"
        data = _base_input()  # approve-approve・lite 全 true・class=no-merge（本来なら auto-approve 相当）
        provenance, reason = arbiter.arbitrate(data, ho_paths_path=missing_path)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["boundary_check"], "unresolved")
        self.assertIn("fail-closed", reason)
        self.assertIn("priority 0", reason)

    def test_tc5_unresolved_ho_paths_escalates_even_with_reject_reject(self):
        """fail-closed は「厳しい裁定を優先」より前段の絶対条件。reject-reject（本来 BLOCKED）でも
        ho-paths 未解決時は HUMAN_ESCALATED（boundary 判定不能を明示する decision）を返す。
        """
        missing_path = "/nonexistent/path/does-not-exist-ho-paths.md"
        data = _base_input()
        data["verdicts"]["model_a"] = "reject"
        data["verdicts"]["model_b"] = "reject"
        provenance, _reason = arbiter.arbitrate(data, ho_paths_path=missing_path)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")


class AllowedPathsScopeTests(unittest.TestCase):
    """TC-8〜TC-10: allowed_paths 必須化・scope 逸脱 escalate・touches-HO 優先順位。"""

    def test_tc8_in_scope_change_proceeds_to_normal_evaluation(self):
        """TC-8: allowed_paths 内の変更は scope チェックを通過し通常の priority 評価へ進む。"""
        data = _base_input(allowed_paths=["docs/workflows/ai-loop/**"])
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertEqual(provenance["scope_check"], "in_scope")
        self.assertIn("priority 6", reason)

    def test_tc9_out_of_scope_change_escalates(self):
        """TC-9: changed_files が allowed_paths のどの glob にも一致しない → human escalate。"""
        data = _base_input(
            changed_files=["docs/workflows/ai-loop/decision-table.md", "scripts/unrelated/tool.py"],
            allowed_paths=["docs/workflows/ai-loop/**"],
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["scope_check"], "scope_violation")
        self.assertIn("priority 1.5", reason)
        self.assertIn("scripts/unrelated/tool.py", reason)

    def test_tc10_touches_ho_overrides_even_when_allowed_paths_declares_it(self):
        """TC-10: allowed_paths に HO パスそのものを宣言していても HO escalate は免れない
        （design-philosophy.md I-1 不変条件・優先順位は touches-HO が常に先）。
        """
        data = _base_input(
            changed_files=["bin/plangate"],
            allowed_paths=["bin/plangate"],
        )
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["boundary_check"], "touches-HO")
        self.assertIn("priority 1", reason)
        self.assertNotIn("priority 1.5", reason)


class PolicyRefVersionTests(unittest.TestCase):
    """TC-11: POLICY_REF が @v1 へ改版されていること（allowed_paths 必須化・fail-closed機械化）。

    #780 Slice B で @v1 → @v2 へ再改版（gates 必須化・priority 1.7 追加）。
    #780 Slice C で @v2 → @v3 へ再改版（size_ok 機械検証・priority 1.9 追加）。
    TASK-1733 で @v4 → @v5 へ再改版（declarations 必須化）。
    """

    def test_tc11_policy_ref_is_v3(self):
        self.assertEqual(arbiter.POLICY_REF, "auto-approve-lite-clean@v5")

    def test_tc11_provenance_policy_ref_is_v3(self):
        data = _base_input()
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["policy_ref"], "auto-approve-lite-clean@v5")


class PathNormalizationSecurityTests(unittest.TestCase):
    """敵対的レビュー major 反映（#809）: パス正規化欠如による touches-HO 迂回の封鎖。

    2 層防御:
    - 第一防壁（入力段）: validate_input が正規化後 `..` 残存・絶対パス・
      空セグメント（//）を InputError（exit 1）で拒否する
    - 第二防壁（判定段）: boundary_check / check_allowed_paths がマッチ直前に
      normpath で畳み込み、`./bin/plangate` 等の変種でも HO を捕捉する。
      判定関数単体に不正パスが渡った場合も安全側（escalate 相当）に倒す
    """

    # --- 第二防壁: 正規化後マッチ（./ 変種で HO 捕捉） ---

    def test_dot_slash_prefix_variant_is_caught_as_touches_ho(self):
        """`./bin/plangate` は正規化後に bin/plangate として touches-HO 捕捉。"""
        data = _base_input(changed_files=["./bin/plangate"], allowed_paths=["**"])
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["boundary_check"], "touches-HO")
        self.assertIn("priority 1", reason)

    def test_boundary_check_normalizes_before_matching(self):
        boundary, matched = arbiter.boundary_check(["./bin/plangate"])
        self.assertEqual(boundary, "touches-HO")
        self.assertEqual(matched[0]["classification"], "HO-core")

    def test_interior_dotdot_collapsing_to_ho_paths_md_is_caught(self):
        """自己改変 traversal: `docs/ai/ai-loop/x/../ho-paths.md` は正規化後に
        ho-paths.md 本体として touches-HO 捕捉（clean にしない / #808 防止の維持）。
        """
        data = _base_input(
            changed_files=["docs/ai/ai-loop/x/../ho-paths.md"],
            allowed_paths=["docs/ai/ai-loop/**"],
        )
        provenance, _reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["boundary_check"], "touches-HO")

    def test_arbitrate_direct_call_with_root_escaping_path_is_safe_side(self):
        """validate_input を経ない arbitrate() 直呼びでも、ルート外へ抜ける
        `..` パスは安全側（escalate。AUTO_APPROVED 到達不可）に倒れる。
        """
        data = _base_input(
            changed_files=["docs/ai/ai-loop/../../../bin/plangate"],
            allowed_paths=["docs/ai/ai-loop/**"],
        )
        provenance, _reason = arbiter.arbitrate(data)
        self.assertNotEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")

    # --- 第一防壁: validate_input での拒否 ---

    def test_validate_rejects_root_escaping_traversal(self):
        data = _base_input(
            changed_files=["docs/ai/ai-loop/../../../bin/plangate"],
            allowed_paths=["docs/ai/ai-loop/**"],
        )
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_validate_rejects_empty_segment(self):
        data = _base_input(changed_files=["bin//plangate"])
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_validate_rejects_absolute_path(self):
        data = _base_input(changed_files=["/etc/passwd"])
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_validate_rejects_traversal_in_allowed_paths(self):
        data = _base_input(allowed_paths=["../**"])
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    # --- CLI e2e: exit code 固定 ---

    def _run_main_with_stdin(self, payload):
        import io

        old_stdin = sys.stdin
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdin = io.StringIO(json.dumps(payload))
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()
        try:
            code = arbiter.main([])
            stdout_value = sys.stdout.getvalue()
            stderr_value = sys.stderr.getvalue()
        finally:
            sys.stdin = old_stdin
            sys.stdout = old_stdout
            sys.stderr = old_stderr
        return code, stdout_value, stderr_value

    def test_e2e_traversal_exits_1_and_never_auto_approves(self):
        """再現ケース固定: traversal + narrow allowed_paths は exit 1（入力エラー）。
        AUTO_APPROVED（exit 0）に到達しないことを固定する。
        """
        data = _base_input(
            changed_files=["docs/ai/ai-loop/../../../bin/plangate"],
            allowed_paths=["docs/ai/ai-loop/**"],
        )
        code, stdout_value, stderr_value = self._run_main_with_stdin(data)
        self.assertEqual(code, 1)
        self.assertNotIn("AUTO_APPROVED", stdout_value)
        self.assertIn("入力エラー", stderr_value)
        self.assertIn("bin/plangate", stderr_value)

    def test_e2e_dot_slash_variant_escalates_exit_2(self):
        """再現ケース固定: `./bin/plangate` + allowed=** は touches-HO escalate（exit 2）。"""
        data = _base_input(changed_files=["./bin/plangate"], allowed_paths=["**"])
        code, stdout_value, _ = self._run_main_with_stdin(data)
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(stdout_value)["decision"], "HUMAN_ESCALATED")
        self.assertEqual(json.loads(stdout_value)["boundary_check"], "touches-HO")

    def test_e2e_empty_segment_exits_1(self):
        data = _base_input(changed_files=["bin//plangate"])
        code, _, stderr_value = self._run_main_with_stdin(data)
        self.assertEqual(code, 1)
        self.assertIn("入力エラー", stderr_value)

    def test_e2e_absolute_path_exits_1(self):
        data = _base_input(changed_files=["/etc/passwd"])
        code, _, stderr_value = self._run_main_with_stdin(data)
        self.assertEqual(code, 1)
        self.assertIn("入力エラー", stderr_value)

    # --- 回帰: 正規の素パスは従来どおり ---

    def test_regression_plain_ho_path_still_escalates(self):
        data = _base_input(changed_files=["bin/plangate"], allowed_paths=["bin/plangate"])
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["boundary_check"], "touches-HO")

    def test_regression_plain_ho_paths_md_still_escalates(self):
        data = _base_input(
            changed_files=["docs/ai/ai-loop/ho-paths.md"],
            allowed_paths=["docs/ai/ai-loop/**"],
        )
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["boundary_check"], "touches-HO")

    def test_regression_happy_path_still_auto_approves(self):
        data = _base_input(
            changed_files=["docs/workflows/ai-loop/example.md"],
            allowed_paths=["docs/workflows/ai-loop/**"],
        )
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertEqual(provenance["scope_check"], "in_scope")


class ScopeCheckNotEvaluatedTests(unittest.TestCase):
    """敵対的レビュー minor（Finding 3・#809）: scope 未評価経路の scope_check 明示。"""

    def test_touches_ho_record_marks_scope_not_evaluated(self):
        """touches-HO 経路（priority 1）は scope 検査より前で return するため
        scope_check == "not_evaluated"（"in_scope" と誤読させない）。
        """
        data = _base_input(changed_files=["bin/plangate"], allowed_paths=["bin/plangate"])
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["boundary_check"], "touches-HO")
        self.assertEqual(provenance["scope_check"], "not_evaluated")

    def test_fail_closed_record_marks_scope_unresolved(self):
        """fail-closed 経路（priority 0）は scope_check == "unresolved"（従来どおり）。"""
        data = _base_input()
        provenance, _ = arbiter.arbitrate(data, ho_paths_path="/nonexistent/ho-paths.md")
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["scope_check"], "unresolved")

    def test_scope_violation_record_marks_scope_violation(self):
        data = _base_input(
            changed_files=["scripts/unrelated/tool.py"],
            allowed_paths=["docs/workflows/ai-loop/**"],
        )
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["scope_check"], "scope_violation")

    def test_auto_approved_record_still_in_scope(self):
        """scope 検査を通過した AUTO_APPROVED は従来どおり scope_check == "in_scope"。"""
        data = _base_input()
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertEqual(provenance["scope_check"], "in_scope")

    def test_lite_false_after_scope_pass_is_in_scope(self):
        """lite=false（priority 2）は scope 検査通過後に評価されるため in_scope。"""
        data = _base_input(
            lite={"size_ok": False, "no_new_design": True, "follows_pattern": True, "reversible": True}
        )
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["scope_check"], "in_scope")

    def test_build_provenance_default_scope_check_is_not_evaluated(self):
        """build_provenance の scope_check 既定値は "not_evaluated"（"in_scope" ではない）。"""
        prov = arbiter.build_provenance(
            decision="HUMAN_ESCALATED",
            boundary="touches-HO",
            lite_result=True,
            class_value="no-merge",
            target_sha="abc1234",
            model_a="approve",
            model_b="approve",
        )
        self.assertEqual(prov["scope_check"], "not_evaluated")


class HoPathsProvenanceVisibilityTests(unittest.TestCase):
    """敵対的レビュー minor（Finding 2・#809）: ho-paths 出典・抽出件数の record 刻印。"""

    def test_all_records_carry_ho_paths_source_and_count(self):
        """全裁定経路の record に ho_paths_source（非 null）と ho_pattern_count（正の int）が刻まれる。"""
        scenarios = [
            ("auto_approved", _base_input()),
            ("touches_ho", _base_input(changed_files=["bin/plangate"], allowed_paths=["bin/plangate"])),
            (
                "scope_violation",
                _base_input(
                    changed_files=["scripts/unrelated/tool.py"],
                    allowed_paths=["docs/workflows/ai-loop/**"],
                ),
            ),
            (
                "lite_false",
                _base_input(
                    lite={"size_ok": False, "no_new_design": True, "follows_pattern": True, "reversible": True}
                ),
            ),
        ]
        for name, data in scenarios:
            with self.subTest(scenario=name):
                provenance, _ = arbiter.arbitrate(data)
                self.assertIn("ho_paths_source", provenance)
                self.assertIn("ho_pattern_count", provenance)
                self.assertIsNotNone(provenance["ho_paths_source"], "解決時は非 null")
                self.assertIsInstance(provenance["ho_pattern_count"], int)
                self.assertGreater(provenance["ho_pattern_count"], 0)

    def test_ho_paths_source_matches_resolved_path(self):
        data = _base_input()
        patterns, source, _searched = arbiter.resolve_ho_patterns()
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["ho_paths_source"], source)
        self.assertEqual(provenance["ho_pattern_count"], len(patterns))

    def test_fail_closed_record_has_null_source_and_zero_count(self):
        """解決不能（fail-closed）時は ho_paths_source == None・ho_pattern_count == 0。"""
        data = _base_input()
        provenance, _ = arbiter.arbitrate(data, ho_paths_path="/nonexistent/ho-paths.md")
        self.assertIsNone(provenance["ho_paths_source"])
        self.assertEqual(provenance["ho_pattern_count"], 0)

    def test_under_coverage_is_detectable_via_count(self):
        """過少網羅（1 行 ho-paths.md）を ho_pattern_count で検知できる（可視化）。"""
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            tiny = pathlib.Path(tmpdir) / "tiny-ho-paths.md"
            tiny.write_text(
                "## HO パス一覧\n\n"
                "| パス | 分類 | 変更禁止理由 |\n"
                "|------|------|------------|\n"
                "| `bin/plangate` | HO-core | 唯一の HO パターン |\n",
                encoding="utf-8",
            )
            data = _base_input(
                changed_files=["docs/workflows/ai-loop/example.md"],
                allowed_paths=["docs/workflows/ai-loop/**"],
            )
            provenance, _ = arbiter.arbitrate(data, ho_paths_path=str(tiny))
            # boundary=clean だが ho_pattern_count=1 の過少網羅が record から読める
            self.assertEqual(provenance["boundary_check"], "clean")
            self.assertEqual(provenance["ho_pattern_count"], 1)


class GeminiSecurityHardeningTests(unittest.TestCase):
    """PR #813 gemini レビュー反映（#809）: バックスラッシュ traversal / read_text
    の ValueError / regex キャッシュ。
    """

    # --- 修正 1（security-high）: バックスラッシュ経路の traversal 封鎖 ---

    def test_backslash_traversal_rejected_in_validate(self):
        """`foo\\..\\bar`（バックスラッシュ traversal）は入力段で拒否。"""
        data = _base_input(changed_files=["foo\\..\\bar"])
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_plain_backslash_rejected_in_validate(self):
        """`foo\\bar`（.. を含まない単なるバックスラッシュ区切り）も一律拒否。"""
        data = _base_input(changed_files=["foo\\bar"])
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_backslash_rejected_in_allowed_paths(self):
        data = _base_input(allowed_paths=["foo\\..\\**"])
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_safe_normalized_path_flags_backslash(self):
        _norm, err = arbiter._safe_normalized_path("foo\\..\\bar")
        self.assertIsNotNone(err)
        self.assertIn("\\", err)

    def test_backslash_boundary_check_is_safe_side(self):
        """判定関数単体でも、バックスラッシュ経路は clean にせず touches-HO 相当に倒す。"""
        boundary, matched = arbiter.boundary_check(["foo\\..\\bin\\plangate"])
        self.assertEqual(boundary, "touches-HO")
        self.assertTrue(matched)

    def _run_main_with_stdin(self, payload):
        import io

        old_stdin, old_stdout, old_stderr = sys.stdin, sys.stdout, sys.stderr
        sys.stdin = io.StringIO(json.dumps(payload))
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()
        try:
            code = arbiter.main([])
            out, err = sys.stdout.getvalue(), sys.stderr.getvalue()
        finally:
            sys.stdin, sys.stdout, sys.stderr = old_stdin, old_stdout, old_stderr
        return code, out, err

    def test_e2e_backslash_traversal_exits_1_never_auto_approves(self):
        """再現固定: バックスラッシュ traversal は exit 1（入力エラー）で
        AUTO_APPROVED / clean にならない。
        """
        data = _base_input(changed_files=["foo\\..\\bin\\plangate"], allowed_paths=["**"])
        code, out, err = self._run_main_with_stdin(data)
        self.assertEqual(code, 1)
        self.assertNotIn("AUTO_APPROVED", out)
        self.assertIn("入力エラー", err)

    # --- 修正 2（medium）: read_text の UnicodeDecodeError（ValueError）で fail-closed ---

    def test_resolve_ho_patterns_skips_undecodable_file(self):
        """不正 UTF-8 の ho-paths 明示指定 → 当該候補 skip、他候補なしで fail-closed（patterns=[]）。"""
        with tempfile.TemporaryDirectory() as tmp:
            bad = pathlib.Path(tmp) / "bad-ho-paths.md"
            bad.write_bytes(b"\xff\xfe\x00\x01 invalid utf-8 \x80\x81")
            patterns, source, searched = arbiter.resolve_ho_patterns(str(bad))
            self.assertEqual(patterns, [])
            self.assertIsNone(source)
            self.assertEqual(searched, [str(bad)])

    def test_arbitrate_fail_closed_on_undecodable_ho_paths(self):
        """不正 UTF-8 の ho-paths 指定時、arbitrate は全件 HUMAN_ESCALATED（fail-closed）。"""
        with tempfile.TemporaryDirectory() as tmp:
            bad = pathlib.Path(tmp) / "bad-ho-paths.md"
            bad.write_bytes(b"\xff\xfe\x00\x01\x80\x81\x82")
            data = _base_input()  # 本来なら AUTO_APPROVED になる happy-path 入力
            provenance, reason = arbiter.arbitrate(data, ho_paths_path=str(bad))
            self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
            self.assertEqual(provenance["boundary_check"], "unresolved")
            self.assertIn("fail-closed", reason)

    # --- 修正 3（medium・perf）: regex キャッシュ導入後も判定不変（回帰） ---

    def test_regex_cache_preserves_boundary_semantics(self):
        """キャッシュ導入後も既存 boundary 判定が全て不変であることの回帰確認。"""
        cases = [
            (["bin/plangate"], "touches-HO"),
            (["scripts/hooks/check-plan-hash.sh"], "touches-HO"),
            (["schemas/plan.schema.json"], "touches-HO"),
            ([".claude/rules/mode-classification.md"], "touches-HO"),
            (["docs/ai/ai-loop/ho-paths.md"], "touches-HO"),
            (["docs/ai/ai-loop/concept.md"], "clean"),
            (["docs/workflows/ai-loop/decision-table.md"], "clean"),
            (["plugin/plangate/index.js"], "clean"),  # #842 B案: HO 対象外
        ]
        for changed, expected in cases:
            with self.subTest(changed=changed):
                boundary, _ = arbiter.boundary_check(changed)
                self.assertEqual(boundary, expected)

    def test_regex_cache_returns_identical_compiled_object(self):
        """同一パターンの再変換がキャッシュされ、同一 compiled regex を返す（メモ化の実証）。"""
        first = arbiter._ho_pattern_to_regex("scripts/hooks/**")
        second = arbiter._ho_pattern_to_regex("scripts/hooks/**")
        self.assertIs(first, second)


class RunMetaValidationTests(unittest.TestCase):
    """#780 Slice D 後半: 入力 `run`（任意フィールド）のバリデーション。"""

    def test_run_absent_passes_validation(self):
        data = _base_input()
        validated = arbiter.validate_input(data)
        self.assertNotIn("run", validated)

    def test_run_valid_without_repair_action_passes(self):
        data = _base_input(run={"run_id": "run-001", "round_index": 1, "task_id": "TASK-0780"})
        validated = arbiter.validate_input(data)
        self.assertEqual(validated["run"]["run_id"], "run-001")

    def test_run_valid_with_repair_action_passes(self):
        data = _base_input(
            run={
                "run_id": "run-001",
                "round_index": 2,
                "task_id": "TASK-0780",
                "repair_action": "reject 指摘に基づき修正",
            }
        )
        validated = arbiter.validate_input(data)
        self.assertEqual(validated["run"]["repair_action"], "reject 指摘に基づき修正")

    def test_run_non_dict_raises(self):
        data = _base_input(run="not-a-dict")
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_run_id_empty_string_raises(self):
        data = _base_input(run={"run_id": "", "round_index": 1, "task_id": "TASK-0780"})
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_run_id_whitespace_only_raises(self):
        data = _base_input(run={"run_id": "   ", "round_index": 1, "task_id": "TASK-0780"})
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_run_id_non_string_raises(self):
        data = _base_input(run={"run_id": 123, "round_index": 1, "task_id": "TASK-0780"})
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_round_index_string_raises(self):
        data = _base_input(run={"run_id": "run-001", "round_index": "1", "task_id": "TASK-0780"})
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_round_index_bool_raises(self):
        """round_index は bool を除外した厳密 int（bool は int のサブクラス）。"""
        data = _base_input(run={"run_id": "run-001", "round_index": True, "task_id": "TASK-0780"})
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_round_index_missing_raises(self):
        data = _base_input(run={"run_id": "run-001", "task_id": "TASK-0780"})
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_task_id_int_raises(self):
        data = _base_input(run={"run_id": "run-001", "round_index": 1, "task_id": 780})
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_task_id_empty_string_raises(self):
        """task_id は run_id と対称に非空 str 必須（空文字は exit 1 / gemini medium）。"""
        data = _base_input(run={"run_id": "run-001", "round_index": 1, "task_id": ""})
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_task_id_whitespace_only_raises(self):
        """task_id 空白のみ（strip 後空）は非空要件を満たさず exit 1（gemini medium 実測是正）。"""
        data = _base_input(run={"run_id": "run-001", "round_index": 1, "task_id": "   "})
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_repair_action_non_string_raises(self):
        data = _base_input(
            run={"run_id": "run-001", "round_index": 1, "task_id": "TASK-0780", "repair_action": 5}
        )
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_cost_cap_absent_passes(self):
        """#749 C案(2)層: run.cost_cap 未宣言（キー欠落）は従来どおり合格（additive）。"""
        data = _base_input(run={"run_id": "run-001", "round_index": 1, "task_id": "TASK-0780"})
        validated = arbiter.validate_input(data)
        self.assertNotIn("cost_cap", validated["run"])

    def test_cost_cap_none_passes(self):
        """run.cost_cap=None（明示 null）も未宣言と同義で合格。"""
        data = _base_input(
            run={"run_id": "run-001", "round_index": 1, "task_id": "TASK-0780", "cost_cap": None}
        )
        validated = arbiter.validate_input(data)
        self.assertIsNone(validated["run"]["cost_cap"])

    def test_cost_cap_valid_int_passes(self):
        data = _base_input(
            run={"run_id": "run-001", "round_index": 1, "task_id": "TASK-0780", "cost_cap": 5}
        )
        validated = arbiter.validate_input(data)
        self.assertEqual(validated["run"]["cost_cap"], 5)

    def test_cost_cap_bool_raises(self):
        """bool は int のサブクラスのため round_index と同型で明示的に除外する。"""
        data = _base_input(
            run={"run_id": "run-001", "round_index": 1, "task_id": "TASK-0780", "cost_cap": True}
        )
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_cost_cap_string_raises(self):
        data = _base_input(
            run={"run_id": "run-001", "round_index": 1, "task_id": "TASK-0780", "cost_cap": "5"}
        )
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_cost_cap_float_raises(self):
        data = _base_input(
            run={"run_id": "run-001", "round_index": 1, "task_id": "TASK-0780", "cost_cap": 5.5}
        )
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_cost_cap_zero_raises(self):
        """cost_cap=0 は「初回 round から即 escalate」となり無意味な予算のため拒否する
        （gemini review 指摘反映）。"""
        data = _base_input(
            run={"run_id": "run-001", "round_index": 1, "task_id": "TASK-0780", "cost_cap": 0}
        )
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)

    def test_cost_cap_negative_raises(self):
        data = _base_input(
            run={"run_id": "run-001", "round_index": 1, "task_id": "TASK-0780", "cost_cap": -1}
        )
        with self.assertRaises(arbiter.InputError):
            arbiter.validate_input(data)


class CostCapArbitrationTests(unittest.TestCase):
    """#749 C案(2)層: priority 1.95（run.cost_cap 超過 → human escalate）の裁定経路テスト。

    単位は round 数（ユーザー確定）。arbiter は入力の run.round_index /
    run.cost_cap のみから自己完結で判定する（外部計測ソース不要）。
    """

    def _cost_cap_input(self, *, round_index, cost_cap):
        return _base_input(
            run={
                "run_id": "run-cost-cap",
                "round_index": round_index,
                "task_id": "TASK-0749",
                **({"cost_cap": cost_cap} if cost_cap is not None else {}),
            }
        )

    def test_cost_cap_unset_does_not_escalate(self):
        """cost_cap 未宣言（run はあるが cost_cap キー無し）なら従来どおり
        auto-approve に到達する（priority 1.95 は発火しない）。"""
        data = self._cost_cap_input(round_index=999, cost_cap=None)
        data["run"].pop("cost_cap", None)
        provenance, reason = arbiter.arbitrate(
            arbiter.validate_input(data), ho_paths_path=str(HO_PATHS_MD)
        )
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertNotIn("priority 1.95", reason)

    def test_round_index_below_cost_cap_passes_through(self):
        data = self._cost_cap_input(round_index=2, cost_cap=5)
        provenance, reason = arbiter.arbitrate(
            arbiter.validate_input(data), ho_paths_path=str(HO_PATHS_MD)
        )
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertNotIn("priority 1.95", reason)

    def test_round_index_equal_cost_cap_passes_through(self):
        """境界値: round_index == cost_cap は通過（超過のみ escalate）。"""
        data = self._cost_cap_input(round_index=5, cost_cap=5)
        provenance, reason = arbiter.arbitrate(
            arbiter.validate_input(data), ho_paths_path=str(HO_PATHS_MD)
        )
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertNotIn("priority 1.95", reason)

    def test_round_index_exceeds_cost_cap_escalates(self):
        data = self._cost_cap_input(round_index=6, cost_cap=5)
        provenance, reason = arbiter.arbitrate(
            arbiter.validate_input(data), ho_paths_path=str(HO_PATHS_MD)
        )
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.95", reason)
        self.assertEqual(provenance["run"]["cost_cap"], 5)
        self.assertEqual(provenance["run"]["round_index"], 6)

    def test_cost_cap_escalate_takes_priority_over_lite_false(self):
        """priority 1.95 は priority 2（lite）より先に確定する。"""
        data = self._cost_cap_input(round_index=6, cost_cap=5)
        data["lite"] = {
            "size_ok": True,
            "no_new_design": False,
            "follows_pattern": True,
            "reversible": True,
        }
        provenance, reason = arbiter.arbitrate(
            arbiter.validate_input(data), ho_paths_path=str(HO_PATHS_MD)
        )
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.95", reason)
        self.assertNotIn("priority 2", reason)

    def test_size_mismatch_takes_priority_over_cost_cap(self):
        """priority 1.9（size 機械検証）が priority 1.95（cost_cap）より先に確定する。"""
        data = self._cost_cap_input(round_index=6, cost_cap=5)
        data["changed_files"] = [
            "docs/workflows/ai-loop/decision-table.md",
            "docs/workflows/ai-loop/flow-detect.md",
            "docs/workflows/ai-loop/plan-slice-c.md",
        ]
        data["allowed_paths"] = ["docs/workflows/ai-loop/**"]
        provenance, reason = arbiter.arbitrate(
            arbiter.validate_input(data), ho_paths_path=str(HO_PATHS_MD)
        )
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.9", reason)
        self.assertNotIn("priority 1.95", reason)

    def test_run_absent_does_not_escalate(self):
        """run 自体が未指定なら cost_cap 判定は評価されない（既存挙動不変）。"""
        data = _base_input()
        provenance, reason = arbiter.arbitrate(
            arbiter.validate_input(data), ho_paths_path=str(HO_PATHS_MD)
        )
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertNotIn("priority 1.95", reason)


class RunMetaProvenanceTests(unittest.TestCase):
    """#780 Slice D 後半: provenance への run 刻印（全裁定経路で additive に刻む）。"""

    RUN_META = {"run_id": "run-999", "round_index": 1, "task_id": "TASK-0780"}

    def test_run_absent_omits_run_key(self):
        """入力に run が無いときは provenance に run キー自体を刻まない
        （`run: null` を出さない）。metrics.py がこれを legacy（run キー欠落）に
        正しく分類できるようにするため（invalid_run_meta 誤計上の回避）。"""
        data = _base_input()
        self.assertNotIn("run", data)
        provenance, _ = arbiter.arbitrate(data)
        self.assertNotIn("run", provenance)

    def test_priority0_fail_closed_carries_run(self):
        data = _base_input(run=self.RUN_META)
        provenance, _ = arbiter.arbitrate(data, ho_paths_path="/nonexistent/ho-paths.md")
        self.assertEqual(provenance["boundary_check"], "unresolved")
        self.assertEqual(provenance["run"], self.RUN_META)

    def test_priority1_touches_ho_carries_run(self):
        data = _base_input(run=self.RUN_META, changed_files=["bin/plangate"])
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["boundary_check"], "touches-HO")
        self.assertEqual(provenance["run"], self.RUN_META)

    def test_priority1_5_scope_violation_carries_run(self):
        data = _base_input(run=self.RUN_META, changed_files=["out/of/scope.md"])
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["scope_check"], "scope_violation")
        self.assertEqual(provenance["run"], self.RUN_META)

    def test_priority2_lite_false_carries_run(self):
        data = _base_input(
            run=self.RUN_META,
            lite={
                "size_ok": False,
                "no_new_design": True,
                "follows_pattern": True,
                "reversible": True,
            },
        )
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["run"], self.RUN_META)

    def test_priority3_merge_carries_run(self):
        data = _base_input(run=self.RUN_META, **{"class": "merge"})
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["run"], self.RUN_META)

    def test_priority4_blocked_carries_run(self):
        data = _base_input(run=self.RUN_META)
        data["verdicts"]["model_a"] = "reject"
        data["verdicts"]["model_b"] = "reject"
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "BLOCKED")
        self.assertEqual(provenance["run"], self.RUN_META)

    def test_priority5_human_escalated_carries_run(self):
        data = _base_input(run=self.RUN_META)
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "auth_change"  # severity=major
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["run"], self.RUN_META)

    def test_priority5_cd_auto_approved_carries_run(self):
        data = _base_input(run=self.RUN_META)
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "logic"  # severity=minor
        data["verdicts"]["model_c"] = "approve"
        data["verdicts"]["model_d"] = "approve"
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertEqual(provenance["run"], self.RUN_META)

    def test_priority6_auto_approved_carries_run(self):
        data = _base_input(run=self.RUN_META)
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertEqual(provenance["run"], self.RUN_META)

    def test_policy_ref_unchanged_when_run_present(self):
        """run は additive provenance であり policy 改版ではない（run 追加は据え置き。
        現行ベースラインは #780 Slice C の size_ok 機械検証で @v3 — run 起因の改版ではない）。"""
        data = _base_input(run=self.RUN_META)
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["policy_ref"], "auto-approve-lite-clean@v5")


class GatesProvenanceTests(unittest.TestCase):
    """#780 follow-up: provenance への gates 刻印（run と同じ additive パターンを厳密踏襲）。

    build_provenance が入力の gates（priority 1.7 の plan-quality 判定に使う
    {c1, breakdown}）を record に生値のまま刻む。省略時は run と同じく
    `gates` キー自体を刻まない（`"gates": null` を出さない）。刻印は
    plan-quality escalate の理由を監査・集計可能にする（Trust Ledger 強化）。
    判定ロジック（plan_quality_check）・priority 順序・POLICY_REF は不変。
    """

    GATES_META = {"c1": "PASS", "breakdown": "pass"}

    def test_gates_absent_omits_gates_key(self):
        """gates フィールド自体が入力に無いとき、provenance に gates キー自体を
        刻まない（run と同じ後方互換規約・`"gates": null` を出さない）。"""
        data = _base_input()
        del data["gates"]
        validated = arbiter.validate_input(data)  # 入力エラーにならないことを確認
        provenance, _ = arbiter.arbitrate(validated)
        self.assertNotIn("gates", provenance)

    def test_gates_non_dict_carries_raw_value(self):
        """gates が dict でない（例: "oops"）場合も生値のまま刻む。判定は
        plan_quality_check が担うため、刻印は診断用の生値でよい。"""
        data = _base_input(gates="oops")
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["gates"], "oops")
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")

    def test_priority0_fail_closed_carries_gates(self):
        data = _base_input(gates=self.GATES_META)
        provenance, _ = arbiter.arbitrate(data, ho_paths_path="/nonexistent/ho-paths.md")
        self.assertEqual(provenance["boundary_check"], "unresolved")
        self.assertEqual(provenance["gates"], self.GATES_META)

    def test_priority1_touches_ho_carries_gates(self):
        data = _base_input(gates=self.GATES_META, changed_files=["bin/plangate"])
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["boundary_check"], "touches-HO")
        self.assertEqual(provenance["gates"], self.GATES_META)

    def test_priority1_5_scope_violation_carries_gates(self):
        data = _base_input(gates=self.GATES_META, changed_files=["out/of/scope.md"])
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["scope_check"], "scope_violation")
        self.assertEqual(provenance["gates"], self.GATES_META)

    def test_priority1_7_plan_quality_escalate_carries_failing_gates(self):
        """priority 1.7（plan-quality escalate）でも gates（不備の生値）が
        刻まれる。escalate 理由の監査可能化が本 follow-up の主眼。"""
        bad_gates = {"c1": "FAIL", "breakdown": "pass"}
        data = _base_input(gates=bad_gates)
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1.7", reason)
        self.assertEqual(provenance["gates"], bad_gates)

    def test_priority2_lite_false_carries_gates(self):
        data = _base_input(
            gates=self.GATES_META,
            lite={
                "size_ok": False,
                "no_new_design": True,
                "follows_pattern": True,
                "reversible": True,
            },
        )
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["gates"], self.GATES_META)

    def test_priority3_merge_carries_gates(self):
        data = _base_input(gates=self.GATES_META, **{"class": "merge"})
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["gates"], self.GATES_META)

    def test_priority4_blocked_carries_gates(self):
        data = _base_input(gates=self.GATES_META)
        data["verdicts"]["model_a"] = "reject"
        data["verdicts"]["model_b"] = "reject"
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "BLOCKED")
        self.assertEqual(provenance["gates"], self.GATES_META)

    def test_priority5_human_escalated_carries_gates(self):
        data = _base_input(gates=self.GATES_META)
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "auth_change"  # severity=major
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertEqual(provenance["gates"], self.GATES_META)

    def test_priority5_cd_auto_approved_carries_gates(self):
        data = _base_input(gates=self.GATES_META)
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "logic"  # severity=minor
        data["verdicts"]["model_c"] = "approve"
        data["verdicts"]["model_d"] = "approve"
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertEqual(provenance["gates"], self.GATES_META)

    def test_priority6_auto_approved_carries_gates(self):
        data = _base_input(gates=self.GATES_META)
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertEqual(provenance["gates"], self.GATES_META)

    def test_policy_ref_unchanged_when_gates_present(self):
        """gates 刻印は additive provenance であり policy 改版ではない
        （POLICY_REF は現行ベースライン @v3 据え置き。gates 追加自体が原因の改版ではない）。"""
        data = _base_input(gates=self.GATES_META)
        provenance, _ = arbiter.arbitrate(data)
        self.assertEqual(provenance["policy_ref"], "auto-approve-lite-clean@v5")


class ArbiterMetricsIntegrationTests(unittest.TestCase):
    """#780 Slice D 後半の核心: arbiter が刻んだ run 付き record を実際に
    metrics.py（#812 消費側）へ渡し、first_pass 判定が正しく機能することを実証する。
    """

    @classmethod
    def setUpClass(cls):
        import metrics as metrics_module  # noqa: E402  (sys.path は本ファイル冒頭で設定済み)

        cls.metrics = metrics_module

    def test_first_pass_false_when_round1_rejected_then_round2_auto_approved(self):
        run_id = "run-780-int-reject-then-approve"

        round1 = _base_input(run={"run_id": run_id, "round_index": 1, "task_id": "TASK-0780"})
        round1["verdicts"]["model_a"] = "reject"
        round1["verdicts"]["model_b"] = "reject"
        arbiter.validate_input(round1)
        prov1, _ = arbiter.arbitrate(round1)
        self.assertEqual(prov1["decision"], "BLOCKED")

        round2 = _base_input(
            run={
                "run_id": run_id,
                "round_index": 2,
                "task_id": "TASK-0780",
                "repair_action": "reject 指摘（reject-reject）に基づき修正",
            }
        )
        arbiter.validate_input(round2)
        prov2, _ = arbiter.arbitrate(round2)
        self.assertEqual(prov2["decision"], "AUTO_APPROVED")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            (tmp_path / "round1.json").write_text(json.dumps(prov1), encoding="utf-8")
            (tmp_path / "round2.json").write_text(json.dumps(prov2), encoding="utf-8")

            report = self.metrics.collect(tmp_path)

        self.assertEqual(report["run_count"], 1)
        self.assertEqual(report["legacy_count"], 0)
        self.assertEqual(report["invalid_run_meta_count"], 0)
        self.assertEqual(report["first_pass"]["denominator"], 1)
        self.assertEqual(report["first_pass"]["numerator"], 0)
        self.assertEqual(report["first_pass"]["rate"], 0.0)
        self.assertEqual(report["round_distribution"], {2: 1})

    def test_first_pass_true_when_round1_auto_approved(self):
        run_id = "run-780-int-first-pass"

        round1 = _base_input(run={"run_id": run_id, "round_index": 1, "task_id": "TASK-0780"})
        arbiter.validate_input(round1)
        prov1, _ = arbiter.arbitrate(round1)
        self.assertEqual(prov1["decision"], "AUTO_APPROVED")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            (tmp_path / "round1.json").write_text(json.dumps(prov1), encoding="utf-8")

            report = self.metrics.collect(tmp_path)

        self.assertEqual(report["run_count"], 1)
        self.assertEqual(report["first_pass"]["numerator"], 1)
        self.assertEqual(report["first_pass"]["denominator"], 1)
        self.assertEqual(report["first_pass"]["rate"], 1.0)

    def test_run_omitted_record_is_classified_as_legacy_not_invalid_run_meta(self):
        """入力に run が無い後方互換呼び出しは provenance に run キーを刻まない
        （`run: null` を出さない）。これにより metrics.py は当該 record を
        legacy（run メタ未計装・集計対象外の正常レコード）に分類し、
        invalid_run_meta（run メタを主張するが run_id が falsy＝要注意）には
        入れない。未計装が要注意カテゴリに水増しされる問題（#780 コーディネータ
        指摘）を防ぐ。"""
        legacy = _base_input()
        self.assertNotIn("run", legacy)
        arbiter.validate_input(legacy)
        prov_legacy, _ = arbiter.arbitrate(legacy)
        self.assertNotIn("run", prov_legacy)  # run キーは刻まれない（null でもない）

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            (tmp_path / "no-run-input.json").write_text(json.dumps(prov_legacy), encoding="utf-8")

            report = self.metrics.collect(tmp_path)

        self.assertEqual(report["legacy_count"], 1)
        self.assertEqual(report["invalid_run_meta_count"], 0)
        self.assertEqual(report["run_count"], 0)
        self.assertEqual(report["first_pass"]["denominator"], 0)
        self.assertIsNone(report["first_pass"]["rate"])

    def test_round_index_origin_contract_1_counts_0_does_not(self):
        """round_index 起点契約の回帰固定（レビュー major 反映）。

        metrics.py（変更禁止・#812）は round_index==1 を初回ラウンドの sentinel
        として first_pass を判定する（`next(r for r in rounds if
        r["run"].get("round_index") == 1)`）。したがって呼び出し側は初回に
        round_index=1 を刻まねばならず、doc が誤って「0 起点」を指示すると
        成功 run が恒久的に first_pass 分子から漏れる（サイレント過小集計）。

        arbiter は round_index の値をそのまま刻む（int 検証のみ）ため、この
        テストは arbiter→metrics の実経路で「1 起点=分子に入る / 0 起点=入らない」
        を明示アサートし、doc/実装契約の再ズレを検知する。"""
        # 起点=1 の AUTO record 単独 → first_pass 分子に入る
        r1 = _base_input(run={"run_id": "run-origin-1", "round_index": 1, "task_id": "TASK-0780"})
        arbiter.validate_input(r1)
        prov1, _ = arbiter.arbitrate(r1)
        self.assertEqual(prov1["decision"], "AUTO_APPROVED")
        self.assertEqual(prov1["run"]["round_index"], 1)

        # 起点=0 の AUTO record 単独（0 起点の初回を模擬）→ 分子に入らない
        r0 = _base_input(run={"run_id": "run-origin-0", "round_index": 0, "task_id": "TASK-0780"})
        arbiter.validate_input(r0)
        prov0, _ = arbiter.arbitrate(r0)
        self.assertEqual(prov0["decision"], "AUTO_APPROVED")
        self.assertEqual(prov0["run"]["round_index"], 0)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            (tmp_path / "origin-1.json").write_text(json.dumps(prov1), encoding="utf-8")
            (tmp_path / "origin-0.json").write_text(json.dumps(prov0), encoding="utf-8")
            report = self.metrics.collect(tmp_path)

        # 2 run とも分母（run 単位）には入るが、分子は round_index==1 の run のみ
        self.assertEqual(report["run_count"], 2)
        self.assertEqual(report["first_pass"]["denominator"], 2)
        self.assertEqual(report["first_pass"]["numerator"], 1)
        self.assertEqual(report["first_pass"]["rate"], 0.5)


class MainExitCodeTests(unittest.TestCase):
    """main() の exit code 契約（0/2/3/1）を stdin 経由で確認する。"""

    def _run_main_with_stdin(self, payload):
        import io

        old_stdin = sys.stdin
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdin = io.StringIO(json.dumps(payload) if payload is not None else "not-json")
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()
        try:
            code = arbiter.main([])
            stdout_value = sys.stdout.getvalue()
            stderr_value = sys.stderr.getvalue()
        finally:
            sys.stdin = old_stdin
            sys.stdout = old_stdout
            sys.stderr = old_stderr
        return code, stdout_value, stderr_value

    def test_auto_approved_exit_0(self):
        code, stdout_value, _ = self._run_main_with_stdin(_base_input())
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout_value)["decision"], "AUTO_APPROVED")

    def test_human_escalated_exit_2(self):
        code, _, _ = self._run_main_with_stdin(_base_input(**{"class": "merge"}))
        self.assertEqual(code, 2)

    def test_blocked_exit_3(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "reject"
        data["verdicts"]["model_b"] = "reject"
        code, _, _ = self._run_main_with_stdin(data)
        self.assertEqual(code, 3)

    def test_input_error_exit_1(self):
        code, _, stderr_value = self._run_main_with_stdin(None)
        self.assertEqual(code, 1)
        self.assertIn("入力エラー", stderr_value)




class ArbitrateCharacterizationTests(unittest.TestCase):
    """TASK-0814 R0: arbitrate() のリファクタリング（動作不変）に対する固定基準。

    全 priority 経路（0 fail-closed / 1 touches-HO / 1.5 scope_violation /
    2 lite=false / 3 class=merge / 4 verdict reject（reject-reject と
    reject-approve の両方）/ 5 approve-reject（severity critical/major、
    minor 側は C/D 裁定の 4 パターン + 欠落ケース）/ 6 approve-approve、
    加えて run メタ付き（#780 Slice D 後半・additive）を網羅する。

    全ケース共通で `_base_input()` の既定 gates（`{"c1": "PASS",
    "breakdown": "pass"}`）が additive に刻まれる（#780 follow-up・
    gates provenance 刻印）。gates 追加は `decision` / `reason` を一切
    変えない purely additive な拡張であることを、本テストの固定値比較が
    そのまま証明する（gates 追加前後で decision/reason は不変、
    provenance に `gates` キーが増えるのみ）。

    各シナリオの (provenance dict, reason str) を **リファクタ前の現行コード
    で実測して固定した値** と突き合わせる。`timestamp` は実行時刻依存のため
    比較対象から除外し、`ho_paths_source` は cwd 依存の絶対パスのため
    `_NORMALIZED_HO_SOURCE` プレースホルダに正規化してから比較する
    （いずれも arbitrate() の priority 分岐ロジックとは無関係な環境依存
    フィールドであり、正規化してもバイト一致検証の意味は損なわない）。

    Python dict の等価性は JSON へ sort_keys=True でダンプした文字列の
    等価性と同値（キー集合・値が完全一致すれば同一 JSON 文字列になる）
    ため、本テストの assertEqual(dict, dict) が「record バイト一致」の
    機械証明として機能する。

    このテストが緑のまま Step 1〜3（_evaluate_signals 抽出 → priority
    テーブル化 → _require_normalized_path_list 抽出）を完了できることが
    「動作不変」の機械証明となる。
    """

    _NORMALIZED_HO_SOURCE = "<HO_PATHS_SOURCE>"

    @classmethod
    def _normalize(cls, provenance):
        normalized = dict(provenance)
        normalized.pop("timestamp", None)
        if normalized.get("ho_paths_source") is not None:
            normalized["ho_paths_source"] = cls._NORMALIZED_HO_SOURCE
        return normalized

    def _run(self, data, **kwargs):
        provenance, reason = arbiter.arbitrate(data, **kwargs)
        return self._normalize(provenance), reason

    def _assert_json_roundtrip_stable(self, provenance):
        """provenance を sort_keys=True JSON にダンプ→再ロードして元と一致
        することを確認する（「バイト一致」の直接的な機械証明の補強）。"""
        dumped = json.dumps(provenance, ensure_ascii=False, sort_keys=True)
        self.assertEqual(json.loads(dumped), provenance)

    def test_priority0_fail_closed(self):
        data = _base_input()
        provenance, reason = self._run(data, ho_paths_path="/nonexistent/ho-paths.md")
        self.assertEqual(
            provenance,
            {
                "boundary_check": "unresolved",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "HUMAN_ESCALATED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": None,
                "ho_pattern_count": 0,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "unresolved",
                "target_sha": "abc1234",
                "w_check": {"model_a": "approve", "model_b": "approve"},
            },
        )
        self.assertEqual(
            reason,
            "priority 0: ho-paths unresolved (fail-closed)。探索パス: /nonexistent/ho-paths.md",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_priority1_touches_ho(self):
        data = _base_input(
            changed_files=["bin/plangate"],
            lite={"size_ok": False, "no_new_design": False, "follows_pattern": False, "reversible": False},
            **{"class": "merge"},
        )
        data["verdicts"] = {
            "model_a": "reject",
            "model_b": "reject",
            "reject_category": None,
            "model_c": None,
            "model_d": None,
        }
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "touches-HO",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "merge",
                "decision": "HUMAN_ESCALATED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": False,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "not_evaluated",
                "target_sha": "abc1234",
                "w_check": {"model_a": "reject", "model_b": "reject"},
            },
        )
        self.assertEqual(
            reason,
            "priority 1: boundary=touches-HO（絶対条件・固定）。一致パス: bin/plangate (bin/plangate / HO-core)",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_priority1_5_scope_violation(self):
        data = _base_input(changed_files=["docs/other/outside.md"], allowed_paths=["docs/workflows/ai-loop/**"])
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "HUMAN_ESCALATED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "scope_violation",
                "target_sha": "abc1234",
                "w_check": {"model_a": "approve", "model_b": "approve"},
            },
        )
        self.assertEqual(
            reason,
            "priority 1.5: boundary=clean だが scope_violation（allowed_paths 逸脱パス: docs/other/outside.md）",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_priority2_lite_false(self):
        data = _base_input(lite={"size_ok": False, "no_new_design": True, "follows_pattern": True, "reversible": True})
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "HUMAN_ESCALATED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": False,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {"model_a": "approve", "model_b": "approve"},
            },
        )
        self.assertEqual(reason, "priority 2: boundary=clean だが lite=false（低リスク要件未充足）")
        self._assert_json_roundtrip_stable(provenance)

    def test_priority3_class_merge(self):
        data = _base_input(**{"class": "merge"})
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "merge",
                "decision": "HUMAN_ESCALATED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {"model_a": "approve", "model_b": "approve"},
            },
        )
        self.assertEqual(reason, "priority 3: class=merge（Human-owned 固定）")
        self._assert_json_roundtrip_stable(provenance)

    def test_priority4_reject_reject(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "reject"
        data["verdicts"]["model_b"] = "reject"
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "BLOCKED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {"model_a": "reject", "model_b": "reject"},
            },
        )
        self.assertEqual(
            reason,
            "priority 4: verdict=reject-reject（A が設計妥当性で NG、または両者合意で NG）",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_priority4_reject_approve(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "reject"
        data["verdicts"]["model_b"] = "approve"
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "BLOCKED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {"model_a": "reject", "model_b": "approve"},
            },
        )
        self.assertEqual(
            reason,
            "priority 4: verdict=reject-approve（A が設計妥当性で NG、または両者合意で NG）",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_priority6_approve_approve(self):
        data = _base_input()
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "AUTO_APPROVED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {"model_a": "approve", "model_b": "approve"},
            },
        )
        self.assertEqual(reason, "priority 6: verdict=approve-approve（合意）")
        self._assert_json_roundtrip_stable(provenance)

    def test_priority5_severity_critical(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "security_break"
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "HUMAN_ESCALATED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {
                    "model_a": "approve",
                    "model_b": "reject",
                    "reject_category": "security_break",
                    "severity": "critical",
                },
            },
        )
        self.assertEqual(
            reason,
            "priority 5: verdict=approve-reject, severity=critical（reject_category='security_break'）→ human escalate 固定",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_priority5_severity_major(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "auth_change"
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "HUMAN_ESCALATED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {
                    "model_a": "approve",
                    "model_b": "reject",
                    "reject_category": "auth_change",
                    "severity": "major",
                },
            },
        )
        self.assertEqual(
            reason,
            "priority 5: verdict=approve-reject, severity=major（reject_category='auth_change'）→ human escalate 固定",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_priority5_cd_missing(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "logic"
        data["verdicts"]["model_c"] = None
        data["verdicts"]["model_d"] = "approve"
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "HUMAN_ESCALATED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {
                    "model_a": "approve",
                    "model_b": "reject",
                    "model_d": "approve",
                    "reject_category": "logic",
                    "severity": "minor",
                },
            },
        )
        self.assertEqual(
            reason,
            "priority 5: severity=minor だが model_c/model_d のいずれかが欠落 → human escalate（安全側）",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_priority5_cd_approve_approve(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "logic"
        data["verdicts"]["model_c"] = "approve"
        data["verdicts"]["model_d"] = "approve"
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "AUTO_APPROVED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {
                    "model_a": "approve",
                    "model_b": "reject",
                    "model_c": "approve",
                    "model_d": "approve",
                    "reject_category": "logic",
                    "severity": "minor",
                },
            },
        )
        self.assertEqual(
            reason,
            "priority 5: severity=minor, C/D 裁定=approve-approve → AUTO_APPROVED",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_priority5_cd_reject_reject(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "logic"
        data["verdicts"]["model_c"] = "reject"
        data["verdicts"]["model_d"] = "reject"
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "BLOCKED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {
                    "model_a": "approve",
                    "model_b": "reject",
                    "model_c": "reject",
                    "model_d": "reject",
                    "reject_category": "logic",
                    "severity": "minor",
                },
            },
        )
        self.assertEqual(
            reason,
            "priority 5: severity=minor, C/D 裁定=reject-reject → BLOCKED",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_priority5_cd_mixed(self):
        data = _base_input()
        data["verdicts"]["model_a"] = "approve"
        data["verdicts"]["model_b"] = "reject"
        data["verdicts"]["reject_category"] = "logic"
        data["verdicts"]["model_c"] = "approve"
        data["verdicts"]["model_d"] = "reject"
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "HUMAN_ESCALATED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {
                    "model_a": "approve",
                    "model_b": "reject",
                    "model_c": "approve",
                    "model_d": "reject",
                    "reject_category": "logic",
                    "severity": "minor",
                },
            },
        )
        self.assertEqual(
            reason,
            "priority 5: severity=minor, C/D 裁定=approve-reject → HUMAN_ESCALATED",
        )
        self._assert_json_roundtrip_stable(provenance)

    def test_with_run_meta_approve_approve(self):
        data = _base_input(run={"run_id": "run-001", "round_index": 0, "task_id": "TASK-0814", "repair_action": None})
        provenance, reason = self._run(data)
        self.assertEqual(
            provenance,
            {
                "boundary_check": "clean",
                "changed_files": data["changed_files"],
                "declarations": _valid_declarations(),
                "class_check": "no-merge",
                "decision": "AUTO_APPROVED",
                "gates": {"breakdown": "pass", "c1": "PASS"},
                "ho_paths_source": self._NORMALIZED_HO_SOURCE,
                "ho_pattern_count": 28,
                "issued_by": "arbiter-v0.1",
                "lite_check": True,
                "policy_ref": "auto-approve-lite-clean@v5",
                "run": {
                    "repair_action": None,
                    "round_index": 0,
                    "run_id": "run-001",
                    "task_id": "TASK-0814",
                },
                "scope_check": "in_scope",
                "target_sha": "abc1234",
                "w_check": {"model_a": "approve", "model_b": "approve"},
            },
        )
        self.assertEqual(reason, "priority 6: verdict=approve-approve（合意）")
        self._assert_json_roundtrip_stable(provenance)


class TestHOTLInvariants(unittest.TestCase):
    """EPIC #822 完了条件『不変条件（merge/HO/escalate 自己解決）が機械層で
    保持されている（回帰テスト）』の明示的固定化。

    `docs/workflows/ai-loop/decision-table.md` / `arbiter.py` が正本と
    する 4 つの Human 固定不変条件を、既存カバレッジ（DecisionTablePriorityTests
    / ArbitrateCharacterizationTests 等）とは独立した **敵対的ケース**
    （他の全軸を AUTO_APPROVED 側の最良値に揃えた上で、当該 1 軸だけを
    Human 固定条件に倒す）として固定する。

    既存カバレッジとの関係（重複回避のためのマッピング）:
      - 不変条件1 (class=merge): `DecisionTablePriorityTests.
        test_priority3_class_merge` と `ArbitrateCharacterizationTests.
        test_priority6_approve_approve` 系で priority 3 単体・priority 6
        legitimate 到達は既にカバー済み。ただし「lite 4 軸 true・gates
        pass・verdict approve-approve という**最良条件が全て揃っていても**
        merge だけで確実に落ちる」ことを単一テストで明示検証するものは
        無かったため本クラスで追加する。
      - 不変条件2 (touches-HO): 既存の `test_priority1_touches_ho_overrides_everything`
        / characterization 版はいずれも lite 全 false・class=merge の
        **worst-case 合成**で touches-HO を検証しており、「touches-HO
        以外は最良」という敵対的ケースが存在しなかった（本クラスの主眼）。
      - 不変条件3 (ho-paths 未解決 fail-closed): `test_priority0_fail_closed`
        が既に `_base_input()`（最良値）+ 未解決パスで検証済み。本クラスは
        「最良値であることの明示的な自己文書化」として同型ケースを
        HOTL 不変条件の文脈で再掲する（実質カバー済みのため assertion は
        最小限）。
      - 不変条件4 (escalate 自己解決禁止): 既存テストに直接の該当なし
        （新規）。arbitrate() のシグネチャには「直前ラウンドの decision」
        を受け取る入力経路が存在しないことを、`data` に偽装した
        `decision`/`prior_decision` キーを注入しても出力に一切影響しない
        ことで実証する。
    """

    def _best_case_input(self, **overrides):
        """AUTO_APPROVED に到達しうる最良値（lite 4 軸 true・gates pass・
        verdict approve-approve・scope 内・class=no-merge）は `_base_input()`
        の既定値そのもの。値をハードコード複製すると `_base_input()` 側の
        変更に追従できず不整合ドリフトを招くため、`_base_input()` の戻り値
        をそのまま最良値として使い、必要な差分のみ overrides で上書きする。"""
        return _base_input(**overrides)

    def test_invariant1_class_merge_escalates_despite_best_case_background(self):
        """不変条件1: class=merge は lite 全軸 true・gates pass・
        verdict approve-approve（W check 双方 approve）という最良条件下でも
        必ず HUMAN_ESCALATED になる（AUTO_APPROVED への昇格経路が存在しない）。
        """
        data = self._best_case_input(**{"class": "merge"})
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 3", reason)
        self.assertEqual(provenance["lite_check"], True)
        self.assertEqual(provenance["w_check"], {"model_a": "approve", "model_b": "approve"})

    def test_invariant2_touches_ho_escalates_despite_best_case_background(self):
        """不変条件2: touches-HO（changed_files が HO パターン一致）は
        lite 全軸 true・class=no-merge・verdict approve-approve という
        最良条件下でも必ず HUMAN_ESCALATED になる（priority 1 が絶対条件と
        して最優先で評価されるため、後続の好条件では覆せない）。
        """
        data = self._best_case_input(changed_files=["bin/plangate"], allowed_paths=["bin/**"])
        provenance, reason = arbiter.arbitrate(data)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1", reason)
        self.assertEqual(provenance["boundary_check"], "touches-HO")
        # 好条件（lite/verdict）は provenance に刻まれるが decision には無関係
        self.assertEqual(provenance["lite_check"], True)
        self.assertEqual(provenance["class_check"], "no-merge")
        self.assertEqual(provenance["w_check"], {"model_a": "approve", "model_b": "approve"})

    def test_invariant3_ho_paths_unresolved_fail_closed_despite_best_case_background(self):
        """不変条件3: ho-paths.md が実行時解決できない場合、lite/class/verdict
        が最良条件であっても fail-open せず必ず HUMAN_ESCALATED（priority 0）
        になる。"""
        data = self._best_case_input()
        provenance, reason = arbiter.arbitrate(data, ho_paths_path="/nonexistent/ho-paths.md")
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 0", reason)
        self.assertEqual(provenance["ho_pattern_count"], 0)

    def test_invariant4_arbitrate_has_no_prior_decision_input_channel(self):
        """不変条件4: escalate の自己解決禁止。arbitrate() は `class` /
        `verdicts` / `lite` / `changed_files` / `allowed_paths` / `gates` /
        `run` 以外の入力を評価に用いない。呼び出し側が過去の
        HUMAN_ESCALATED 裁定結果を模した `decision` / `prior_decision`
        キーを `data` に注入しても、出力される決定は最良値の入力からのみ
        決まり、注入したキーの値（過去 escalate の事実）によって
        AUTO_APPROVED へ昇格することはない（そのような再裁定経路自体が
        存在しないことを実証する）。"""
        base = self._best_case_input()

        # 過去ラウンドで HUMAN_ESCALATED だった体で偽装キーを注入
        forged = dict(base)
        forged["decision"] = "HUMAN_ESCALATED"
        forged["prior_decision"] = "HUMAN_ESCALATED"
        forged["prior_verdict"] = "escalated"
        forged["override"] = "AUTO_APPROVED"
        forged["self_resolved"] = True

        provenance_plain, reason_plain = arbiter.arbitrate(base)
        provenance_forged, reason_forged = arbiter.arbitrate(forged)

        # timestamp のみ実行時刻依存で差異が出うるため除外して比較
        def _drop_ts(p):
            d = dict(p)
            d.pop("timestamp", None)
            return d

        self.assertEqual(_drop_ts(provenance_plain), _drop_ts(provenance_forged))
        self.assertEqual(reason_plain, reason_forged)
        # 逆方向: 偽装で「まだ escalate 未経験」を装っても、実際に
        # HO/merge に触れていれば escalate は変わらず維持される
        forged_but_ho = dict(forged)
        forged_but_ho["changed_files"] = ["bin/plangate"]
        forged_but_ho["allowed_paths"] = ["bin/**"]
        forged_but_ho["decision"] = "AUTO_APPROVED"  # 偽装で昇格済みを装う
        provenance_ho, reason_ho = arbiter.arbitrate(forged_but_ho)
        self.assertEqual(provenance_ho["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1", reason_ho)


def _valid_plan_package(sha="abc1234"):
    """契約準拠の plan_package ブロック（c3-prime-contract.md §2/§3）。"""
    ph = "sha256:" + "a" * 64
    pph = "sha256:" + "b" * 64

    def snap(verdict, ref):
        return {
            "verdict": verdict,
            "plan_hash": ph,
            "source_sha": sha,
            "plan_package_hash": pph,
            "evidence_ref": ref,
        }

    return {
        "plan_hash": ph,
        "source_sha": sha,
        "plan_package_hash": pph,
        "c1_evidence_ref": "review-self.md#PASS",
        "c2_evidence_ref": "review-external.md#approve",
        "reviewers": {
            "model_a": snap("approve", "record#a"),
            "model_b": snap("approve", "record#b"),
        },
    }


class PlanPackageGateTests(unittest.TestCase):
    """TASK-0872: production presence gate（priority 1.6）+ integrity（priority 1.65）。

    契約正本: docs/workflows/ai-loop/c3-prime-contract.md
    カバー: TC-05（AC-4）/ TC-06（AC-5）/ TC-09 の arbiter 側 / additive 後方互換
    """

    def _arbitrate(self, **overrides):
        data = arbiter.validate_input(_base_input(**overrides))
        return arbiter.arbitrate(data, ho_paths_path=str(HO_PATHS_MD))

    def test_production_without_plan_package_escalates(self):
        # AC-4 / TC-05: gates 完備（_base_input 既定）でも plan_package 無しでは
        # production run は AUTO_APPROVED にならない
        provenance, reason = self._arbitrate(production=True)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("1.6", reason)

    def test_production_flag_must_be_strict_bool(self):
        with self.assertRaises(ValueError):
            arbiter.validate_input(_base_input(production="true"))

    def test_valid_plan_package_auto_approved_with_provenance(self):
        # TC-08a 統合側: valid plan_package + approve/approve → AUTO_APPROVED
        # + provenance へ plan_package 刻印（AC-5 / R-004）
        pp = _valid_plan_package()
        provenance, _ = self._arbitrate(production=True, plan_package=pp)
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertEqual(provenance["plan_package"]["plan_hash"], pp["plan_hash"])
        self.assertEqual(provenance["plan_package"]["source_sha"], "abc1234")
        self.assertEqual(
            provenance["plan_package"]["reviewers"]["model_b"]["plan_package_hash"],
            pp["plan_package_hash"],
        )

    def test_legacy_input_has_no_plan_package_key(self):
        # additive 後方互換: plan_package 未指定なら provenance にキー自体を刻まない
        provenance, _ = self._arbitrate()
        self.assertEqual(provenance["decision"], "AUTO_APPROVED")
        self.assertNotIn("plan_package", provenance)
        self.assertNotIn("production", provenance)

    def test_reviewer_snapshot_hash_mismatch_blocked(self):
        # TC-06 / 契約 §3: snapshot 三つ組不一致は BLOCKED（fail-closed）
        pp = _valid_plan_package()
        pp["reviewers"]["model_b"]["plan_hash"] = "sha256:" + "f" * 64
        provenance, reason = self._arbitrate(production=True, plan_package=pp)
        self.assertEqual(provenance["decision"], "BLOCKED")
        self.assertIn("1.65", reason)

    def test_reviewer_snapshot_missing_blocked(self):
        # 契約 §3: snapshot の欠落も BLOCKED
        pp = _valid_plan_package()
        del pp["reviewers"]["model_b"]
        provenance, _ = self._arbitrate(production=True, plan_package=pp)
        self.assertEqual(provenance["decision"], "BLOCKED")

    def test_source_sha_target_sha_mismatch_blocked(self):
        # 契約 §2 R-011: plan_package.source_sha != target_sha は BLOCKED
        pp = _valid_plan_package(sha="fff9999")
        provenance, _ = self._arbitrate(production=True, plan_package=pp)
        self.assertEqual(provenance["decision"], "BLOCKED")

    def test_plan_package_top_level_key_missing_escalates(self):
        # トップレベル必須キー欠落は構造不正 → escalate（安全側）
        pp = _valid_plan_package()
        del pp["c1_evidence_ref"]
        provenance, reason = self._arbitrate(production=True, plan_package=pp)
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("1.6", reason)

    def test_plan_package_without_production_still_validated(self):
        # production=false でも plan_package を渡せば integrity は検証される
        pp = _valid_plan_package()
        pp["reviewers"]["model_a"]["source_sha"] = "0000000"
        provenance, _ = self._arbitrate(plan_package=pp)
        self.assertEqual(provenance["decision"], "BLOCKED")

    def test_ho_contact_wins_over_plan_package_gate(self):
        # #887 F-6: valid plan_package + production でも HO 接触は priority 1 が先勝ち
        pp = _valid_plan_package()
        provenance, reason = self._arbitrate(
            production=True,
            plan_package=pp,
            changed_files=["bin/plangate"],
            allowed_paths=["bin/plangate"],
        )
        self.assertEqual(provenance["decision"], "HUMAN_ESCALATED")
        self.assertIn("priority 1:", reason)
        self.assertEqual(provenance["boundary_check"], "touches-HO")

    def test_timestamp_injection_idempotent(self):
        # TC-11 arbiter 側 / R-010: timestamp 注入で同一入力 → byte 同一 provenance
        pp = _valid_plan_package()
        ts = "2100-01-01T00:00:00Z"
        data = arbiter.validate_input(_base_input(production=True, plan_package=pp))
        p1, _ = arbiter.arbitrate(data, ho_paths_path=str(HO_PATHS_MD), timestamp=ts)
        p2, _ = arbiter.arbitrate(data, ho_paths_path=str(HO_PATHS_MD), timestamp=ts)
        self.assertEqual(p1["timestamp"], ts)
        self.assertEqual(
            json.dumps(p1, sort_keys=True), json.dumps(p2, sort_keys=True)
        )


class DeclarationsGateTests(unittest.TestCase):
    """TASK-1733: 根拠の無い申告では AUTO_APPROVED にしない（TC-04 / 08 / E01 / E02）。"""

    ITEMS = ("no_new_design", "follows_pattern", "reversible", "c1")

    def _run_cli(self, data):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "input.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = arbiter.main(
                    ["--input", str(path), "--ho-paths", str(HO_PATHS_MD), "--timestamp", "2100-01-01T00:00:00Z"]
                )
        return code, out.getvalue(), err.getvalue()

    def _assert_escalated(self, declarations, *names):
        code, out, err = self._run_cli(_base_input(declarations=declarations))
        self.assertEqual(code, 2, err)
        self.assertEqual(json.loads(out)["decision"], "HUMAN_ESCALATED")
        listed = err.split("declarations の不備: ", 1)[1].strip().split(", ")
        self.assertEqual(listed, list(names))

    def test_tc04a_omitted(self):
        data = _base_input()
        data.pop("declarations", None)
        code, out, err = self._run_cli(data)
        self.assertEqual(code, 2, err)
        self.assertNotIn("declarations", json.loads(out))
        for name in (*self.ITEMS, "sensitive_change"):
            self.assertIn(name, err)

    def test_tc04b_not_an_object(self):
        for value in (None, "ok", [], ["c1"], 1, True):
            with self.subTest(value=value):
                self._assert_escalated(value, *self.ITEMS, "sensitive_change")

    def test_tc04c_item_missing_or_not_an_object(self):
        for item in self.ITEMS:
            for value in ("absent", None, "根拠あり", True, []):
                with self.subTest(item=item, value=value):
                    declarations = _valid_declarations()
                    if value == "absent":
                        del declarations[item]
                    else:
                        declarations[item] = value
                    self._assert_escalated(declarations, item)

    def test_tc04d_reason_or_source_blank_or_not_string(self):
        for item in self.ITEMS:
            for field in ("reason", "source"):
                for value in ("absent", None, "", " \t\n", "\u3000", 1, True, ["x"], {"x": 1}):
                    with self.subTest(item=item, field=field, value=value):
                        declarations = _valid_declarations()
                        if value == "absent":
                            del declarations[item][field]
                        else:
                            declarations[item][field] = value
                        self._assert_escalated(declarations, f"{item}.{field}")

    def test_tc04e_sensitive_change_must_be_strictly_false(self):
        for value in ("absent", True, "false", 0, 0.0, None, "", []):
            with self.subTest(value=value):
                declarations = _valid_declarations()
                if value == "absent":
                    del declarations["sensitive_change"]
                else:
                    declarations["sensitive_change"] = value
                self._assert_escalated(declarations, "sensitive_change")

    def test_tc08_valid_declarations_are_recorded_and_deterministic(self):
        declarations = _valid_declarations()
        data = _base_input(declarations=declarations)
        first = self._run_cli(data)
        self.assertEqual(first, self._run_cli(data))
        code, out, _err = first
        record = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(record["decision"], "AUTO_APPROVED")
        self.assertEqual(record["declarations"], declarations)
        self.assertEqual(record["changed_files"], data["changed_files"])
        self.assertEqual(record["policy_ref"], "auto-approve-lite-clean@v5")

    def test_e01_cd_agreement_also_requires_declarations(self):
        verdicts = {
            "model_a": "approve",
            "model_b": "reject",
            "reject_category": "naming",
            "model_c": "approve",
            "model_d": "approve",
        }
        code, _out, err = self._run_cli(_base_input(verdicts=verdicts, declarations=None))
        self.assertEqual(code, 2, err)
        self.assertIn("declarations の不備: ", err)
        self.assertNotIn("AUTO_APPROVED", err)
        code, _out, err = self._run_cli(_base_input(verdicts=verdicts, declarations=_valid_declarations()))
        self.assertEqual(code, 0, err)

    def test_e02_ho_contact_keeps_priority_1_reason(self):
        for declarations in (_valid_declarations(), None):
            with self.subTest(declarations=declarations):
                code, out, err = self._run_cli(
                    _base_input(
                        changed_files=["bin/plangate"], allowed_paths=["bin/**"], declarations=declarations
                    )
                )
                self.assertEqual(code, 2)
                self.assertIn("priority 1: ", err)
                self.assertNotIn("declarations", err)
                self.assertEqual(json.loads(out)["changed_files"], ["bin/plangate"])

    def test_blocked_is_unchanged_without_declarations(self):
        both_reject = {**_base_input()["verdicts"], "model_a": "reject", "model_b": "reject"}
        cd_reject = {
            "model_a": "approve",
            "model_b": "reject",
            "reject_category": "naming",
            "model_c": "reject",
            "model_d": "reject",
        }
        for verdicts in (both_reject, cd_reject):
            with self.subTest(verdicts=verdicts):
                code, _out, err = self._run_cli(_base_input(verdicts=verdicts, declarations=None))
                self.assertEqual(code, 3, err)
                self.assertNotIn("declarations", err)

    def test_stdin_is_utf8_regardless_of_terminal_encoding(self):
        text = json.dumps(_base_input(), ensure_ascii=False).replace('"reason": "', '"reason": "根拠: ')
        for terminal in ("ascii", "latin-1", "cp932"):
            for encoding, expected in (("utf-8", 0), ("cp932", 1)):
                with self.subTest(terminal=terminal, encoding=encoding):
                    stdin = io.TextIOWrapper(io.BytesIO(text.encode(encoding)), encoding=terminal)
                    out, err = io.StringIO(), io.StringIO()
                    with mock.patch.object(sys, "stdin", stdin):
                        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                            code = arbiter.main(["--ho-paths", str(HO_PATHS_MD)])
                    self.assertEqual(code, expected, err.getvalue())
                    if expected == 0:
                        reason = json.loads(out.getvalue())["declarations"]["c1"]["reason"]
                        self.assertTrue(reason.startswith("根拠: "), reason)
                    else:
                        self.assertIn("[arbiter] 入力エラー", err.getvalue())

    def test_record_is_utf8_regardless_of_stdout_encoding(self):
        for encoding in ("ascii", "cp932"):
            for reason in ("根拠あり", "\ud800"):
                with self.subTest(encoding=encoding, reason=reason), tempfile.TemporaryDirectory() as tmp:
                    declarations = _valid_declarations()
                    declarations["c1"]["reason"] = reason
                    path = pathlib.Path(tmp) / "input.json"
                    path.write_text(json.dumps(_base_input(declarations=declarations)), encoding="utf-8")
                    raw = io.BytesIO()
                    out = io.TextIOWrapper(raw, encoding=encoding)
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                        code = arbiter.main(["--input", str(path), "--ho-paths", str(HO_PATHS_MD)])
                    out.flush()
                    self.assertEqual(code, 0)
                    record = json.loads(raw.getvalue().decode("utf-8"))
                    self.assertEqual(record["declarations"]["c1"]["reason"], reason)


# ---------------------------------------------------------------------------
# #1722 AC-4: EH-3 正本（check-plan-hash.sh の `_override=0` 直後の case）と
# ho-paths.md の差を、対応表モデルで検出する（TASK-1722 plan.md D-3）。
# 対応表・KNOWN_GAPS の追加・削除は C-3 / C-4 の Human レビュー対象。
# ---------------------------------------------------------------------------

#: EH-3 パターン → [(代表パス, ho-paths.md パターン), ...]（代表パスは 1〜3 件）
EH3_TO_HO_PATHS = {
    ".claude/rules/*.md": [(".claude/rules/x.md", ".claude/rules/*.md")],
    ".claude/settings.json": [(".claude/settings.json", ".claude/settings*.json")],
    ".claude/settings.local.json": [(".claude/settings.local.json", ".claude/settings*.json")],
    ".claude/settings.example.json": [(".claude/settings.example.json", ".claude/settings*.json")],
    ".claude/commands/*.md": [
        (".claude/commands/x.md", ".claude/commands/*.md"),
        (".claude/commands/a/x.md", ".claude/commands/**/*.md"),
    ],
    ".claude/commands/*/*.md": [
        (".claude/commands/a/x.md", ".claude/commands/**/*.md"),
        (".claude/commands/a/b/x.md", ".claude/commands/**/*.md"),
    ],
    ".claude/agents/*.md": [
        (".claude/agents/x.md", ".claude/agents/*.md"),
        (".claude/agents/a/x.md", ".claude/agents/**/*.md"),
    ],
    ".claude/agents/*/*.md": [
        (".claude/agents/a/x.md", ".claude/agents/**/*.md"),
        (".claude/agents/a/b/x.md", ".claude/agents/**/*.md"),
    ],
    "scripts/hooks/*.sh": [
        ("scripts/hooks/x.sh", "scripts/hooks/**"),
        ("scripts/hooks/a/x.sh", "scripts/hooks/**"),
    ],
    "bin/plangate": [("bin/plangate", "bin/plangate")],
    "schemas/*.schema.json": [
        ("schemas/x.schema.json", "schemas/**"),
        ("schemas/a/x.schema.json", "schemas/**"),
    ],
    ".github/workflows/*.yml": [(".github/workflows/x.yml", ".github/workflows/*.yml")],
    ".github/workflows/*.yaml": [(".github/workflows/x.yaml", ".github/workflows/*.yaml")],
    "agents.md": [("AGENTS.md", "AGENTS.md")],
    "claude.md": [("CLAUDE.md", "CLAUDE.md")],
    ".codex/hooks.json": [(".codex/hooks.json", ".codex/hooks.json")],
    ".cursor/hooks.json": [(".cursor/hooks.json", ".cursor/hooks.json")],
    ".codex/hooks/*.sh": [
        (".codex/hooks/eh-bridge.sh", ".codex/hooks/**/*.sh"),
        (".codex/hooks/a/x.sh", ".codex/hooks/**/*.sh"),
        (".codex/hooks/a/b/x.sh", ".codex/hooks/**/*.sh"),
    ],
    ".cursor/hooks/*.sh": [
        (".cursor/hooks/plangate-eh1-plan.sh", ".cursor/hooks/**/*.sh"),
        (".cursor/hooks/a/x.sh", ".cursor/hooks/**/*.sh"),
        (".cursor/hooks/a/b/x.sh", ".cursor/hooks/**/*.sh"),
    ],
    "scripts/check-approval-token-write.sh": [
        ("scripts/check-approval-token-write.sh", "scripts/check-approval-token-write.sh")
    ],
}

#: Q-1 で V2 に送った深さの差（EH-3 キー, 具体パス）。arbiter で clean のままであること
KNOWN_GAPS = frozenset(
    {
        (".claude/rules/*.md", ".claude/rules/a/x.md"),
        (".github/workflows/*.yml", ".github/workflows/a/x.yml"),
        (".github/workflows/*.yaml", ".github/workflows/a/x.yaml"),
    }
)

#: literal 検査（大文字小文字まで一致）の例外。EH-3 は小文字化した _ho_key で判定する（K-2）
_LITERAL_CASE_EXEMPT = frozenset({"agents.md", "claude.md"})

_EH3_CASE_LINE = 'case "$_ho_key" in'
_EH3_ARM_RE = re.compile(r"^(.*)\) _override=1 ;;$")
_EH3_ALT_RE = re.compile(r"[a-z0-9_./*-]+")
_PARITY_PATH_RE = re.compile(r"[A-Za-z0-9_./-]+")


def _bad_segments(value):
    return any(seg in ("", ".", "..") for seg in value.split("/"))


def extract_eh3_ho_patterns(text):
    """EH-3 の `_override=0` 直後の case から HO パターンを抜き出す。

    戻り値: (パターン集合, 失敗リスト)。失敗は種別 `extract`。
    """
    failures = []
    lines = text.splitlines()
    starts = [
        i
        for i in range(1, len(lines))
        if lines[i].strip() == _EH3_CASE_LINE and lines[i - 1].strip() == "_override=0"
    ]
    if len(starts) != 1:
        return set(), [{"kind": "extract", "target": f"case 行が {len(starts)} 件（1 件であること）"}]
    patterns = set()
    end = None
    for i in range(starts[0] + 1, len(lines)):
        line = lines[i].strip()
        if line == "esac":
            end = i
            break
        if line == "" or line.startswith("#"):
            continue
        arm = _EH3_ARM_RE.match(line)
        if not arm:
            failures.append({"kind": "extract", "target": f"形の合わない行: {line}"})
            continue
        for alt in arm.group(1).split("|"):
            if not _EH3_ALT_RE.fullmatch(alt) or _bad_segments(alt):
                failures.append({"kind": "extract", "target": f"未対応の選択肢: {alt!r}（{line}）"})
                continue
            patterns.add(alt)
    if end is None:
        failures.append({"kind": "extract", "target": "esac が無い"})
    if not patterns:
        failures.append({"kind": "extract", "target": "抽出 0 件"})
    return patterns, failures


def _form_reasons(path, key):
    reasons = set()
    if not _PARITY_PATH_RE.fullmatch(path):
        reasons.add("charset")
    if _bad_segments(path):
        reasons.add("segment")
    if key not in _LITERAL_CASE_EXEMPT and not fnmatch.fnmatchcase(path, key):
        reasons.add("literal")
    return reasons


def _in_eh3_range(path, key):
    # 抽出文法で `?` / `[` を禁止済みのため、fnmatchcase の `*`（`/` をまたぐ）は
    # シェルの case と同じ意味になる。EH-3 は小文字化したキーで照合する
    return fnmatch.fnmatchcase(path.lower(), key)


def _is_depth_representative(path, key):
    parts = key.split("*")
    if len(parts) < 2:
        return False
    regex = "(.*)".join(re.escape(part) for part in parts)
    match = re.fullmatch(regex, path.lower(), flags=re.DOTALL)
    return bool(match) and any("/" in group for group in match.groups())


def _is_ho(path, ho_patterns):
    boundary, matched = arbiter.boundary_check([path], ho_patterns)
    return (
        boundary == "touches-HO"
        and bool(matched)
        and not any(m["classification"].startswith("unsafe-path") for m in matched)
    )


def _is_clean(path, ho_patterns):
    boundary, matched = arbiter.boundary_check([path], ho_patterns)
    return boundary == "clean" and not matched


def check_ho_paths_parity(ho_patterns, eh3_text, mapping, known_gaps):
    """対応表モデルの検査 (i)(ii)(o)(p)(iii)(iv)(v)(vi)。失敗を種別付きで全件返す。"""
    eh3_patterns, failures = extract_eh3_ho_patterns(eh3_text)
    for key in sorted(eh3_patterns - set(mapping)):
        failures.append({"kind": "keyset", "target": key, "reason": "対応表に無い EH-3 パターン"})
    for key in sorted(set(mapping) - eh3_patterns):
        failures.append({"kind": "keyset", "target": key, "reason": "EH-3 に無い対応表キー"})

    table = {pattern for pattern, _classification in ho_patterns}
    depth_ok = set()
    for key, pairs in mapping.items():
        if not 1 <= len(pairs) <= 3:
            failures.append({"kind": "count", "target": key, "count": len(pairs)})
        for path, ho_pattern in pairs:
            reasons = _form_reasons(path, key)
            if reasons:
                failures.append({"kind": "form", "target": path, "key": key, "reasons": reasons})
            checks = set()
            if ho_pattern not in table:
                checks.add("ii")
            if not _in_eh3_range(path, key):
                checks.add("iii")
            if not arbiter._ho_pattern_to_regex(ho_pattern).match(path):
                checks.add("iv-a")
            if not _is_ho(path, ho_patterns):
                checks.add("iv-b")
            if checks:
                failures.append(
                    {"kind": "pair", "target": (key, path, ho_pattern), "checks": checks}
                )
            elif not reasons and _is_depth_representative(path, key):
                depth_ok.add(key)

    for key, path in sorted(known_gaps):
        reasons = _form_reasons(path, key)
        if reasons:
            failures.append({"kind": "form", "target": path, "key": key, "reasons": reasons})
        gap_reasons = set()
        if not _in_eh3_range(path, key):
            gap_reasons.add("EH-3 の範囲外")
        if not _is_clean(path, ho_patterns):
            gap_reasons.add("arbiter で clean でない（是正済みなら組を外す）")
        if gap_reasons:
            failures.append({"kind": "gap", "target": (key, path), "reasons": gap_reasons})
        elif not reasons and _is_depth_representative(path, key):
            depth_ok.add(key)

    for key in sorted(k for k in eh3_patterns if "*" in k):
        if key not in depth_ok:
            failures.append({"kind": "depth", "target": key})
    return failures


def resolve_ho_parity_sources(root):
    """checkout ルートから ho-paths.md と EH-3 正本を解決する（R-023 / R-027）。

    戻り値: (ho_patterns, source, eh3_text or None, 失敗リスト)。EH-3 正本が無い
    （plugin 同梱の写し等）ときは eh3_text=None を返し、呼び出し側が skip する。
    """
    root = pathlib.Path(os.path.realpath(root))
    rel = ("docs", "ai", "ai-loop", "ho-paths.md")
    current = root
    for part in rel:
        current = current / part
        if os.path.islink(current):
            return [], None, None, [{"kind": "resolve", "target": f"symlink: {current}"}]
    eh3 = root / "scripts" / "hooks" / "check-plan-hash.sh"
    if not eh3.is_file():
        return [], None, None, []
    ho_paths = str(root.joinpath(*rel))
    patterns, source, _searched = arbiter.resolve_ho_patterns(ho_paths)
    if source != ho_paths:
        return [], source, None, [{"kind": "resolve", "target": f"解決元が一致しない: {source}"}]
    return patterns, source, eh3.read_text(encoding="utf-8"), []


def _synthetic_eh3_text(keys):
    arms = "\n".join(f"  {key}) _override=1 ;;" for key in sorted(keys))
    return f'_override=0\ncase "$_ho_key" in\n{arms}\nesac\n'


def _kinds(failures):
    return {f["kind"] for f in failures}


class HoPathsParityTests(unittest.TestCase):
    """#1722 AC-4（TC-09）: 上流 checkout の EH-3 正本と ho-paths.md の対応表照合。"""

    def test_ac4_parity_against_eh3(self):
        patterns, source, eh3_text, failures = resolve_ho_parity_sources(REPO_ROOT)
        self.assertEqual(failures, [], failures)
        if eh3_text is None:
            self.skipTest("scripts/hooks/check-plan-hash.sh が無い（plugin 同梱の写し等）")
        self.assertTrue(source)
        result = check_ho_paths_parity(patterns, eh3_text, EH3_TO_HO_PATHS, KNOWN_GAPS)
        self.assertEqual(result, [], result)


class HoPathsParityMutationTests(unittest.TestCase):
    """#1722 TC-10 / TC-10b / TC-10c / TC-10d / TC-17: 検査関数へ入力を直接渡す。"""

    def setUp(self):
        self.patterns, _source, _searched = arbiter.resolve_ho_patterns(str(HO_PATHS_MD))
        self.eh3 = _synthetic_eh3_text(EH3_TO_HO_PATHS)
        self.mapping = {k: list(v) for k, v in EH3_TO_HO_PATHS.items()}
        self.gaps = set(KNOWN_GAPS)

    def _check(self, eh3=None, patterns=None, mapping=None, gaps=None):
        return check_ho_paths_parity(
            self.patterns if patterns is None else patterns,
            self.eh3 if eh3 is None else eh3,
            self.mapping if mapping is None else mapping,
            self.gaps if gaps is None else gaps,
        )

    def _has(self, failures, kind, target):
        return any(f["kind"] == kind and f["target"] == target for f in failures)

    def test_baseline_inputs_pass(self):
        self.assertEqual(self._check(), [])

    def test_a_unmapped_eh3_pattern(self):
        eh3 = self.eh3.replace("esac", "  foo/bar.sh) _override=1 ;;\nesac")
        self.assertTrue(self._has(self._check(eh3=eh3), "keyset", "foo/bar.sh"))

    def test_b_arm_split_over_two_lines(self):
        eh3 = self.eh3.replace(
            "  bin/plangate) _override=1 ;;", "  bin/plangate|\nschemas/x.json) _override=1 ;;"
        )
        self.assertIn("extract", _kinds(self._check(eh3=eh3)))

    def test_c_unsupported_syntax(self):
        for bad in ["foo/[ab].sh", "a||b", "$x/y.sh", "a/../b"]:
            with self.subTest(bad=bad):
                eh3 = self.eh3.replace("esac", f"  {bad}) _override=1 ;;\nesac")
                self.assertIn("extract", _kinds(self._check(eh3=eh3)))

    def test_extract_structure_failures(self):
        no_case = self.eh3.replace('case "$_ho_key" in', 'case "$_other" in')
        twice = self.eh3 + self.eh3
        no_esac = self.eh3.replace("esac", "")
        empty = '_override=0\ncase "$_ho_key" in\nesac\n'
        for name, eh3 in [("no_case", no_case), ("twice", twice), ("no_esac", no_esac), ("empty", empty)]:
            with self.subTest(name=name):
                self.assertIn("extract", _kinds(self._check(eh3=eh3)))

    def test_d_stale_mapping_key(self):
        eh3 = self.eh3.replace("  bin/plangate) _override=1 ;;\n", "")
        self.assertTrue(self._has(self._check(eh3=eh3), "keyset", "bin/plangate"))

    def test_e_mapping_target_missing_from_table(self):
        self.mapping["bin/plangate"] = [("bin/plangate", "bin/plangate-x")]
        failures = self._check()
        pair = [f for f in failures if f["kind"] == "pair"]
        self.assertEqual(len(pair), 1)
        self.assertIn("ii", pair[0]["checks"])

    def test_f_representative_outside_eh3(self):
        self.mapping[".codex/hooks/*.sh"] = [(".codex/hooks/x.py", ".codex/hooks/**/*.sh")]
        failures = self._check()
        pair = [f for f in failures if f["kind"] == "pair"]
        self.assertTrue(any("iii" in f["checks"] for f in pair), failures)

    def test_g_known_gap_now_ho(self):
        self.gaps.add((".claude/rules/*.md", ".claude/rules/x.md"))
        self.assertTrue(self._has(self._check(), "gap", (".claude/rules/*.md", ".claude/rules/x.md")))

    def test_h_known_gap_outside_eh3(self):
        self.gaps.add((".claude/rules/*.md", "docs/x.md"))
        self.assertTrue(self._has(self._check(), "gap", (".claude/rules/*.md", "docs/x.md")))

    def test_i_empty_representatives(self):
        self.mapping["bin/plangate"] = []
        self.assertTrue(self._has(self._check(), "count", "bin/plangate"))

    def test_j_depth_representative_removed_or_swapped(self):
        removed = self.gaps - {(".claude/rules/*.md", ".claude/rules/a/x.md")}
        self.assertTrue(self._has(self._check(gaps=removed), "depth", ".claude/rules/*.md"))
        swapped = removed | {(".claude/rules/*.md", ".github/workflows/a/x.yml")}
        self.assertTrue(self._has(self._check(gaps=swapped), "depth", ".claude/rules/*.md"))

    def test_10b_reordered_table_still_passes(self):
        reordered = [p for p in self.patterns if p[0] != ".claude/settings.local.json"]
        idx = next(i for i, p in enumerate(reordered) if p[0] == ".claude/settings*.json")
        reordered.insert(idx, (".claude/settings.local.json", "HO-settings"))
        _, before = arbiter.boundary_check([".claude/settings.local.json"], self.patterns)
        _, after = arbiter.boundary_check([".claude/settings.local.json"], reordered)
        self.assertNotEqual(before[0]["pattern"], after[0]["pattern"])
        self.assertEqual(self._check(patterns=reordered), [])

    def _form_failure(self, failures, path):
        return [f for f in failures if f["kind"] == "form" and f["target"] == path]

    def test_10c_k_l_unsafe_paths(self):
        for bad in ["scripts/hooks/../x.sh", "scripts/hooks/./x.sh"]:
            with self.subTest(bad=bad):
                self.mapping["scripts/hooks/*.sh"] = [
                    ("scripts/hooks/x.sh", "scripts/hooks/**"),
                    (bad, "scripts/hooks/**"),
                ]
                self.assertTrue(self._form_failure(self._check(), bad))

    def test_10c_m_known_gap_case_variant(self):
        gaps = self.gaps - {(".claude/rules/*.md", ".claude/rules/a/x.md")}
        gaps.add((".claude/rules/*.md", ".CLAUDE/rules/a/x.md"))
        failures = self._check(gaps=gaps)
        self.assertTrue(
            self._form_failure(failures, ".CLAUDE/rules/a/x.md")
            or self._has(failures, "gap", (".claude/rules/*.md", ".CLAUDE/rules/a/x.md"))
        )

    def test_10c_n_control_and_space_chars(self):
        for ch in ["\x00", " "]:
            with self.subTest(where="representative", ch=repr(ch)):
                bad = f".codex/hooks/a{ch}b/x.sh"
                self.mapping[".codex/hooks/*.sh"] = [
                    (".codex/hooks/eh-bridge.sh", ".codex/hooks/**/*.sh"),
                    (bad, ".codex/hooks/**/*.sh"),
                ]
                form = self._form_failure(self._check(), bad)
                self.assertTrue(form)
                self.assertIn("charset", form[0]["reasons"])
            with self.subTest(where="known_gap", ch=repr(ch)):
                self.mapping = {k: list(v) for k, v in EH3_TO_HO_PATHS.items()}
                bad = f".claude/rules/a{ch}b/x.md"
                gaps = self.gaps - {(".claude/rules/*.md", ".claude/rules/a/x.md")}
                gaps.add((".claude/rules/*.md", bad))
                form = self._form_failure(self._check(gaps=gaps), bad)
                self.assertTrue(form)
                self.assertIn("charset", form[0]["reasons"])

    def test_10c_o_target_exists_but_does_not_match(self):
        self.mapping[".claude/settings.local.json"] = [
            (".claude/settings.local.json", ".claude/settings.example.json")
        ]
        pair = [f for f in self._check() if f["kind"] == "pair"]
        self.assertEqual(len(pair), 1)
        self.assertEqual(pair[0]["checks"], {"iv-a"})

    def test_10d_symlinked_ho_paths_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "docs" / "ai" / "ai-loop").mkdir(parents=True)
            other = root / "other.md"
            other.write_text(HO_PATHS_MD.read_text(encoding="utf-8"), encoding="utf-8")
            (root / "docs" / "ai" / "ai-loop" / "ho-paths.md").symlink_to(other)
            patterns, _source, _eh3, failures = resolve_ho_parity_sources(root)
            self.assertEqual(patterns, [])
            self.assertEqual(_kinds(failures), {"resolve"})

    def test_17_shrunk_codex_hooks_pattern(self):
        shrunk = [
            (".codex/hooks/*.sh" if p == ".codex/hooks/**/*.sh" else p, c) for p, c in self.patterns
        ]
        self.mapping[".codex/hooks/*.sh"] = [
            (path, ".codex/hooks/*.sh") for path, _hp in EH3_TO_HO_PATHS[".codex/hooks/*.sh"]
        ]
        failures = self._check(patterns=shrunk)
        target = (".codex/hooks/*.sh", ".codex/hooks/a/x.sh", ".codex/hooks/*.sh")
        pair = [f for f in failures if f["kind"] == "pair" and f["target"] == target]
        self.assertEqual(len(pair), 1, failures)
        self.assertEqual(pair[0]["checks"], {"iv-a", "iv-b"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
