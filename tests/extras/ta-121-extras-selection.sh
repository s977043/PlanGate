# tests/extras/ta-121-extras-selection.sh
# PG_EXTRA_CAPABILITY: standalone-capable
# Sourced by tests/run-tests.sh — uses $pass / $fail counters
# run-tests.sh の extras 選択 env（PG_EXTRAS_INCLUDE / PG_EXTRAS_EXCLUDE / #1684）の回帰テスト。
#
# 構成は ta-72 と同じ sandbox（runner を複製、bin/plangate は exit 1 のスタブ、
# tests/fixtures は symlink）。extras にはダミー 3 本（ta-901〜903）を置く。
# 判定は `[extras] >>>` マーカーの集合・選択由来の `[FAIL]` 行・`Results:` の fail 差分で行い、
# sandbox の base テスト（スタブで常に FAIL）の合否そのものは使わない。
# シェル実装差を確かめるケース（docs/working/TASK-1684/test-cases.md「クラス別の実測」）は
# bash と dash の両方で起動する。見つからないシェルは [INFO] を出して PASS に数えない。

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
pg_extra_contract_init ta-121-extras-selection standalone-capable

# ta-26 TC-33（静的検査 / README 規約 8）準拠
if pg_extra_contract_is_standalone; then
  unset PLANGATE_SKIP_REASON PLANGATE_HOOK_TASK PLANGATE_HOOK_FILE PLANGATE_BYPASS_HOOK PLANGATE_HOOK_STRICT PG_HARNESS_SOURCED PLANGATE_ALLOW_MASS_DELETE 2>/dev/null || true
fi

printf '\n=== TA-121: extras selection env (PG_EXTRAS_INCLUDE / PG_EXTRAS_EXCLUDE) ===\n'

t121_pass() { pass=$((pass + 1)); printf '  [PASS] %s\n' "$1"; }
t121_fail() { fail=$((fail + 1)); printf '  [FAIL] %s\n' "$1" >&2; }

_T121_ROOT="$(CDPATH= cd -- "$_pg_extra_dir/../.." && pwd)"
_T121_RUNNER="$_T121_ROOT/tests/run-tests.sh"
_T121_T61="$_T121_ROOT/tests/extras/ta-61-extra-contract.sh"

# === TC-09 (1) runner は選択 env を空代入し、unset しない ===
_t121_unset_n=$(grep -cE '^[^#]*unset[^#]*PG_EXTRAS_' "$_T121_RUNNER" || true)
if grep -qxE '[[:space:]]*PG_EXTRAS_INCLUDE=' "$_T121_RUNNER" \
  && grep -qxE '[[:space:]]*PG_EXTRAS_EXCLUDE=' "$_T121_RUNNER" \
  && [ "$_t121_unset_n" = "0" ]; then
  t121_pass "TC-09(1) runner は PG_EXTRAS_INCLUDE / PG_EXTRAS_EXCLUDE を空代入し unset 行は 0 件"
else
  t121_fail "TC-09(1) runner の空代入が無いか unset 行がある (unset=$_t121_unset_n): $_T121_RUNNER"
fi

# === TC-09 (2) ta-61 の子起動 4 箇所に前置がある ===
# 受理する位置: 行頭（または `$(` の直後）から代入語だけを挟んで前置し、その後に代入語・`_w_to`・`sh` が続く形
#               / `env` と `sh` の間。`_w_to VAR= sh` のような位置は受理しない。
_t121_pre_a='(^|\$\()[[:space:]]*([A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+)*PG_EXTRAS_INCLUDE= PG_EXTRAS_EXCLUDE= ([A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+)*(_w_to[[:space:]]+)?sh "'
_t121_pre_b='env[[:space:]]+([^[:space:]]+[[:space:]]+)*PG_EXTRAS_INCLUDE= PG_EXTRAS_EXCLUDE= ([A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+)*sh "'
_t121_t61_ok=1
_t121_t61_why=''
for _t121_tgt in 'sh "$_T61_RUNNER"' 'sh "$_w_f"'; do
  _t121_sites=$(grep -vE '^[[:space:]]*#' "$_T121_T61" | grep -F -- "$_t121_tgt" || true)
  _t121_n=$(printf '%s\n' "$_t121_sites" | grep -cF -- "$_t121_tgt" || true)
  _t121_ok_n=$(printf '%s\n' "$_t121_sites" | grep -E -- "$_t121_pre_a|$_t121_pre_b" | grep -cF -- "$_t121_tgt" || true)
  printf '  [INFO] TC-09(2) %s: sites=%s prefixed=%s\n' "$_t121_tgt" "$_t121_n" "$_t121_ok_n"
  if [ "$_t121_n" != "2" ] || [ "$_t121_ok_n" != "2" ]; then
    _t121_t61_ok=0
    _t121_t61_why="$_t121_t61_why [$_t121_tgt sites=$_t121_n prefixed=$_t121_ok_n]"
  fi
