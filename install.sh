#!/bin/sh
# install.sh — PlanGate を Claude Code / Codex にインストール
#
# Usage:
#   sh install.sh                   # 自動検出してインストール
#   sh install.sh --claude          # Claude Code のみ
#   sh install.sh --codex           # Codex のみ
#   sh install.sh --target DIR      # インストール先を指定
#   sh install.sh --force           # 管理済み・未編集ファイルを更新
#   sh install.sh --uninstall       # アンインストール（manifest から）
#   sh install.sh --version         # インストール済みバージョン表示
#   sh install.sh --dry-run         # 変更内容を確認（実行しない）

set -eu

REPO_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
PLUGIN_DIR="$REPO_ROOT/plugin/plangate"
PLUGIN_VERSION="$(command -v python3 >/dev/null 2>&1 && python3 - "$PLUGIN_DIR/.claude-plugin/plugin.json" << 'PYEOF' || echo "unknown"
import json, sys
try:
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.load(f)['version'])
except Exception:
    print('unknown')
PYEOF
)"
DRY_RUN=0
MODE="auto"
FORCE=0
SHOW_VERSION=0
UNINSTALL=0
TARGET_DIR=""
MANIFEST_NAME="plangate-manifest.json"
# --target が指定された場合は auto モードでも Claude Code のみ対象

_log()  { printf '\033[1;32m[plangate]\033[0m %s\n' "$1"; }
_warn() { printf '\033[1;33m[plangate]\033[0m %s\n' "$1"; }
_dry()  { printf '\033[1;36m[dry-run] \033[0m %s\n' "$1"; }

# python3 が必要な操作（manifest 生成・読み込み・アンインストール）の前に呼ぶ
_require_python3() {
  command -v python3 >/dev/null 2>&1 || {
    printf '\033[1;31m[plangate]\033[0m Error: python3 is required for this operation\n' >&2
    exit 1
  }
}

while [ $# -gt 0 ]; do
  case "$1" in
    --claude)     MODE="claude"; shift ;;
    --codex)      MODE="codex"; shift ;;
    --target)
      if [ $# -lt 2 ] || [ -z "${2:-}" ]; then
        printf "Error: --target requires a directory argument\n" >&2; exit 1
      fi
      TARGET_DIR="$2"; shift 2 ;;
    --force)      FORCE=1; shift ;;
    --uninstall)  UNINSTALL=1; shift ;;
    --version)    SHOW_VERSION=1; shift ;;
    --dry-run)    DRY_RUN=1; shift ;;
    --help|-h)
      printf 'Usage: sh install.sh [OPTIONS]\n\n'
      printf '  --claude        Claude Code のみインストール\n'
      printf '  --codex         Codex のみインストール\n'
      printf '  --target DIR    インストール先を指定\n'
      printf '  --force         管理済み・未編集ファイルを更新\n'
      printf '  --uninstall     アンインストール\n'
      printf '  --version       インストール済みバージョン表示\n'
      printf '  --dry-run       変更内容を確認（実行しない）\n'
      exit 0 ;;
    *) printf 'Unknown option: %s\n' "$1" >&2; exit 1 ;;
  esac
done

# バージョン表示
if [ "$SHOW_VERSION" = "1" ]; then
  printf 'PlanGate v%s\n' "$PLUGIN_VERSION"
  DEST="${TARGET_DIR:-$(pwd)/.claude}"
  MANIFEST="$DEST/plangate-owned-v2.json"
  [ -f "$MANIFEST" ] || MANIFEST="$DEST/$MANIFEST_NAME"
  if [ -f "$MANIFEST" ]; then
    _require_python3
    installed=$(python3 - "$MANIFEST" << 'PYEOF'
import json, sys
try:
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.load(f).get('version', 'unknown'))
except Exception:
    print('unknown')
PYEOF
)
    printf 'Installed: v%s  (manifest: %s)\n' "$installed" "$MANIFEST"
  else
    printf 'Not installed (no manifest found at %s)\n' "$DEST/$MANIFEST_NAME"
  fi
  exit 0
fi

