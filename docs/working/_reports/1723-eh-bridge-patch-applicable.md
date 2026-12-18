# #1723 Codex EH bridge 拒否応答の修正案

Refs #1723 / #1722 / #1728

## Human C-3 判断待ち（high-risk）

基準 b81d6a04fe8447f09953970ce5bca259b1f4d041。実装対象は .codex/hooks/eh-bridge.sh と tests/extras/ta-15-codex-hook-bridge.sh のみ。本資料のマージでは動作は変わらない。保護対象の適用はHumanが承認済み計画に従って行い、C-4もHumanが判断する。

案Bでは未指定・空名・不存在・子の全非ゼロ終了をPreToolUse denyにする。子rc=0のみallow。bridgeはJSON返却時にexit 0を維持する。拒否理由への任意文字列の挿入をやめ、子の出力を破棄して数値rcを返す。診断の詳細が失われるため、このトレードオフも承認対象。既存の一時ログは不要になる。

## 隔離検証

同じ新TA-15をsourceし、passとfailを0で初期化、FIXTURES_DIRを隔離コピーのtests/fixturesに設定。failが非ゼロならrunnerは失敗。旧版は静的4件成功、動作17件中12件失敗（未指定・空・引用符入り不存在・想定外7件・特殊文字ログのrc=1/2）。候補はgit apply --checkと適用成功後に以下の結果。124/137/143は終了コードの模擬。

```text
=== TA-15: .codex/hooks/eh-bridge.sh (Gap 4 / #336) ===
  [PASS] TC-01 eh-bridge.sh exists and is executable
  [PASS] TC-02 eh-bridge.sh shell syntax OK
  [PASS] TC-03 .codex/hooks.json is valid JSON
  [PASS] TC-04 hooks.json wires all 5 PlanGate hooks (EH-1/2/3/6/9)
TC-05 missing OK
TC-05 empty OK
TC-06 absent OK
TC-06 quote OK
TC-07 rc=0 OK
TC-07 rc=1 OK
TC-07 rc=2 OK
TC-07 rc=3 OK
TC-07 rc=124 OK
TC-07 rc=126 OK
TC-07 rc=127 OK
TC-07 rc=137 OK
TC-07 rc=143 OK
TC-07 rc=255 OK
TC-08 diagnostic rc=1 OK
TC-08 diagnostic rc=2 OK
TC-08 diagnostic rc=3 OK
  [PASS] TC-05..08 isolated decision matrix
e0bba709a603a1bb1044b66bb95f03645e62a9e2f3aa47f685abb4b4d5c8ec43  candidate.patch
```

再現は下のdiffブロックを末尾改行付きで抽出し、使い捨ての基準版コピーでテスト側だけ適用してから、bridge側も適用し、各段階で PG_EXTRAS_INCLUDE=ta-15-codex-hook-bridge.sh sh tests/run-tests.sh を実行する。今回の実測は限定runner。全ハーネス・独立RR・実CLIの登録、信頼、matcher、発火、拒否後のファイル不変、実timeoutは未検証。不正入力、複数対象、stdin転送は別途要検討。#1728のHO判定変更は含めない。

## 適用候補

