# TEST CASES: TASK-1733

## 受入基準 → テストケース

| 受入基準 | テストケース |
|---|---|
| AC-1 | TC-01 |
| AC-2 | TC-02 |
| AC-3 | TC-03 |
| AC-4 | TC-04, TC-E01 |
| AC-5 | TC-05, TC-E02 |
| AC-6 | TC-06, TC-07, TC-E03, TC-E04 |
| AC-7 | TC-08, TC-09 |
| AC-8 | TC-10, TC-11, TC-12 |

## テストケース一覧

| ID | 前提 / 入力 | 期待出力 | 変更前の結果 | 種別 |
|---|---|---|---|---|
| TC-01 | SKILL.md 2 部の見出し順 | 「run 開始時の TODO」が Step 0 より前。TODO 内で grader と強化セルフレビューが PR 作成より前 | 見出しが無い | 手動照合 |
| TC-02 | SKILL.md 2 部の Step 5 と、Step 5.5〜Step 6 の間 | 「PR 作成前チェック」が Step 5.5 と Step 6 の間にあり、Step 5 の exit 0 の行に grader とチェックが PR 作成より前に並ぶ。rubric 5 項目の表は各ファイルに 1 つだけ | 見出しが無く、exit 0 の行に grader が無い | 手動照合 |
| TC-03 | Model A / B それぞれの委託定型のコードブロック内 | 3 条件が両方にあり、出力は `verdict` / `reject_category` / `理由` の 3 行のまま | 3 条件が無い | 手動照合 |
| TC-04 | 他がすべて承認側の入力で、`declarations` を (a) 省略 (b) null・文字列・配列 (c) 4 項目を 1 つずつ欠落 (d) `reason` / `source` が空白・文字列以外 (e) `sensitive_change` が欠落・`true`・`"false"`・`0` | すべて exit 2・`HUMAN_ESCALATED`（exit 1 にならない）。理由に不足した項目名が出る | (a)〜(e) とも `AUTO_APPROVED` | unit |
| TC-05 | T-2 で保存した代表入力（全 priority）を `declarations` なし・`--timestamp` 固定で流す | 変更前に `AUTO_APPROVED` だったものだけが `HUMAN_ESCALATED` に変わり、他は裁定と理由が一致 | —（前後比較） | unit |
| TC-06 | 条件をすべて満たす record と証跡。unit は `run_git` を差し替え、TA（sh）は一時 git リポジトリで確かめる。差分には record に無い `docs/working/TASK-*/` と `docs/working/ai-loop-runs/` のファイル、日本語のファイル名も含める。証跡の後に運用記録だけを commit した場合も試す | exit 0。除いた運用記録の一覧が出る | スクリプトが無い | unit + TA |
| TC-07 | TC-06 から条件を 1 つずつ外す（下の表） | それぞれ exit 2 で、外した条件が理由に出る | スクリプトが無い | unit + TA |
| TC-08 | 有効な `declarations` つきの入力を、`--timestamp` を固定して 2 回流す | `AUTO_APPROVED`・出力が byte 一致・record に `declarations`・`changed_files`・`@v5` がある | `declarations` と `changed_files` が record に無い | unit |
| TC-09 | `python3 scripts/ai-loop/check_exec_boundary.py` と、新規スクリプトの import | violation 0 件、標準ライブラリと同じディレクトリの `gh_exec` だけ。外部実行は `gh_exec.run_git` 経由だけ | スクリプトが無い | static |
| TC-10 | commit 後に `sh scripts/sync-plugin-plangate.sh`、続けて `git diff --quiet -- plugin/plangate/` | rc=0 | 正本だけ変えると差分が出る | CI 同等 |
| TC-11 | `plugin/plangate/skills/ai-loop-cycle/scripts/` の `test_arbiter.py` と `test_pre_pr_check.py` を実行 | どちらも OK | 後者が無い | CI 同等 |
| TC-12 | commit 後に `sh scripts/install-plangate-skills-to-codex.sh --force`、続けて `.codex/skills/`（`agents/openai.yaml` を除く）の差分を確認 | 差分なし | 正本だけ変えると差分が出る | CI 同等 |

### TC-07 で外す条件

| 外す条件 | 入力 |
|---|---|
| 裁定 | record が `HUMAN_ESCALATED` / `BLOCKED` / `@v4` |
| 対象 SHA | `target_sha` が別の commit / 7 桁未満 / HEAD を指す / 裁定後に base を取り込んだ |
| 差分の範囲 | `changed_files` に無いファイルが差分にある / `docs/working/TASK-*/approvals/` のファイルが差分にある / 宣言外のファイルを rename した / 追跡ファイルに未 commit の変更がある |
| grader の証跡 | 実在しない / `README.md` など無関係なファイル / 古い SHA（その後に運用記録以外の commit がある） / `verdict: fail` / `verdict:` が 2 行（前回の `pass` と今回の `fail`） |
| セルフレビューの証跡 | 同上（`verdict: FAIL`） |
| 申告の根拠 | `source` が実在しない |

## エッジケース

| ID | 入力 | 期待出力 |
|---|---|---|
| TC-E01 | priority 5 の C / D が両方 approve で、`declarations` なし | `HUMAN_ESCALATED`（もう 1 つの承認経路も塞ぐ） |
| TC-E02 | `declarations` が有効だが HO パスに触れる | `HUMAN_ESCALATED`、理由は priority 1 のまま |
| TC-E03 | 差分が空、`source` が絶対パスや `..` でリポジトリの外を指す | exit 2 |
| TC-E04 | record が JSON でない、git リポジトリの外やサブディレクトリで実行 | exit 1 |

## 変異確認（TC-04・07）

新しい判定を 1 つずつ外し、対応するテストが FAIL することを確かめる。

## 自動化できないもの

| 項目 | 理由 | 代わり |
|---|---|---|
| TC-01〜03 | 文章の意味は機械で判定しない | V-3 のレビュアーが照合 |
| `gh pr create` の前に実際にチェックが走るか | hook を配布しないため強制できない | 守れない範囲として runbook に明記 |
| 証跡の中身が本物か | maker も書けるファイルのため | 守れない範囲として runbook に明記し、PR 本文か run 記録に残した証跡を C-4 で人が見る |
