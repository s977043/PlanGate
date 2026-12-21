"""EHS-2 structure and DS-930 synthetic evidence replay. Never grants approval."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = (ROOT / "docs/working/templates/handoff.md").read_text(encoding="utf-8")


class HandoffTest(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.path = Path(sandbox.name) / "handoff.md"
        relative = Path("scripts/hooks/check-handoff-elements.sh")
        self.hook = self.path.parent / relative
        self.hook.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / relative, self.hook)

    def check_hook(self, text, code=0, message="PASS", strict=True, bypass=False):
        self.path.write_text(text, encoding="utf-8")
        env = dict(os.environ, PLANGATE_HOOK_STRICT=str(int(strict)),
                   PLANGATE_BYPASS_HOOK=str(int(bypass)))
        run = subprocess.run(["sh", self.hook, self.path], env=env, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(run.returncode, code, run.stdout)
        self.assertIn(message, run.stdout)

    def test_numbers(self):
        def headings(numbers):
            return "".join(f"## {n}. title\n" for n in numbers)

        self.check_hook(headings("76543211"))
        for missing in "123456":
            with self.subTest(missing=missing):
                duplicate = "2" if missing == "1" else "1"
                text = headings("123456".replace(missing, "") + "77" + duplicate)
                self.check_hook(text, 1, "missing sections: " + missing)
        repeated = headings("111111")
        self.check_hook(repeated, 1, "missing sections: 2 3 4 5 6")
        self.check_hook(repeated, 0, "WARNING", strict=False)
        self.check_hook(repeated, 0, "BYPASS", bypass=True)
        self.check_hook("", 1, "BLOCK")
        self.check_hook(headings("12345") + "## 60. x\n### 6. x\n## 6x\n", 1, "BLOCK")

    def test_external_example(self):
        self.check_hook(TEMPLATE)
        example = next(block for block in re.findall(r"<!--(.*?)-->", TEMPLATE, re.S)
                       if "OP-4" in block)
        for marker in ("§1 基準", "§2 残余リスク", "§4 説明", "§5 観測", "§5 判断",
                       "§6 照合", "s1→s2", "on→off", "未判断なら保留"):
            self.assertIn(marker, example)

    def test_evidence_replay(self):
        cases = [
            ("label", "Save", "保存", "日本語化", "表示幅"),
            ("dep", "v1", "v2", "互換性修正", "推移依存"),
            ("role", "write", "read", "権限縮小", "更新不可"),
            ("external", "on", "off", "連携停止", "反映遅延"),
        ]
        # Synthetic records only. Re-read the rendered sections, including the
        # observation reference. A human label alone cannot identify the reviewer.
        complete = held = 0
        for name, before, after, reason, risk in cases:
            target = name + ("@s2" if name == "external" else "@git2")
            observation = {target: (before, after)}
            fields = {
                1: f"AC {target}={after}",
                2: risk,
                4: f"B {reason}",
                5: f"audit/{target} D-4 human A",
                6: f"V {target}={after}",
            }
            variants = {
                "ok": ({}, None),
                "ai": ({6: f"AI {target}={after}"}, "verification"),
                "stale": ({6: f"V {name}@old={after}"}, "revision"),
                "noEvidence": ({}, "observation"),
                "noActor": ({5: f"audit/{target} D-4 human"}, "actor"),
                "noReason": ({4: "B"}, "reason"),
                "noRisk": ({2: ""}, "risk"),
            }
            for fault, (changes, expected) in variants.items():
                with self.subTest(change=name, fault=fault):
                    rows = {**fields, **changes}
                    text = TEMPLATE
                    for section, value in rows.items():
                        heading = re.search(rf"^## {section}\. .*", text, re.M).group()
                        text = text.replace(heading, heading + "\n" + value, 1)
                    self.check_hook(text)
                    evidence = {} if fault == "noEvidence" else observation
                    actual = missing_evidence(self.path.read_text(encoding="utf-8"), evidence)
                    self.assertEqual(actual, expected)
                    if actual is None:
                        complete += 1
                    else:
                        held += 1
        self.assertEqual((complete, held), (4, 24))


def missing_evidence(text, observations):
    """Test oracle for the synthetic first lines, not a general Markdown parser."""
    rows = dict(re.findall(r"^## ([1-6])\. [^\n]*\n([^\n]*)", text, re.M))
    target, result = rows["1"].split()[1].split("=")
    verifier, observed = rows["6"].split()
    if verifier != "V":
        return "verification"
    if observed != f"{target}={result}":
        return "revision"
    ref, decision, kind, *actor = rows["5"].split()
    pair = observations.get(target)
    if ref != "audit/" + target or not pair or not pair[0] or pair[1] != result:
        return "observation"
    if not actor or kind != "human" or not decision:
        return "actor"
    if len(rows["4"].split()) < 2:
        return "reason"
    if not rows["2"].strip():
        return "risk"
    return None


if __name__ == "__main__":
    unittest.main()
