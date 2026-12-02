# TASK-1673 TEST CASES

> 生成日: 2026-11-30（C-2 R1/R2 を 1 回確定反映済み。Refs: R-001〜R-027）
> 更新: 2026-11-30（Human 回答 Q-001〜Q-006 と C-2 R3 を反映。Refs: R-028〜R-035）
> 実装先: `tests/extras/ta-120-dispatch-preflight.sh`（CI は `sh tests/run-tests.sh` 経由で実行）
> 判定規約: `tests/extras/README.md` P-1〜P-10。各 TC は **rc と一意 reason トークンの連言**で判定し（P-1/P-3）、違反 TC には同じ入力軸の対照を置く（P-4）
> 書法: rc≠0 を期待する TC は `rc=0; out=$(...) || rc=$?`（set -e 互換）。trap 不使用・`register_cleanup`（R-014 / R-015）
> 隔離: すべて `mktemp -d` 配下の git sandbox と、PATH 先頭に置いた fake `gh`（引数と cwd を記録）。実 repo・実 GitHub には触れない

## 受入基準 → テストケース マッピング

| AC | TC |
|----|----|
| AC-1 | TC-01, TC-02, TC-03, TC-04, TC-05, TC-06 |
| AC-2 | TC-07, TC-08, TC-09, TC-10, TC-11, TC-12 |
| AC-3 | TC-13, TC-14, TC-15, TC-16, TC-17, TC-18, TC-19, TC-23, TC-24 |
| AC-4 | TC-20, TC-21 |
| AC-5 | M1〜M12（変異注入。`evidence/test-runs/mutation.md`）|
| AC-6 | TC-22 |

## テストケース一覧

基準入力: sandbox worktree がブランチ `feat/x`・tracked clean、fake gh は open PR 0 件、委託文は worktree 配下と `/tmp/x` のみ参照、`--allow-path <scratch>`。

