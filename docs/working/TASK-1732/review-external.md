# 外部レビュー: TASK-1732

> 追記専用。指摘 ID は `R-NNN`。根拠の列は、指摘後に実際に動かして確かめた結果を含む

## ラウンド 1: RR review-team（計画、2026-12-18）

- 対象: plan パッケージの全文（`stage: plan`）
- ロール: bug-hunter / security-scanner / test-gap。担当外: dependency-reviewer / frontend-reviewer / ci-cd-reviewer
- 件数: critical 0 / major 7 / minor 5 / info 3
- レビュアーは読むだけで、コードは実行していない

| ID | severity | 指摘 | 採否 | 根拠と反映先 |
|----|----------|------|------|-------------|
| R-001 | major | TC-05 / TC-06 は変更前でも PASS する | 採用 | 既存の「変種を試す」と同じ v3 の例だった。TC-05 は新しい節のコードブロックを取り出して実行し、TC-06 は節の記述も確かめる形に変更（plan A-4・test-cases） |
| R-002 | major | TC-01 / TC-04 をファイル全体の grep にすると変更前でも PASS する | 採用 | 判定を新しい節の中に限り、見出しが無ければ FAIL にした。変更前の版で TC-01〜06 がすべて FAIL することを clone で確認（test-cases） |
| R-003 | major | RR QA が commit 前に走り、証拠が変更前の HEAD を指す。開始時刻と対応表も未定義 | 採用 | 実装 commit と V-3 の後に移し、`--started-at` と `--map` を固定。clone で通し、`accepted: true`・4 AC とも `status: PASS`・`dirty: false` を確認（plan Step 4〜7・todo） |
| R-004 | major | `verifier_id` / `kind` / `required_verifiers` の書き換えは runtime が受け付けない | 一部採用 | 実測では一部だけ当てはまる。拒否: `specification.plan` の改名、`deterministic.tests` の kind 変更、`required_verifiers` への追加。受理: `deterministic.tests` / `independent.review` の改名、`independent.review` の kind 変更。値によって結果が変わるため、案内は「status だけを変える」にした（plan A-3・A-4） |
| R-005 | major | v1 を unavailable にすると rc=1。対象の id が未指定 | 採用 | 実測で rc=1（`unconsumed input events after terminal decision: 3`）。seq 7 以降を削ると rc=0 / `BLOCKED`。Step 1 に id を明記し、削った版を案内の例にした（plan A-4・Step 1） |
| R-006 | major | TC-03 が CI の drift-check と違う | 採用 | commit 後に同期し `git diff --quiet -- plugin/plangate/` で判定。plugin 側が commit に入っていることも確かめる（test-cases） |
| R-007 | major | TC-07 が ta-123 だけで、CI と同じではない | 採用 | 提案の 2 案目を採り、ta-123 / ta-54 / ta-26 / ta-77 を実行して「狭い」と明記。全体は CI の 2 シャードで確かめる。main シャード全体は、macOS では変更前の版でも ta-100 で止まる（rc=2）ため、ローカルの合格条件にしない（plan・test-cases） |
| R-008 | minor | `=>` 行に stop が無く、照合が書き手の解釈に依存する | 採用 | 最後の `decision_made` 行と `=>` 行の 2 行を、節の text ブロックと照合（TC-05） |
| R-009 | minor | status の列挙に `inconclusive` が無い | 採用 | 実測で `unavailable` と同じ `BLOCKED`。列挙に追加。なお `skipped` は終端にならないのではなく、rc=1 で拒否される（plan A-4） |
| R-010 | minor | 公開 issue に貼るときの注意が無い | 採用 | 節の末尾に 1 文を追加し、TC-01 で確かめる（plan A-5） |
| R-011 | minor | `.river/qa/` が gitignore されていない | 採用 | RR QA の出力を repo の外に書く（plan・todo T-7） |
| R-012 | minor | plugin の SKILL.md から references/README.md への導線が無い | 見送り | 変更対象の 3 ファイルを超えるため。handoff の V2 候補に残す（todo T-8） |
| R-013 | info | fixture の写しの置き場所が未指定 | 採用 | 例を `mktemp -d` にした（plan A-4） |
| R-014 | info | 実測ログにローカルの絶対パスが入りうる | 採用 | `<scratchpad>` に置き換えて記録（plan Step 1・todo T-2） |
| R-015 | info | T-5 の rollback の範囲が広すぎる | 採用 | 対象を `references/README.md` だけにした（todo T-5） |

