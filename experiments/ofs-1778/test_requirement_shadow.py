"""Synthetic AC-1 defined independently of the two plans. Observation only."""
from copy import deepcopy
from itertools import product
import unittest

from shadow import observe
from test_shadow import BASE


def inspect_ac1(reference, effective):
    """AC-1 v1 requires build and lint, then tests and a report."""
    result = observe(reference, effective)
    if result["shadow"] != "MATCH":
        return result["shadow"], "unknown"
    plan = result["projection"]
    if (plan["source"], plan["version"]) != ("plan-1", "v1"):
        return result["shadow"], "unknown"
    stages = {s["id"]: s for s in plan["stages"]}
    for stage, done, check in (("code", "build", "lint"), ("qa", "report", "tests")):
        if stage not in stages or done not in stages[stage]["done"] or check not in stages[stage]["checks"]:
            return result["shadow"], "gap"
    covered = "code" in stages["qa"]["needs"]
    return result["shadow"], "covered" if covered else "gap"


class RequirementShadow(unittest.TestCase):
    def test_common_omissions(self):
        for dep, check, report in product((False, True), repeat=3):
            plan = deepcopy(BASE)
            qa = plan["stages"][1]
            if not dep:
                qa["needs"] = []
            if not check:
                qa["checks"] = ["lint"]
            if not report:
                qa["done"] = ["build"]
            expected = "covered" if dep and check and report else "gap"
            self.assertEqual(inspect_ac1(plan, deepcopy(plan)), ("MATCH", expected))

    def test_unknown_is_not_coverage(self):
        other = dict(BASE, version="v2")
        self.assertEqual(inspect_ac1(other, other), ("MATCH", "unknown"))
        self.assertEqual(inspect_ac1(BASE, other), ("HOLD", "unknown"))
        self.assertEqual(inspect_ac1({}, {}), ("HOLD", "unknown"))

    def test_each_required_stage_and_code_obligation(self):
        for key, replacement in (("done", ["report"]), ("checks", ["tests"])):
            plan = deepcopy(BASE)
            plan["stages"][0][key] = replacement
            self.assertEqual(inspect_ac1(plan, deepcopy(plan)), ("MATCH", "gap"))
        for stage in BASE["stages"]:
            lone = dict(BASE, stages=[dict(stage, needs=[])])
            self.assertEqual(inspect_ac1(lone, deepcopy(lone)), ("MATCH", "gap"))

    def test_source_scope_and_order(self):
        unrelated = dict(BASE, source="other")
        self.assertEqual(inspect_ac1(unrelated, unrelated), ("MATCH", "unknown"))
        reverse = dict(BASE, stages=list(reversed(BASE["stages"])))
        self.assertEqual(inspect_ac1(reverse, deepcopy(reverse)), ("MATCH", "covered"))
