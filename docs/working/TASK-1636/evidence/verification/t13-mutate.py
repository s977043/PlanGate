"""Mutation check for TASK-1636: each mutant must make its named tests fail."""
import os
from pathlib import Path
import subprocess
import sys

repo = Path(sys.argv[1])
work = Path(sys.argv[2])
work.mkdir(parents=True, exist_ok=True)
source = (repo / 'install.sh').read_text(encoding='utf-8')
T = 'InstallerTests.'
TESTS = {
    'TC-01': 'test_symlinked_ancestor_target_installs_and_uninstalls', 'TC-02': 'test_target_itself_symlink_dotfiles',
    'TC-03': 'test_symlink_root_with_symlinked_parent_inside_is_not_written',
    'TC-04a': 'test_symlink_root_parent_replaced_after_install_is_not_traversed',
    'TC-05': 'test_symlinked_manifest_is_rejected', 'TC-06': 'test_root_spellings_share_one_record',
    'TC-07': 'test_root_repointed_to_copy_is_not_deleted', 'TC-08': 'test_unresolved_symlink_targets_are_rejected',
    'TC-10': 'test_legacy_only_force_stops_before_writing', 'TC-11': 'test_legacy_only_without_force_warns_and_proceeds',
    'TC-12': 'test_legacy_only_dry_run_writes_nothing', 'TC-13a': 'test_legacy_manifest_never_authorizes_deletion',
    'TC-15': 'test_hint_commands_run_from_another_directory', 'TC-16': 'test_ctime_only_change_is_retained',
    'TC-23': 'test_ascii_stdout_does_not_fail_after_writing', 'TC-24': 'test_no_completion_hint_without_changes',
    'TC-25': 'test_uninstall_without_any_manifest_fails', 'TC-E04': 'test_legacy_and_v2_coexisting',
}
GUARD = """    if legacy_found and not os.path.lexists(manifest):
        if force:
            fail('legacy manifest found (plangate-manifest.json) and no ownership manifest; '
                 '--force cannot update files this installer does not own. Nothing was changed. ' + migration)
        print('[plangate] WARNING: legacy manifest found (plangate-manifest.json) and no ownership manifest; '
              'files already present stay protected and will not be updated or removed by this installer. ' + migration)
"""
SUMMARY = "    print('[plangate] summary:"
MATCHES = 'return no_symlinks(path) and receipt(path) == expected'
UNINSTALL = """        if legacy_found:
            fail('no ownership manifest (plangate-owned-v2.json); nothing was removed. '
                 'Legacy manifest found (plangate-manifest.json): ' + migration)
        fail('no ownership manifest (plangate-owned-v2.json); nothing was removed')"""
MUTANTS = [
    ('MU-1', [('root = Path(os.path.realpath(target))', 'root = Path(os.path.abspath(target))')], ['TC-01', 'TC-02']),
    ('MU-2', [("    if os.path.islink(current) and not os.path.exists(current):\n        fail('unresolved symlink in target path: ' + current)\n", '')], ['TC-08']),
    ('MU-3', [("                if not no_symlinks(dest):\n                    print('[plangate] protected symlink: '", "                if False:\n                    print('[plangate] protected symlink: '")], ['TC-03']),
    ('MU-4', [(MATCHES, 'return receipt(path) == expected')], ['TC-04a']),
    ('MU-5', [("    if not no_symlinks(manifest):\n        fail('symlink in manifest path')\n", '')], ['TC-05']),
    ('MU-6', [('    if legacy_found and not os.path.lexists(manifest):\n        if force:', '    if False:\n        if force:')], ['TC-10', 'TC-12']),
    ('MU-7', [("        if force:\n            fail('legacy", "        if True:\n            fail('legacy")], ['TC-11', 'TC-12']),
    ('MU-8', [(GUARD, ''), (SUMMARY, GUARD + SUMMARY)], ['TC-10']),
    ('MU-9', [(MATCHES, "return no_symlinks(path) and {k: v for k, v in receipt(path).items() if k != 'ctime_ns'} == {k: v for k, v in expected.items() if k != 'ctime_ns'}")], ['TC-16']),
    ('MU-10', [(MATCHES, "return no_symlinks(path) and {k: v for k, v in receipt(path).items() if k not in ('dev', 'ino', 'ctime_ns')} == {k: v for k, v in expected.items() if k not in ('dev', 'ino', 'ctime_ns')}")], ['TC-07']),
    ('MU-11', [("                    records[rel] = receipt(dest)\n                    save(records)\n" + SUMMARY, "                    records[str(dest)] = receipt(dest)\n                    save(records)\n" + SUMMARY)], ['TC-06']),
    ('MU-12', [('if not dry and copied + updated > 0 and', 'if False and')], ['TC-15']),
    ('MU-13', [('copied + updated > 0 and ', '')], ['TC-24']),
    ('MU-14', [("sys.stdout.reconfigure(errors='backslashreplace')\n", '')], ['TC-23']),
    ('MU-15', [('shlex.quote(', 'str(')], ['TC-15']),
    ('MU-16', [("--claude --force --target %s'\n              % (shlex.quote(str(repo)), installer, shlex.quote(str(root))))", "--claude --force'\n              % (shlex.quote(str(repo)), installer))")], ['TC-15']),
    ('MU-17', [("        print('[plangate] WARNING: legacy", "        0 and print('[plangate] WARNING: legacy")], ['TC-11']),
    ('MU-18', [(UNINSTALL, "        print('[plangate] no verified ownership manifest; all files retained')\n        sys.exit(0)")], ['TC-13a', 'TC-25']),
    ('MU-19', [("uninstall. ' + migration)", "uninstall.')")], ['TC-E04']),
]

def run(installer, names):
    env = {**os.environ, 'PLANGATE_TEST_INSTALLER': str(installer)}
    r = subprocess.run([sys.executable, str(repo / 'tests/test_installer_ownership.py'), *[T + TESTS[n] for n in names]],
                       env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return r.returncode, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ''

control = work / 'control.sh'
control.write_text(source, encoding='utf-8')
all_names = sorted({n for _, _, names in MUTANTS for n in names})
rc, last = run(control, all_names)
print('control (unmutated):', 'GREEN' if rc == 0 else 'RED', last)
if rc != 0:
    sys.exit(2)
survivors = []
for mid, edits, names in MUTANTS:
    text = source
    for old, new in edits:
        count = text.count(old)
        if count < 1 or (old != 'shlex.quote(' and count != 1):
            print(mid, 'NOT APPLIED', repr(old[:60]), count)
            sys.exit(3)
        text = text.replace(old, new)
    path = work / (mid + '.sh')
    path.write_text(text, encoding='utf-8')
    rc, last = run(path, names)
    status = 'KILLED' if rc != 0 else 'SURVIVED'
    if rc == 0:
        survivors.append(mid)
    print('%-6s %-8s %-18s %s' % (mid, status, ','.join(names), last))
print('survivors:', survivors or 'none')
sys.exit(1 if survivors else 0)
