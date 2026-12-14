#!/usr/bin/env python3
"""Black-box regression tests for Issue #1636, using disposable fixtures only.

Run: PLANGATE_TEST_INSTALLER=/absolute/path/install.sh python3 tests/test_installer_ownership.py -v
The script under test must be self-contained or ship its helper relative to the
installer. Set PLANGATE_TEST_HELPER to that helper's relative path if needed.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest

INSTALLER = Path(os.environ.get('PLANGATE_TEST_INSTALLER', Path(__file__).resolve().parents[1] / 'install.sh')).resolve()
MIGRATION_DOC = Path(__file__).resolve().parents[1] / 'docs' / 'plangate-plugin-migration.md'
DOC_REF = 'docs/plangate-plugin-migration.md'
E1 = '--force cannot update'
NOTHING_REMOVED = 'nothing was removed'
WARN_LEGACY = 'WARNING: legacy manifest found'
RETAINED_LEGACY = 'legacy manifest retained'
DONE = 'インストール完了'
GIT = ['git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', '-c', 'commit.gpgsign=false', '-c', 'tag.gpgsign=false']

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='plangate-1636-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(os.path.realpath(self.temp.name))
        self.repo = self.root / 'repo'
        self.make_repo(self.repo)
        self.plugin = self.repo / 'plugin' / 'plangate'
        self.dest = self.root / 'target'
        self.manifest = self.dest / 'plangate-manifest.json'
        self.v2 = self.dest / 'plangate-owned-v2.json'

    def make_repo(self, repo):
        repo.mkdir(parents=True)
        shutil.copy2(INSTALLER, repo / 'install.sh')
        helper = os.environ.get('PLANGATE_TEST_HELPER')
        if helper:
            helper_path = Path(helper)
            if helper_path.is_absolute() or '..' in helper_path.parts:
                raise ValueError('helper must be a repository-relative path')
            (repo / helper_path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(INSTALLER.parent / helper_path, repo / helper_path)
        plugin = repo / 'plugin' / 'plangate'
        self.put(plugin / '.claude-plugin/plugin.json', '{"version":"1.0.0"}')
        self.put(plugin / 'agents/existing.md', 'distribution existing\n')
        self.put(plugin / 'agents/new.md', 'distribution new\n')
        self.put(plugin / 'skills/example/SKILL.md', 'distribution skill\n')
        self.put(plugin / 'skills/example/sub/data.txt', 'distribution data\n')

    def put(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def run_installer(self, *args, rc=0, expect=(), absent=(), target=None, cwd=None, env=None, repo=None):
        target = self.dest if target is None else target
        command = ['sh', str((repo or self.repo) / 'install.sh'), '--target', str(target), *args]
        environment = {**os.environ, 'PLANGATE_SETUP_HINT': '0'}
        for key, value in (env or {}).items():
            if value is None:
                environment.pop(key, None)
            else:
                environment[key] = value
        result = subprocess.run(command, cwd=cwd or self.root, env=environment, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(result.returncode, rc, result.stdout)
        for text in expect:
            self.assertIn(text, result.stdout)
        for text in absent:
            self.assertNotIn(text, result.stdout)
        return result

    def install(self, *args, **kwargs):
        return self.run_installer('--claude', *args, **kwargs)

    def uninstall(self, *args, **kwargs):
        return self.run_installer('--uninstall', *args, **kwargs)

    def snapshot(self, base=None):
        base = self.dest if base is None else base
        if not os.path.lexists(base):
            return None
        result = {}
        for p in sorted(base.rglob('*')):
            key = str(p.relative_to(base))
            result[key] = ('symlink', os.readlink(p)) if p.is_symlink() else ('file', p.read_bytes()) if p.is_file() else ('dir',)
        return result

    def deletion_set(self, output):
        return {line.split('WOULD DELETE: ', 1)[1] for line in output.splitlines() if 'WOULD DELETE: ' in line}

    def put_legacy(self, *files):
        self.put(self.manifest, json.dumps({'version': 'old', 'files': [str(f) for f in files]}))
        return self.manifest.read_bytes()

    def test_preexisting_and_new_file_lifecycle(self):
        existing = self.dest / 'agents/existing.md'
        self.put(existing, 'original user content\n')
        self.install()
        self.assertEqual(existing.read_text(), 'original user content\n')
        new = self.dest / 'agents/new.md'
        self.assertTrue(new.is_file())
        self.uninstall()
        self.assertEqual(existing.read_text(), 'original user content\n')
        self.assertFalse(new.exists())
        self.assertFalse((self.dest / 'skills/example/SKILL.md').exists())

    def test_reinstall_preserves_owned_file(self):
        self.install()
        self.install()
        self.uninstall()
        self.assertFalse((self.dest / 'agents/new.md').exists())
        self.assertFalse((self.dest / 'skills/example/SKILL.md').exists())

    def test_modified_file_survives_uninstall_after_reinstall(self):
        self.install()
        edited = self.dest / 'agents/new.md'
        edited.write_text('user edits\n')
        self.install()
        self.uninstall()
        self.assertEqual(edited.read_text(), 'user edits\n')
        self.assertFalse((self.dest / 'agents/existing.md').exists())

    def test_user_added_file_inside_owned_directory_survives(self):
        self.install()
        extra = self.dest / 'skills/example/user.txt'
        self.put(extra, 'user content\n')
        self.uninstall()
        self.assertEqual(extra.read_text(), 'user content\n')

    def test_legacy_manifest_never_authorizes_deletion(self):
        # TC-13(a)
        existing = self.dest / 'agents/existing.md'
        self.put(existing, 'user data\n')
        old = self.put_legacy(existing)
        self.uninstall(rc=1, expect=(NOTHING_REMOVED, 'Migrating from a v1 manifest', DOC_REF))
        self.assertEqual(self.manifest.read_bytes(), old)
        self.assertEqual(existing.read_text(), 'user data\n')

    def test_legacy_manifest_followed_by_install_and_uninstall(self):
        # TC-13(b)
        existing = self.dest / 'agents/existing.md'
        self.put(existing, 'user data\n')
        old = self.put_legacy(existing)
        self.install(expect=(WARN_LEGACY, DOC_REF, 'protected existing: agents/existing.md'))
        self.assertEqual(existing.read_text(), 'user data\n')
        recorded = set(json.loads(self.v2.read_text())['files'])
        self.assertNotIn('agents/existing.md', recorded)
        self.uninstall()
        for rel in recorded:
            self.assertFalse((self.dest / rel).exists(), rel)
        self.assertEqual(existing.read_text(), 'user data\n')
        self.assertEqual(self.manifest.read_bytes(), old)

    def test_install_dry_run_does_not_write(self):
        self.put(self.dest / 'agents/existing.md', 'user data\n')
        before = self.snapshot()
        self.install('--dry-run')
        self.assertEqual(self.snapshot(), before)

    def test_uninstall_dry_run_does_not_write_and_matches_candidates(self):
        self.install()
        edited = self.dest / 'agents/new.md'
        edited.write_text('user edits\n')
        owned = self.dest / 'agents/existing.md'
        before = self.snapshot()
        result = self.uninstall('--dry-run')
        self.assertEqual(self.snapshot(), before)
        self.assertIn('existing.md', result.stdout)
        expected = self.deletion_set(result.stdout)
        deletion_lines = [line for line in result.stdout.splitlines() if 'WOULD DELETE:' in line]
        self.assertFalse(any('new.md' in line for line in deletion_lines), result.stdout)
        files_before = {str(p.relative_to(self.dest)) for p in self.dest.rglob('*') if p.is_file()}
        self.uninstall()
        files_after = {str(p.relative_to(self.dest)) for p in self.dest.rglob('*') if p.is_file()}
        self.assertEqual(files_before - files_after, expected)
        self.assertFalse(owned.exists())
        self.assertEqual(edited.read_text(), 'user edits\n')

    def test_force_protects_unowned_and_edited_files(self):
        existing = self.dest / 'agents/existing.md'
        self.put(existing, 'user original\n')
        self.install()
        edited = self.dest / 'agents/new.md'
        edited.write_text('user edits\n')
        self.install('--force', expect=('protected existing: agents/existing.md', 'protected existing: agents/new.md'))
        self.assertEqual(existing.read_text(), 'user original\n')
        self.assertEqual(edited.read_text(), 'user edits\n')
        self.uninstall(expect=('retained (modified or unsafe): agents/new.md',))
        self.assertEqual(existing.read_text(), 'user original\n')
        self.assertEqual(edited.read_text(), 'user edits\n')

    def test_force_updates_owned_unchanged_file(self):
        self.install()
        self.put(self.plugin / 'agents/new.md', 'updated distribution\n')
        self.install('--force')
        installed = self.dest / 'agents/new.md'
        self.assertEqual(installed.read_text(), 'updated distribution\n')
        self.uninstall()
        self.assertFalse(installed.exists())

    def test_missing_receipt_expires_on_uninstall(self):
        self.install()
        p = self.dest / 'agents/new.md'
        original = p.read_bytes()
        p.unlink()
        self.uninstall()
        p.write_bytes(original)
        self.uninstall()
        self.assertEqual(p.read_bytes(), original)

    def test_same_content_replacement_is_protected(self):
        self.install()
        p = self.dest / 'agents/new.md'
        replacement = self.dest / 'agents/replacement.tmp'
        replacement.write_bytes(p.read_bytes())
        replacement.replace(p)
        self.uninstall()
        self.assertTrue(p.exists())

    def test_metadata_edit_is_protected(self):
        self.install()
        p = self.dest / 'agents/new.md'
        p.chmod(p.stat().st_mode ^ 0o100)
        self.uninstall()
        self.assertTrue(p.exists())

    def test_malformed_v2_manifest_fails_closed(self):
        self.install()
        p = self.dest / 'agents/new.md'
        self.v2.write_text('{bad')
        self.uninstall(rc=1, expect=('invalid ownership manifest',))
        self.assertTrue(p.exists())

    def test_existing_symlinked_parent_is_not_written(self):
        outside = self.root / 'outside-directory'
        outside.mkdir()
        self.dest.mkdir()
        (self.dest / 'agents').symlink_to(outside, target_is_directory=True)
        self.install(expect=('protected symlink: agents/new.md',))
        self.assertEqual(list(outside.iterdir()), [])

    def test_parent_replaced_with_symlink_is_not_traversed(self):
        self.install()
        (self.dest / 'agents').rename(self.root / 'original-agents')
        outside = self.root / 'outside-directory'
        outside.mkdir()
        self.put(outside / 'new.md', 'distribution new\n')
        (self.dest / 'agents').symlink_to(outside, target_is_directory=True)
        self.uninstall(expect=('retained (modified or unsafe): agents/new.md',))
        self.assertEqual((outside / 'new.md').read_text(), 'distribution new\n')

    def test_symlink_replacement_does_not_delete_target(self):
        self.install()
        outside = self.root / 'outside.txt'
        self.put(outside, 'outside user data\n')
        owned = self.dest / 'agents/new.md'
        owned.unlink()
        owned.symlink_to(outside)
        self.uninstall(expect=('retained (modified or unsafe): agents/new.md',))
        self.assertEqual(outside.read_text(), 'outside user data\n')
        self.assertTrue(owned.is_symlink())

    # TC-01
    def test_symlinked_ancestor_target_installs_and_uninstalls(self):
        (self.root / 'real').mkdir()
        (self.root / 'link').symlink_to('real', target_is_directory=True)
        target = self.root / 'link' / 'proj'
        self.install(target=target, absent=('symlink in target path',))
        installed = self.root / 'real/proj/agents/new.md'
        self.assertTrue(installed.is_file())
        self.uninstall(target=target, absent=('symlink in target path',))
        self.assertFalse(installed.exists())

    # TC-02
    def test_target_itself_symlink_dotfiles(self):
        (self.root / 'dotfiles/claude').mkdir(parents=True)
        dot = self.root / 'dot'
        dot.symlink_to('dotfiles/claude', target_is_directory=True)
        self.install(target=dot)
        self.assertTrue(dot.is_symlink())
        self.assertTrue((self.root / 'dotfiles/claude/plangate-owned-v2.json').is_file())

    # TC-03
    def test_symlink_root_with_symlinked_parent_inside_is_not_written(self):
        real = self.root / 'C'
        real.mkdir()
        out = self.root / 'out'
        out.mkdir()
        (real / 'agents').symlink_to(out, target_is_directory=True)
        link = self.root / 'l'
        link.symlink_to('C', target_is_directory=True)
        self.install(target=link, expect=('protected symlink: agents/new.md',))
        self.assertEqual(list(out.iterdir()), [])

    # TC-04(a)
    def test_symlink_root_parent_replaced_after_install_is_not_traversed(self):
        real = self.root / 'C'
        real.mkdir()
        link = self.root / 'l'
        link.symlink_to('C', target_is_directory=True)
        self.install(target=link)
        moved = self.root / 'moved-agents'
        (real / 'agents').rename(moved)
        (real / 'agents').symlink_to(moved, target_is_directory=True)
        before = (moved / 'new.md').read_bytes()
        self.uninstall(target=link, expect=('retained (modified or unsafe): agents/new.md',))
        self.assertEqual((moved / 'new.md').read_bytes(), before)

    # TC-04(b)
    def test_symlink_root_file_replaced_with_symlink_is_not_deleted(self):
        real = self.root / 'C'
        real.mkdir()
        link = self.root / 'l'
        link.symlink_to('C', target_is_directory=True)
        self.install(target=link)
        outside = self.root / 'outside.txt'
        self.put(outside, 'outside user data\n')
        owned = real / 'agents/new.md'
        owned.unlink()
        owned.symlink_to(outside)
        self.uninstall(target=link, expect=('retained (modified or unsafe): agents/new.md',))
        self.assertEqual(outside.read_text(), 'outside user data\n')

    # TC-05
    def test_symlinked_manifest_is_rejected(self):
        self.dest.mkdir()
        outm = self.root / 'outm.json'
        outm.write_text('{}')
        self.v2.symlink_to(outm)
        self.install(rc=1, expect=('symlink in manifest path',))
        self.assertEqual(outm.read_text(), '{}')

    # TC-06
    def test_root_spellings_share_one_record(self):
        real = self.root / 'real'
        real.mkdir()
        (self.root / 'l').symlink_to('real', target_is_directory=True)
        self.install(target=self.root / 'l')
        keys = list(json.loads((real / 'plangate-owned-v2.json').read_text())['files'])
        self.assertTrue(keys)
        self.assertFalse([k for k in keys if k.startswith('/')], keys)
        sets = []
        for spelling in (str(real), 'l', 'l/../real/', str(real) + '/'):
            result = self.uninstall('--dry-run', target=spelling, cwd=self.root)
            sets.append(self.deletion_set(result.stdout))
        self.assertTrue(sets[0])
        for s in sets[1:]:
            self.assertEqual(s, sets[0])
        self.uninstall(target=real)
        self.assertFalse((real / 'agents/new.md').exists())

    # TC-07
    def test_root_repointed_to_copy_is_not_deleted(self):
        a = self.root / 'A'
        a.mkdir()
        link = self.root / 'l'
        link.symlink_to('A', target_is_directory=True)
        self.install(target=link)
        b = self.root / 'B'
        shutil.copytree(a, b, symlinks=True)
        link.unlink()
        link.symlink_to('B', target_is_directory=True)
        self.uninstall(target=link, expect=('retained (modified or unsafe): agents/new.md',))
        self.assertTrue((b / 'agents/new.md').exists())

    # TC-08
    def test_unresolved_symlink_targets_are_rejected(self):
        (self.root / 'dang').symlink_to('nowhere')
        (self.root / 'd').symlink_to('nowhere2')
        (self.root / 'loop-a').symlink_to('loop-b')
        (self.root / 'loop-b').symlink_to('loop-a')
        for target in ('dang', 'd/x', 'd/../y', 'loop-a'):
            with self.subTest(target=target):
                self.install(target=target, cwd=self.root, rc=1, expect=('unresolved symlink in target path',))
        for name in ('nowhere', 'nowhere2', 'y'):
            self.assertFalse(os.path.lexists(self.root / name), name)

    # TC-09
    def test_unresolved_symlink_rejected_for_dry_run_and_uninstall(self):
        (self.root / 'dang').symlink_to('nowhere')
        self.install('--dry-run', target=self.root / 'dang', rc=1, expect=('unresolved symlink in target path',))
        self.uninstall(target=self.root / 'dang', rc=1, expect=('unresolved symlink in target path',))
        self.assertFalse(os.path.lexists(self.root / 'nowhere'))

    def legacy_only_fixture(self):
        new = self.dest / 'agents/new.md'
        self.put(new, 'user version\n')
        old = self.put_legacy(new)
        return new, old

    # TC-10
    def test_legacy_only_force_stops_before_writing(self):
        self.legacy_only_fixture()
        before = self.snapshot()
        self.install('--force', rc=1, expect=('legacy manifest found', E1, DOC_REF, 'Migrating from a v1 manifest'))
        self.assertEqual(self.snapshot(), before)

    # TC-11
    def test_legacy_only_without_force_warns_and_proceeds(self):
        new, old = self.legacy_only_fixture()
        self.install(expect=(WARN_LEGACY, DOC_REF, 'protected existing: agents/new.md'))
        self.assertEqual(new.read_text(), 'user version\n')
        self.assertEqual((self.dest / 'agents/existing.md').read_text(), 'distribution existing\n')
        recorded = json.loads(self.v2.read_text())['files']
        self.assertIn('agents/existing.md', recorded)
        self.assertNotIn('agents/new.md', recorded)
        self.assertEqual(self.manifest.read_bytes(), old)

    # TC-12
    def test_legacy_only_dry_run_writes_nothing(self):
        self.legacy_only_fixture()
        before = self.snapshot()
        self.install('--force', '--dry-run', rc=1, expect=(E1, DOC_REF))
        self.assertEqual(self.snapshot(), before)
        self.install('--dry-run', expect=(WARN_LEGACY, DOC_REF))
        self.assertEqual(self.snapshot(), before)

    # TC-14
    def test_migration_procedure_from_document(self):
        doc = MIGRATION_DOC.read_text(encoding='utf-8')
        self.assertIn('Migrating from a v1 manifest', doc)
        compare = [line.strip() for line in doc.splitlines() if 'cmp' in line and 'git -C <clone>' in line]
        self.assertEqual(len(compare), 1, compare)
        template = compare[0]
        subprocess.run(['git', 'init', '-q', str(self.repo)], check=True)
        subprocess.run([*GIT, '-C', str(self.repo), 'add', '-A'], check=True)
        subprocess.run([*GIT, '-C', str(self.repo), 'commit', '-q', '-m', 'dist'], check=True)
        subprocess.run([*GIT, '-C', str(self.repo), 'tag', 'v1.0.0'], check=True)
        files = {
            'agents/new.md': 'distribution new\n',
            'agents/existing.md': 'user data\n',
            'agents/empty.md': '',
            'skills/example/SKILL.md': 'distribution skill\n',
            'skills/example/user.txt': 'user content\n',
        }
        for rel, text in files.items():
            self.put(self.dest / rel, text)
        self.put(self.manifest, json.dumps({'version': '1.0.0', 'files': [str(self.dest / 'agents/new.md'), str(self.dest / 'agents/existing.md'), str(self.dest / 'agents/empty.md'), str(self.dest / 'skills/example')]}))

        def same(rel, version='1.0.0'):
            command = (template.replace('<clone>', "'" + str(self.repo) + "'").replace('<version>', version)
                       .replace('<相対パス>', rel).replace('<導入先のファイル>', "'" + str(self.dest / rel) + "'"))
            self.assertNotIn('<', command)
            return subprocess.run(['sh', '-c', command], cwd=self.root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0

        self.assertFalse(same('agents/new.md', version='9.9.9'))
        self.assertFalse(same('agents/empty.md', version='9.9.9'))
        matched = [rel for rel in files if same(rel)]
        self.assertEqual(sorted(matched), ['agents/new.md', 'skills/example/SKILL.md'])
        for rel in matched:
            (self.dest / rel).unlink()
        self.manifest.rename(self.dest / 'plangate-manifest.json.bak')
        self.install(expect=('protected existing: agents/existing.md',))
        recorded = json.loads(self.v2.read_text())['files']
        for rel in matched:
            self.assertEqual((self.dest / rel).read_text(), files[rel])
            self.assertIn(rel, recorded)
        self.uninstall()
        self.assertFalse((self.dest / 'agents/new.md').exists())
        for rel in ('agents/existing.md', 'agents/empty.md', 'skills/example/user.txt', 'plangate-manifest.json.bak'):
            self.assertTrue((self.dest / rel).exists(), rel)

    # TC-15
    def test_hint_commands_run_from_another_directory(self):
        upstream = self.root / 'upstream'
        self.make_repo(upstream)
        subprocess.run(['git', 'init', '-q', str(upstream)], check=True)
        subprocess.run([*GIT, '-C', str(upstream), 'add', '-A'], check=True)
        subprocess.run([*GIT, '-C', str(upstream), 'commit', '-q', '-m', 'dist'], check=True)
        clone = self.root / "my repo's"
        subprocess.run(['git', 'clone', '-q', str(upstream), str(clone)], check=True)
        real = self.root / "real tgt dir's"
        real.mkdir()
        (self.root / 'lnk x').symlink_to(real.name, target_is_directory=True)
        target = 'lnk x/proj'
        unset = {'PLANGATE_SETUP_HINT': None}
        result = self.install(target=target, cwd=self.root, env=unset, repo=clone, expect=(DONE, 'summary:'))
        update = [line.strip() for line in result.stdout.splitlines() if '--force --target' in line]
        remove = [line.strip() for line in result.stdout.splitlines() if '--uninstall --target' in line]
        self.assertEqual(len(update), 1, result.stdout)
        self.assertEqual(len(remove), 1, result.stdout)
        self.put(upstream / 'plugin/plangate/agents/new.md', 'updated distribution\n')
        subprocess.run([*GIT, '-C', str(upstream), 'commit', '-q', '-am', 'update'], check=True)
        elsewhere = self.root / 'elsewhere'
        elsewhere.mkdir()
        ran = subprocess.run(['sh', '-c', update[0]], cwd=elsewhere, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             env={**os.environ, 'PLANGATE_SETUP_HINT': '0'})
        self.assertEqual(ran.returncode, 0, ran.stdout)
        self.assertEqual((real / 'proj/agents/new.md').read_text(), 'updated distribution\n')
        self.assertFalse((elsewhere / '.claude').exists())
        ran = subprocess.run(['sh', '-c', remove[0]], cwd=elsewhere, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(ran.returncode, 0, ran.stdout)
        self.assertFalse((real / 'proj/agents/new.md').exists())
        other = self.root / 'other-target'
        self.install(target=other, env={'PLANGATE_SETUP_HINT': '0'}, expect=('summary:',), absent=(DONE,))
        self.install('--dry-run', target=self.root / 'dry-target', env=unset, expect=('summary:', '(dry-run)'), absent=(DONE,))

    # TC-16
    def test_ctime_only_change_is_retained(self):
        self.install()
        p = self.dest / 'agents/new.md'
        before = os.lstat(p)
        content = p.read_bytes()
        link = self.dest / 'agents/hardlink.tmp'
        deadline = time.time() + 2
        while True:
            os.link(p, link)
            link.unlink()
            after = os.lstat(p)
            if after.st_ctime_ns != before.st_ctime_ns or time.time() > deadline:
                break
            time.sleep(0.05)
        self.assertEqual(p.read_bytes(), content)
        self.assertEqual(after.st_ino, before.st_ino)
        self.assertEqual(after.st_mode, before.st_mode)
        self.assertNotEqual(after.st_ctime_ns, before.st_ctime_ns)
        self.uninstall(expect=('retained (modified or unsafe): agents/new.md',))
        self.assertTrue(p.exists())

    # TC-22
    def test_migration_keeping_every_file(self):
        for rel in ('agents/existing.md', 'agents/new.md', 'skills/example/SKILL.md', 'skills/example/sub/data.txt'):
            self.put(self.dest / rel, 'kept by user\n')
        self.put(self.dest / 'plangate-manifest.json.bak', '{}')
        self.install('--force', env={'PLANGATE_SETUP_HINT': None}, expect=('copied=0 updated=0',), absent=(DONE,))
        self.assertFalse(self.v2.exists())
        before = self.snapshot()
        self.uninstall(rc=1, expect=(NOTHING_REMOVED,), absent=('Migrating from a v1 manifest',))
        self.assertEqual(self.snapshot(), before)

    # TC-25
    def test_uninstall_without_any_manifest_fails(self):
        self.put(self.dest / 'agents/existing.md', 'user data\n')
        before = self.snapshot()
        for args in ((), ('--dry-run',)):
            with self.subTest(args=args):
                self.uninstall(*args, rc=1, expect=(NOTHING_REMOVED,), absent=('Migrating from a v1 manifest',))
                self.assertEqual(self.snapshot(), before)

    # TC-23
    def test_ascii_stdout_does_not_fail_after_writing(self):
        result = self.install(env={'PYTHONIOENCODING': 'ascii', 'PLANGATE_SETUP_HINT': None}, absent=('Traceback',))
        self.assertIn('agents/new.md', json.loads(self.v2.read_text())['files'])
        self.assertIn('summary:', result.stdout)

    # TC-24
    def test_no_completion_hint_without_changes(self):
        unset = {'PLANGATE_SETUP_HINT': None}
        self.install()
        self.install(env=unset, expect=('copied=0 updated=0 protected=4',), absent=(DONE,))
        for rel in ('agents/existing.md', 'agents/new.md', 'skills/example/SKILL.md', 'skills/example/sub/data.txt'):
            (self.dest / rel).write_text('user edits\n')
        self.install('--force', env=unset, expect=('copied=0 updated=0 protected=4',), absent=(DONE,))
        self.v2.write_text('{bad')
        self.install(env=unset, rc=1, absent=(DONE,))

    # TC-E01
    def test_real_macos_tmp_target(self):
        if not os.path.islink('/tmp'):
            self.skipTest('/tmp is not a symlink on this platform; TC-01 covers explicit symlinks')
        base = tempfile.mkdtemp(prefix='plangate-1636-', dir='/tmp')
        self.addCleanup(shutil.rmtree, base, True)
        self.install(target=Path(base) / 'proj')

    # TC-E02
    def test_broken_or_dangling_legacy_manifest_is_not_read(self):
        for kind in ('broken', 'dangling'):
            with self.subTest(kind=kind):
                if os.path.lexists(self.dest):
                    shutil.rmtree(self.dest)
                self.dest.mkdir()
                if kind == 'broken':
                    self.manifest.write_text('{bad')
                else:
                    self.manifest.symlink_to(self.root / 'nowhere-v1')
                before = self.snapshot()
                self.install('--force', rc=1, expect=(E1,), absent=('Traceback',))
                self.assertEqual(self.snapshot(), before)
                self.install(expect=(WARN_LEGACY,), absent=('Traceback',))
                self.assertFalse(os.path.lexists(self.root / 'nowhere-v1'))

    # TC-E03
    def test_target_resolving_to_distribution_source(self):
        link = self.root / 'l'
        link.symlink_to(self.plugin, target_is_directory=True)
        before = self.snapshot(self.plugin)
        self.install(target=link, expect=('protected existing',))
        self.uninstall(target=link, rc=1, expect=(NOTHING_REMOVED,))
        self.assertEqual(self.snapshot(self.plugin), before)
        self.assertFalse((self.plugin / 'plangate-owned-v2.json').exists())

    # TC-E04
    def test_legacy_and_v2_coexisting(self):
        self.install()
        user = self.dest / 'agents/user.md'
        self.put(user, 'user data\n')
        old = self.put_legacy(user)
        self.install('--force', expect=(RETAINED_LEGACY, DOC_REF))
        self.uninstall(expect=(RETAINED_LEGACY, DOC_REF))
        self.assertEqual(user.read_text(), 'user data\n')
        self.assertFalse((self.dest / 'agents/new.md').exists())
        self.assertEqual(self.manifest.read_bytes(), old)

if __name__ == '__main__':
    unittest.main()
