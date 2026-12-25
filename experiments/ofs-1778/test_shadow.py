import unittest
from copy import deepcopy
from shadow import observe

BASE = dict(source="plan-1", version="v1", approver="human", stages=[
    dict(id="code", needs=[], done=["build"], checks=["lint"]),
    dict(id="qa", needs=["code"], done=["report"], checks=["tests"])])

class TestBlueprint(unittest.TestCase):
    def test_round_trip(self):
        before=deepcopy(BASE)
        obs=observe(BASE, BASE)
        self.assertEqual(obs["projection"], before)
        self.assertEqual(obs["shadow"], "MATCH")
        obs["projection"]["stages"].clear()
        self.assertEqual(before, BASE)

    def test_invalid(self):
        for path, value in [
            (["stages",0,"needs"],["qa"]), (["stages",1,"checks"],[]),
            (["stages",1,"needs"],[]), (["stages",1,"done"],["other"]),
            (["approver"],"bot"), (["version"],"main"), (["hook"],"run"),
            (["stages"],BASE["stages"][:1]), (["stages",1,"id"],"code")]:
            with self.subTest(path=path):
                new=deepcopy(BASE)
                dst=new
                for key in path[:-1]:
                    dst=dst[key]
                dst[path[-1]]=value
                self.assertEqual(observe(BASE,new)["shadow"],"HOLD")
        bad=deepcopy(BASE)
        bad["stages"][0]["needs"]=["qa"]
        self.assertEqual(observe(bad,bad)["shadow"],"HOLD")
