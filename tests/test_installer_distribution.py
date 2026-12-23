#!/usr/bin/env python3
"""Black-box regression tests for Issue #1707 (distribution source validation).

Run: PLANGATE_TEST_INSTALLER=/absolute/path/install.sh python3 tests/test_installer_distribution.py -v
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

INSTALLER = Path(os.environ.get('PLANGATE_TEST_INSTALLER', Path(__file__).resolve().parents[1] / 'install.sh')).resolve()


class DistributionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='plangate-1707-')
        self.addCleanup(temp.cleanup)
        self.root = Path(os.path.realpath(temp.name))
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        shutil.copy2(INSTALLER, self.repo / 'install.sh')
        self.plugin = self.repo / 'plugin' / 'plangate'
        self.put(self.plugin / '.claude-plugin/plugin.json', '{"version":"1.0.0"}')
        self.dest = self.root / 'target'

    def put(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def install(self, *args, rc=0, expect=()):
        result = subprocess.run(['sh', str(self.repo / 'install.sh'), '--claude', '--target', str(self.dest), *args],
                                cwd=self.root, env={**os.environ, 'PLANGATE_SETUP_HINT': '0'}, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(result.returncode, rc, result.stdout)
        for text in expect:
            self.assertIn(text, result.stdout)
        return result

    def test_missing_agents_directory_fails(self):
        self.put(self.plugin / 'skills/example/SKILL.md', 'skill\n')
        self.install(rc=1, expect=('no agent found',))
        self.assertFalse(self.dest.exists())

    def test_empty_agents_directory_fails(self):
        (self.plugin / 'agents').mkdir()
        self.put(self.plugin / 'skills/example/SKILL.md', 'skill\n')
        self.install(rc=1, expect=('no agent found',))
        self.assertFalse(self.dest.exists())

    def test_no_category_fails_including_dry_run(self):
        self.install(rc=1, expect=('no agent found',))
        self.install('--dry-run', rc=1, expect=('no agent found',))
        self.assertFalse(self.dest.exists())

    def test_agents_only_distribution_installs(self):
        self.put(self.plugin / 'agents/a.md', 'agent\n')
        self.install(expect=('copied=1',))
        self.assertTrue((self.dest / 'agents/a.md').is_file())

    def test_agents_with_other_categories_installs(self):
        self.put(self.plugin / 'agents/a.md', 'agent\n')
        self.put(self.plugin / 'skills/example/SKILL.md', 'skill\n')
        self.install(expect=('copied=2',))
        self.assertTrue((self.dest / 'skills/example/SKILL.md').is_file())

    @unittest.skipIf(hasattr(os, 'geteuid') and os.geteuid() == 0, 'root ignores directory permissions')
    def test_unreadable_directory_is_an_error(self):
        self.put(self.plugin / 'agents/a.md', 'agent\n')
        locked = self.plugin / 'skills/locked'
        self.put(locked / 'SKILL.md', 'skill\n')
        locked.chmod(0)
        self.addCleanup(locked.chmod, 0o755)
        self.install(rc=1, expect=('cannot read distribution',))
        self.assertFalse(self.dest.exists())


if __name__ == '__main__':
    unittest.main()
