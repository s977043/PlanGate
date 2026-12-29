#!/bin/sh
# PG_EXTRA_CAPABILITY: standalone-capable
# TA-126 — ai-loop の PR 作成前チェック pre_pr_check.py (#1733).
#
# test_pre_pr_check.py は git を差し替えるため、ここで一時リポジトリと実際の
# arbiter.py の record を使い、正常系 1 周と「条件を 1 つ外すと exit 2」を確かめる。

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
pg_extra_contract_init ta-126-ai-loop-pre-pr-check standalone-capable

if pg_extra_contract_is_standalone; then
  unset PLANGATE_SKIP_REASON PLANGATE_HOOK_TASK PLANGATE_HOOK_FILE \
    PLANGATE_BYPASS_HOOK PLANGATE_HOOK_STRICT PG_HARNESS_SOURCED \
    PLANGATE_ALLOW_MASS_DELETE 2>/dev/null || true
fi

if [ "$_pg_extra_mode" = harness ]; then
  _T126_ROOT="$(CDPATH= cd -- "$FIXTURES_DIR/../.." && pwd)"
else
  _T126_ROOT="${_pg_extra_dir%/tests/extras}"
fi

_T126_SRC="$_T126_ROOT/scripts/ai-loop"
_T126_PLUGIN="$_T126_ROOT/plugin/plangate/skills/ai-loop-cycle/scripts"
_T126_PY="${PLANGATE_PYTHON:-python3}"

printf 'TA-126: ai-loop pre-PR check (#1733)\n'

_t126_tmp=$(mktemp -d)
register_cleanup "$_t126_tmp"
_t126_log="$_t126_tmp/log"
_t126_repo="$_t126_tmp/repo"

_t126_pass() {
  printf '  [PASS] %s\n' "$1"
  pass=$((pass + 1))
}

_t126_fail() {
  printf '  [FAIL] %s\n' "$1" >&2
  [ ! -f "$_t126_log" ] || sed 's/^/    /' "$_t126_log" >&2
  fail=$((fail + 1))
}

# 利用者の git 設定・hook・署名・呼び出し元の GIT_* に左右されない git
_t126_env() {
  env -u GIT_DIR -u GIT_WORK_TREE -u GIT_INDEX_FILE \
    GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL="$_t126_tmp/gitconfig" "$@"
}

_t126_git() {
  _t126_env git -C "$_t126_repo" "$@"
}

_t126_commit() {
  _t126_git add -A
  _t126_git commit -q -m "$1"
}

_t126_evidence() {
  printf 'head_sha: %s\nverdict: pass\nfailed_criteria: なし\n' "$1" >"$_t126_repo/$_T126_RUNS/grader-1.md"
  printf 'head_sha: %s\nverdict: PASS\n' "$1" >"$_t126_repo/$_T126_RUNS/self-review-1.md"
}

# $1=説明 $2=期待する終了値 $3=出力に含まれる文字列 $4...=追加の引数
_t126_check() {
  _t126_name=$1 _t126_want=$2 _t126_text=$3
  shift 3
  _t126_rc=0
  (
    cd "$_t126_cwd"
    _t126_env "$_T126_PY" "$_T126_SRC/pre_pr_check.py" --record "$_t126_record" \
      --grader "$_t126_repo/$_T126_RUNS/grader-1.md" \
      --self-review "$_t126_repo/$_T126_RUNS/self-review-1.md" "$@"
  ) >"$_t126_log" 2>&1 || _t126_rc=$?
  if [ "$_t126_rc" -eq "$_t126_want" ] && grep -qF -- "$_t126_text" "$_t126_log"; then
    _t126_pass "$_t126_name (exit $_t126_rc)"
  else
    _t126_fail "$_t126_name: rc=$_t126_rc (want $_t126_want), text=$_t126_text"
  fi
}

_t126_reset() {
  _t126_git reset -q --hard "$_t126_good"
  _t126_git clean -fdq
}

# 1. unit（正本と配布コピー）
for _t126_dir in "$_T126_SRC" "$_T126_PLUGIN"; do
  _t126_rc=0
  "$_T126_PY" "$_t126_dir/test_pre_pr_check.py" >"$_t126_log" 2>&1 || _t126_rc=$?
  _t126_n=$(sed -n 's/^Ran \([0-9][0-9]*\) tests* in .*/\1/p' "$_t126_log" | head -1)
  if [ "$_t126_rc" -eq 0 ] && [ "${_t126_n:-0}" -gt 0 ] && grep -q '^OK' "$_t126_log"; then
    _t126_pass "unit: ${_t126_dir#"$_T126_ROOT"/}/test_pre_pr_check.py (Ran ${_t126_n})"
  else
    _t126_fail "unit: ${_t126_dir#"$_T126_ROOT"/}/test_pre_pr_check.py (rc=$_t126_rc)"
  fi