done
if [ "$_t121_t61_ok" = "1" ]; then
  t121_pass "TC-09(2) ta-61 の子起動 4 箇所（nested 2 / per-file worker 2）に選択 env の前置がある"
else
  t121_fail "TC-09(2) ta-61 の子起動の前置が不足:$_t121_t61_why ($_T121_T61)"
fi

# === TC-E16 選択の加算がパイプラインの while の中に無く、for … in $ の再展開が無い ===
_t121_pipe_add=$(awk '
  { l = $0; sub(/^[ \t]+/, "", l) }
  l ~ /^#/ { next }
  depth > 0 && l ~ /^(while|for|until)[ \t]/ && !(prev ~ /\|[ \t]*$/) { inner++ }
  (prev ~ /\|[ \t]*$/ && l ~ /^while[ \t]/) || l ~ /\|[ \t]*while[ \t]/ { depth++ }
  depth > 0 && l ~ /(_PG_SEL_FAIL|fail)=\$\(\(/ { bad++ }
  depth > 0 && l ~ /^done([ \t;<>|)]|$)/ { if (inner > 0) inner--; else depth-- }
  { prev = l }
  END { print bad + 0 }' "$_T121_RUNNER")
_t121_forin=$(grep -vE '^[[:space:]]*#' "$_T121_RUNNER" | grep -cE '(^|[;([:space:]])for[[:space:]]+[A-Za-z_][A-Za-z0-9_]*[[:space:]]+in[[:space:]]+\$' || true)
_t121_selfail_n=$(grep -cE '_PG_SEL_FAIL=\$\(\(' "$_T121_RUNNER" || true)
if [ "$_t121_selfail_n" -gt 0 ] && [ "$_t121_pipe_add" = "0" ] && [ "$_t121_forin" = "0" ]; then
  t121_pass "TC-E16 加算 ${_t121_selfail_n} 箇所はパイプラインの while の外、for … in \$ の再展開は 0 件"
else
  t121_fail "TC-E16 静的検査 (selfail-sites=$_t121_selfail_n pipe-while-adds=$_t121_pipe_add for-in-\$=$_t121_forin): $_T121_RUNNER"
fi

# ---------------------------------------------------------------------------
# 動的検査: sandbox（ta-72 と同じ構成）
_T121_TMP=$(mktemp -d "${TMPDIR:-/tmp}/ta121.XXXXXX")
register_cleanup "$_T121_TMP"
_T121_SB="$_T121_TMP/sb"
_T121_EX="$_T121_SB/tests/extras"
_T121_STUBLOG="$_T121_TMP/stub-env.log"
mkdir -p "$_T121_SB/bin" "$_T121_EX" "$_T121_SB/docs/working"
printf '#!/bin/sh\nprintf "[%%s][%%s]\\n" "${PG_EXTRAS_INCLUDE-}" "${PG_EXTRAS_EXCLUDE-}" >>"%s"\nexit 1\n' "$_T121_STUBLOG" >"$_T121_SB/bin/plangate"
chmod +x "$_T121_SB/bin/plangate"
ln -s "$_T121_ROOT/tests/fixtures" "$_T121_SB/tests/fixtures"
cp "$_T121_RUNNER" "$_T121_SB/tests/run-tests.sh"
printf 'pass=$((pass + 1)); printf "  [T121-A] argc=%%s\\n" "$#"\n' >"$_T121_EX/ta-901-a.sh"
printf 'pass=$((pass + 1)); printf "  [T121-B]\\n"\n' >"$_T121_EX/ta-902-b.sh"
printf 'pass=$((pass + 1)); printf "  [T121-C]\\n"\n' >"$_T121_EX/ta-903-c.sh"

_A='ta-901-a.sh '
_B='ta-902-b.sh '
_C='ta-903-c.sh '
_ALL="$_A$_B$_C"
_SF='[FAIL] extras selection: '
_UNK="${_SF}unknown name: "
_NOSEL="${_SF}no extras selected"
_EMPTY_IN="${_SF}empty value: INCLUDE"
_EMPTY_EX="${_SF}empty value: EXCLUDE"
_PROTO="${_SF}internal protocol error"
_NLCAND="${_SF}candidate name contains newline"
_SEL='[extras] selection: '
_NL='
'
_TAB=$(printf '\t')

_T121_USE="$_T121_SB/tests/run-tests.sh"
_t121_seq=0
# _t121_run <shell> <include|@unset> <exclude> [cwd] — 出力を _T121_OUT、Summary を _T121_SUM に置く
_t121_run() {
  _t121_seq=$((_t121_seq + 1))
  _T121_OUT="$_T121_TMP/out.$_t121_seq"
  _T121_SUM="$_T121_TMP/sum.$_t121_seq"
  : >"$_T121_SUM"
  if [ "$2" = "@unset" ]; then
    (cd "${4:-$_T121_TMP}" && env -u PG_EXTRAS_INCLUDE -u PG_EXTRAS_EXCLUDE GITHUB_STEP_SUMMARY="$_T121_SUM" \
      PG_EXTRA_WATCHDOG_SEC=0 PG_EXTRA_TOP_SLOW=0 "$1" "$_T121_USE" </dev/null) >"$_T121_OUT" 2>&1 || true
  else
    (cd "${4:-$_T121_TMP}" && env PG_EXTRAS_INCLUDE="$2" PG_EXTRAS_EXCLUDE="$3" GITHUB_STEP_SUMMARY="$_T121_SUM" \
      PG_EXTRA_WATCHDOG_SEC=0 PG_EXTRA_TOP_SLOW=0 "$1" "$_T121_USE" </dev/null) >"$_T121_OUT" 2>&1 || true
  fi
}
_t121_sources() { sed -n 's/^\[extras\] >>> \(.*\) (start t+[0-9]*s)$/\1/p' "$_T121_OUT" | tr '\n' ' '; }
_t121_failed() { sed -n 's/^Results: [0-9]* passed, \([0-9]*\) failed$/\1/p' "$_T121_OUT" | head -1; }
# _t121_count <line>: 完全一致する行の数。先頭 "S:" は Summary、"P:" は前方一致で stdout を数える
_t121_count() {
  case "$1" in
    S:*) grep -cxF -- "${1#S:}" "$_T121_SUM" || true ;;
    P:*) grep -cF -- "${1#P:}" "$_T121_OUT" || true ;;
    *) grep -cxF -- "$1" "$_T121_OUT" || true ;;
  esac
}
# _t121_expect <label> <sources> <fail-delta|-> [<line> <count>]...
_t121_expect() {
  _e_label=$1
  _e_src=$2
  _e_d=$3
  shift 3
  _e_ok=1
  _e_why=''
  _e_got=$(_t121_sources)
  if [ "$_e_got" != "$_e_src" ]; then
    _e_ok=0
    _e_why="$_e_why sources=[$_e_got] want=[$_e_src]"
  fi
  _e_f=$(_t121_failed)
  if [ "$_e_d" != "-" ]; then
    if [ -z "$_e_f" ]; then
      _e_ok=0
      _e_why="$_e_why no-Results-line"
    elif [ "$_e_f" -ne $((_T121_BASE + _e_d)) ]; then
      _e_ok=0
      _e_why="$_e_why failed=$_e_f want=$((_T121_BASE + _e_d))"
    fi
  fi
  while [ $# -ge 2 ]; do
    _e_c=$(_t121_count "$1")
    if [ "$_e_c" != "$2" ]; then
      _e_ok=0
      _e_why="$_e_why count{$1}=$_e_c want=$2"
    fi
    shift 2
  done
  if [ "$_e_ok" = "1" ]; then
    t121_pass "$_e_label"
  else
    t121_fail "$_e_label:$_e_why (out=$_T121_OUT)"
  fi
}
# 各シェルで env 未指定時の fail 件数（sandbox の base は常に FAIL するため差分で判定する）
_t121_base() {
  _t121_run "$1" "" ""
  _T121_BASE=$(_t121_failed)
  [ -n "$_T121_BASE" ] || _T121_BASE=0
}

# --- 通常ケース（sh） --------------------------------------------------------
_t121_base sh
_t121_expect "TC-01 env 未指定: 3 本すべて source、selection 行なし" "$_ALL" 0 "P:$_SEL" 0
_t121_run sh ta-902-b.sh ""
_t121_expect "TC-02 INCLUDE=ta-902-b.sh: ta-902-b.sh のみ source、1 of 3" "$_B" 0 \
  "${_SEL}include=ta-902-b.sh exclude= → 1 of 3 files" 1
_t121_run sh "" ta-902-b.sh
_t121_expect "TC-03 EXCLUDE=ta-902-b.sh: ta-901 / ta-903 のみ" "$_A$_C" 0
_t121_run sh "ta-901-a.sh ta-902-b.sh" ta-901-a.sh
_t121_expect "TC-04 INCLUDE で絞った後に EXCLUDE を引く: ta-902-b.sh のみ" "$_B" 0
_t121_run sh ta-999-nope.sh ""
_t121_expect "TC-05 未知名: 固定文言 1 行・fail +1・ゼロ件 FAIL は出ない" "" 1 \
  "${_UNK}ta-999-nope.sh" 1 "$_NOSEL" 0
_t121_run sh "" "ta-901-a.sh ta-902-b.sh ta-903-c.sh"
_t121_expect "TC-06 全件除外: no extras selected が 1 行・fail +1" "" 1 "$_NOSEL" 1
_t121_run sh ta-90 ""
_t121_expect "TC-07 前方一致しない: unknown name: ta-90 が 1 行・fail +1" "" 1 "${_UNK}ta-90" 1
_t121_run sh "" ""
_t121_expect "TC-08(a) 空文字は未指定と同じ" "$_ALL" 0 "P:$_SEL" 0
_t121_run sh tests/extras/ta-901-a.sh ""
_t121_expect "TC-E2 パス付きは未知名" "" 1 "${_UNK}tests/extras/ta-901-a.sh" 1
_t121_run sh ta-901-a.sh ""
_t121_expect "TC-E8 INCLUDE 指定後も glob が展開され指定した 1 本が source される" "$_A" 0
_t121_run sh "ta-901-a.sh  ta-902-b.sh" ""
_t121_expect "TC-E10 空白 2 個区切り: 2 本 source・表示は空白 1 個" "$_A$_B" 0 \
  "${_SEL}include=ta-901-a.sh ta-902-b.sh exclude= → 2 of 3 files" 1
_t121_run sh " ta-901-a.sh ta-902-b.sh " ""
_t121_expect "TC-E10 先頭・末尾の空白: 2 本 source・表示は空白 1 個" "$_A$_B" 0 \
  "${_SEL}include=ta-901-a.sh ta-902-b.sh exclude= → 2 of 3 files" 1
_t121_run sh "ta-901-a.sh ta-999-nope.sh" ""
_t121_expect "TC-E11 有効名と未知名の混在: 有効名だけ source・未知名 1 行" "$_A" 1 \
  "${_UNK}ta-999-nope.sh" 1 "$_NOSEL" 0
_t121_run sh "ta-901-a.sh ta-901-a.sh" ""
_t121_expect "TC-E12 重複した有効名は 1 回だけ source・1 of 3" "$_A" 0 \
  "${_SEL}include=ta-901-a.sh exclude= → 1 of 3 files" 1
_t121_run sh "ta-999-nope.sh ta-999-nope.sh" ""
_t121_expect "TC-E12 重複した未知名は 1 行・fail +1" "" 1 "${_UNK}ta-999-nope.sh" 1
_t121_run sh "ta-901-a.sh ta-902-b.sh" ta-903-c.sh
_t121_expect "TC-E13 INCLUDE と EXCLUDE が重ならない: 2 本 source" "$_A$_B" 0
_t121_run sh "ta-901-a.sh ta-902-b.sh" "ta-901-a.sh ta-902-b.sh"
_t121_expect "TC-E14 EXCLUDE が全部消す: no extras selected が 1 行" "" 1 "$_NOSEL" 1

mkdir "$_T121_EX/ta-904-dir.sh"
_t121_run sh ta-904-dir.sh ""
_t121_expect "TC-E6 ディレクトリは候補にならない: 未知名 1 行・ゼロ件 FAIL なし" "" 1 \
  "${_UNK}ta-904-dir.sh" 1 "$_NOSEL" 0
rmdir "$_T121_EX/ta-904-dir.sh"

# TC-11: 層 1 の空代入が sandbox runner の子（extras の子プロセス / base テストの bin/plangate）に効く
printf '%s\n' 'sh -c '"'"'printf "  [T121-ENV] include=[%s] exclude=[%s]\n" "${PG_EXTRAS_INCLUDE-}" "${PG_EXTRAS_EXCLUDE-}"'"'" \
  'pass=$((pass + 1))' >"$_T121_EX/ta-904-env.sh"
: >"$_T121_STUBLOG"
_t121_run sh ta-904-env.sh ta-901-a.sh
_t121_stub_n=$(grep -c '' "$_T121_STUBLOG" || true)
_t121_stub_bad=$(grep -cvxF '[][]' "$_T121_STUBLOG" || true)
if [ "$(_t121_count '  [T121-ENV] include=[] exclude=[]')" = "1" ] && [ "$_t121_stub_n" -gt 0 ] && [ "$_t121_stub_bad" = "0" ]; then
  t121_pass "TC-11 extras の子と base の bin/plangate が見る選択 env は空 (stub calls=$_t121_stub_n)"
else
  t121_fail "TC-11 子に選択 env が漏れた (env-line=$(_t121_count '  [T121-ENV] include=[] exclude=[]') stub calls=$_t121_stub_n non-empty=$_t121_stub_bad) (out=$_T121_OUT)"
fi
rm -f "$_T121_EX/ta-904-env.sh"

# --- クラス別の実測（bash と dash の両方 / C11〜C16） ------------------------
_T121_SHELLS=''
for _t121_sh in bash dash; do
  if command -v "$_t121_sh" >/dev/null 2>&1; then
    _T121_SHELLS="$_T121_SHELLS $_t121_sh"
  else
    printf '  [INFO] skipped: %s not found\n' "$_t121_sh"
  fi
done

# TC-E17 用の mutant（子処理だけを書き換える）
_T121_AWK="$_T121_TMP/mutate.awk"
cat >"$_T121_AWK" <<'AWK'
index($0, "printf 'F %s\\n' \"$_pg_sel_f\"") {
  if (mode == "a") next
  if (mode == "b") { print; print "exit 3"; next }
  if (mode == "c") print "printf 'X foo\\n'"
}
{ print }
AWK
for _t121_m in a b c; do
  awk -v mode="$_t121_m" -f "$_T121_AWK" "$_T121_RUNNER" >"$_T121_SB/tests/run-tests-m$_t121_m.sh"
  if cmp -s "$_T121_RUNNER" "$_T121_SB/tests/run-tests-m$_t121_m.sh"; then
    t121_fail "TC-E17($_t121_m) mutant が生成できない（子処理の F 行出力が runner に見つからない）"
  fi
done

for _t121_sh in $_T121_SHELLS; do
  _t121_base "$_t121_sh"
  _s=" [$_t121_sh]"

  # C11: パス名展開・パターン一致をしない（cwd を sandbox の extras/ にする）
  for _t121_tok in 'ta-90*' 'ta-90?-a.sh' 'ta-90[1]-a.sh'; do
    _t121_run "$_t121_sh" "$_t121_tok" "" "$_T121_EX"
    _t121_expect "TC-E4 INCLUDE='$_t121_tok' は展開も一致もしない$_s" "" 1 "${_UNK}$_t121_tok" 1 "$_NOSEL" 0
  done
  _t121_run "$_t121_sh" "" 'ta-*.sh' "$_T121_EX"
  _t121_expect "TC-E5 EXCLUDE='ta-*.sh' は未知名・全件は除外されない$_s" "$_ALL" 1 "${_UNK}ta-*.sh" 1

  # C12: 改行区切りの有効名・特殊文字の表示
  _t121_run "$_t121_sh" "ta-901-a.sh${_NL}ta-902-b.sh" ""
  _t121_expect "TC-E3 改行区切りの 2 名: selection 行は stdout / Summary とも 1 行で 2 of 3$_s" "$_A$_B" 0 \
    "P:$_SEL" 1 "${_SEL}include=ta-901-a.sh ta-902-b.sh exclude= → 2 of 3 files" 1 \
    'S:- selection: include=`ta-901-a.sh ta-902-b.sh` exclude=`` → 2 of 3 files' 1
  _t121_run "$_t121_sh" "$(printf 'ta-901-a.sh\r')" ""
  _t121_expect "TC-E9 \\r は表示で ? に置換$_s" "" 1 "${_UNK}ta-901-a.sh?" 1 \
    "${_SEL}include=ta-901-a.sh? exclude= → 0 of 3 files" 1
  _t121_run "$_t121_sh" 'ta-%s\x' ""
  _t121_expect "TC-E9 %s と \\x は文字どおり出る$_s" "" 1 "${_UNK}ta-%s\\x" 1 \
    "${_SEL}include=ta-%s\\x exclude= → 0 of 3 files" 1
  _t121_run "$_t121_sh" '<b>ta-9</b>' ""
  _t121_expect "TC-E9 Summary の表示文字列はインラインコード$_s" "" 1 \
    'S:- selection: include=`<b>ta-9</b>` exclude=`` → 0 of 3 files' 1
  _t121_run "$_t121_sh" 'a`<b>x</b>`' ""
  _t121_expect "TC-E9 バッククォートは ? に置換されコードスパンが閉じない$_s" "" 1 \
    'S:- selection: include=`a?<b>x</b>?` exclude=`` → 0 of 3 files' 1

  # C13: 空白・タブ・改行だけの値
  _t121_run "$_t121_sh" "" ' '
  _t121_expect "TC-08(b) EXCLUDE=' ': empty value: EXCLUDE・3 本 source・3 of 3$_s" "$_ALL" 1 \
    "$_EMPTY_EX" 1 "${_SEL}include= exclude= → 3 of 3 files" 1
  for _t121_v in tab nl spaces; do
    case "$_t121_v" in
      tab) _t121_val=$_TAB ;;
      nl) _t121_val=$_NL ;;
      *) _t121_val='   ' ;;
    esac
    _t121_run "$_t121_sh" "$_t121_val" ""
    _t121_expect "TC-08(c-e) INCLUDE=<$_t121_v>: empty value: INCLUDE・source 0 本・0 of 3$_s" "" 1 \
      "$_EMPTY_IN" 1 "${_SEL}include= exclude= → 0 of 3 files" 1 "$_NOSEL" 0 \
      'S:- selection failures: 1' 1
  done
  _t121_run "$_t121_sh" ta-901-a.sh ' '
  _t121_expect "TC-E7 片側の入力エラーがもう片側の選択を壊さない$_s" "$_A" 1 "$_EMPTY_EX" 1

  # C14: サブシェル境界（位置パラメータ・改行を含む候補）
  _t121_run "$_t121_sh" ta-901-a.sh ""
  _t121_expect "TC-E19 選択後も runner の \$# は 0 のまま$_s" "$_A" 0 '  [T121-A] argc=0' 1
  printf 'pass=$((pass + 1))\n' >"$_T121_EX/ta-905-${_NL}x.sh"
  _t121_run "$_t121_sh" "" ta-903-c.sh
  _t121_expect "TC-E18 改行を含む候補は FAIL 1 行で source されない$_s" "$_A$_B" 1 "$_NLCAND" 1
  rm -f "$_T121_EX/ta-905-${_NL}x.sh"

  # C15: 状態変数の初期化（set -u）
  _t121_run "$_t121_sh" @unset ""
  _t121_expect "TC-E15 選択 env 自体が無くても set -u で中断しない$_s" "$_ALL" 0
  _t121_run "$_t121_sh" ta-902-b.sh ""
  _t121_head=$(grep -nxF '### plangate test suite' "$_T121_SUM" | head -1 | cut -d: -f1)
  _t121_selno=$(grep -nF -- '- selection: include=' "$_T121_SUM" | head -1 | cut -d: -f1)
  _t121_expect "TC-10 Summary に selection 行と selection failures: 0$_s" "$_B" 0 \
    'S:- selection: include=`ta-902-b.sh` exclude=`` → 1 of 3 files' 1 'S:- selection failures: 0' 1
  if [ -n "$_t121_head" ] && [ -n "$_t121_selno" ] && [ "$_t121_head" -lt "$_t121_selno" ]; then
    t121_pass "TC-10 selection 行は ### plangate test suite 見出しの後$_s"
  else
    t121_fail "TC-10 selection 行の位置が不正 (heading=${_t121_head:-none} selection=${_t121_selno:-none})$_s"
  fi
  _t121_run "$_t121_sh" ta-999-nope.sh ""
  _t121_expect "TC-10 未知名の Summary に selection 行と selection failures: 1$_s" "" 1 \
    'S:- selection: include=`ta-999-nope.sh` exclude=`` → 0 of 3 files' 1 'S:- selection failures: 1' 1

  # C16: 子処理の終了状態と出力の完全性
  for _t121_m in a b c; do
    _T121_USE="$_T121_SB/tests/run-tests-m$_t121_m.sh"
    _t121_run "$_t121_sh" ta-901-a.sh ""
    _t121_expect "TC-E17($_t121_m) 親子間プロトコル異常は internal protocol error・source 0 本$_s" "" 1 \
      "$_PROTO" 1 'S:### plangate test suite' 1
  done
  _T121_USE="$_T121_SB/tests/run-tests.sh"
done

rm -rf "$_T121_TMP"

pg_extra_contract_finalize
