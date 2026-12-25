# PR-3 の検証記録

## T-12: 実装前の FAIL

`test_pre_pr_check.py` を先に書いて実行し、`ModuleNotFoundError: No module named 'pre_pr_check'` で失敗することを確認した（base `eea457e2`）。

## 最終の検証

対象はすべて `94dc308c`（独立検証と再レビューの是正後）。これより後の変更は TASK の記録だけ。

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

- `tests/run-tests.sh` の全体と、Jekyll で作った Pages のリンク検査（CI で確かめる）
- Windows の実機、Linux の UTF-8 以外の端末
- 実際の fork と、clone した submodule（どちらも ref や index の操作で状態を作って確かめた）
- 実際の ai-loop の run での使用（grader と W チェックは起動せず、証跡は手で作った）
- 別のモデル系列によるレビューと、最後の是正（`94dc308c`。R-113・R-115・R-116）の再レビュー
