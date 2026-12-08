# TASK-1682 exec T-1〜T-6 実行ログ（2026-12-09、worktree task-1682、base c33018fd、Python 3.14.7、macOS）

## T-1: runtime 直接呼び出し（`python3 -I -B`、一時 root）

`delivery_runtime.run_spec_fixture` を 2 fixture に直接適用。イベント種別列・verification 状態・decision・投影は plan「期待出力」のイベント行・`=>` 行と一致。

- repair-convergence: 11 events、`v1 deterministic.tests=fail` → `decision action=repair` → `artifact_changed` → `v3 deterministic.tests=pass` → `outcome=MERGE_READY`、projection `evidence_status=ready`
- no-progress-stop: 11 events、`repair_attempted`（artifact 不変）→ `progress_assessed (no_progress=true)` → `outcome=HUMAN_ESCALATED stop_reasons=['NO_PROGRESS']`、projection `terminal_unready`

## T-2: RED（try_delivery.py 不在）

`sh tests/extras/ta-123-ai-loop-v2-preview-try.sh </dev/null` → rc=1、`TA-123 standalone: 3 passed, 16 failed`（TC-01/02/03・TC-03 docs/template・TC-05・TC-E02・TC-E04(a)〜(g)・TC-E05(a)(b)・sandbox が FAIL。PASS は TC-04 の 3 件のみ）

## T-2b: 偽実装（一時的に差し替え、検査後に正実装へ戻した）

| 偽実装 | rc | 結果 | 落とした TC |
|---|---|---|---|
| 1: fixture の値（`decision_made` / `expected_projection`）を表示するだけ | 1 | 10 passed, 12 failed | TC-E05(a)(b)・TC-E03（照合で落ちない）・TC-E02/E04/E06 |
| 2: 正常系の固定出力を返すだけ（`--fixture` の入力検証は実装） | 1 | 18 passed, 4 failed | TC-E05(b)（`outcome=BLOCKED` が出ない）。sandbox 系 3 件は偽実装が手順書を読みに行った副次的 FAIL |

## T-3〜T-5: GREEN

`sh tests/extras/ta-123-ai-loop-v2-preview-try.sh </dev/null` → rc=0、`22 passed, 0 failed`

## T-6: 検証

- standalone: 上記 rc=0
- `sh tests/run-tests.sh </dev/null` → rc=2。`ta-100-runtime-evidence-codex-probe-candidate.sh` で中断（`output parent path must not traverse symlinks`。本変更と無関係のローカル環境要因）。TA-87 / TA-93 / TA-123 まで到達しない。ta-10 にも既存 FAIL 1 件
- 代替: README「set -e 互換書法」どおり `set -eu` + source の harness 再現ドライバで TA-87 / TA-93 / TA-123 を実行 → `HARNESS TOTAL: 25 passed, 0 failed`（TA-87 0 failures、TA-93 80 tests OK、TA-123 0 failures）
- 生成物: TA-123 の TC-04（自身の実行前後の `git status --porcelain --ignored --untracked-files=all` 一致）は 3 時点とも PASS。スイート全体の前後では `scripts/ai-loop-v2/__pycache__/` 等が増えたが、TA-93 が `python3`（`-B` 無し）で `test_delivery_v2.py` を実行するため（既存挙動）
- ラベル: `gh label list` で `feedback` / `ai-loop` の実在を確認
