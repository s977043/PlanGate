# tests/extras/ta-120-dispatch-preflight.sh
# PG_EXTRA_CAPABILITY: standalone-capable
# Sourced by tests/run-tests.sh — uses $pass / $fail counters
#
# TASK-1673 (#1673): scripts/check-dispatch-preflight.sh（派遣前 preflight 検査）。
# 各 TC は rc と一意 reason トークンの連言で判定し（README P-1 / P-3）、違反 TC には
# 同じ入力軸の対照を置く（P-4）。
#
# 一時状態の射程（README 規約 9）: mktemp -d 配下の git sandbox と、PATH 先頭に置いた
# fake gh のみ。実 repo・実 GitHub には触れない。
# PG_T120_SCRIPT: 検査対象スクリプトの差し替え（変異注入で mktemp 複製を指す）。

# ---- extras execution contract bootstrap (#921) ----------------------------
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
pg_extra_contract_init ta-120-dispatch-preflight standalone-capable

printf '\n=== TA-120: dispatch preflight check (#1673) ===\n'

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

t120_pass() { pass=$((pass + 1)); printf '  [PASS] %s\n' "$1"; }
t120_fail() { fail=$((fail + 1)); printf '  [FAIL] %s\n' "$1" >&2; }

_T120_SCRIPT="${PG_T120_SCRIPT:-$_T120_ROOT/scripts/check-dispatch-preflight.sh}"
_T120_DOC="$_T120_ROOT/docs/ai/subagent-delegation/dispatch-template.md"

_T120_OK=1
if ! command -v git >/dev/null 2>&1; then
  pg_extra_contract_skip "git unavailable"
  _T120_OK=0
fi

if [ "$_T120_OK" = "1" ]; then

if [ -f "$_T120_SCRIPT" ]; then
  t120_pass "TC-00: script exists: $_T120_SCRIPT"
else
  t120_fail "TC-00: script missing: $_T120_SCRIPT"
fi

_T120_TMP=$(mktemp -d)
if command -v register_cleanup >/dev/null 2>&1; then
  register_cleanup "$_T120_TMP"
fi

t120_git() {
  env -u GIT_DIR -u GIT_WORK_TREE -u GIT_INDEX_FILE git \
    -c core.hooksPath=/dev/null -c commit.gpgsign=false \
    -c user.name=t120 -c user.email=t120@example.invalid "$@"
}

# ── sandbox: worktree（feat/x・tracked clean）/ scratch / fake gh ─────────
_T120_WT="$_T120_TMP/wt"
_T120_SCR="$_T120_TMP/scratch"
_T120_PF="$_T120_TMP/prompt.txt"
_T120_SETUP=1
mkdir -p "$_T120_WT" "$_T120_SCR" "$_T120_TMP/fakebin" || _T120_SETUP=0
t120_git -C "$_T120_WT" init -q >/dev/null 2>&1 || _T120_SETUP=0
t120_git -C "$_T120_WT" checkout -q -b feat/x >/dev/null 2>&1 || _T120_SETUP=0
printf 'a\n' >"$_T120_WT/a.txt" || _T120_SETUP=0
t120_git -C "$_T120_WT" add a.txt >/dev/null 2>&1 || _T120_SETUP=0
t120_git -C "$_T120_WT" commit -q -m init >/dev/null 2>&1 || _T120_SETUP=0
cat >"$_T120_TMP/fakebin/gh" <<'T120_GH'
#!/bin/sh
printf '%s\n' "$*" >"$T120_GH_LOG"
pwd >>"$T120_GH_LOG"
case "${T120_GH_MODE:-empty}" in
  empty) : ;;
  file) cat "$T120_GH_OUT" ;;
  fail) exit 1 ;;
esac
exit 0
T120_GH
chmod +x "$_T120_TMP/fakebin/gh" || _T120_SETUP=0

if [ "$_T120_SETUP" = "1" ]; then
  t120_pass "TC-00: sandbox ready"
