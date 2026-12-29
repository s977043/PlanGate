#!/bin/sh
# PG_EXTRA_CAPABILITY: standalone-capable
# TA-125 — ho-paths.md と EH-3 正本の対応表照合（#1722 AC-4）。
#
# 上流の scripts/ai-loop/test_arbiter.py の AC-4 テストを完全修飾名で 1 件だけ
# ロードして実行し、testsRun == 1・skip 0・成功の 3 条件を満たさなければ FAIL
# にする（plugin 同梱の写しを走らせる ta-30 TC-08 では EH-3 正本が無く skip
# されるため、上流ではここで skip を FAIL として扱う）。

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
pg_extra_contract_init ta-125-ho-paths-parity standalone-capable

# README convention 8 / ta-26 TC-33:
# standalone-capable extras must neutralize the runner's guarded env set
# in the file itself (do not rely only on the shared helper).
if pg_extra_contract_is_standalone; then
  unset PLANGATE_SKIP_REASON PLANGATE_HOOK_TASK PLANGATE_HOOK_FILE \
    PLANGATE_BYPASS_HOOK PLANGATE_HOOK_STRICT PG_HARNESS_SOURCED \
    PLANGATE_ALLOW_MASS_DELETE 2>/dev/null || true
fi

if [ "$_pg_extra_mode" = harness ]; then
  _T125_ROOT="$(CDPATH= cd -- "$FIXTURES_DIR/../.." && pwd)"
else
  _T125_ROOT="${_pg_extra_dir%/tests/extras}"
fi

printf 'TA-125: ho-paths.md / EH-3 parity (#1722)\n'

_t125_pass() { pass=$((pass + 1)); printf '  [PASS] %s\n' "$1"; }
_t125_fail() { fail=$((fail + 1)); printf '  [FAIL] %s\n' "$1" >&2; }

_T125_TEST="test_arbiter.HoPathsParityTests.test_ac4_parity_against_eh3"
_t125_rc=0
_t125_out="$(python3 - "$_T125_ROOT/scripts/ai-loop" "$_T125_TEST" 2>&1 <<'PY'
import io
import sys
import unittest

sys.path.insert(0, sys.argv[1])
stream = io.StringIO()
try:
    suite = unittest.defaultTestLoader.loadTestsFromName(sys.argv[2])
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    run, skipped, ok = result.testsRun, len(result.skipped), result.wasSuccessful()
except Exception as exc:  # noqa: BLE001 - load failure must be reported, not raised
    print(f"T125_LOAD_ERROR {type(exc).__name__}: {exc}")
    sys.exit(1)
print(stream.getvalue())
print(f"T125_RESULT run={run} skipped={skipped} ok={ok}")
sys.exit(0 if (run == 1 and skipped == 0 and ok) else 1)
PY
)" || _t125_rc=$?

if [ "$_t125_rc" -eq 0 ] && printf '%s\n' "$_t125_out" | grep -q '^T125_RESULT run=1 skipped=0 ok=True$'; then
  _t125_pass "TC-01: AC-4 parity test ran once, not skipped, passed"
else
  _t125_fail "TC-01: AC-4 parity test did not pass as a single non-skipped run (rc=$_t125_rc)"
  printf '%s\n' "$_t125_out" | sed 's/^/    /' >&2
fi

pg_extra_contract_finalize
