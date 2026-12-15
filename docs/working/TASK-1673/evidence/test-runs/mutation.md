# TASK-1673 変異注入（AC-5 / P-7）

- 実施: 2026-11-30、対象 commit `503adeeb`（全角句読点の終端修正後）
- 方法: `scripts/check-dispatch-preflight.sh` を `mktemp -d` 配下へ `sed` で 1 変異ずつ複製し、`PG_T120_SCRIPT=<複製> sh tests/extras/ta-120-dispatch-preflight.sh` を実行。変異が当たらない（`cmp` で原本と同一）ものは `NOT-APPLIED` として数える。KILLED = 期待 TC がすべて FAIL かつ rc≠0
- runner: セッション scratchpad の `mutate.sh`（repo 外。式は下表）
- 戻した状態（原本）: `sh tests/extras/ta-120-dispatch-preflight.sh` → rc=0・72 passed / 0 failed

| ID | 変異 | sed 式（要旨） | 期待 FAIL | 結果 | TA-120 | FAIL した TC（抜粋） |
|----|------|---------------|-----------|------|--------|---------------------|
| M1 | branch 比較を常に一致 | `if [ "$_actual" != "$BR" ]` → `if false` | TC-01 | KILLED | rc=1 / 3 件 | TC-01, TC-05, TC-20b |
| M2 | dirty 判定を常に空 | `_st=$(git … status …)` → `_st=$(true)` | TC-03 | KILLED | rc=1 / 1 件 | TC-03 |
| M3 | peer PR 列挙を 0 件 | `if (tolower($2) ~ re …)` → `if (0)` | TC-07 | KILLED | rc=1 / 4 件 | TC-07, TC-09a/b/c |
| M4 | gh 失敗で続行 | `if [ "$_gh_rc" -ne 0 ]` → `if false` | TC-11 | KILLED | rc=1 / 2 件 | TC-11b, TC-20c |
| M5 | outside-path を常に許可 | `if (allowed(n)) return` → `if (1) return` | TC-13, TC-15 | KILLED | rc=1 / 41 件 | TC-06, TC-11a〜e, TC-13, TC-15 … |
| M6 | 違反でも rc=0 | `then exit 1; fi # rc-violation` → `exit 0` | TC-01, TC-20 | KILLED | rc=1 / 42 件 | TC-01, TC-03, TC-20b … |
| M7 | `--untracked-files=no` を外す | ` --untracked-files=no` を削除 | TC-04 | KILLED | rc=1 / 1 件 | TC-04 |
| M8 | TASK 照合の数字境界を外す | `"([^0-9]\|$)"` を削除 | TC-10 | KILLED | rc=1 / 1 件 | TC-10 |
| M9 | URL スキーム除外を外す | `if (c ~ /[A-Za-z]/ && …` → `if (0 && …` | TC-16 | KILLED | rc=1 / 2 件 | TC-16, TC-17 |
| M10 | 空ルートを unavailable にしない | `# root-invalid` 行を削除 | TC-19 | KILLED | rc=1 / 2 件 | TC-19, TC-19b |
| M11 | 除外を配下全部に広げる | `[^\/]+$/) return 1` → `.+$/) return 1` | TC-23(b) | KILLED | rc=1 / 1 件 | TC-23b `/usr/bin/a/b` |
| M12 | 除外照合を正規化前へ | `excluded(n)` → `excluded(t)` | TC-23(b) | KILLED | rc=1 / 1 件 | TC-23b `/usr/bin/..` |

**killed 12 / 12（NOT-APPLIED 0・SURVIVED 0）**

## 計画からの差分

- M12 を検出するため TC-23(b) に `/usr/bin/..` を追加した。test-cases.md の TC-23(b) の入力（`/usr/bin/../../Users/x` 等）は正規化前の値が除外規則に一致しないため、照合を正規化前に移しても結果が変わらず M12 が生き残る。正規化前は「直下 1 セグメント」に一致し、正規化後は除外外（`/usr`）になる入力が要る
