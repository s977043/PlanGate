"""TC-05: 全 priority を通る代表入力で arbiter を CLI として実行し、結果を JSON に出す。

使い方: python3 tc05_inputs.py <arbiter.py> <ho-paths.md> <出力.json> [declarations.json]
declarations.json を渡すと、全入力にその内容を `declarations` として足す。
"""

import copy
import json
import pathlib
import subprocess
import sys

TIMESTAMP = "2026-12-25T00:00:00Z"


def package(source_sha):
    hashes = {
        "plan_hash": "sha256:" + "a" * 64,
        "source_sha": source_sha,
        "plan_package_hash": "sha256:" + "b" * 64,
    }
    snapshot = {**hashes, "verdict": "approve", "evidence_ref": "record"}
    return {
        **hashes,
        "c1_evidence_ref": "docs/working/TASK-9999/review-self.md",
        "c2_evidence_ref": "docs/working/TASK-9999/review-external.md",
        "reviewers": {"model_a": snapshot, "model_b": snapshot},
    }


BASE = {
    "changed_files": ["docs/workflows/ai-loop/x.md"],
    "allowed_paths": ["docs/workflows/ai-loop/**"],
    "lite": {"size_ok": True, "no_new_design": True, "follows_pattern": True, "reversible": True},
    "class": "no-merge",
    "verdicts": {"model_a": "approve", "model_b": "approve", "reject_category": None,
                 "model_c": None, "model_d": None},
    "target_sha": "abc1234",
    "gates": {"c1": "PASS", "breakdown": "pass"},
}


def case(**overrides):
    data = copy.deepcopy(BASE)
    data.update(copy.deepcopy(overrides))
    return data


def verdicts(a, b, category=None, c=None, d=None):
    return {"model_a": a, "model_b": b, "reject_category": category, "model_c": c, "model_d": d}


def run_meta(**extra):
    return {"run_id": "run-1", "round_index": 0, "task_id": "TASK-9999", **extra}


CASES = {
    "p0_ho_paths_unresolved": case(),
    "p1_touches_ho": case(changed_files=["bin/plangate"], allowed_paths=["bin/**"]),
    "p1.5_scope_violation": case(changed_files=["docs/other/outside.md"]),
    "p1.6_production_without_package": case(production=True),
    "p1.65_source_sha_mismatch": case(production=True, plan_package=package("fff9999")),
    "p1.7_c1_fail": case(gates={"c1": "FAIL", "breakdown": "pass"}),
    "p1.7_gates_missing": case(gates=None),
    "p1.9_size_mismatch": case(changed_files=[f"docs/workflows/ai-loop/{n}.md" for n in "abc"]),
    "p1.95_cost_cap": case(run=run_meta(round_index=3, cost_cap=2)),
    "p2_lite_false": case(lite={**BASE["lite"], "reversible": False}),
    "p3_class_merge": case(**{"class": "merge"}),
    "p4_reject_approve": case(verdicts=verdicts("reject", "approve")),
    "p4_reject_reject": case(verdicts=verdicts("reject", "reject", "logic")),
    "p5_critical": case(verdicts=verdicts("approve", "reject", "security_break")),
    "p5_major": case(verdicts=verdicts("approve", "reject", "public_api")),
    "p5_minor_cd_missing": case(verdicts=verdicts("approve", "reject", "naming")),
    "p5_minor_cd_approve": case(verdicts=verdicts("approve", "reject", "naming", "approve", "approve")),
    "p5_minor_cd_split": case(verdicts=verdicts("approve", "reject", "naming", "approve", "reject")),
    "p5_minor_cd_reject": case(verdicts=verdicts("approve", "reject", "naming", "reject", "reject")),
    "p6_approve_approve": case(),
    "p6_with_run": case(run=run_meta()),
    "p6_production": case(production=True, plan_package=package("abc1234")),
}


def main(argv):
    arbiter, ho_paths, output = argv[:3]
    declarations = json.loads(pathlib.Path(argv[3]).read_text(encoding="utf-8")) if len(argv) > 3 else None
    results = {}
    for name, data in CASES.items():
        if declarations is not None:
            data = {**data, "declarations": declarations}
        ho = "nonexistent/ho-paths.md" if name.startswith("p0_") else ho_paths
        proc = subprocess.run(
            [sys.executable, arbiter, "--ho-paths", ho, "--timestamp", TIMESTAMP],
            input=json.dumps(data), capture_output=True, text=True, check=False,
        )
        results[name] = {
            "exit": proc.returncode,
            "record": json.loads(proc.stdout) if proc.stdout else None,
            "reason": proc.stderr.strip(),
        }
    text = json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True)
    pathlib.Path(output).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
