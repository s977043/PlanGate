#!/bin/sh
# PG_EXTRA_CAPABILITY: standalone-capable
# TA-1393 — ai-loop V2 pure Decision Engine tests (#1393 S1, DC-20).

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
pg_extra_contract_init ta-1393-ai-loop-v2-decision-engine standalone-capable

if pg_extra_contract_is_standalone; then
  unset PLANGATE_SKIP_REASON PLANGATE_HOOK_TASK PLANGATE_HOOK_FILE \
    PLANGATE_BYPASS_HOOK PLANGATE_HOOK_STRICT PG_HARNESS_SOURCED \
    PLANGATE_ALLOW_MASS_DELETE 2>/dev/null || true
fi

if [ "$_pg_extra_mode" = harness ]; then
  _T1393_ROOT="$(CDPATH= cd -- "$FIXTURES_DIR/../.." && pwd)"
else
  _T1393_ROOT="${_pg_extra_dir%/tests/extras}"
fi

printf 'TA-1393: ai-loop V2 decision engine\n'

# Run one test file; rc=0 only when it passed, ran at least one test, and skipped none.
_t1393_run() {
  _T1393_RC=0
  _T1393_OUT=$(python3 "$1" 2>&1) || _T1393_RC=$?
  [ "$_T1393_RC" -eq 0 ] &&
    printf '%s\n' "$_T1393_OUT" | awk '
      /^Ran [1-9][0-9]* tests? in / { ran++ }
      /^Ran 0 tests? in / { rejected = 1 }
      /^OK$/ { ok++ }
      /^OK \(.*(skipped|expected failures)=[1-9][0-9]*([,)])/ { rejected = 1 }
      END { exit !(ran == 1 && ok == 1 && !rejected) }
    '
}

if _t1393_run "$_T1393_ROOT/scripts/ai-loop-v2/test_decision_engine.py"; then
  printf '%s\n' "$_T1393_OUT"
  printf '  [PASS] decision engine tests\n'
  pass=$((pass + 1))
else
  printf '%s\n' "$_T1393_OUT" >&2
  printf '  [FAIL] decision engine tests failed or did not run completely (rc=%s)\n' "$_T1393_RC" >&2
  fail=$((fail + 1))
fi

# Positive controls in a copy: an unchanged copy passes, so each FAIL below has one cause.
_T1393_COPY=$(mktemp -d)
register_cleanup "$_T1393_COPY"
cp "$_T1393_ROOT"/scripts/ai-loop-v2/*.py "$_T1393_COPY/"
_T1393_COPIED="$_T1393_COPY/test_decision_engine.py"
_T1393_MAIN='if __name__ == "__main__":'

if _t1393_run "$_T1393_COPIED"; then
  printf '  [PASS] control: unchanged copy passes\n'
  pass=$((pass + 1))
else
  printf '%s\n  [FAIL] control: unchanged copy does not pass\n' "$_T1393_OUT" >&2
  fail=$((fail + 1))
fi

# $1 = label, $2 = text that the run must print, $3 = lines put before the __main__ block
_t1393_control() {
  awk -v main="$_T1393_MAIN" '$0 == main { exit } { print }' \
    "$_T1393_ROOT/scripts/ai-loop-v2/test_decision_engine.py" >"$_T1393_COPIED"
  printf '%s\n%s\n    unittest.main()\n' "$3" "$_T1393_MAIN" >>"$_T1393_COPIED"
  if _t1393_run "$_T1393_COPIED"; then
    printf '  [FAIL] control: %s was accepted\n' "$1" >&2
    fail=$((fail + 1))
  elif printf '%s\n' "$_T1393_OUT" | grep -q "$2"; then
    printf '  [PASS] control: %s is rejected\n' "$1"
    pass=$((pass + 1))
  else
    printf '%s\n  [FAIL] control: %s failed for another reason\n' "$_T1393_OUT" "$1" >&2
    fail=$((fail + 1))
  fi
}

_t1393_control 'one failing test' '^FAILED (failures=1)$' 'class Planted(unittest.TestCase):
    def test_planted(self):
        self.fail("planted")'
_t1393_control 'one skipped test' '^OK (skipped=1)$' 'class Planted(unittest.TestCase):
    @unittest.skip("planted")
    def test_planted(self):
        pass'
_t1393_control 'a file with no tests' '^Ran 0 tests in ' 'for _name in [n for n in globals() if n.endswith("Test")]:
    del globals()[_name]'

pg_extra_contract_finalize
