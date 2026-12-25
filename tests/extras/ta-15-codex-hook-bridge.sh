# tests/extras/ta-15-codex-hook-bridge.sh
# Sourced by tests/run-tests.sh — uses $pass / $fail counters
# Gap 4 / #336: .codex/hooks/eh-bridge.sh と .codex/hooks.json の検証

printf '\n=== TA-15: .codex/hooks/eh-bridge.sh (Gap 4 / #336) ===\n'

PG_T15_ROOT="$(CDPATH= cd -- "$FIXTURES_DIR/../.." && pwd)"
PG_T15_BRIDGE="$PG_T15_ROOT/.codex/hooks/eh-bridge.sh"
PG_T15_HOOKS_JSON="$PG_T15_ROOT/.codex/hooks.json"

t15_pass() { pass=$((pass + 1)); printf '  [PASS] %s\n' "$1"; }
t15_fail() { fail=$((fail + 1)); printf '  [FAIL] %s\n' "$1" >&2; }

# === TC-01: bridge script 存在 + 実行権限 ===
if [ -f "$PG_T15_BRIDGE" ] && [ -x "$PG_T15_BRIDGE" ]; then
  t15_pass "TC-01 eh-bridge.sh exists and is executable"
else
  t15_fail "TC-01 eh-bridge.sh missing or not executable"
fi

# === TC-02: shell syntax ===
if sh -n "$PG_T15_BRIDGE" 2>/dev/null; then
  t15_pass "TC-02 eh-bridge.sh shell syntax OK"
else
  t15_fail "TC-02 eh-bridge.sh shell syntax error"
fi

# === TC-03: hooks.json valid JSON ===
if [ -f "$PG_T15_HOOKS_JSON" ] && python3 -m json.tool "$PG_T15_HOOKS_JSON" >/dev/null 2>&1; then
  t15_pass "TC-03 .codex/hooks.json is valid JSON"
else
  t15_fail "TC-03 .codex/hooks.json missing or invalid JSON"
fi

# === TC-04: hooks.json に PlanGate EH-1/2/3/6/9 hook 配線あり ===
_tc04_count=0
for eh in check-plan-exists check-c3-approval check-plan-hash check-forbidden-files check-delegation-commit-boundary; do
  if grep -q "$eh" "$PG_T15_HOOKS_JSON" 2>/dev/null; then
    _tc04_count=$((_tc04_count + 1))
  fi
done
if [ "$_tc04_count" = "5" ]; then
  t15_pass "TC-04 hooks.json wires all 5 PlanGate hooks (EH-1/2/3/6/9)"
else
  t15_fail "TC-04 hooks.json wires $_tc04_count/5 PlanGate hooks"
fi

# TC-05..08: use only synthetic children; leave the checkout untouched.
if python3 -I - "$PG_T15_BRIDGE" <<'PY'
import json, pathlib, shutil, subprocess, sys, tempfile

with tempfile.TemporaryDirectory(prefix="pg-ta15-") as tmp:
    root = pathlib.Path(tmp)
    bridge = root / ".codex/hooks/eh-bridge.sh"
    bridge.parent.mkdir(parents=True)
    shutil.copyfile(sys.argv[1], bridge)
    stub = root / "scripts/hooks/check-plan-exists.sh"
    stub.parent.mkdir(parents=True)
    payload = json.dumps({"tool_name":"Edit","tool_input":{"file_path":"fixture.txt"}})
    failures = []
    def check(label, args, expected, reason=None):
        result = subprocess.run(["sh", str(bridge), *args], cwd=root,
            input=payload, capture_output=True, text=True, timeout=5)
        try:
            out = json.loads(result.stdout)["hookSpecificOutput"]
            valid = (result.returncode == 0 and out["hookEventName"] == "PreToolUse"
                     and out["permissionDecision"] == expected
                     and out.get("permissionDecisionReason") == reason
                     and "PRIVATE_FIXTURE" not in result.stdout + result.stderr)
        except (ValueError, KeyError, TypeError):
            valid = False
        print(label, "OK" if valid else "FAIL")
        if not valid:
            failures.append(label)

    check("TC-05 missing", [], "deny", "eh-bridge: hook name missing")
    check("TC-05 empty", [""], "deny", "eh-bridge: hook name missing")
    check("TC-06 absent", ["missing.sh"], "deny", "eh-bridge: PlanGate hook not found")
    check("TC-06 quote", ['missing"PRIVATE_FIXTURE.sh'], "deny", "eh-bridge: PlanGate hook not found")
    for rc in (0, 1, 2, 3, 124, 126, 127, 137, 143, 255):
        stub.write_text('test "$PLANGATE_HOOK_FILE" = fixture.txt || exit 99\n'
                        'echo PRIVATE_FIXTURE\n'
                        'echo PRIVATE_FIXTURE >&2\n'
                        'exit %d\n' % rc)
        check("TC-07 rc=%d" % rc, [stub.name], "allow" if rc == 0 else "deny",
              None if rc == 0 else "PlanGate hook denied (rc=%d)" % rc)
    for rc in (1, 2, 3):
        stub.write_text("printf '%%s\\n' 'PRIVATE_FIXTURE\\q\"' >&2\nexit %d\n" % rc)
        check("TC-08 diagnostic rc=%d" % rc, [stub.name], "deny",
              "PlanGate hook denied (rc=%d)" % rc)
    if failures:
        sys.exit("failed: " + ", ".join(failures))
PY
then
  t15_pass "TC-05..08 isolated decision matrix"
else
  t15_fail "TC-05..08 isolated decision matrix"
fi