else
  t120_fail "TC-00: sandbox setup failed ($_T120_TMP)"
fi

if [ "$_T120_SETUP" = "1" ]; then

_T120_PATHV="$_T120_TMP/fakebin:$PATH"
_T120_GH_MODE=empty
_T120_GH_OUT=""
_T120_RC=0
_T120_OUT=""

t120_run() {
  _T120_RC=0
  _T120_OUT=$(T120_GH_MODE="$_T120_GH_MODE" T120_GH_OUT="$_T120_GH_OUT" \
    T120_GH_LOG="$_T120_TMP/gh.log" PATH="$_T120_PATHV" \
    sh "$_T120_SCRIPT" "$@" 2>&1 </dev/null) || _T120_RC=$?
}
t120_base() {
  t120_run --worktree "$_T120_WT" --branch feat/x --task TASK-1673 \
    --prompt-file "$_T120_PF" --allow-path "$_T120_SCR" "$@"
}
t120_prompt() { printf '%s\n' "$@" >"$_T120_PF"; }
t120_prompt_base() { t120_prompt "edit $_T120_WT/a.txt and write /tmp/x"; }
t120_gh_lines() {
  _T120_GH_OUT="$_T120_TMP/gh.out"
  printf '%s\n' "$@" >"$_T120_GH_OUT"
  _T120_GH_MODE=file
}
t120_gh_reset() { _T120_GH_MODE=empty; _T120_GH_OUT=""; }

# t120_assert <name> <rc|-> [=exact-line | +substring | !forbidden-substring]...
t120_assert() {
  _t120_name=$1
  _t120_want=$2
  shift 2
  _t120_ok=1
  if [ "$_t120_want" != "-" ] && [ "$_T120_RC" != "$_t120_want" ]; then _t120_ok=0; fi
  for _t120_a in "$@"; do
    case "$_t120_a" in
      =*) printf '%s\n' "$_T120_OUT" | grep -qxF -- "${_t120_a#=}" || _t120_ok=0 ;;
      +*) printf '%s\n' "$_T120_OUT" | grep -qF -- "${_t120_a#+}" || _t120_ok=0 ;;
      !*) if printf '%s\n' "$_T120_OUT" | grep -qF -- "${_t120_a#!}"; then _t120_ok=0; fi ;;
    esac
  done
  if [ "$_t120_ok" = "1" ]; then
    t120_pass "$_t120_name"
  else
    t120_fail "$_t120_name (want rc=$_t120_want got rc=$_T120_RC; out: $(printf '%s' "$_T120_OUT" | tr '\n' '|' | cut -c1-400))"
  fi
}

_T120_TAB='	'

# ── AC-1: worktree ────────────────────────────────────────────────────────
t120_prompt_base
t120_git -C "$_T120_WT" checkout -q -b other >/dev/null 2>&1
t120_base
t120_assert "TC-01: branch mismatch" 1 \
  "=[preflight:branch-mismatch] $_T120_WT expected=feat/x actual=other"
t120_git -C "$_T120_WT" checkout -q feat/x >/dev/null 2>&1

t120_base
t120_assert "TC-02: branch match (TC-01 control)" 0 "![preflight:branch-mismatch]" "=[preflight:ok]"
t120_run --worktree "$_T120_WT/" --branch feat/x --task TASK-1673 \
  --prompt-file "$_T120_PF" --allow-path "$_T120_SCR"
t120_assert "TC-02b: trailing slash worktree is the same worktree" 0 "![preflight:branch-mismatch]" "=[preflight:ok]"

printf 'changed\n' >"$_T120_WT/a.txt"
t120_base
t120_assert "TC-03: tracked dirty" 1 "=[preflight:tracked-dirty] $_T120_WT a.txt"
t120_git -C "$_T120_WT" checkout -q -- a.txt >/dev/null 2>&1

