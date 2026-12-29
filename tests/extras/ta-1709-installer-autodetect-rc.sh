#!/bin/sh
# PG_EXTRA_CAPABILITY: standalone-capable
# Issue #1709: install.sh の自動検出は、導入が成功したら rc=0、検出なしは rc=1。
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
pg_extra_contract_init ta-1709-installer-autodetect-rc standalone-capable
if pg_extra_contract_is_standalone; then
  unset PLANGATE_SKIP_REASON PLANGATE_HOOK_TASK PLANGATE_HOOK_FILE \
    PLANGATE_BYPASS_HOOK PLANGATE_HOOK_STRICT PG_HARNESS_SOURCED \
    PLANGATE_ALLOW_MASS_DELETE 2>/dev/null || true
fi
if [ "$_pg_extra_mode" = harness ]; then
  _T1709_ROOT="$(CDPATH= cd -- "$FIXTURES_DIR/../.." && pwd)"
else
  _T1709_ROOT="${_pg_extra_dir%/tests/extras}"
fi
if ! command -v python3 >/dev/null 2>&1; then
  pg_extra_contract_skip 'python3 required'
  return 0
fi

_t1709_tmp="$(mktemp -d 2>/dev/null || mktemp -d -t ta1709)"
_t1709_repo="$_t1709_tmp/repo"
mkdir -p "$_t1709_repo/plugin/plangate/.claude-plugin" "$_t1709_repo/plugin/plangate/agents" "$_t1709_repo/plugin/plangate/scripts"
cp "$_T1709_ROOT/install.sh" "$_t1709_repo/install.sh"
printf '{"version":"1.0.0"}\n' > "$_t1709_repo/plugin/plangate/.claude-plugin/plugin.json"
printf 'agent\n' > "$_t1709_repo/plugin/plangate/agents/a.md"
printf '#!/bin/sh\nexit 0\n' > "$_t1709_repo/plugin/plangate/scripts/install-plangate-skills.sh"

# usage: _t1709_case <label> <expected-rc> <dirs...>
_t1709_case() {
  _label="$1"; _want="$2"; shift 2
  _work="$_t1709_tmp/work-$_label"
  mkdir -p "$_work"
  for _d in "$@"; do mkdir -p "$_work/$_d"; done
  (cd "$_work" && PLANGATE_SETUP_HINT=0 sh "$_t1709_repo/install.sh" >/dev/null 2>&1) && _got=0 || _got=$?
  if [ "$_got" = "$_want" ]; then
    printf '  [PASS] autodetect rc (%s): %s\n' "$_label" "$_got"
    pass=$((pass + 1))
  else
    printf '  [FAIL] autodetect rc (%s): want %s got %s\n' "$_label" "$_want" "$_got" >&2
    fail=$((fail + 1))
  fi
}

_t1709_case claude-only 0 .claude
_t1709_case codex-only 0 .codex
_t1709_case both 0 .claude .codex
_t1709_case neither 1

rm -rf "$_t1709_tmp"
pg_extra_contract_finalize