## ラウンド 2: 改訂 2 への再レビュー（2026-12-18）

- 対象: 改訂 2 の plan 全文、todo / test-cases / 本ファイル、TC スクリプト
- ロール: bug-hunter / test-gap（どちらも repo の外の clone で実行して確認）
- 件数: critical 0 / major 2 / minor 6 / info 1。すべて反映し、未対応の critical / major は 0
- R-001〜R-003・R-005〜R-015 の反映に問題は無し。反映後の確認は計画側で行い、3 回目のレビューはしていない

| ID | severity | 指摘 | 採否 | 根拠と反映先 |
|----|----------|------|------|-------------|
| R-016 | major | 「status だけを変える」は対象の検証によって誤り。v2 を unavailable にしても `MERGE_READY`、pv1 は rc=1 | 採用 | 手元でも再現。変えるのは `deterministic.tests` だけに限定し、pv1 と v2 の扱いを明記。実測表と Step 1 に 2 行追加（plan A-4） |
| R-017 | major | `fail` にして `failure_recorded` を足すだけでは rc=1 | 採用 | 手元でも再現（`invalid transition: REPAIRING -> PR_CONVERGING`）。`fail` への書き換えは案内せず、同梱の `no-progress-stop.json` を見てもらう（plan A-4） |
| R-018 | minor | 承認記録が残っているため `approve` は `--force` が無いと止まる | 採用 | `bin/plangate` の実装で確認（todo H-1・INDEX） |
| R-019 | minor | `progress_assessed` を省けることが検証されない | 採用 | TC-06 と Step 1 (ii) に `no-progress-stop.json` を追加。2 種別とも実際に除いたことも確かめる |
| R-020 | minor | TC-01 / TC-06 は AC と逆の説明でも PASS する | 採用 | 肯定・否定まで含む文言で照合。逆の説明に変えると FAIL になることを確認（test-cases） |
| R-021 | minor | TC-04 は区切り行が壊れた表でも PASS する | 採用 | 7 列の区切り行を必須にした。6 列にすると FAIL になることを確認（test-cases） |
| R-022 | minor | TC-04 は `\|` を含む正しい表を FAIL にする | 採用 | エスケープされたパイプを区切りに数えない。PASS になることを確認（test-cases） |
| R-023 | minor | plan Step 7 に「TC を実行し直す」が無い。監査は JUnit と commit のずれを検出しない | 採用 | 最終 commit で実行し直すと明記（plan Step 7） |
| R-024 | info | `gh run watch` は 1 つの run しか待たない | 採用 | 最後に `gh pr checks` で全チェックを確認（todo T-8） |

補足（R-004）: `deterministic.tests` の改名が受理されるのは、`required_verifiers` も同時に変えたときだけ。検証側だけの改名は rc=1。

## 監査表

| R-NNN | status | reflected_in(commit) | notes |
|-------|--------|----------------------|-------|
| R-001〜R-003, R-005〜R-011, R-013〜R-015 | reflected | 配置時の commit で記入 | 改訂 2 に 1 回で反映 |
| R-004 | partially accepted | 配置時の commit で記入 | 実測に合わせて指摘を書き直した |
| R-012 | deferred | — | handoff の V2 候補 |
| R-016〜R-024 | reflected | 配置時の commit で記入 | 再承認の前に反映 |
