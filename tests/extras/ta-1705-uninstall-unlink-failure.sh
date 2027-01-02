#!/bin/sh
# PG_EXTRA_CAPABILITY: standalone-capable
# TA-1705 — install.sh --uninstall: unlink に失敗したファイルは所有記録に残り rc≠0 で終わる (#1705).

if [ "${PG_HARNESS_SOURCED:-0}" = "1" ] && [ -n "${FIXTURES_DIR:-}" ] && [ -n "${EXTRAS_DIR:-}" ]; then
  _pg_extra_mode=harness
  _pg_extra_dir="$EXTRAS_DIR"
else
  _pg_extra_mode=standalone
  _pg_extra_dir="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
fi

_pg_extra_helper="$_pg_extra_dir/_extra-contract.sh"
if [ ! -r "$_pg_extra_helper" ]; then
  printf '  [FAIL] helper unresolved: %s\n' "$_pg_extra_helper" >&2
  if [ "$_pg_extra_mode" = harness ]; then
    fail=$((fail + 1))
    return 0
  fi
  exit 1
fi

. "$_pg_extra_helper"
pg_extra_contract_init ta-1705-uninstall-unlink-failure standalone-capable

if pg_extra_contract_is_standalone; then
  unset PLANGATE_SKIP_REASON PLANGATE_HOOK_TASK PLANGATE_HOOK_FILE \
    PLANGATE_BYPASS_HOOK PLANGATE_HOOK_STRICT PG_HARNESS_SOURCED \
    PLANGATE_ALLOW_MASS_DELETE 2>/dev/null || true
fi

if [ "$_pg_extra_mode" = harness ]; then
  _T1705_ROOT="$(CDPATH= cd -- "$FIXTURES_DIR/../.." && pwd)"
else
  _T1705_ROOT="${_pg_extra_dir%/tests/extras}"
fi
_T1705_INSTALL="$_T1705_ROOT/install.sh"

printf 'TA-1705: --uninstall keeps ownership of files whose unlink failed (#1705)\n'

if ! command -v python3 >/dev/null 2>&1; then
  pg_extra_contract_skip 'python3 required'
  return 0
fi

_t1705_owned() { grep -c "^ *\"$1" "$_t1705_mf" 2>/dev/null || true; }

_t1705_tmp=$(mktemp -d)
register_cleanup "$_t1705_tmp"
_t1705_run=1

# 前提: 書込不可ディレクトリ内のファイルが実際に unlink できないこと（root 等では成立しない）
mkdir "$_t1705_tmp/probe"
: > "$_t1705_tmp/probe/f"
chmod 555 "$_t1705_tmp/probe"
if rm -f "$_t1705_tmp/probe/f" 2>/dev/null; then
  _t1705_run=0
  pg_extra_contract_skip "unlink is not blocked by a read-only directory (running as root?)"
fi
chmod 755 "$_t1705_tmp/probe"

if [ "$_t1705_run" = 1 ]; then
  _t1705_tgt="$_t1705_tmp/target"
  _t1705_mf="$_t1705_tgt/plangate-owned-v2.json"
  _t1705_rc=0
  PLANGATE_SETUP_HINT=0 sh "$_T1705_INSTALL" --claude --target "$_t1705_tgt" >"$_t1705_tmp/install.out" 2>&1 </dev/null || _t1705_rc=$?
  _t1705_victim=$(ls "$_t1705_tgt/agents" 2>/dev/null | head -1)
  _t1705_other=$(find "$_t1705_tgt/skills" -type f 2>/dev/null | head -1)

  # setup: 撤去対象 (agents/ のファイルと skills/ のファイル) が揃っていること
  if [ "$_t1705_rc" -eq 0 ] && [ -n "$_t1705_victim" ] && [ -n "$_t1705_other" ] \
    && grep -qF "\"agents/$_t1705_victim\"" "$_t1705_mf"; then
    printf '  [PASS] setup: install rc=0 and manifest owns agents/%s\n' "$_t1705_victim"
    pass=$((pass + 1))
  else
    printf '  [FAIL] setup: install failed or fixture empty (rc=%s victim=%s)\n' "$_t1705_rc" "$_t1705_victim" >&2
    fail=$((fail + 1))
    _t1705_run=0
  fi
fi

