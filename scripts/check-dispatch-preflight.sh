#!/bin/sh
# check-dispatch-preflight.sh — 委託の派遣前 preflight 検査（TASK-1673 / #1673）
#
# ターミナル派遣の直前に、派遣先 worktree の状態・同 TASK の並行 open PR・
# 委託文中の作業ディレクトリ外の絶対パスを検査する。副作用なし
# （書き込み・fetch・push をしない。検査して rc とメッセージを返すだけ）。
#
# Usage:
#   sh scripts/check-dispatch-preflight.sh \
#     --worktree <abs-path> --branch <expected-branch> \
#     --task TASK-NNNN [--allow-pr <n>]... \
#     --prompt-file <path> [--allow-path <abs-path>]...
#
# 検査:
#   1. worktree: HEAD のブランチが --branch と一致し、tracked 変更が無いこと（untracked は対象外）
#   2. open PR: title / headRefName に TASK-NNNN（大小無視・数字境界付き、draft 含む）を
#      含む open PR が --allow-pr 以外に無いこと。gh は worktree を cwd にして呼ぶ
#   3. 委託文: 字句として現れる絶対パス（file:// 含む）が、worktree・--allow-path・
#      /tmp・/private/tmp の配下にあること。OS 所有のコマンドパスとデバイス
#      （/dev/null 等・/dev/fd/<数字>・/bin /sbin /usr/bin /usr/sbin の直下）は除外
#
# Output: 1 違反 1 行の `[preflight:<reason>] <対象>`。全検査が実行でき違反 0 件のときだけ `[preflight:ok]`。
#   branch-mismatch / tracked-dirty / worktree-unavailable
#   peer-pr / allow-pr-unmatched（警告。rc を変えない）/ pr-check-unavailable
#   outside-path / path-check-unavailable / usage
#
# Exit codes:
#   0 = 全検査が実行でき違反 0 件
#   1 = 違反あり
#   2 = 引数エラー・検査不能（1 と 2 が同時なら 2）
#
# 残存脅威モデル（検知は完全ではない。本検査は多層防御の 1 層）:
#   守るもの: 委託文に字句として現れる、作業ディレクトリ・--allow-path・/tmp・/private/tmp の
#     外を指す絶対パス（file:// 含む）。派遣先 worktree のブランチ不一致と tracked 変更。
#     同 TASK の open PR（200 件以下）
#   守らないもの: symlink 経由の外部参照（/tmp 配下・除外ディレクトリ直下を含む）/
#     ~/・$HOME/・環境変数・相対パスで書かれた参照 / 委託文に字句として現れない参照 /
#     除外一覧に一致する OS 所有パス / file 以外のスキームの URL 内のパス /
#     空白等を挟まず : , ; | で連結されたパス（/tmp/a:/Users/x・|/Users/x| 等）/
#     PR body のみに TASK 番号がある並行 PR / TASK_NNNN・番号だけのブランチ名の並行 PR /
#     実行時点以降に開かれた PR
#   保証の主体: 委託文の作成者のレビューと、ワーカー側の作業ディレクトリ外を読まない規範
#     （docs/ai/subagent-delegation/dispatch-template.md 要素 6）

set -u
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE 2>/dev/null || true

NL='
'

print_help() {
  awk 'NR > 1 && /^#/ { sub(/^# ?/, ""); print; next } NR > 1 { exit }' "$0"
}

usage_err() {
  printf '[preflight:usage] %s\n' "$1" >&2
  printf 'see: sh %s --help\n' "$0" >&2
  exit 2
}

# 字句正規化（// /./ .. を畳む。ルート超えの .. は / に丸める。symlink は解決しない）
NORM_AWK='
function norm(p,    n, a, i, k, st, out, s) {
  n = split(p, a, "/"); k = 0
  for (i = 1; i <= n; i++) {
    s = a[i]
    if (s == "" || s == ".") continue
    if (s == "..") { if (k > 0) k--; continue }
    st[++k] = s
  }
  out = ""
  for (i = 1; i <= k; i++) out = out "/" st[i]
  return (out == "" ? "/" : out)
}'

norm() {
  printf '%s\n' "$1" | LC_ALL=C awk "$NORM_AWK"'{ print norm($0) }'
}

WT=""
BR=""
TASK=""
PF=""
ALLOW_PRS=""
ALLOW_PATHS=""
HAVE_ALLOW_PATH=0

while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) print_help; exit 0 ;;
    --worktree|--branch|--task|--allow-pr|--prompt-file|--allow-path)
      [ $# -ge 2 ] || usage_err "$1 requires a value"
      _opt=$1
      _val=$2
      shift 2
      case "$_opt" in
        --worktree) WT=$_val ;;
        --branch) BR=$_val ;;
        --task) TASK=$_val ;;
        --allow-pr)
          case "$_val" in ''|*[!0-9]*) usage_err "--allow-pr must be a PR number: '$_val'" ;; esac
          ALLOW_PRS="$ALLOW_PRS $_val " ;;
        --prompt-file) PF=$_val ;;
        --allow-path) ALLOW_PATHS="$ALLOW_PATHS$_val$NL"; HAVE_ALLOW_PATH=1 ;;
      esac
      ;;
    *) usage_err "unknown argument: $1" ;;
  esac