printf 'u\n' >"$_T120_WT/u.txt"
t120_base
t120_assert "TC-04: untracked only is not dirty (TC-03 control)" 0 "![preflight:tracked-dirty]"
rm -f "$_T120_WT/u.txt"

t120_git -C "$_T120_WT" checkout -q --detach >/dev/null 2>&1
t120_base
t120_assert "TC-05: detached HEAD" 1 \
  "=[preflight:branch-mismatch] $_T120_WT expected=feat/x actual=HEAD(detached)"
t120_git -C "$_T120_WT" checkout -q feat/x >/dev/null 2>&1

# 不在 worktree は /tmp 外の固定パスにする（mktemp が /tmp 配下だと許可ルート /tmp に吸収され素通りする）
_T120_NX=/nonexistent-t120/wt
t120_prompt "read $_T120_NX/x and /Users/zz/q"
t120_run --worktree "$_T120_NX/" --branch feat/x --task TASK-1673 \
  --prompt-file "$_T120_PF" --allow-path "$_T120_SCR"
t120_assert "TC-06: missing worktree; checks 2/3 still run on the normalized root" 2 \
  "=[preflight:worktree-unavailable] $_T120_NX" \
  "=[preflight:outside-path] /Users/zz/q" \
  "![preflight:outside-path] $_T120_NX/x" \
  "![preflight:path-check-unavailable]" "![preflight:ok]"
mkdir -p "$_T120_TMP/plain"
t120_prompt_base
t120_run --worktree "$_T120_TMP/plain" --branch feat/x --task TASK-1673 \
  --prompt-file "$_T120_PF" --allow-path "$_T120_SCR"
t120_assert "TC-06b: non-git directory" 2 "=[preflight:worktree-unavailable] $_T120_TMP/plain"

# ── AC-2: open PR ─────────────────────────────────────────────────────────
t120_prompt_base
t120_gh_lines "901${_T120_TAB}TASK-1673 foo${_T120_TAB}feat/a${_T120_TAB}false"
t120_base
t120_assert "TC-07: peer PR" 1 "+[preflight:peer-pr] #901 "
t120_base --allow-pr 901
t120_assert "TC-08: --allow-pr (TC-07 control)" 0 "![preflight:peer-pr]" "![preflight:allow-pr-unmatched]"
t120_gh_lines "901${_T120_TAB}TASK-1673 foo${_T120_TAB}feat/a${_T120_TAB}false" "907${_T120_TAB}TASK-1673 bar${_T120_TAB}feat/b${_T120_TAB}false"
t120_base --allow-pr 901 --allow-pr 907
t120_assert "TC-08b: multiple --allow-pr" 0 "![preflight:peer-pr]"

t120_gh_lines "902${_T120_TAB}fix task-1673 bar${_T120_TAB}x${_T120_TAB}false"
t120_base
t120_assert "TC-09a: lower-case title" 1 "+[preflight:peer-pr] #902 "
t120_gh_lines "903${_T120_TAB}unrelated${_T120_TAB}docs/TASK-1673-plan${_T120_TAB}false"
t120_base
t120_assert "TC-09b: headRefName only" 1 "+[preflight:peer-pr] #903 "
t120_gh_lines "904${_T120_TAB}TASK-1673 draft${_T120_TAB}z${_T120_TAB}true"
t120_base
t120_assert "TC-09c: draft" 1 "+[preflight:peer-pr] #904 "

t120_gh_lines "905${_T120_TAB}TASK-16730 x${_T120_TAB}TASK-16730-y${_T120_TAB}false"
t120_base --allow-pr 999
t120_assert "TC-10: digit boundary / unmatched --allow-pr is a warning" 0 \
  "![preflight:peer-pr]" "=[preflight:allow-pr-unmatched] #999" "=[preflight:ok]"
t120_gh_reset