done

# 2. 一時リポジトリで 1 サイクル: 裁定（base を指す）→ 実装 commit → 証跡 → 運用記録の commit
_T126_RUNS=docs/working/ai-loop-runs
_t126_cwd="$_t126_repo"
_t126_record="$_t126_repo/$_T126_RUNS/record.json"

# rename 検出が有効な利用者設定。チェックの側で上書きできていなければ rename の旧ファイルが隠れる
cat >"$_t126_tmp/gitconfig" <<'EOF'
[user]
  name = ta-126
  email = ta-126@example.invalid
[diff]
  renames = true
EOF

mkdir -p "$_t126_repo/$_T126_RUNS" "$_t126_repo/docs/working/TASK-0001" "$_t126_repo/src"
_t126_env git init -q -b work "$_t126_repo"
_t126_git commit -q --allow-empty -m old
printf 'plan\n' >"$_t126_repo/docs/working/TASK-0001/plan.md"
printf 'one\ntwo\nthree\n' >"$_t126_repo/src/keep.txt"
printf 'before\n' >"$_t126_repo/src/設計 メモ.md"
# clone せずに submodule の状態だけを作る。ignore = all は diff.ignoreSubmodules より優先される
mkdir "$_t126_repo/sub"
printf '[submodule "sub"]\n\tpath = sub\n\turl = ./sub\n\tignore = all\n' >"$_t126_repo/.gitmodules"
_t126_git update-index --add --cacheinfo 160000,1111111111111111111111111111111111111111,sub
_t126_commit base
_t126_git update-ref refs/remotes/origin/main HEAD
_t126_base=$(_t126_git rev-parse HEAD)

cat >"$_t126_tmp/input.json" <<EOF
{
  "changed_files": ["src/設計 メモ.md"],
  "allowed_paths": ["src/設計 メモ.md"],
  "lite": {"size_ok": true, "no_new_design": true, "follows_pattern": true, "reversible": true},
  "class": "no-merge",
  "verdicts": {"model_a": "approve", "model_b": "approve", "reject_category": null, "model_c": null, "model_d": null},
  "target_sha": "$_t126_base",
  "gates": {"c1": "PASS", "breakdown": "pass"},
  "declarations": {
    "no_new_design": {"reason": "1 行の変更", "source": "docs/working/TASK-0001/plan.md"},
    "follows_pattern": {"reason": "既存と同じ形", "source": "src/keep.txt"},
    "reversible": {"reason": "revert で戻る", "source": "docs/working/TASK-0001/plan.md"},
    "c1": {"reason": "全項目 PASS", "source": "docs/working/TASK-0001/plan.md"},
    "sensitive_change": false
  }
}
EOF
_t126_rc=0
"$_T126_PY" "$_T126_SRC/arbiter.py" --input "$_t126_tmp/input.json" \
  --ho-paths "$_T126_ROOT/docs/ai/ai-loop/ho-paths.md" >"$_t126_record" 2>"$_t126_log" || _t126_rc=$?
if [ "$_t126_rc" -eq 0 ]; then
  _t126_pass "arbiter.py の record は AUTO_APPROVED"
else
  _t126_fail "arbiter.py が AUTO_APPROVED を返さない (rc=$_t126_rc)"
fi
cp "$_t126_record" "$_t126_tmp/record.json"

_t126_evidence "$_t126_base"
_t126_check "差分が空" 2 "差分が空"

printf 'after\n' >"$_t126_repo/src/設計 メモ.md"
printf 'todo\n' >"$_t126_repo/docs/working/TASK-0001/todo.md"
_t126_git add -- src docs/working/TASK-0001/todo.md
_t126_git commit -q -m impl
_t126_impl=$(_t126_git rev-parse HEAD)
_t126_evidence "$_t126_impl"
_t126_check "証跡を commit する前" 0 "OK"

printf 'status\n' >"$_t126_repo/docs/working/TASK-0001/status.md"
_t126_commit records
_t126_good=$(_t126_git rev-parse HEAD)
_t126_check "運用記録を commit した後" 0 "docs/working/TASK-0001/status.md"

_t126_check "同じ PR に入れた TASK 文書" 0 "宣言外の TASK 文書: 1 件"

# 3. 条件を 1 つずつ外す
printf 'changed\n' >"$_t126_repo/docs/working/TASK-0001/plan.md"
_t126_commit plan
_t126_check "証跡の後に TASK 文書を変更" 2 "docs/working/TASK-0001/plan.md"
_t126_reset

_t126_git mv src/keep.txt src/moved.txt
_t126_commit rename
_t126_evidence "$(_t126_git rev-parse HEAD)"
_t126_commit records
_t126_check "宣言外のファイルの rename" 2 "src/keep.txt, src/moved.txt"
GIT_CONFIG_PARAMETERS="'diff.renames'='true'"
export GIT_CONFIG_PARAMETERS
_t126_check "git -c の設定を引き継いだ起動" 2 "src/keep.txt, src/moved.txt"
unset GIT_CONFIG_PARAMETERS
_t126_reset

