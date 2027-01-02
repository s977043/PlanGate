# #1723 Codex EH bridge 案B（high-risk）

Refs #1723 / #1722 / #1728

2026-12-19 に依頼者が案BのHuman C-3を明示承認。承認ファイルは代理発行していない。CLAUDE.md の承認境界により本体はHuman適用。TA-15はPR内に反映し、下のdiffは本体のみ。適用後もC-4はHuman判断。

子rc=0のみallow、未指定・不存在・全非ゼロはdeny。bridge rc=0とPreToolUse JSONを維持。任意のログ・Hook名を応答に入れず、診断詳細を数値rcに限定する。入力解析、複数対象、stdin転送、設定変更は対象外。

## 隔離検証

基準 b81d6a04fe8447f09953970ce5bca259b1f4d041。独立レビュー後、拒否理由の完全一致、両出力の非開示、対象パスの受け渡しを追加。限定source runnerで静的4件成功。動作17件中、旧版16件失敗（理由の変更を含む）、候補全件成功。124/137/143は終了値の模擬。実CLIの強制力は未検証。

## Human適用手順

PRブランチのクリーンなcheckoutで下のdiffを末尾改行付きで抽出。SHA256 9409a89b76d852abc7959cdf56f1aa972d4e8ce39a93872771fac227425785d5 と元のbridge blob ba3923d654f13d155160f4e1c9d01c36d4c24fce を照合。git apply --check 後に人間が適用し、PG_EXTRAS_INCLUDE=ta-15-codex-hook-bridge.sh sh tests/run-tests.sh とCI、Mac実CLIを再確認する。

```diff
--- a/.codex/hooks/eh-bridge.sh
+++ b/.codex/hooks/eh-bridge.sh
@@ -3,7 +3,7 @@
 #
 # Reads Codex stdin JSON, extracts file path(s) from tool_input (Edit/Write or
 # apply_patch), runs the named PlanGate hook with PLANGATE_HOOK_FILE /
-# PLANGATE_HOOK_TASK set, translates exit code / stdout JSON to Codex's
+# PLANGATE_HOOK_TASK set, translates only the child exit code to Codex's
 # hookSpecificOutput {permissionDecision}.
 #
 # Usage:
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
```
