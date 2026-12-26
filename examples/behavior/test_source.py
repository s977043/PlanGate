import shutil
import tempfile
import unittest
from pathlib import Path

from approved_source import ROOT, TASK, read_source


class Source(unittest.TestCase):
    def test_binding(self):
        original = ROOT / "docs/working" / TASK
        source = read_source(original)
        self.assertIn("PLANGATE_VALIDATION_BIAS", source["expected"])
        self.assertFalse(source["identityVerified"])
        for name in ["plan.md", "approvals/c3.json"]:
            with tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                (directory / "approvals").mkdir()
                for file in ["plan.md", "approvals/c3.json"]:
                    shutil.copyfile(original / file, directory / file)
                with (directory / name).open("ab") as stream:
                    stream.write(b" ")
                with self.assertRaises(ValueError):
                    read_source(directory)