_t126_git update-index --cacheinfo 160000,2222222222222222222222222222222222222222,sub
_t126_git commit -q -m submodule
_t126_evidence "$(_t126_git rev-parse HEAD)"
_t126_git commit -q -m records -- "$_T126_RUNS"
_t126_check "ignore = all の submodule の更新" 2 "無い変更がある: sub"
_t126_reset

# locale が無い環境では C になり、同じ結果になる
_t126_saved_lc=${LC_ALL-unset}
LC_ALL=en_US.ISO8859-1
export LC_ALL
_t126_check "UTF-8 以外の端末" 0 "OK"
if [ "$_t126_saved_lc" = unset ]; then unset LC_ALL; else LC_ALL=$_t126_saved_lc; fi

_t126_git update-ref refs/heads/main "$_t126_impl"
_t126_check "ローカルの枝を base に渡す" 1 "追跡枝" --base heads/main
# git は origin/main を、追跡枝より先に同じ名前のローカルの枝として読む
_t126_git update-ref refs/heads/origin/main "$_t126_impl"
_t126_check "origin/main という名前のローカルの枝" 0 "merge-base=$_t126_base"
_t126_git update-ref -d refs/heads/origin/main

_t126_git update-ref refs/remotes/origin/v2+next "$_t126_base"
_t126_check "gh_exec が拒否する枝名" 1 "40 桁の SHA" --base origin/v2+next
_t126_check "拒否される枝名の代わりに SHA を渡す" 0 "OK" \
  --base "$(_t126_git rev-parse --verify refs/remotes/origin/v2+next)"

# fork からの PR: origin（fork）が古くても、PR 先の upstream を渡せば通る
_t126_git update-ref refs/remotes/upstream/main "$_t126_base"
_t126_git update-ref refs/remotes/origin/main "$_t126_base^"
_t126_check "PR 先が origin ではない" 0 "OK" --base upstream/main
_t126_git update-ref refs/remotes/origin/main "$_t126_base"

printf 'again\n' >"$_t126_repo/src/設計 メモ.md"
_t126_check "未 commit の変更" 2 "未 commit"
_t126_commit later
_t126_check "証跡の後に実装を変更" 2 "証跡が古い"
_t126_reset

mkdir -p "$_t126_repo/docs/working/TASK-0001/approvals"
printf '{}\n' >"$_t126_repo/docs/working/TASK-0001/approvals/c3.json"
_t126_commit approvals
_t126_check "approvals/ の変更" 2 "docs/working/TASK-0001/approvals/c3.json"
_t126_reset

printf 'verdict: fail\n' >>"$_t126_repo/$_T126_RUNS/grader-1.md"
_t126_commit verdict
_t126_check "verdict が 2 行" 2 "grader の証跡に"
_t126_reset

_t126_record="$_t126_tmp/v4.json"
sed 's/@v5/@v4/' "$_t126_tmp/record.json" >"$_t126_record"
_t126_check "古い版の record" 2 "policy_ref"
_t126_record="$_t126_tmp/source.json"
sed 's#src/keep.txt#src/missing.txt#' "$_t126_tmp/record.json" >"$_t126_record"
_t126_check "source が実在しない" 2 "declarations.follows_pattern.source"
_t126_record="$_t126_tmp/broken.json"
printf 'not json\n' >"$_t126_record"
_t126_check "record が JSON でない" 1 "record を読めません"
_t126_record="$_t126_repo/$_T126_RUNS/record.json"

_t126_git checkout -q --detach "$_t126_base"
printf 'base\n' >"$_t126_repo/src/other.txt"
_t126_commit upstream
_t126_git update-ref refs/remotes/origin/main HEAD
_t126_upstream=$(_t126_git rev-parse HEAD)
_t126_git checkout -q --detach "$_t126_good"
_t126_check "base が進んだだけ" 0 "OK"
_t126_git merge -q --no-edit "$_t126_upstream"
_t126_check "裁定の後に base を取り込んだ" 2 "target_sha"
_t126_git update-ref refs/remotes/origin/main "$_t126_base"
_t126_reset

_t126_cwd="$_t126_repo/src"
_t126_check "サブディレクトリで実行" 1 "直下"
_t126_cwd="$_t126_tmp"
_t126_check "リポジトリの外で実行" 1 "直下"
_t126_cwd="$_t126_repo"
_t126_check "無い base" 1 "git rev-parse" --base origin/missing
_t126_check "元に戻すと通る" 0 "OK"

rm -rf "$_t126_tmp"
pg_extra_contract_finalize
