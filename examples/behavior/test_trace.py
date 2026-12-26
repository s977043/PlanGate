import unittest
from trace import fixture, inspect_trace


class TraceTest(unittest.TestCase):
    def test_history(self):
        data = fixture()
        self.assertEqual(len(data["cases"]), 10)
        self.assertEqual(inspect_trace(data), [])
        self.assertEqual(data["specs"][0]["prs"], [1, 2])
        self.assertEqual(data["cases"][-1]["active"], ["user@3"])

    def test_revert(self):
        data = fixture()
        versions = [v for v in data["specs"] if v["given"] == "user"]
        first, changed, reverted = versions
        self.assertNotEqual(first["then"], changed["then"])
        self.assertEqual(first["then"], reverted["then"])
        self.assertEqual(reverted["previous"], changed["key"])
        for index, current in [(5, changed), (9, reverted)]:
            case = data["cases"][index]
            self.assertEqual(case["active"], [current["key"]])
            self.assertEqual(case["tests"][0]["key"], first["key"])

    def test_invalid(self):
        for field, value in [("key", "admin@1"), ("approval", ""),
                             ("previous", "unknown"), ("links", [])]:
            data = fixture()
            data["specs"][0][field] = value
            self.assertTrue(inspect_trace(data), field)