# Claude direct-install ownership is tracked per regular file. Legacy manifests
# cannot prove ownership and are deliberately left untouched.
#
# Residual threat model. Protected: writes and deletions through symlinks below
# the resolved target root, files this installer did not create (or that changed
# since), and deletion on the basis of a legacy manifest. Not protected: where a
# symlinked target points (the user chose it), a path replaced between the check
# and the write or unlink (no TOCTOU defence against concurrent processes), and
# running an older installer on a target that has a legacy manifest. This is one
# layer; the user's backup and human review remain the safeguards.
_claude_files() {
  _require_python3
  python3 - "$1" "${TARGET_DIR:-$(pwd)/.claude}" "$PLUGIN_DIR" "$PLUGIN_VERSION" "$DRY_RUN" "$FORCE" <<'PYEOF'
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shlex
import shutil
import stat
import sys
import tempfile
from datetime import datetime, timezone

sys.stdout.reconfigure(errors='backslashreplace')
operation, target, source, version, dry, force = sys.argv[1:]
dry, force = dry == '1', force == '1'
src = Path(source)
allowed = {'agents', 'skills', 'commands', 'rules'}
migration = 'See "Migrating from a v1 manifest" in docs/plangate-plugin-migration.md'

def fail(message):
    print('[plangate] ERROR: ' + message, file=sys.stderr)
    sys.exit(1)

# realpath follows a dangling symlink to a path that would then be created, so
# resolve one component at a time and stop at links that do not resolve.
current = '/'
for part in os.path.join(os.getcwd(), target).split('/'):
    if part in ('', '.'):
        continue
    current = os.path.join(current, part)
    if os.path.islink(current) and not os.path.exists(current):
        fail('unresolved symlink in target path: ' + current)
    current = os.path.realpath(current)
root = Path(os.path.realpath(target))
manifest = root / 'plangate-owned-v2.json'
legacy = root / 'plangate-manifest.json'

def safe_rel(value):
    if not isinstance(value, str) or not value or '\\' in value:
        return False
    p = PurePosixPath(value)
    return (not p.is_absolute() and len(p.parts) >= 2 and p.parts[0] in allowed
            and all(x not in ('', '.', '..') for x in value.split('/')))

def no_symlinks(path, include_leaf=True):
    # Also inspect ancestors of the target itself, without resolving symlinks.
    parts = path.parts if include_leaf else path.parts[:-1]
    p = Path(parts[0])
    for part in parts[1:]:
        p = p / part
        if p.is_symlink():
            return False
    return True

def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def receipt(path):
    st = os.lstat(path)
    if not stat.S_ISREG(st.st_mode):
        raise ValueError('not a regular file')
    return {'sha256': digest(path), 'dev': st.st_dev, 'ino': st.st_ino,
            'ctime_ns': st.st_ctime_ns, 'mode': stat.S_IMODE(st.st_mode)}

def matches(path, expected):
    try:
        return no_symlinks(path) and receipt(path) == expected
    except (OSError, ValueError):
        return False

def read_records():
    if not no_symlinks(manifest):
        fail('symlink in manifest path')
    if not manifest.exists():
        return {}
    try:
        data = json.loads(manifest.read_text(encoding='utf-8'))
        if not isinstance(data, dict) or data.get('format') != 2 or not isinstance(data.get('files'), dict):
            raise ValueError('unsupported manifest format')
        files = data['files']
        for name, checksum in files.items():
            if (not safe_rel(name) or not isinstance(checksum, dict) or set(checksum) != {'sha256', 'dev', 'ino', 'ctime_ns', 'mode'} or not isinstance(checksum['sha256'], str) or len(checksum['sha256']) != 64 or any(c not in '0123456789abcdef' for c in checksum['sha256']) or any(type(checksum[k]) is not int or checksum[k] < 0 for k in ('dev', 'ino', 'ctime_ns', 'mode'))):
                raise ValueError('invalid manifest entry')
        return files
    except (OSError, ValueError, TypeError) as exc:
        fail('invalid ownership manifest: ' + str(exc))

def save(files):
    data = {'format': 2, 'version': version,
            'updated_at': datetime.now(timezone.utc).isoformat(), 'files': files}
    fd, tmp = tempfile.mkstemp(prefix='.plangate-owned-', dir=root)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as out:
            json.dump(data, out, ensure_ascii=False, indent=2, sort_keys=True)
            out.write('\n')
        os.replace(tmp, manifest)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

if not no_symlinks(root):
    fail('symlink in target path')
records = read_records()
legacy_found = os.path.lexists(legacy)
if legacy_found and os.path.lexists(manifest):
    print('[plangate] legacy manifest retained; do not use an older installer to uninstall. ' + migration)

if operation == 'install':
    # Validate the distribution before any write: an unreadable or agent-less
    # source must not end in a successful install.
    def unreadable(exc):
        fail('cannot read distribution: ' + str(exc) + '; nothing was written')
    agents = 0
    for category in sorted(allowed):
        base = src / category
        if base.is_symlink() or not base.is_dir():
            continue
        for folder, dirs, files in os.walk(base, followlinks=False, onerror=unreadable):
            dirs[:] = [d for d in dirs if not (Path(folder) / d).is_symlink()]
            if category == 'agents':
                agents += sum(1 for n in files if (Path(folder) / n).is_file() and not (Path(folder) / n).is_symlink())
    if not agents:
        fail('no agent found under ' + str(src / 'agents') + '; nothing was written')
    # The legacy manifest is never read: it cannot prove which files we own.
    if legacy_found and not os.path.lexists(manifest):
        if force:
            fail('legacy manifest found (plangate-manifest.json) and no ownership manifest; '
                 '--force cannot update files this installer does not own. Nothing was changed. ' + migration)
        print('[plangate] WARNING: legacy manifest found (plangate-manifest.json) and no ownership manifest; '
              'files already present stay protected and will not be updated or removed by this installer. ' + migration)
    copied = updated = protected = 0
    # A missing file loses ownership as soon as its absence is observed.
    for rel in list(records):
        dest = root / rel
        if no_symlinks(dest) and not os.path.lexists(dest):
            if not dry:
                del records[rel]
                save(records)
    # No destination writes occur in dry-run, including directory creation.
    for category in sorted(allowed):
        base = src / category
        if base.is_symlink() or not base.is_dir():
            continue
        for folder, dirs, files in os.walk(base, followlinks=False):
            dirs[:] = sorted(d for d in dirs if not (Path(folder) / d).is_symlink())
            for name in sorted(files):
                origin = Path(folder) / name
                if origin.is_symlink() or not origin.is_file():
                    continue
                rel = origin.relative_to(src).as_posix()
                dest = root / rel
                if not no_symlinks(dest):
                    print('[plangate] protected symlink: ' + rel)
                    protected += 1
                    continue
                present = os.path.lexists(dest)
                if present:
                    if not (force and rel in records and matches(dest, records[rel])):
                        print('[plangate] protected existing: ' + rel)
                        protected += 1
                        continue
                    # Avoid overwriting anything changed by the user.
                    print(('[dry-run] WOULD UPDATE: ' if dry else '[plangate] update: ') + rel)
                    updated += 1
                    if not dry:
                        fd, tmp = tempfile.mkstemp(prefix='.plangate-copy-', dir=dest.parent)
                        try:
                            with open(origin, 'rb') as inp, os.fdopen(fd, 'wb') as out:
                                shutil.copyfileobj(inp, out)
                            shutil.copymode(origin, tmp)
                            if not matches(dest, records[rel]):
                                fail('file changed during update: ' + rel)
                            # A failure before saving the new receipt leaves it unowned.
                            os.replace(tmp, dest)
                            records[rel] = receipt(dest)
                            save(records)
                        finally:
                            if os.path.exists(tmp):
                                os.unlink(tmp)
                    continue
                print(('[dry-run] WOULD COPY: ' if dry else '[plangate] copy: ') + rel)
                copied += 1
                if not dry:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    # Exclusive creation prevents claiming an existing file.
                    with open(origin, 'rb') as inp, open(dest, 'xb') as out:
                        shutil.copyfileobj(inp, out)
                    shutil.copymode(origin, dest)
                    records[rel] = receipt(dest)
                    save(records)
    print('[plangate] summary: copied=%d updated=%d protected=%d%s'
          % (copied, updated, protected, ' (dry-run)' if dry else ''))
    if not dry and copied + updated > 0 and os.environ.get('PLANGATE_SETUP_HINT', '1') != '0':
        repo = src.parent.parent
        installer = shlex.quote(str(repo / 'install.sh'))
        print('\n━━━ PlanGate v%s インストール完了 ━━━' % version)
        print('\nStep 1: Claude Code セッションで確認\n  /subagent-team-design')
        print('\nStep 2: プラグインパスを settings.json に追加（任意）')
        print('  .claude/settings.json の "plugins" に以下を追記:\n  ' + json.dumps(str(src), ensure_ascii=False))
        print('\nアップデート:\n  git -C %s pull && sh %s --claude --force --target %s'
              % (shlex.quote(str(repo)), installer, shlex.quote(str(root))))
        print('\nアンインストール:\n  sh %s --uninstall --target %s' % (installer, shlex.quote(str(root))))
        print('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n')
elif operation == 'uninstall':
    if not manifest.exists():
        if legacy_found:
            fail('no ownership manifest (plangate-owned-v2.json); nothing was removed. '
                 'Legacy manifest found (plangate-manifest.json): ' + migration)
        fail('no ownership manifest (plangate-owned-v2.json); nothing was removed')
    failed = 0
    can_save = dry
    for rel, expected in sorted(records.items()):
        dest = root / rel
        # os.path.lexists() can report an inaccessible file as absent, so use lstat.
        missing = False
        try:
            if no_symlinks(dest):
                os.lstat(dest)
        except (FileNotFoundError, NotADirectoryError):
            missing = True
        except OSError as exc:
            print('[plangate] ERROR: could not check ' + rel + ': ' + str(exc), file=sys.stderr)
            failed += 1
            continue
        if not missing and not matches(dest, expected):
            print('[plangate] retained (modified or unsafe): ' + rel)
            continue
        if not can_save:
            # Before the first removal, make sure ownership changes can be recorded.
            try:
                save(records)
            except OSError as exc:
                fail('cannot update the ownership manifest: ' + str(exc) + '; nothing was removed')
            can_save = True
        if missing:
            print('[plangate] missing; ownership expired: ' + rel)
            if not dry:
                del records[rel]
                save(records)
            continue
        if dry:
            print('[dry-run] WOULD DELETE: ' + rel)
            continue
        # Forget ownership only after the unlink succeeded; a failed removal stays owned.
        try:
            os.unlink(dest)
        except OSError as exc:
            print('[plangate] ERROR: could not remove ' + rel + ': ' + str(exc), file=sys.stderr)
            failed += 1
            continue
        print('[plangate] deleted: ' + rel)
        del records[rel]
        save(records)
    if failed:
        fail('%d file(s) could not be checked or removed; their ownership records were kept. Fix the cause and rerun --uninstall' % failed)
    # Retain the manifest and directories, including records for modified files.
else:
    fail('unknown operation')
PYEOF
}

