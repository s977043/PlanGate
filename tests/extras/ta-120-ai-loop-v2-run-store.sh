#!/bin/sh
# PG_EXTRA_CAPABILITY: standalone-capable
# TA-120 — ai-loop V2 RunState store, model B (#1392).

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
pg_extra_contract_init ta-120-ai-loop-v2-run-store standalone-capable

if pg_extra_contract_is_standalone; then
  unset PLANGATE_SKIP_REASON PLANGATE_HOOK_TASK PLANGATE_HOOK_FILE \
    PLANGATE_BYPASS_HOOK PLANGATE_HOOK_STRICT PG_HARNESS_SOURCED \
    PLANGATE_ALLOW_MASS_DELETE 2>/dev/null || true
fi

if [ "$_pg_extra_mode" = harness ]; then
  _T120_ROOT="$(CDPATH= cd -- "$FIXTURES_DIR/../.." && pwd)"
else
  _T120_ROOT="${_pg_extra_dir%/tests/extras}"
fi

printf 'TA-120: ai-loop V2 RunState store (model B)\n'

_T120_RC=0
_T120_OUT=$(python3 "$_T120_ROOT/scripts/ai-loop-v2/test_run_store.py" -v 2>&1) || _T120_RC=$?
if [ "$_T120_RC" -eq 0 ] &&
  printf '%s\n' "$_T120_OUT" | awk '
    /^Ran [0-9]+ tests? in / { count = $2; ran++ }
    /^OK$/ { ok++ }
    /^OK \(.*(skipped|expected failures)=[1-9][0-9]*([,)])/ { rejected = 1 }
    /^test_fault_matrix_commit .* \.\.\. ok$/ { fault++ }
    /^test_st32_st32a_latency_at_event_bound .* \.\.\. ok$/ { perf++ }
    END { exit !(ran == 1 && count >= 70 && ok == 1 && fault == 1 && perf == 1 && !rejected) }
  '; then
  printf '%s\n' "$_T120_OUT"
  printf '  [PASS] RunState store tests\n'
  pass=$((pass + 1))
else
  printf '%s\n' "$_T120_OUT" >&2
  printf '  [FAIL] RunState store tests failed or did not run completely (rc=%s)\n' "$_T120_RC" >&2
  fail=$((fail + 1))
fi

pg_extra_contract_finalize
