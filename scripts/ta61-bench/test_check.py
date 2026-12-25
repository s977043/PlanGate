"""Run with TA61_BASELINE=/absolute/path/to/serial-run python3 test_check.py."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).with_name("check.py")


class EvidenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = Path(os.environ["TA61_BASELINE"]).resolve()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.copy = Path(tmp.name) / "candidate"
        shutil.copytree(self.base, self.copy)
        self.log = self.copy / "15.log"

    def verify(self, expected=False):
        proc = subprocess.run([sys.executable, str(CHECK), str(self.base), str(self.copy)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode == 0, expected, proc.stderr or proc.stdout)

    def test_control(self):
        self.verify(expected=True)

    def test_missing_rc(self):
        (self.copy / "14.rc").unlink()
        self.verify()

    def test_nonzero_child(self):
        (self.copy / "15.rc").write_text("1\n")
        self.verify()

    def test_nested_failure_with_green_summary(self):
        self.log.write_text("[FAIL] injected\n" + self.log.read_text())
        self.verify()

    def test_skip_reason(self):
        self.log.write_text(self.log.read_text().replace("[SKIP]", "[SKIP] changed", 1))
        self.verify()

    def test_duplicate_pass(self):
        text = self.log.read_text()
        event = next(line for line in text.splitlines() if line.startswith("[PASS]"))
        self.log.write_text(event + "\n" + text)
        self.verify()

    def test_missing_end(self):
        self.log.write_text(self.log.read_text().replace("[extras] <<<", "lost", 1))
        self.verify()

    def test_swapped_groups(self):
        text = self.log.read_text()
        a, b, c = [m.start() for m in re.finditer(r"^\[extras\] >>>", text, re.M)][:3]
        self.log.write_text(text[:a] + text[b:c] + text[a:b] + text[c:])
        self.verify()

    def test_reused_log(self):
        shutil.copyfile(self.copy / "14.log", self.log)
        self.verify()

    def test_degree(self):
        meta = self.copy / "meta"
        sha, degree, mode = meta.read_text().split()
        meta.write_text(f"{sha} {6-int(degree)} {mode}\n")
        self.verify()

    def test_overlap_claim(self):
        meta = self.copy / "meta"
        meta.write_text(meta.read_text().replace("False", "True"))
        self.verify()

    def test_missing_timestamp(self):
        times = self.copy / "times"
        times.write_text(times.read_text().split("\n", 1)[1])
        self.verify()


if __name__ == "__main__":
    unittest.main()
