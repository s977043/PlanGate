# TASK-1673 RED / GREEN / lint

| 段階 | コマンド | 結果 |
|------|---------|------|
| RED（スクリプト不在） | `sh tests/extras/ta-120-dispatch-preflight.sh` | rc=1・2 passed / 68 failed（PASS は TC-00 sandbox と TC-11a0 の前提確認のみ） |
| GREEN（初回） | 同上 | rc=1・67 / 3。TC-02b（テスト側の assert 誤り）・TC-18 `、and`（plan 外に足した変種）・TC-22（T-14 前） |
| GREEN | 同上（T-14 後） | rc=0・70 / 0 |
| GREEN（全角句読点の是正後, `503adeeb`） | 同上 | rc=0・72 / 0・real 6.74s（Replan 閾値 60s 未満） |
| dash | `dash tests/extras/ta-120-dispatch-preflight.sh` | rc=0・72 / 0 |
| harness 経路 | scratchpad の `harness-120.sh`（`set -eu`・`PG_HARNESS_SOURCED=1`・共有カウンタで source） | rc=0・pass=70 fail=0（是正前に実施） |
| shellcheck | `shellcheck -S error scripts/check-dispatch-preflight.sh` / `shellcheck -S error -s sh tests/extras/ta-120-dispatch-preflight.sh` | findings 0 |
| lint 対象入り | `sh scripts/lint-shell.sh --list`（commit 後） | 両ファイルが一覧に含まれる |
| 全体 harness | `sh tests/run-tests.sh` | **ローカルでは rc=2 で中断**。`ta-10` TC-7 FAIL と `ta-100`（`output parent path must not traverse symlinks`）で harness が停止し ta-120 まで到達しない。どちらも本差分のファイルを参照しない既存テストで、`TMPDIR` を symlink を含まない scratchpad に変えても同じ。全体の判定は CI（`test.yml` が同じコマンドを実行）に置く |

## TC の計画からの差分

- TC-02b（`--worktree` 末尾 `/`）・TC-06b（非 git ディレクトリ）・TC-08b（`--allow-pr` 複数）・TC-11a0（no-gh bin の前提確認）・TC-11e（200 件の対照）・TC-14b（空の委託文）・TC-19b（`--allow-path /`）・TC-21c（不正な `--task`）・TC-21d（`--help`）を追加。いずれも test-cases.md のエッジケース欄・同 TC の対照（P-4）・前提の陽性確認
- TC-19b は実装上の判断（正規化後 `/` になる許可ルートも全許可なので path-check-unavailable にする。R-019 と同型）を固定するもの
