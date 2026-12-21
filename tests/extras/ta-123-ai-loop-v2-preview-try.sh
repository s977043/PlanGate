#!/bin/sh
# PG_EXTRA_CAPABILITY: standalone-capable
# TA-123 — ai-loop v2 preview try script (#1682).
#
# Checks scripts/ai-loop-v2-preview/try_delivery.py: full event listing of the
# two bundled scenarios, the non-authoritative banner, that displayed values are
# recomputed by the runtime (not copied from the fixture), input-boundary
# rejection, and that a run leaves no trace in the clone.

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
pg_extra_contract_init ta-123-ai-loop-v2-preview-try standalone-capable

# README convention 8 / ta-26 TC-33:
# standalone-capable extras must neutralize the runner's guarded env set
# in the file itself (do not rely only on the shared helper).
if pg_extra_contract_is_standalone; then
  unset PLANGATE_SKIP_REASON PLANGATE_HOOK_TASK PLANGATE_HOOK_FILE \
    PLANGATE_BYPASS_HOOK PLANGATE_HOOK_STRICT PG_HARNESS_SOURCED \
    PLANGATE_ALLOW_MASS_DELETE 2>/dev/null || true
fi

if [ "$_pg_extra_mode" = harness ]; then
  _T123_ROOT="$(CDPATH= cd -- "$FIXTURES_DIR/../.." && pwd)"
else
  _T123_ROOT="${_pg_extra_dir%/tests/extras}"
fi

printf 'TA-123: ai-loop v2 preview try script (#1682)\n'

_t123_pass() { pass=$((pass + 1)); printf '  [PASS] %s\n' "$1"; }
_t123_fail() { fail=$((fail + 1)); printf '  [FAIL] %s\n' "$1" >&2; }

_T123_PY="$_T123_ROOT/scripts/ai-loop-v2-preview/try_delivery.py"
_T123_DOC="$_T123_ROOT/docs/ai/ai-loop-v2/preview-try.md"
_T123_TPL="$_T123_ROOT/.github/ISSUE_TEMPLATE/ai-loop-v2-preview-feedback.yml"
_T123_FX="$_T123_ROOT/tests/fixtures/ai-loop-v2/delivery"
_T123_BANNER='NON-AUTHORITATIVE PREVIEW（非正式）'
_T123_URL='https://github.com/s977043/plangate/issues/new?template=ai-loop-v2-preview-feedback.yml'

_T123_EXPECTED='NON-AUTHORITATIVE PREVIEW（非正式）: ai-loop v2 暫定 runtime / fixture 専用。Production runtime / Decision Engine ではない
[repair-convergence]
 1 plan_contract_bound
 2 verification_recorded specification.plan=pass
 3 worker_completed
 4 verification_recorded deterministic.tests=fail
 5 verification_recorded independent.review=pass
 6 failure_recorded
 7 decision_made action=repair outcome=None stop=[]
 8 artifact_changed
 9 verification_recorded deterministic.tests=pass
10 pr_convergence_recorded
11 decision_made action=stop outcome=MERGE_READY stop=[]
 => outcome=MERGE_READY evidence_status=ready
[no-progress-stop]
 1 plan_contract_bound
 2 verification_recorded specification.plan=pass
 3 worker_completed
 4 verification_recorded deterministic.tests=fail
 5 failure_recorded
 6 decision_made action=repair outcome=None stop=[]
 7 repair_attempted
 8 verification_recorded deterministic.tests=fail
 9 failure_recorded
10 progress_assessed
11 decision_made action=stop outcome=HUMAN_ESCALATED stop=['"'"'NO_PROGRESS'"'"']
 => outcome=HUMAN_ESCALATED evidence_status=terminal_unready
RESULT: OK (2/2 scenarios matched)
FEEDBACK: https://github.com/s977043/plangate/issues/new?template=ai-loop-v2-preview-feedback.yml
NON-AUTHORITATIVE PREVIEW（非正式）'

_t123_status() {
  git -C "$_T123_ROOT" status --porcelain --ignored --untracked-files=all 2>&1
}

# Runs the CLI; sets _t123_rc / _t123_out (stdout) / _t123_err (stderr).
_t123_run() {
  _t123_rc=0
  _t123_out=$(python3 -I -B "$@" 2>"$_T123_TMP/stderr") || _t123_rc=$?
  _t123_err=$(cat "$_T123_TMP/stderr")
}

