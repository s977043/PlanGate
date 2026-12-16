import tempfile
import unittest
from pathlib import Path

from check_links import broken


class LinkTest(unittest.TestCase):
    def test_public_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "index.html").write_text('<h1 id="先頭">Start</h1>')
            (root / "pages").mkdir()
            (root / "pages/help.html").write_text("""
                <a href="../#%E5%85%88%E9%A0%AD">OK</a>
                <a href="/PlanGate/index.html?test#先頭">OK</a>
                <a href="https://github.com/">external</a>
                <a href="../../../plugin/plangate/README.md">outside</a>
                <a href="../#missing">anchor</a>
                <a href="gone.html">gone</a>""")
            self.assertEqual(broken(root), {
                ("pages/help.html", "../../../plugin/plangate/README.md", "outside /PlanGate/"),
                ("pages/help.html", "../#missing", "missing anchor"),
                ("pages/help.html", "gone.html", "missing file"),
            })


if __name__ == "__main__":
    unittest.main()