if [ "$_t1705_run" = 1 ]; then
  _t1705_agents=$(_t1705_owned agents/)
  _t1705_all=$(find "$_t1705_tgt" -type f | wc -l)

  # 1. 導入先の直下が書込不可（所有記録を保存できない）→ rc≠0・1 件も消さない
  chmod 555 "$_t1705_tgt"
  _t1705_dry_rc=0
  sh "$_T1705_INSTALL" --uninstall --dry-run --target "$_t1705_tgt" >"$_t1705_tmp/dry.out" 2>&1 </dev/null || _t1705_dry_rc=$?
  _t1705_rc=0
  sh "$_T1705_INSTALL" --uninstall --target "$_t1705_tgt" >"$_t1705_tmp/u0.out" 2>"$_t1705_tmp/u0.err" </dev/null || _t1705_rc=$?
  chmod 755 "$_t1705_tgt"
  if [ "$_t1705_dry_rc" -eq 0 ] && [ "$_t1705_rc" -eq 1 ] && grep -qF 'nothing was removed' "$_t1705_tmp/u0.err" \
    && [ "$(find "$_t1705_tgt" -type f | wc -l)" -eq "$_t1705_all" ]; then
    printf '  [PASS] manifest not writable → rc=1 and nothing is removed (dry-run still rc=0)\n'
    pass=$((pass + 1))
  else
    printf '  [FAIL] manifest not writable: files were removed or no diagnostic (dry rc=%s rc=%s)\n' "$_t1705_dry_rc" "$_t1705_rc" >&2
    fail=$((fail + 1))
  fi

  # 2. agents/ に検索権がなく存在を確認できない → rc≠0・「無い」と扱わず全記録を保持
  chmod 600 "$_t1705_tgt/agents"
  _t1705_rc=0
  sh "$_T1705_INSTALL" --uninstall --target "$_t1705_tgt" >"$_t1705_tmp/c1.out" 2>"$_t1705_tmp/c1.err" </dev/null || _t1705_rc=$?
  chmod 755 "$_t1705_tgt/agents"
  if [ "$_t1705_rc" -eq 1 ] && grep -qF "could not check agents/$_t1705_victim" "$_t1705_tmp/c1.err" \
    && [ "$(_t1705_owned agents/)" -eq "$_t1705_agents" ]; then
    printf '  [PASS] uncheckable files → rc=1 and all records are kept\n'
    pass=$((pass + 1))
  else
    printf '  [FAIL] uncheckable files were treated as missing (rc=%s)\n' "$_t1705_rc" >&2
    fail=$((fail + 1))
  fi

  # 3. agents/ を書込不可にして撤去 → rc≠0・記録を保持・ファイルは残る・他は従来どおり撤去
  # （2. で撤去された skills/ などを入れ直してから行う）
  PLANGATE_SETUP_HINT=0 sh "$_T1705_INSTALL" --claude --target "$_t1705_tgt" >"$_t1705_tmp/install2.out" 2>&1 </dev/null || true
  chmod 555 "$_t1705_tgt/agents"
  _t1705_rc=0
  sh "$_T1705_INSTALL" --uninstall --target "$_t1705_tgt" >"$_t1705_tmp/u1.out" 2>"$_t1705_tmp/u1.err" </dev/null || _t1705_rc=$?

  if [ "$_t1705_rc" -eq 1 ] && grep -qF "could not remove agents/$_t1705_victim" "$_t1705_tmp/u1.err"; then
    printf '  [PASS] AC-1a: unlink failure → rc=1 with per-file diagnostic\n'
    pass=$((pass + 1))
  else
    printf '  [FAIL] AC-1a: expected rc=1 + diagnostic (rc=%s)\n' "$_t1705_rc" >&2
    sed 's/^/    /' "$_t1705_tmp/u1.err" >&2
    fail=$((fail + 1))
  fi

  if [ -f "$_t1705_tgt/agents/$_t1705_victim" ] && [ "$(_t1705_owned agents/)" -eq "$_t1705_agents" ] \
    && ! grep -qF "deleted: agents/" "$_t1705_tmp/u1.out"; then
    printf '  [PASS] AC-1b: every failed file stays owned and is not reported deleted\n'
    pass=$((pass + 1))
  else
    printf '  [FAIL] AC-1b: a failed file lost ownership or was reported deleted\n' >&2
    fail=$((fail + 1))
  fi

  if [ ! -e "$_t1705_other" ] \
    && grep -qF "deleted: skills/" "$_t1705_tmp/u1.out" \
    && ! grep -qF "\"skills/" "$_t1705_mf" 2>/dev/null; then
    printf '  [PASS] AC-3: successful removals still print deleted: and leave the manifest\n'
    pass=$((pass + 1))
  else
    printf '  [FAIL] AC-3: successful removals were affected by the failure\n' >&2
    fail=$((fail + 1))
  fi

  # 4. 原因を取り除いて再実行 → rc=0 で残りも撤去され、記録も消える
  chmod 755 "$_t1705_tgt/agents"
  _t1705_rc=0
  sh "$_T1705_INSTALL" --uninstall --target "$_t1705_tgt" >"$_t1705_tmp/u2.out" 2>"$_t1705_tmp/u2.err" </dev/null || _t1705_rc=$?

  if [ "$_t1705_rc" -eq 0 ] && [ -z "$(find "$_t1705_tgt/agents" -type f)" ] \
    && grep -qF "deleted: agents/$_t1705_victim" "$_t1705_tmp/u2.out" \
    && ! grep -qF "\"agents/" "$_t1705_mf"; then
    printf '  [PASS] AC-2: rerun after fixing the cause removes every file (rc=0) and drops the records\n'
    pass=$((pass + 1))
  else
    printf '  [FAIL] AC-2: rerun did not finish the removal (rc=%s)\n' "$_t1705_rc" >&2
    sed 's/^/    /' "$_t1705_tmp/u2.err" >&2
    fail=$((fail + 1))
  fi
fi

chmod -R u+rwx "$_t1705_tmp" 2>/dev/null || true

pg_extra_contract_finalize