# ERROR contract: non-zero rc, exactly one stderr line, it starts with
# "ERROR:" and contains the branch-specific token, no traceback.
_t123_expect_error() {
  _t123_label="$1"
  _t123_token="$2"
  _t123_lines=$(printf '%s\n' "$_t123_err" | grep -c . || true)
  if [ "$_t123_rc" != "0" ] && [ "$_t123_lines" = "1" ] \
    && printf '%s' "$_t123_err" | grep -q '^ERROR: ' \
    && printf '%s' "$_t123_err" | grep -qF -- "$_t123_token" \
    && ! printf '%s\n%s' "$_t123_out" "$_t123_err" | grep -q 'Traceback'; then
    _t123_pass "${_t123_label}: rc=${_t123_rc} + ERROR token '${_t123_token}'"
  else
    _t123_fail "${_t123_label}: want rc!=0 and one 'ERROR: ...${_t123_token}...' line; got rc=${_t123_rc} stderr=[${_t123_err}]"
  fi
}

_T123_TMP=$(mktemp -d)
register_cleanup "$_T123_TMP"

if [ ! -f "$_T123_ROOT/bin/plangate" ] || [ ! -r "$_T123_FX/repair-convergence.json" ]; then
  _t123_fail "repo root unresolved: ${_T123_ROOT}"
else
  _T123_STATUS_BEFORE=$(_t123_status)

  # --- TC-01 / TC-02 / TC-03 (output) / TC-E01: default run --------------
  _t123_run "$_T123_PY"
  if [ "$_t123_rc" = "0" ] && [ "$_t123_out" = "$_T123_EXPECTED" ]; then
    _t123_pass "TC-01/02/03: rc=0 and full output (banner, both event listings, RESULT, FEEDBACK, banner) matches"
  else
    _t123_fail "TC-01/02/03: rc=${_t123_rc}; output differs from expected"
    printf '%s\n' "$_T123_EXPECTED" > "$_T123_TMP/want.txt"
    printf '%s\n' "$_t123_out" > "$_T123_TMP/got.txt"
    diff "$_T123_TMP/want.txt" "$_T123_TMP/got.txt" >&2 || true
    printf '%s\n' "$_t123_err" >&2
  fi
  if [ "$(_t123_status)" = "$_T123_STATUS_BEFORE" ]; then
    _t123_pass "TC-04: clone status unchanged after default run"
  else
    _t123_fail "TC-04: clone status changed after default run"
  fi

  # TC-06: the manual plan and both Legacy entry points must travel together.
  _t123_manual=$(sed -n '/^## 実タスクへの手動適用$/,/^## /p' "$_T123_DOC" | sed -n '/^```text$/,/^```$/p')
  _t123_missing=
  for _t123_field in 'NON-AUTHORITATIVE PREVIEW' 'Human C-3' 'Human C-4' \
    'Verifier 名・必須/任意・コマンド・成功条件' '対象/除外・CI との差' \
    '利用不能時の代替手段・担当・再開条件' '試行 ID・対象 SHA' \
    '終了値または未実行理由・PASS/FAIL/INCONCLUSIVE' \
    '同じ失敗が再発し有意な差分がない場合（NO_PROGRESS）' '修正上限'; do
    if ! printf '%s\n' "$_t123_manual" | grep -qF "$_t123_field"; then
      _t123_missing="$_t123_missing $_t123_field"
    fi
  done
  if [ -z "$_t123_missing" ]; then
    _t123_pass "TC-06: manual verification and stop conditions"
  else
    _t123_fail "TC-06: missing manual guidance:$_t123_missing"
  fi
  for _t123_entry in docs/ai/ai-loop/README.md \
    plugin/plangate/skills/ai-loop-cycle/references/README.md; do
    if python3 -I -B - "$_T123_ROOT/$_t123_entry" <<'PY'
