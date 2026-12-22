import unittest
from trace import fixture, inspect_trace


class TraceTest(unittest.TestCase):
    def test_history(self):
        data = fixture()
        self.assertEqual(len(data["cases"]), 10)
        self.assertEqual(inspect_trace(data), [])
        self.assertEqual(data["specs"][0]["prs"], [1, 2])
        self.assertEqual(data["cases"][-1]["active"], ["user@2"])

    def test_invalid(self):
        for field, value in [("key", "admin@1"), ("approval", ""),
                             ("previous", "unknown"), ("links", [])]:
            data = fixture()
            data["specs"][0][field] = value
            self.assertTrue(inspect_trace(data), field)
