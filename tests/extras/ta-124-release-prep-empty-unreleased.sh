#!/bin/sh
# PG_EXTRA_CAPABILITY: standalone-capable
# TA-124 — release-prep.sh v<VERSION> must stop on an empty Unreleased section (#1708).
#
# 隔離: 実 repo は読むだけ。release-prep.sh / sync-release-docs.sh を mktemp -d の
# 合成 git repo へ複製し、その中で release-prep.sh v9.9.9 を実行する。
# fixture は v 節を 2 つ置く（v 節 1 つでは変更前のコードでもバグが再現しない）。

if [ "${PG_HARNESS_SOURCED:-0}" = "1" ] && [ -n "${FIXTURES_DIR:-}" ] && [ -n "${EXTRAS_DIR:-}" ]; then
  _pg_extra_mode=harness
  _pg_extra_dir="$EXTRAS_DIR"
else
  _pg_extra_mode=standalone
  _pg_extra_dir="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
  unset PLANGATE_SKIP_REASON PLANGATE_HOOK_TASK PLANGATE_HOOK_FILE \
    PLANGATE_BYPASS_HOOK PLANGATE_HOOK_STRICT PG_HARNESS_SOURCED \
    PLANGATE_ALLOW_MASS_DELETE 2>/dev/null || true
fi

_pg_extra_helper="$_pg_extra_dir/_extra-contract.sh"
if [ ! -r "$_pg_extra_helper" ]; then
  printf '  [FAIL] helper unresolved: %s\n' "$_pg_extra_helper" >&2
  if [ "$_pg_extra_mode" = harness ]; then fail=$((fail + 1)); return 0; fi
  exit 1
fi
. "$_pg_extra_helper"
pg_extra_contract_init ta-124-release-prep-empty-unreleased standalone-capable

if [ "$_pg_extra_mode" = harness ]; then
  _T124_ROOT="$(CDPATH= cd -- "$FIXTURES_DIR/../.." && pwd)"
else
  _T124_ROOT="${_pg_extra_dir%/tests/extras}"
fi

printf 'TA-124: release-prep v<VERSION> stops on an empty Unreleased section (#1708)\n'

_t124_ok() { printf '  [PASS] %s\n' "$1"; pass=$((pass + 1)); }
_t124_ng() { printf '  [FAIL] %s\n' "$1" >&2; fail=$((fail + 1)); }

_T124_TAIL='## v1.1.0 - 2026-02-01\n- b\n\n## v1.0.0 - 2026-01-01\n- a\n'

# $1 = sandbox dir, $2 = Unreleased 見出しの直後に置く本文（printf 書式）
_t124_fixture() {
  mkdir -p "$1/scripts" "$1/docs"
  cp "$_T124_ROOT/scripts/release-prep.sh" "$_T124_ROOT/scripts/sync-release-docs.sh" "$1/scripts/"
  printf "# Changelog\n\n## Unreleased\n$2$_T124_TAIL" > "$1/CHANGELOG.md"
  git -C "$1" init -q
  git -C "$1" -c user.name=t -c user.email=t@example.invalid add -A
  git -C "$1" -c user.name=t -c user.email=t@example.invalid commit -qm fixture
}

_T124_SB="$(mktemp -d "${TMPDIR:-/tmp}/ta124.XXXXXX")"
register_cleanup "$_T124_SB"
_t124_fixture "$_T124_SB/empty" '\n'
_t124_fixture "$_T124_SB/blank" '\n  \n\t\n'
_t124_fixture "$_T124_SB/content" '- new\n\n'

# $1 = sandbox dir。rc≠0 かつ CHANGELOG.md 不変なら 0
_t124_stops() {
  sh "$1/scripts/release-prep.sh" v9.9.9 >/dev/null 2>&1 && _t124_rc=0 || _t124_rc=$?
  [ "$_t124_rc" -ne 0 ] && [ -z "$(git -C "$1" status --porcelain -- CHANGELOG.md)" ]
}

# TC-01: 空の Unreleased（v 節 2 つ）で止まり、CHANGELOG.md を書き換えない
if _t124_stops "$_T124_SB/empty"; then
  _t124_ok "TC-01 empty Unreleased stops without touching CHANGELOG.md (rc=$_t124_rc)"
else
  _t124_ng "TC-01 empty Unreleased was not rejected (rc=$_t124_rc, CHANGELOG: $(git -C "$_T124_SB/empty" status --porcelain -- CHANGELOG.md))"
fi

# TC-02: 空白行だけの Unreleased でも止まる
if _t124_stops "$_T124_SB/blank"; then
  _t124_ok "TC-02 whitespace-only Unreleased stops without touching CHANGELOG.md (rc=$_t124_rc)"
else
  _t124_ng "TC-02 whitespace-only Unreleased was not rejected (rc=$_t124_rc)"
fi

# TC-03 (positive control): 中身があれば v9.9.9 節ができ、エントリがその直下に残る（rc は判定に使わない）
sh "$_T124_SB/content/scripts/release-prep.sh" v9.9.9 >/dev/null 2>&1 || true
if awk '/^## v9\.9\.9 - /{f=1; next} f && /^- new$/{ok=1; exit} f && /^## /{exit} END{exit !ok}' "$_T124_SB/content/CHANGELOG.md"; then
  _t124_ok "TC-03 positive control: non-empty Unreleased becomes the v9.9.9 section"
else
  _t124_ng "TC-03 positive control failed: no '## v9.9.9' section holding '- new'"
fi

unset _t124_rc 2>/dev/null || true

pg_extra_contract_finalize
