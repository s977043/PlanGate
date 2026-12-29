# PR-3 の検証記録

## T-12: 実装前の FAIL

`test_pre_pr_check.py` を先に書いて実行し、`ModuleNotFoundError: No module named 'pre_pr_check'` で失敗することを確認した（base `eea457e2`）。

## 最終の検証

対象はすべて `94dc308c`（独立検証と再レビューの是正後）。これより後の変更は、TASK の記録、main の取り込み（`d062a4f8`）、下の「CI の失敗と是正」の ta-126 だけ。

| 検査 | 終了値 | 結果 |
|---|---|---|
| `test_pre_pr_check.py`（正本・plugin。TA-126 から実行） | 0 / 0 | 52 件 OK |
| 同上（正本を Python 3.9.6 で実行） | 0 | 52 件 OK |
| TA-126（実際の git で 1 周と、条件を外した場合） | 0 | 30 passed, 0 failed |
| `test_arbiter.py`（正本 / TC-11: plugin） | 0 / 0 | 288 件 OK / 288 件 OK（skip 1） |
| TC-09: `check_exec_boundary.py` | 0 | 69 ファイル、違反 0 |
| TC-10: plugin の再生成 | 0 | 差分なし |
| TC-12: `.codex/skills/` の再生成 | 0 | 差分なし |
| extras ta-54・57 | 0 | 54 passed, 0 failed |
| extras ta-30・60・70・77・84・94・126 | 0 | 118 passed, 0 failed |
| `markdownlint-cli2@0.24.2`（`execution-runbook.md`） | 0 | 0 件 |
| `scripts/pages/check_links.py`（base `eea457e2` と比較） | 0 | new: 0（是正前の `46e8561b` は new: 1 で exit 1） |

- extras の件数は、各実行に共通の base テストを含む
- リンク検査に渡したのは、Jekyll の出力ではなく、`docs/` の見出しとリンクだけを HTML にした近似
- `2bed2be2` で extras を 4 組並列に走らせたときは、ta-30 と ta-70 が 2 件ずつ失敗した。ta-54 が実行中に `plugin/plangate` を退避・復元するためで、重ねずに走らせると失敗 0

## CI の失敗と是正（R-117）

#1785 の `d062a4f8` で、`plangate CLI tests (main)` が 1721 passed, 2 failed（run 51739963266）。失敗は ta-26 の TC-33 と TC-13 だけ。原因は ta-126 の standalone 分岐に 7 個の env の `unset` が無いこと。ta-118 と同じ形で足した。

`d062a4f8` に ta-126 の是正を加えた状態で実行した結果:

| 検査 | 終了値 | 結果 |
|---|---|---|
| ta-26・62・69・70・71・72・76・83・85・121・126（harness、1 回で実行） | 1 | 261 passed, 1 failed。失敗は ta-62 の TC-D だけ。ta-26 は TC-33・TC-13 を含め失敗 0 |
| ta-62 だけを再実行（harness） | 1 | 15 passed, 1 failed。TC-D が同じ失敗 |
| ta-62 の写しで、上限だけを 180 秒から 1500 秒に延ばして実行 | 0 | TC-S・TC-D とも PASS（433 秒） |
| ta-61（harness、`PG_T61_NO_RECURSE=1`） | 0 | 43 passed, 0 failed。静的な走査だけで、extras を 1 本ずつ起動する検査は含まない |
| ta-126（standalone） | 0 | 30 passed, 0 failed |
| ta-126（standalone、`PLANGATE_*` と `PG_HARNESS_SOURCED` が漏れた状態） | 0 | 30 passed, 0 failed |
| `scripts/lint-shell.sh --require-tool` | 0 | 0 件 |

- TC-13 は連鎖による失敗だった。ta-126 だけを直して、TC-33 と一緒に通った
- ta-62 の TC-D は、ta-26 を 2 本同時に走らせて出力を比べる。手元は load が約 30 で、ta-26 が 1 本でも 159 秒かかり、180 秒の上限を超えた。是正前の CI では PASS

## テストケースとの対応

| ID | 結果 | 確かめた場所 |
|---|---|---|
| TC-06 | PASS | unit と TA-126（証跡の commit 前・後、TASK 文書を同じ PR に入れた場合、日本語名、UTF-8 以外の端末） |
| TC-07 | PASS | unit と TA-126（条件を 1 つずつ外すと exit 2 で、理由に出る） |
| TC-09〜12 | PASS | 上の表 |
| TC-E03 | PASS | unit（空の差分、リポジトリの外を指す `source`）と TA-126（空の差分） |
| TC-E04 | PASS | unit と TA-126（JSON でない record、サブディレクトリ、リポジトリの外） |

## 変異確認

判定を 1 つずつ外した写しで `test_pre_pr_check.py` を実行し、76 種すべてが FAIL した（判定 64 種、除外する拡張子 10 種、`arbiter.py` との定数の一致 2 種）。変異なしの対照は PASS。

- 途中で生き残った変異は、テストを直してから数え直した（`head_sha` の行数と桁数、引数の省略形）
- River Review の担当者が別に行った 37 種では 13 種が残った。拡張子の 4 種はテストを足した。残り 9 種は、まれな入力への備えなどで、合否が変わらないか止める側に倒れると読める（個別には未実測）

## V-4: リリース前チェック

| 項目 | 結果 |
|---|---|
| 変更ファイルが計画の範囲内 | 手編集 7・生成物・TASK の記録だけ |
| 保護対象、`gh_exec.py`、`c3-prime-contract.md`、`plan.md` | 変更なし |
| `plan_hash` | `c3.json` と一致（`58efdd24…`） |
| `.claude/commands/ai-loop-workflow.md` | 変更不要（裁定の入力や差分の取り方の記述が無い） |
| 最新の `origin/main`（`c916ad82`）との衝突 | なし（`git merge-tree`） |
| 同じファイルに触る open PR | なし |
| 戻し方 | PR-3 を revert する。ほかの処理からは呼ばれない |
| settings タスクロック | worktree の `bin/plangate doctor --check-settings` は FAIL（`.claude/settings.json` が worktree に無い）。主 checkout では PASS（target=user） |

## 未検証

- 是正後の `tests/run-tests.sh` の全体と、ta-61 の全検査（CI で確かめる）。Jekyll で作った Pages のリンク検査は、`d062a4f8` の CI で PASS
- git 2.52.0 より古い版、criss-cross の履歴、SHA-256 のリポジトリ
- Windows の実機、Linux の UTF-8 以外の端末
- 実際の fork と、clone した submodule（どちらも ref や index の操作で状態を作って確かめた）
- 実際の ai-loop の run での使用（grader と W チェックは起動せず、証跡は手で作った）
- 別のモデル系列によるレビューと、最後の是正（`94dc308c`。R-113・R-115・R-116）の再レビュー