done

[ -n "$WT" ] || usage_err "--worktree is required"
case "$WT" in /*) : ;; *) usage_err "--worktree must be an absolute path: '$WT'" ;; esac
[ -n "$BR" ] || usage_err "--branch is required"
[ -n "$PF" ] || usage_err "--prompt-file is required"
TASK_NUM=${TASK#TASK-}
case "$TASK" in
  TASK-*) : ;;
  *) usage_err "--task must be TASK-NNNN: '$TASK'" ;;
esac
case "$TASK_NUM" in ''|*[!0-9]*) usage_err "--task must be TASK-NNNN: '$TASK'" ;; esac

VIOL=0
UNAVAIL=0
violation() { printf '%s\n' "$1"; VIOL=1; }
unavailable() { printf '%s\n' "$1"; UNAVAIL=1; }

WTN=$(norm "$WT")

# ── 検査 1: worktree ─────────────────────────────────────────────────────
_inside=$(git -C "$WTN" rev-parse --is-inside-work-tree 2>/dev/null || true)
if [ ! -d "$WTN" ] || [ "$_inside" != "true" ]; then
  unavailable "[preflight:worktree-unavailable] $WTN"
elif ! _actual=$(git -C "$WTN" rev-parse --abbrev-ref HEAD 2>/dev/null); then
  unavailable "[preflight:worktree-unavailable] $WTN (cannot resolve HEAD)"
else
  [ "$_actual" = "HEAD" ] && _actual='HEAD(detached)'
  if [ "$_actual" != "$BR" ]; then
    violation "[preflight:branch-mismatch] $WTN expected=$BR actual=$_actual"
  fi
  if _st=$(git -C "$WTN" status --porcelain --untracked-files=no 2>/dev/null); then
    if [ -n "$_st" ]; then
      while IFS= read -r _l; do
        [ -n "$_l" ] && violation "[preflight:tracked-dirty] $WTN ${_l#???}"
      done <<EOF
$_st
EOF
    fi
  else
    unavailable "[preflight:worktree-unavailable] $WTN (git status failed)"
  fi
fi

# ── 検査 2: 同 TASK の open PR ───────────────────────────────────────────
PR_JQ='.[] | [(.number | tostring), .title, .headRefName, (.isDraft | tostring)] | @tsv'
PR_AWK='
BEGIN { re = "(^|[^0-9])task-" num "([^0-9]|$)"; c = 0; bad = 0 }
NF == 0 { next }
{
  c++
  if (NF < 4 || $1 !~ /^[0-9]+$/) { bad = 1; next }
  print "N\t" $1
  if (tolower($2) ~ re || tolower($3) ~ re) print "P\t" $1 "\t" $2
}
END { print "C\t" c; if (bad) print "B" }'

if ! command -v gh >/dev/null 2>&1; then
  unavailable "[preflight:pr-check-unavailable] gh not found"
else
  _gh_rc=0
  _prs=$( (cd -- "$WTN" && gh pr list --state open --limit 201 \
    --json number,title,headRefName,isDraft --jq "$PR_JQ") </dev/null 2>/dev/null) || _gh_rc=$?
  if [ "$_gh_rc" -ne 0 ]; then
    unavailable "[preflight:pr-check-unavailable] gh pr list failed (rc=$_gh_rc)"
  else
    _parsed=$(printf '%s\n' "$_prs" | LC_ALL=C awk -F '\t' -v num="$TASK_NUM" "$PR_AWK")
    _count=$(printf '%s\n' "$_parsed" | awk -F '\t' '$1 == "C" { print $2 }')
    if printf '%s\n' "$_parsed" | grep -qx 'B'; then
      unavailable "[preflight:pr-check-unavailable] unparsable gh output"
    elif [ "${_count:-0}" -gt 200 ]; then
      unavailable "[preflight:pr-check-unavailable] more than 200 open PRs (list may be truncated)"
    else
      while IFS="	" read -r _k _n _t; do
        [ "$_k" = "P" ] || continue
        case "$ALLOW_PRS" in *" $_n "*) continue ;; esac
        violation "[preflight:peer-pr] #$_n $_t"
      done <<EOF
$_parsed
EOF
      for _a in $ALLOW_PRS; do
        if ! printf '%s\n' "$_parsed" | grep -qx "N	$_a"; then
          printf '[preflight:allow-pr-unmatched] #%s\n' "$_a"
        fi
      done
    fi
  fi
fi

# ── 検査 3: 委託文の絶対パス ─────────────────────────────────────────────
PATH_BAD=""
ROOTS="$WTN"
[ "$WTN" = "/" ] && PATH_BAD="--worktree resolves to /" # root-invalid
if [ "$HAVE_ALLOW_PATH" = "1" ]; then
  while IFS= read -r _r; do
    _rn=$(norm "$_r")
    case "$_r" in /*) : ;; *) PATH_BAD="--allow-path is not absolute: '$_r'" ;; esac # root-invalid
    [ "$_rn" = "/" ] && PATH_BAD="--allow-path resolves to /" # root-invalid
    ROOTS="$ROOTS$NL$_rn"
  done <<EOF
${ALLOW_PATHS%"$NL"}
EOF
fi
ROOTS="$ROOTS$NL/tmp$NL/private/tmp"

PATH_AWK="$NORM_AWK"'
function allowed(n,    i, p) {
  for (i = 1; i <= nroots; i++) {
    if (n == roots[i]) return 1
    p = (roots[i] == "/") ? "/" : roots[i] "/"
    if (index(n, p) == 1) return 1
  }
  return 0
}
# OS 所有のコマンドパスとデバイス（正規化後の値で判定。定数で、引数から拡張しない）
function excluded(n) {
  if (n ~ /^\/dev\/(null|stdin|stdout|stderr|tty|zero|random|urandom)$/) return 1
  if (n ~ /^\/dev\/fd\/[0-9]+$/) return 1
  if (n ~ /^\/(bin|sbin|usr\/bin|usr\/sbin)\/[^\/]+$/) return 1
  return 0
}
function isterm(i,    c, c3) {
  c = substr(L, i, 1)
  if (c == " " || c == "\t" || c == "\"" || c == Q || c == BT || c == ")" || c == "]" || c == ">") return 1
  c3 = substr(L, i, 3)
  return (c3 == RB || c3 == RP || c3 == KU || c3 == TO)
}
function startok(i,    c, d) {
  if (i == 1) return 1
  c = substr(L, i - 1, 1)
  if (c == " " || c == "\t" || c == "=" || c == "(" || c == "[" || c == "<" || c == ">") return 1
  if (i > 3 && (substr(L, i - 3, 3) == LB || substr(L, i - 3, 3) == LP)) return 1
  if (c == "\"" || c == Q || c == BT) {
    if (i == 2) return 1
    d = substr(L, i - 2, 1)
    if (d == " " || d == "\t" || d == "=" || d == "(" || d == "[") return 1
    return (i > 4 && (substr(L, i - 4, 3) == LB || substr(L, i - 4, 3) == LP))
  }
  return 0
}
function check(raw,    t, e, n) {
  t = raw
  while (t !~ /\/\.\.?$/) {
    e = substr(t, length(t), 1)
    if (e == "." || e == "," || e == ";") { t = substr(t, 1, length(t) - 1); continue }
    if (length(t) >= 3 && (substr(t, length(t) - 2) == KU || substr(t, length(t) - 2) == TO)) {
      t = substr(t, 1, length(t) - 3); continue
    }
    break
  }
  if (t == "" || t ~ /^\/+$/) return
  n = norm(t)
  if (excluded(n)) return
  if (allowed(n)) return
  if (!(t in seen)) { seen[t] = 1; print "[preflight:outside-path] " t }
}
BEGIN {
  Q = "\047"; BT = "\140"
  LB = "\343\200\214"; RB = "\343\200\215"; LP = "\357\274\210"; RP = "\357\274\211"
  KU = "\343\200\202"; TO = "\343\200\201"
  nroots = split(ENVIRON["PF_ROOTS"], roots, "\n")
}
{
  L = $0; len = length(L); i = 1
  while (i <= len) {
    c = substr(L, i, 1)
    if (c ~ /[A-Za-z]/ && (i == 1 || substr(L, i - 1, 1) !~ /[A-Za-z0-9+.-]/) && match(substr(L, i), /^[A-Za-z][A-Za-z0-9+.-]*:\/\//)) {
      sch = tolower(substr(L, i, RLENGTH - 3))
      s = i + RLENGTH
      j = s
      while (j <= len && !isterm(j)) j++
      if (sch == "file") {
        tok = substr(L, s, j - s)
        if (substr(tok, 1, 1) != "/") { k = index(tok, "/"); tok = (k > 0) ? substr(tok, k) : "" }
        if (tok != "") check(tok)
      }
      i = j
      continue
    }
    if (c == "/" && startok(i)) {
      j = i
      while (j <= len && !isterm(j)) j++
      check(substr(L, i, j - i))
      i = j
      continue
    }
    i++
  }
}'

if [ -n "$PATH_BAD" ]; then
  unavailable "[preflight:path-check-unavailable] $PATH_BAD"
elif [ ! -f "$PF" ] || [ ! -r "$PF" ]; then
  unavailable "[preflight:path-check-unavailable] prompt file is not readable: $PF"
else
  _awk_rc=0
  _paths=$(PF_ROOTS="$ROOTS" LC_ALL=C awk "$PATH_AWK" "$PF") || _awk_rc=$?
  if [ "$_awk_rc" -ne 0 ]; then
    unavailable "[preflight:path-check-unavailable] path extraction failed (rc=$_awk_rc)"
  elif [ -n "$_paths" ]; then
    printf '%s\n' "$_paths"
    VIOL=1
  fi
fi

# ── 集約 ─────────────────────────────────────────────────────────────────
if [ "$UNAVAIL" = "1" ]; then exit 2; fi
if [ "$VIOL" = "1" ]; then exit 1; fi # rc-violation
printf '[preflight:ok]\n'
exit 0