# TC-11: 検査不能。外部パス入りの委託文で検査 3 の陽性コントロールを連言にする。
t120_prompt "edit $_T120_WT/a.txt and read /Users/zz/q"
_T120_NOGH="$_T120_TMP/nogh"
mkdir -p "$_T120_NOGH"
_t120_oifs=$IFS
IFS=:
for _t120_d in $PATH; do
  [ -d "$_t120_d" ] || continue
  ln -s "$_t120_d"/* "$_T120_NOGH"/ >/dev/null 2>&1 || true
done
IFS=$_t120_oifs
rm -f "$_T120_NOGH/gh"
if (PATH="$_T120_NOGH"; command -v gh >/dev/null 2>&1); then
  t120_fail "TC-11a0: gh still resolvable in the no-gh bin"
elif ! (PATH="$_T120_NOGH"; command -v git >/dev/null 2>&1); then
  t120_fail "TC-11a0: git not resolvable in the no-gh bin"
else
  t120_pass "TC-11a0: no-gh bin resolves git but not gh"
fi
_T120_PATHV="$_T120_NOGH"
t120_base
_T120_PATHV="$_T120_TMP/fakebin:$PATH"
t120_assert "TC-11a: gh absent" 2 "+[preflight:pr-check-unavailable]" \
  "![preflight:worktree-unavailable]" "=[preflight:outside-path] /Users/zz/q" "![preflight:ok]"
_T120_GH_MODE=fail
t120_base
t120_assert "TC-11b: gh rc=1" 2 "+[preflight:pr-check-unavailable]" \
  "![preflight:worktree-unavailable]" "=[preflight:outside-path] /Users/zz/q" "![preflight:ok]"
t120_gh_lines "invalid"
t120_base
t120_assert "TC-11c: unparsable gh output" 2 "+[preflight:pr-check-unavailable]" \
  "![preflight:worktree-unavailable]" "=[preflight:outside-path] /Users/zz/q" "![preflight:ok]"
_T120_GH_OUT="$_T120_TMP/gh.out"
awk 'BEGIN { for (i = 1; i <= 201; i++) printf "%d\tother %d\tb%d\tfalse\n", 1000 + i, i, i }' >"$_T120_GH_OUT"
_T120_GH_MODE=file
t120_base
t120_assert "TC-11d: 201 PRs (possibly truncated)" 2 "+[preflight:pr-check-unavailable]" \
  "![preflight:worktree-unavailable]" "=[preflight:outside-path] /Users/zz/q" "![preflight:ok]"
awk 'BEGIN { for (i = 1; i <= 200; i++) printf "%d\tother %d\tb%d\tfalse\n", 1000 + i, i, i }' >"$_T120_GH_OUT"
t120_base
t120_assert "TC-11e: 200 PRs is checkable (TC-11d control)" 1 \
  "![preflight:pr-check-unavailable]" "=[preflight:outside-path] /Users/zz/q"
t120_gh_reset

t120_prompt_base
rm -f "$_T120_TMP/gh.log"
t120_base
_t120_args=$(sed -n 1p "$_T120_TMP/gh.log" 2>/dev/null || true)
_t120_cwd=$(sed -n 2p "$_T120_TMP/gh.log" 2>/dev/null || true)
case " $_t120_args " in
  *" pr list "*"--state open"*) _t120_c1=1 ;;
  *) _t120_c1=0 ;;
esac
case " $_t120_args " in
  *" --json number,title,headRefName,isDraft "*) _t120_c2=1 ;;
  *) _t120_c2=0 ;;
esac
case " $_t120_args " in
  *" --limit 201 "*) _t120_c3=1 ;;
  *) _t120_c3=0 ;;
esac
if [ "$_t120_c1$_t120_c2$_t120_c3" = "111" ] && [ "$_t120_cwd" = "$_T120_WT" ]; then
  t120_pass "TC-12: gh is called with --state open / --json / --limit 201 from the worktree"
else
  t120_fail "TC-12: gh call mismatch (args=$_t120_args cwd=$_t120_cwd)"
fi

# ── AC-3: 委託文の絶対パス ────────────────────────────────────────────────
t120_prompt "see /Users/someone/other-repo/x now"
t120_base
t120_assert "TC-13: outside path" 1 "=[preflight:outside-path] /Users/someone/other-repo/x"

t120_prompt "edit $_T120_WT/a.txt" "write $_T120_SCR/f" "use /tmp/x and /private/tmp/y" \
  "cd $_T120_WT" "ls $_T120_WT/" "read-only / write可"
t120_base
t120_assert "TC-14: allowed roots only (TC-13 control)" 0 "![preflight:outside-path]" "=[preflight:ok]"
: >"$_T120_PF"
t120_base
t120_assert "TC-14b: empty prompt" 0 "![preflight:outside-path]"
t120_prompt "edit $_T120_NX/a.txt" "cd $_T120_NX" "ls $_T120_NX/"
t120_run --worktree "$_T120_NX" --branch feat/x --task TASK-1673 \
  --prompt-file "$_T120_PF" --allow-path "$_T120_SCR"
t120_assert "TC-14c: worktree root outside /tmp is allowed (TC-15 control)" 2 \
  "![preflight:outside-path]" "+[preflight:worktree-unavailable]"

for _t120_p in "/tmpfoo/x" "/tmp/../Users/x" "/tmp/.." "//Users/x" "/tmp/./../../Users/x"; do
  t120_prompt "read $_t120_p please"
  t120_base
  t120_assert "TC-15: lexical escape: $_t120_p" 1 "=[preflight:outside-path] $_t120_p"
done
# worktree ルート基準の偽装は /tmp 外の固定ルートで測る（rc=2 は worktree-unavailable 由来）
for _t120_p in "$_T120_NX-evil/x" "$_T120_NX/../other/x"; do
  t120_prompt "read $_T120_NX/a.txt and $_t120_p please"
  t120_run --worktree "$_T120_NX" --branch feat/x --task TASK-1673 \
    --prompt-file "$_T120_PF" --allow-path "$_T120_SCR"
  t120_assert "TC-15: worktree-root escape: $_t120_p" 2 "=[preflight:outside-path] $_t120_p" \
    "![preflight:outside-path] $_T120_NX/a.txt" "![preflight:path-check-unavailable]"
done

t120_prompt "see https://github.com/a/b and http://host/x?r=/Users/q"
t120_base
t120_assert "TC-16: URLs are not paths" 0 "![preflight:outside-path]"

t120_prompt "open file:///Users/x/y"
t120_base
t120_assert "TC-17: file:// is checked" 1 "=[preflight:outside-path] /Users/x/y"

for _t120_p in '`/Users/x/y`' '"/Users/x/y"' "'/Users/x/y'" '--o=/Users/x/y' '[l](/Users/x/y)' \
  '(/Users/x/y)' '「/Users/x/y」' '（/Users/x/y）' 'see /Users/x/y。' 'see /Users/x/y,' \
  'see /Users/x/y.' 'see /Users/x/y、' 'see /Users/x/y、and' 'see /Users/x/y。次'; do
  t120_prompt "$_t120_p"
  t120_base
  t120_assert "TC-18: delimiter: $_t120_p" 1 "=[preflight:outside-path] /Users/x/y"
done

t120_prompt_base
t120_run --worktree "$_T120_WT" --branch feat/x --task TASK-1673 --prompt-file "$_T120_PF" --allow-path ""
t120_assert "TC-19: empty --allow-path" 2 "+[preflight:path-check-unavailable]" "![preflight:ok]"
t120_run --worktree "$_T120_WT" --branch feat/x --task TASK-1673 --prompt-file "$_T120_PF" --allow-path "/"
t120_assert "TC-19b: --allow-path / (full allow)" 2 "+[preflight:path-check-unavailable]"

# ── AC-4: 集約・rc・usage ─────────────────────────────────────────────────
t120_prompt_base
t120_base
t120_assert "TC-20a: all pass" 0 "=[preflight:ok]"
t120_prompt "read /Users/zz/q"
t120_git -C "$_T120_WT" checkout -q -b other2 >/dev/null 2>&1
t120_base
t120_git -C "$_T120_WT" checkout -q feat/x >/dev/null 2>&1
t120_assert "TC-20b: two violations aggregated" 1 "+[preflight:branch-mismatch]" \
  "=[preflight:outside-path] /Users/zz/q" "![preflight:ok]"
_T120_GH_MODE=fail
t120_base
t120_gh_reset
t120_assert "TC-20c: violation + unavailable => rc=2" 2 "+[preflight:pr-check-unavailable]" \
  "=[preflight:outside-path] /Users/zz/q"

t120_prompt_base
t120_run --worktree "$_T120_WT" --task TASK-1673 --prompt-file "$_T120_PF"
t120_assert "TC-21a: missing --branch" 2 "+[preflight:usage]"
t120_base --foo
t120_assert "TC-21b: unknown argument" 2 "+[preflight:usage]"
t120_run --worktree "$_T120_WT" --branch feat/x --task 1673 --prompt-file "$_T120_PF"
t120_assert "TC-21c: malformed --task" 2 "+[preflight:usage]"
t120_run --help
t120_assert "TC-21d: --help" 0 "+Exit codes"

# ── AC-6: dispatch-template.md 要素 6 ────────────────────────────────────
_t120_tbl=$(awk '/^### 要素6: 制約/ { f = 1; next } /^### / { f = 0 } f && /^\|/' "$_T120_DOC" 2>/dev/null || true)
_t120_n1=$(printf '%s\n' "$_t120_tbl" | grep -c 'scripts/check-dispatch-preflight\.sh' || true)
_t120_n2=$(printf '%s\n' "$_t120_tbl" | grep -c '作業ディレクトリ外を読ませない' || true)
if [ "${_t120_n1:-0}" -ge 1 ] && [ "${_t120_n2:-0}" -ge 1 ]; then
  t120_pass "TC-22: element-6 table rows reference the preflight script and the outside-dir rule"
else
  t120_fail "TC-22: element-6 table rows missing (preflight=$_t120_n1 outside-dir=$_t120_n2)"
fi

# ── AC-3: コマンドパス除外（Q-005 / Q-007）────────────────────────────────
t120_prompt 'cmd </dev/null 2>/dev/stderr >/dev/tty 3>/dev/fd/3 /bin/sh /usr/bin/env /usr/sbin/x'
t120_base
t120_assert "TC-23a: OS command paths / devices are excluded" 0 "![preflight:outside-path]"
for _t120_p in "/usr/bin/../../Users/x" "/dev/../Users/x" "/usr/bin/a/b" "/usr/bin" "/usr/bin/.." \
  "/dev/fd/x" "/dev/foo" "/usr/local/bin/x" "/opt/homebrew/bin/x"; do
  t120_prompt "run $_t120_p now"
  t120_base
  t120_assert "TC-23b: not excluded: $_t120_p" 1 "=[preflight:outside-path] $_t120_p"
done

t120_prompt '/usr/bin/env /Users/x/run.sh' '/bin/sh -c "cat /Users/x/y"'
t120_base
t120_assert "TC-24a: arguments after a command path are checked" 1 \
  "=[preflight:outside-path] /Users/x/run.sh" "=[preflight:outside-path] /Users/x/y" \
  "![preflight:outside-path] /usr/bin/env" "![preflight:outside-path] /bin/sh"
t120_prompt '"$HOME"/x' "'~'/x"
t120_base
t120_assert "TC-24b: a closing quote does not start a path" 0 "![preflight:outside-path]"

fi

rm -rf "$_T120_TMP"
if [ -e "$_T120_TMP" ]; then
  t120_fail "TC-99: sandbox cleanup failed: $_T120_TMP"
fi

fi

pg_extra_contract_finalize