import re
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text(encoding="utf-8")
visible = re.sub(r"<!--.*?(?:-->|\Z)", "", text, flags=re.S)
url = "https://github.com/s977043/PlanGate/blob/main/docs/ai/ai-loop-v2/preview-try.md"
link = r"^> \[[^\]\n]+\]\(" + re.escape(url) + r"\)"
sys.exit(0 if re.search(link, visible, re.M) else 1)
PY
    then
      _t123_pass "TC-06: upstream preview link in $_t123_entry"
    else
      _t123_fail "TC-06: missing upstream preview link in $_t123_entry"
    fi
  done

  # --- TC-03 (docs / template) and TC-05 ---------------------------------
  if [ -r "$_T123_DOC" ] && head -n 5 "$_T123_DOC" | grep -qF "$_T123_BANNER"; then
    _t123_pass "TC-03: preview-try.md states the banner near the top"
  else
    _t123_fail "TC-03: preview-try.md missing or banner not in its first 5 lines"
  fi
  if [ -r "$_T123_TPL" ] && grep -qF "$_T123_BANNER" "$_T123_TPL"; then
    _t123_pass "TC-03: feedback template states the banner"
  else
    _t123_fail "TC-03: feedback template missing or without banner"
  fi
  _t123_doc_block=""
  if [ -r "$_T123_DOC" ]; then
    _t123_doc_block=$(awk '
      /<!-- TA-123:expected-output:begin -->/ { on = 1; next }
      /<!-- TA-123:expected-output:end -->/ { on = 0 }
      on && !/^```/ { print }
    ' "$_T123_DOC")
  fi
  if [ -n "$_t123_doc_block" ] && [ "$_t123_doc_block" = "$_T123_EXPECTED" ]; then
    _t123_pass "TC-05: preview-try.md expected-output block equals the checked output"
  else
    _t123_fail "TC-05: preview-try.md expected-output block differs from the checked output"
  fi
  if [ -r "$_T123_DOC" ] && grep -qF "$_T123_URL" "$_T123_DOC"; then
    _t123_pass "TC-05: preview-try.md carries the FEEDBACK URL"
  else
    _t123_fail "TC-05: preview-try.md lacks the FEEDBACK URL"
  fi

  # --- fixture variants (written outside the clone) ----------------------
  _T123_VAR="$_T123_TMP/variants"
  mkdir -p "$_T123_VAR"
  _t123_gen_rc=0
  python3 -I -B - "$_T123_FX" "$_T123_VAR" <<'PY' || _t123_gen_rc=$?
import copy
import json
import sys

fx, out = sys.argv[1:3]
with open(fx + "/repair-convergence.json", encoding="utf-8") as fh:
    base = json.load(fh)


def write(name, trace):
    with open(out + "/" + name + ".json", "w", encoding="utf-8") as fh:
        json.dump(trace, fh)


def terminal_seq(trace):
    return trace["events"][-1]["seq"]


m = copy.deepcopy(base); m["authoritative"] = True; write("e04a", m)
m = copy.deepcopy(base); m["kind"] = "other_trace"; write("e04b", m)
m = copy.deepcopy(base); m["schema_version"] = "spec-2"; write("e04c", m)
m = copy.deepcopy(base); m["events"][4]["harness_manifest_ref"] = "sha256:" + "9" * 64; write("e04d", m)
m = copy.deepcopy(base); m["run_binding"]["harness_manifest_ref"] = "sha256:" + "9" * 64; write("e04e", m)
m = copy.deepcopy(base)
m["events"].append({"seq": terminal_seq(m) + 1, "type": "merge_executed", "state": "PR_CONVERGING",
                    "revision": 99, "harness_manifest_ref": m["harness_manifest_ref"]})
write("e04f", m)
m = copy.deepcopy(base)
m["events"].append({"seq": terminal_seq(m) + 1, "type": "worker_completed", "state": "VERIFYING",
                    "revision": 99, "harness_manifest_ref": m["harness_manifest_ref"],
                    "artifact_ref": "sha256:" + "c" * 64, "evidence_ref": "worker:after-terminal"})
write("e04g", m)

m = copy.deepcopy(base)
for e in m["events"]:
    if e["type"] == "decision_made" and e["decision"].get("outcome") is not None:
        e["decision"]["outcome"] = "BLOCKED"
        e["decision"]["stop_reasons"] = ["VERIFIER_UNAVAILABLE"]
m["expected_projection"]["outcome"] = "BLOCKED"
m["expected_projection"]["evidence_status"] = "terminal_unready"
write("e05a", m)

m = copy.deepcopy(base)
for e in m["events"]:
    if e["type"] == "verification_recorded" and e["verification"]["id"] == "v3":
        e["verification"]["status"] = "unavailable"
write("e05b", m)
PY
  if [ "$_t123_gen_rc" != "0" ]; then
    _t123_fail "variant generation failed (rc=${_t123_gen_rc})"
  else
    # TC-07: explicit input disables matching even for a bundled file.
    _t123_run "$_T123_PY" --fixture "$_T123_FX/repair-convergence.json"
    if [ "$_t123_rc" = 0 ] \
      && printf '%s\n' "$_t123_out" | grep -qF '=> outcome=MERGE_READY' \
      && printf '%s\n' "$_t123_out" | grep -qF 'RESULT: SHOWN (--fixture: no expectation check)' \
      && ! printf '%s\n' "$_t123_out" | grep -qF 'RESULT: OK'; then
      _t123_pass "TC-07: explicit bundled fixture shows projection without matching"
    else
      _t123_fail "TC-07: unexpected explicit fixture result (rc=$_t123_rc)"
    fi

    # --- TC-E02: missing --fixture path ----------------------------------
    _t123_run "$_T123_PY" --fixture "$_T123_TMP/does-not-exist.json"
    _t123_expect_error "TC-E02 missing fixture" "fixture not found"

    # --- TC-E04: input boundary -------------------------------------------
    _t123_run "$_T123_PY" --fixture "$_T123_VAR/e04a.json"
    _t123_expect_error "TC-E04(a) authoritative" "authoritative must be false"
    _t123_run "$_T123_PY" --fixture "$_T123_VAR/e04b.json"
    _t123_expect_error "TC-E04(b) kind" "unsupported kind"
    _t123_run "$_T123_PY" --fixture "$_T123_VAR/e04c.json"
    _t123_expect_error "TC-E04(c) schema_version" "unsupported schema_version"
    _t123_run "$_T123_PY" --fixture "$_T123_VAR/e04d.json"
    _t123_expect_error "TC-E04(d) event harness ref" "harness_manifest_ref mismatch"
    _t123_run "$_T123_PY" --fixture "$_T123_VAR/e04e.json"
    _t123_expect_error "TC-E04(e) run_binding harness ref" "harness_manifest_ref mismatch"
    _t123_run "$_T123_PY" --fixture "$_T123_VAR/e04f.json"
    _t123_expect_error "TC-E04(f) merge_executed" "forbidden event type: merge_executed"
    _t123_run "$_T123_PY" --fixture "$_T123_VAR/e04g.json"
    _t123_expect_error "TC-E04(g) event after terminal" "unconsumed input events after terminal decision"

    # --- TC-E05: display is the runtime's recomputation -------------------
    _t123_run "$_T123_PY" --fixture "$_T123_VAR/e05a.json"
    if [ "$_t123_rc" = "0" ] \
      && printf '%s\n' "$_t123_out" | grep -qxF ' => outcome=MERGE_READY evidence_status=ready' \
      && printf '%s\n' "$_t123_out" | grep -qxF '11 decision_made action=stop outcome=MERGE_READY stop=[]' \
      && ! printf '%s' "$_t123_out" | grep -q 'BLOCKED'; then
      _t123_pass "TC-E05(a): rewritten fixture decision/projection not displayed; runtime value MERGE_READY shown"
    else
      _t123_fail "TC-E05(a): rc=${_t123_rc}; display did not come from the runtime"
    fi
    _t123_run "$_T123_PY" --fixture "$_T123_VAR/e05b.json"
    if [ "$_t123_rc" = "0" ] \
      && printf '%s\n' "$_t123_out" | grep -qxF " => outcome=BLOCKED evidence_status=terminal_unready" \
      && printf '%s\n' "$_t123_out" | grep -qF "outcome=BLOCKED stop=['VERIFIER_UNAVAILABLE']" \
      && printf '%s\n' "$_t123_out" | head -n 1 | grep -qF "$_T123_BANNER" \
      && [ "$(printf '%s\n' "$_t123_out" | tail -n 1)" = "$_T123_BANNER" ]; then
      _t123_pass "TC-E05(b): v3=unavailable copy displays outcome=BLOCKED (VERIFIER_UNAVAILABLE)"
    else
      _t123_fail "TC-E05(b): rc=${_t123_rc}; v3=unavailable copy did not display outcome=BLOCKED"
    fi
  fi
  if [ "$(_t123_status)" = "$_T123_STATUS_BEFORE" ]; then
    _t123_pass "TC-04: clone status unchanged after --fixture runs"
  else
    _t123_fail "TC-04: clone status changed after --fixture runs"
  fi

  # --- TC-E03 / TC-E06: isolated copy of the clone layout ----------------
  _T123_SB="$_T123_TMP/sandbox"
  mkdir -p "$_T123_SB/scripts/ai-loop-v2-preview" "$_T123_SB/tests/fixtures/ai-loop-v2"
  _t123_cp_rc=0
  cp -R "$_T123_ROOT/scripts/ai-loop-v2" "$_T123_SB/scripts/" || _t123_cp_rc=$?
  cp -R "$_T123_FX" "$_T123_SB/tests/fixtures/ai-loop-v2/" || _t123_cp_rc=$?
  if [ -f "$_T123_PY" ]; then
    cp "$_T123_PY" "$_T123_SB/scripts/ai-loop-v2-preview/" || _t123_cp_rc=$?
  fi
  _T123_SB_PY="$_T123_SB/scripts/ai-loop-v2-preview/try_delivery.py"
  if [ "$_t123_cp_rc" != "0" ] || [ ! -f "$_T123_SB_PY" ]; then
    _t123_fail "TC-E03/E06: sandbox copy failed (rc=${_t123_cp_rc})"
  else
    # control (P-4): the pristine copy passes with the same predicates
    _t123_run "$_T123_SB_PY"
    if [ "$_t123_rc" = "0" ] && printf '%s\n' "$_t123_out" | grep -qxF 'RESULT: OK (2/2 scenarios matched)'; then
      _t123_pass "TC-E03/E06 control: pristine sandbox copy rc=0 RESULT: OK"
    else
      _t123_fail "TC-E03/E06 control: pristine sandbox copy rc=${_t123_rc} [${_t123_err}]"
    fi

    _T123_IN_TMP="$_T123_SB/tmp-inside-clone"
    mkdir -p "$_T123_IN_TMP"
    _t123_rc=0
    _t123_out=$(TMPDIR="$_T123_IN_TMP" python3 -I -B "$_T123_SB_PY" 2>"$_T123_TMP/stderr") || _t123_rc=$?
    _t123_err=$(cat "$_T123_TMP/stderr")
    _t123_expect_error "TC-E06 TMPDIR inside clone" "temporary root is inside the clone"
    if [ -z "$(ls -A "$_T123_IN_TMP")" ]; then
      _t123_pass "TC-E06: nothing created under the in-clone TMPDIR"
    else
      _t123_fail "TC-E06: files created under the in-clone TMPDIR"
    fi

    _t123_mut_rc=0
    python3 -I -B - "$_T123_SB/tests/fixtures/ai-loop-v2/delivery/repair-convergence.json" <<'PY' || _t123_mut_rc=$?
import json
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as fh:
    trace = json.load(fh)
hit = 0
for e in trace["events"]:
    if e["type"] == "verification_recorded" and e["verification"]["id"] == "v3":
        e["verification"]["status"] = "unavailable"
        hit += 1
if hit != 1:
    sys.exit(1)
with open(path, "w", encoding="utf-8") as fh:
    json.dump(trace, fh)
PY
    if [ "$_t123_mut_rc" != "0" ]; then
      _t123_fail "TC-E03: mutation not applied (rc=${_t123_mut_rc})"
    else
      _t123_run "$_T123_SB_PY"
      if [ "$_t123_rc" != "0" ] \
        && printf '%s\n%s' "$_t123_out" "$_t123_err" | grep -qF 'expected=MERGE_READY actual=BLOCKED' \
        && ! printf '%s\n' "$_t123_out" | grep -qF 'RESULT: OK'; then
        _t123_pass "TC-E03: v3=unavailable in bundled scenario -> rc=${_t123_rc} with 'expected=MERGE_READY actual=BLOCKED'"
      else
        _t123_fail "TC-E03: rc=${_t123_rc}; mismatch not reported [${_t123_err}]"
      fi
    fi
  fi
  if [ "$(_t123_status)" = "$_T123_STATUS_BEFORE" ]; then
    _t123_pass "TC-04: clone status unchanged after TC-E03 / TC-E06"
  else
    _t123_fail "TC-04: clone status changed after TC-E03 / TC-E06"
  fi
fi

pg_extra_contract_finalize