| TC | 前提条件 | 入力 | 期待出力 | 種別 |
|----|---------|------|---------|------|
| TC-01 | ブランチを `other` に切替 | `--branch feat/x` | rc=1・`[preflight:branch-mismatch]`・worktree パス・`expected=feat/x actual=other` | 異常 |
| TC-02 | 基準入力（TC-01 の対照） | 同上 | `branch-mismatch` を出さない | 対照 |
| TC-03 | tracked ファイルを未 commit で編集 | 基準入力 | rc=1・`[preflight:tracked-dirty]`・変更ファイルの相対パス | 異常 |
| TC-04 | untracked ファイルのみ追加（TC-03 の対照） | 基準入力 | `tracked-dirty` を出さない | 対照・境界 |
| TC-05 | detached HEAD | 基準入力 | rc=1・`branch-mismatch`・`actual=HEAD(detached)` | 境界 |
| TC-06 | `--worktree` が不在 / git 管理外 | 不正パス | rc=2・`[preflight:worktree-unavailable]`・パス。**さらに検査 2・3 も実行され、検査 3 は `path-check-unavailable` ではなく正規化済みルートで判定される**（R-008） | 異常 |
| TC-07 | fake gh が `#901 TASK-1673 ...` を返す | `--task TASK-1673` | rc=1・`[preflight:peer-pr] #901` | 異常 |
| TC-08 | TC-07 + `--allow-pr 901`（対照） | 同上 | `peer-pr` を出さない | 対照 |
| TC-09 | (a) title に `task-1673`（小文字）(b) headRefName のみに `TASK-1673` (c) draft | 同上 | 各々 rc=1・`peer-pr` | 境界 |
| TC-10 | fake gh が `TASK-16730` のみ返す / `--allow-pr 999`（一覧に無い） | 同上 | `peer-pr` を出さない・`[preflight:allow-pr-unmatched] #999`・rc=0 | 境界 |
| TC-11 | (a) gh を除く全 PATH コマンドを symlink した bin（R-024）(b) fake gh rc=1 (c) 解析不能 (d) 201 件返す | 基準入力 | 各々 rc=2・`[preflight:pr-check-unavailable]`・`[preflight:ok]` なし。**同じ TC で `worktree-unavailable` が出ないこと、および委託文に外部パスを入れた変種で `outside-path` が出ること（陽性コントロール）を連言で要求** | 異常 |
| TC-12 | fake gh の記録 | 基準入力 | 引数に `--state open`・`--json number,title,headRefName,isDraft`・`--limit 201`、cwd が worktree（R-012 / R-013） | 静的・呼出 |
| TC-13 | 委託文に `/Users/someone/other-repo/x` | 基準入力 | rc=1・`[preflight:outside-path] /Users/someone/other-repo/x` | 異常 |
| TC-14 | 委託文が worktree 配下・`--allow-path` 配下・`/tmp`・`/private/tmp`・worktree 自身のみ（TC-13 の対照） | 基準入力 | `outside-path` を出さない | 対照 |
| TC-15 | `/tmpfoo/x`・`<wt>-evil/x`・`<wt>/../other/x`・`/tmp/../Users/x`・`/tmp/..`・`//Users/x`・`/tmp/./../../Users/x` | 基準入力 | rc=1・各々 `outside-path`（prefix 偽装・字句すり抜け / R-001・R-023） | 境界 |
| TC-16 | `https://github.com/a/b`・`http://host/x` のみ | 基準入力 | `outside-path` を出さない（URL 除外 / R-020） | 境界 |
| TC-17 | `file:///Users/x/y` | 基準入力 | rc=1・`outside-path`（`file://` は検査対象） | 境界 |
| TC-18 | `/Users/x/y` を `` ` ``・`"`・`'`・`--o=`・`](`・`(`・`「`・`（` で囲む / 末尾 `。` `,` `.` `)` 付き | 基準入力 | 各々 `[preflight:outside-path] /Users/x/y`（区切りを含まない形） | 境界 |
| TC-19 | `--allow-path ""`（空ルート） | 基準入力 | rc=2・`[preflight:path-check-unavailable]`（全許可にしない / R-019） | 異常 |
| TC-20 | 基準入力 / 違反 2 検査同時 / 違反 + 検査不能同時 | 3 入力 | rc=0・`[preflight:ok]` / rc=1・両トークン / rc=2・両トークン（集約・2 優先 / R-007） | 正常＋対照 |
| TC-21 | 必須引数欠落・未知引数 | 不正引数 | rc=2・`[preflight:usage]` | 異常 |
| TC-22 | `docs/ai/subagent-delegation/dispatch-template.md` | 要素 6 の制約表 | 表ブロック内の行（`|` 始まり）として 2 行があり、うち 1 行が `scripts/check-dispatch-preflight.sh` を参照（P-5: 構造で見る） | 静的 |
| TC-23 | (a) 除外側: `</dev/null`・`/dev/stderr`・`/dev/tty`・`/dev/fd/3`・`/bin/sh`・`/usr/bin/env`・`/usr/sbin/x`（b）違反側（同じ入力軸の対照）: `/usr/bin/../../Users/x`・`/dev/../Users/x`・`/usr/bin/a/b`・`/usr/bin`・`/dev/fd/x`・`/dev/foo`・`/usr/local/bin/x`・`/opt/homebrew/bin/x` | 基準入力 | (a) `outside-path` を出さない・rc=0 (b) 各々 rc=1・`outside-path`（正規化後判定・直下 1 セグメント・Q-007 推奨 / R-028・R-029・R-033） | 境界・対照 |
| TC-24 | (a) `/usr/bin/env /Users/x/run.sh`・`/bin/sh -c "cat /Users/x/y"` (b) `"$HOME"/x`・`'~'/x` | 基準入力 | (a) rc=1・`outside-path /Users/x/run.sh` と `/Users/x/y` を出し、`/usr/bin/env`・`/bin/sh` は出さない (b) `outside-path` を出さない（閉じ引用符直後は開始条件外 / R-032・R-035） | 境界 |

## 変異注入（AC-5 / P-7）

| ID | 変異（mktemp 複製に適用） | FAIL すべき TC |
|----|------------------------|---------------|
| M1 | branch 比較を常に一致扱い | TC-01 |
| M2 | dirty 判定を常に空 | TC-03 |
| M3 | peer PR 列挙を常に 0 件 | TC-07 |
| M4 | gh 失敗時に rc=0 で続行 | TC-11 |
| M5 | outside-path を常に許可 | TC-13, TC-15 |
| M6 | 違反があっても rc=0 | TC-01, TC-20 |
| M7 | `--untracked-files=no` を外す（偽陽性側） | TC-04 |
| M8 | TASK 照合の数字境界を外す（偽陽性側） | TC-10 |
| M9 | URL スキーム除外を外す（偽陽性側） | TC-16 |
| M10 | 空ルートを path-check-unavailable にしない | TC-19 |
| M11 | コマンドパス除外を直下 1 セグメントから配下全部（前方一致）に広げる | TC-23(b) |
| M12 | コマンドパス除外の照合を字句正規化の前に移す | TC-23(b) |

## エッジケース

- 空の委託文・パスを含まない委託文 → `outside-path` なし（TC-14 の変種）
- `--allow-pr` 複数指定（TC-08 の変種）
- `--worktree` 末尾 `/` 付き（TC-02 の変種で同一判定）
- symlink 経由の外部参照は保証外（残存脅威。TC にしない）
- 実 API 形状は fixture で検出不能 → 実環境 1 周（plan Step 5）