install_claude() {
  _log "Claude Code: $PLUGIN_DIR → ${TARGET_DIR:-$(pwd)/.claude} (v$PLUGIN_VERSION)"
  _claude_files install
}

uninstall_claude() {
  _claude_files uninstall
}

# ===== Codex インストール =====
install_codex() {
  CODEX_DIR="${TARGET_DIR:-$(pwd)/.codex/skills}"
  _log "Codex: skills → $CODEX_DIR (v$PLUGIN_VERSION)"
  _codex_force=""
  [ "$FORCE" = "1" ] && _codex_force="--force"
  if [ "$DRY_RUN" = "1" ]; then
    _dry "WOULD RUN: sh $PLUGIN_DIR/scripts/install-plangate-skills.sh --target $CODEX_DIR $_codex_force"
  else
    sh "$PLUGIN_DIR/scripts/install-plangate-skills.sh" --target "$CODEX_DIR" $_codex_force
    _log "Codex インストール完了"
    printf '\n\033[1m確認\033[0m: Codex セッションで $plangate-setup を実行してください\n\n'
  fi
}

# ===== メイン =====
if [ "$UNINSTALL" = "1" ]; then
  uninstall_claude; exit 0
fi

case "$MODE" in
  auto)
    # --target 指定時は Claude Code のみ（Codex の --target は --codex と組み合わせる）
    if [ -n "$TARGET_DIR" ]; then install_claude; exit 0; fi
    HAS_CLAUDE=0; HAS_CODEX=0
    [ -d "$(pwd)/.claude" ] && HAS_CLAUDE=1
    [ -d "$(pwd)/.codex" ]  && HAS_CODEX=1
    if [ "$HAS_CLAUDE" = "0" ] && [ "$HAS_CODEX" = "0" ]; then
      _warn ".claude/ / .codex/ が見つかりません"
      printf '  sh install.sh --claude   # Claude Code\n'
      printf '  sh install.sh --codex    # Codex\n'
      exit 1
    fi
    if [ "$HAS_CLAUDE" = "1" ]; then install_claude; fi
    if [ "$HAS_CODEX" = "1" ]; then install_codex; fi
    ;;
  claude) install_claude ;;
  codex)  install_codex ;;
esac