```diff
--- a/.codex/hooks/eh-bridge.sh
+++ b/.codex/hooks/eh-bridge.sh
@@ -18,7 +18,7 @@
 
 HOOK_NAME=${1:-}
 if [ -z "$HOOK_NAME" ]; then
-  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"allow","permissionDecisionReason":"eh-bridge: hook name missing"}}\n'
+  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"eh-bridge: hook name missing"}}\n'
   exit 0
 fi
 
@@ -26,7 +26,7 @@
 HOOK_SCRIPT="$REPO_ROOT/scripts/hooks/$HOOK_NAME"
 
 if [ ! -f "$HOOK_SCRIPT" ]; then
-  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"eh-bridge: PlanGate hook %s not found"}}\n' "$HOOK_NAME"
+  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"eh-bridge: PlanGate hook not found"}}\n'
   exit 0
 fi
 
@@ -64,28 +64,15 @@
   esac
 fi
 
-# Run PlanGate hook. Capture exit code; stderr stays visible for debugging.
-set +e
-sh "$HOOK_SCRIPT" >/tmp/eh-bridge-out.$$ 2>&1
-rc=$?
-set -e
-
-reason=""
-if [ -f /tmp/eh-bridge-out.$$ ]; then
-  reason=$(tail -n 5 /tmp/eh-bridge-out.$$ | tr '\n' ' ' | tr '"' "'" | head -c 400)
-  rm -f /tmp/eh-bridge-out.$$
-fi
-
+# Keep untrusted diagnostics out of the JSON response.
+rc=0
+sh "$HOOK_SCRIPT" >/dev/null 2>&1 || rc=$?
 case "$rc" in
   0)
     printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"allow"}}\n'
     ;;
-  2|1)
-    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"PlanGate %s blocked: %s"}}\n' "$HOOK_NAME" "$reason"
-    ;;
   *)
-    # Unknown exit code: allow but flag in reason for debugging
-    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"allow","permissionDecisionReason":"PlanGate %s rc=%d (unexpected, allowing)"}}\n' "$HOOK_NAME" "$rc"
+    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"PlanGate hook denied (rc=%d)"}}\n' "$rc"
     ;;
 esac
 exit 0
--- a/tests/extras/ta-15-codex-hook-bridge.sh
+++ b/tests/extras/ta-15-codex-hook-bridge.sh
@@ -45,33 +45,49 @@
   t15_fail "TC-04 hooks.json wires $_tc04_count/5 PlanGate hooks"
 fi
 
-# === TC-05: bridge が hook name 未指定で allow を返す (safety default) ===
-_tc05_out=$(echo '{}' | "$PG_T15_BRIDGE" 2>/dev/null || true)
-if printf '%s' "$_tc05_out" | grep -q '"permissionDecision":"allow"'; then
-  t15_pass "TC-05 bridge with missing hook name returns allow (safety default)"
-else
-  t15_fail "TC-05 bridge with missing hook name should return allow, got: $_tc05_out"
-fi
+# TC-05..08: use only synthetic children; leave the checkout untouched.
+if python3 -I - "$PG_T15_BRIDGE" <<'PY'
+import json, pathlib, shutil, subprocess, sys, tempfile
 
-# === TC-06: bridge が存在しない hook script 名で deny を返す ===
-_tc06_out=$(echo '{"tool_name":"Edit"}' | "$PG_T15_BRIDGE" check-nonexistent-xyz.sh 2>/dev/null || true)
-if printf '%s' "$_tc06_out" | grep -q '"permissionDecision":"deny"'; then
-  t15_pass "TC-06 bridge with nonexistent hook returns deny"
-else
-  t15_fail "TC-06 bridge with nonexistent hook should return deny, got: $_tc06_out"
-fi
+with tempfile.TemporaryDirectory(prefix="pg-ta15-") as tmp:
+    root = pathlib.Path(tmp)
+    bridge = root / ".codex/hooks/eh-bridge.sh"
+    bridge.parent.mkdir(parents=True)
+    shutil.copyfile(sys.argv[1], bridge)
+    stub = root / "scripts/hooks/stub.sh"
+    stub.parent.mkdir(parents=True)
+    payload = json.dumps({"tool_name":"Edit","tool_input":{"file_path":"fixture.txt"}})
+    failures = []
+    def check(label, args, expected):
+        result = subprocess.run(["sh", str(bridge), *args], cwd=root,
+            input=payload, capture_output=True, text=True, timeout=5)
+        try:
+            out = json.loads(result.stdout)["hookSpecificOutput"]
+            valid = (result.returncode == 0 and out["hookEventName"] == "PreToolUse"
+                     and out["permissionDecision"] == expected
+                     and (expected == "allow" or bool(str(out.get("permissionDecisionReason") or "").strip()))
+                     and "PRIVATE_FIXTURE" not in result.stdout + result.stderr)
+        except (ValueError, KeyError, TypeError):
+            valid = False
+        print(label, "OK" if valid else "FAIL")
+        if not valid:
+            failures.append(label)
 
-# === TC-07: bridge が JSON 出力するか (hookSpecificOutput 構造) ===
-_tc07_out=$(echo '{"tool_name":"Edit","tool_input":{"file_path":"/tmp/safe.txt"}}' | "$PG_T15_BRIDGE" check-plan-exists.sh 2>/dev/null || true)
-if printf '%s' "$_tc07_out" | python3 -c "
-import json, sys
-d = json.loads(sys.stdin.read())
-assert 'hookSpecificOutput' in d
-assert d['hookSpecificOutput']['hookEventName'] == 'PreToolUse'
-assert d['hookSpecificOutput']['permissionDecision'] in ('allow', 'deny')
-print('OK')
-" 2>/dev/null | grep -q OK; then
-  t15_pass "TC-07 bridge outputs valid Codex hookSpecificOutput JSON"
+    check("TC-05 missing", [], "deny")
+    check("TC-05 empty", [""], "deny")
+    check("TC-06 absent", ["missing.sh"], "deny")
+    check("TC-06 quote", ['missing"PRIVATE_FIXTURE.sh'], "deny")
+    for rc in (0, 1, 2, 3, 124, 126, 127, 137, 143, 255):
+        stub.write_text("exit %d\n" % rc)
+        check("TC-07 rc=%d" % rc, ["stub.sh"], "allow" if rc == 0 else "deny")
+    for rc in (1, 2, 3):
+        stub.write_text("printf '%%s\\n' 'PRIVATE_FIXTURE\\q\"' >&2\nexit %d\n" % rc)
+        check("TC-08 diagnostic rc=%d" % rc, ["stub.sh"], "deny")
+    if failures:
+        sys.exit("failed: " + ", ".join(failures))
+PY
+then
+  t15_pass "TC-05..08 isolated decision matrix"
 else
-  t15_fail "TC-07 bridge output invalid: $_tc07_out"
+  t15_fail "TC-05..08 isolated decision matrix"
 fi
```
