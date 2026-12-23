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

## ラウンド 3: 改訂 3 への RR review-team（計画、2026-12-22）

- 対象: 改訂 3 の plan パッケージ全文（`stage: plan`）。`origin/main` 取り込み後
- ロール: bug-hunter / test-gap / security-scanner。担当外: dependency-reviewer / frontend-reviewer / ci-cd-reviewer
- 件数: critical 0 / major 2 / minor 6 / info 4。bug-hunter と test-gap は clone の外で fixture・TC を実行して確認。security-scanner は読むだけ

| ID | severity | role | 指摘 | 採否 | 根拠と反映先 |
|----|----------|------|------|------|-------------|
| R-025 | minor | bug-hunter | 1 項目めの「`status` だけ」が、4・5 項目め（v2 の書き換え・イベント削除）と食い違う | 採用 | 「だけ」を外し「止まり方を変えるために書き換えるのは」に（plan Approach） |
| R-026 | minor | bug-hunter | v1 の `inconclusive` が実測にも TC にも無い | 採用 | 実測で rc=0・7 行目 `BLOCKED`。実測表 (v-b) と `measure.py` に追加 |
| R-027 | minor | bug-hunter | 「実測 7 通り」と表 8 行・evidence 10 区分の照合単位があいまい | 採用 | 「実測表の全行（12 区分）」に統一（plan・todo・INDEX・review-self） |
| R-028 | info | bug-hunter | `fail` 書き換え・`verifier_id` 等は改訂 2 の実測の流用で、TC-02 で取り直さない | 一部採用 | `fail`（v3）を (viii) として追加（rc=1 `blocking failure lacks FailureRecord`）。`verifier_id` / `kind` / `required_verifiers` は値で結果が変わるため「変えない」とだけ案内し、改訂 2 の実測による旨を明記 |
| R-029 | major | test-gap | TC-01 が語句の有無だけを見ており、逆の意味の記述でも PASS する | 採用 | 主張の単位 + 禁止語に変更 → ラウンド 4 で R-035 が出たため、plan の文面との完全一致に置き換え |
| R-030 | major | test-gap | TC-02 は文書を読まないのに RR QA の `--map` で AC-4 に対応している | 採用 | `--map` を `{"AC-4":["TASK-1732 > TC-01"]}` に。TC-02 は「AC に対応させない」へ（plan・test-cases） |
| R-031 | minor | test-gap | TC-03 の 2 点 diff は、main の merge を挟むと誤判定する | 採用 | `origin/main...HEAD`（merge-base 基準）に。`git fetch origin` の後に実行（plan Step 0・todo T-1b） |
| R-032 | minor | test-gap | TC-03 は範囲外への追加（TA-123 ブロック内など）を検出しない | 採用 | `-U0` の hunk 位置で、追加行が範囲内・既存行の変更なしを確認 |
| R-033 | info | bug-hunter | AC-1 の節名・AC-3 の形（記入欄）を「内容で充足」と plan が自己判断している | 採用 | C-3 で Human に確認する項目として plan Questions・todo H-1・INDEX に記載 |
| R-034 | minor | test-gap | markdownlint がローカルの TC に無い | 一部採用 | `docs/ai/**` は CI の globs の対象外。exec T-5 で globs を再確認し、対象なら同じコマンドを実行と明記 |
| R-036 | info | security-scanner | `--force` 承認の前に何を確かめるかが書かれていない | 採用 | todo H-1 に `git diff 4b00ab1a -- docs/working/TASK-1732/` を追記 |
| R-037 | info | test-gap | `rc=0` の部分一致照合（`rc=10` に一致しうる） | 採用 | 行の完全一致で照合 |

## ラウンド 4: R-029〜R-032 是正への再レビュー（test-gap、2026-12-22）

- 焦点: 是正が効いていない経路・是正で生まれた穴（`review-principles.md` §7-quater）。逆記述・言い換え 6 版を clone で作って実行
- 件数: critical 0 / major 1 / minor 2 / info 2。旧 R-030 は解消、旧 R-029 は「語句を別の行に散らす」型は解消

| ID | severity | 指摘 | クラス | 採否 | 根拠と反映先 |
|----|----------|------|------|------|-------------|
| R-035 | major | 組の語句を残して後ろで打ち消す版・矛盾する行を足す版で TC-01 が PASS | 新しい回避クラス（禁止語が陰性対照 1 本から作られ、一覧の外を測っていなかった） | 採用 | TC-01 を plan Approach の ```markdown ブロックとの完全一致に変更。両版と旧逆記述版の 3 版で FAIL、正例で PASS を実行で確認。文面を変えるときは plan 改訂・再承認（Replan Triggers に追加） |
| R-038 | minor | 箇条書きの折り返しで、正しい記述でも TC-01 が FAIL | 是正で生まれた穴 | 採用（仕様として明記） | 完全一致では文面の変更をすべて FAIL にする。文面は plan に固定する（test-cases に明記） |
| R-039 | minor | 範囲全体の禁止語照合が、正しい補足文でも FAIL | 是正で生まれた穴 | 採用 | 禁止語は主判定から外し、plan ブロック自体の検査に限定 |
| — | info | TC-03 の hunk 判定は TA-123 ブロック内の追加・既存行の変更を検出できる | 確認 | — | 指摘なし |
| — | info | plan / todo / test-cases に食い違いなし | 確認 | — | 完全一致への変更に合わせて記述を更新済み |

回避クラス台帳（§7-quater）:

| クラス | 代表例 | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|-------|--------|------------|------|--------------------------------|
| 語句の存在だけの判定 | 意味を逆にした文でも語句がそろう | R3（R-029） | 主張の単位 + 禁止語 | 改訂 2 までは陰性対照を作っていなかった |
| 禁止語一覧の外の否定 | 「〜が、これは誤りです」の後置・矛盾行の追加 | R4（R-035） | plan 文面との完全一致 | 禁止語は 1 本の逆記述から作っており、一覧の外を測っていなかった |

収束の扱い: R-035 は完全一致への変更で構造的に閉じた（文面を固定したため、言い換えによる回避クラスは成立しない）。ラウンド 5 のレビューは実施していない。代わりに、R4 の全版と自作の逆記述版を TC-01 にかけて全版 FAIL・正例 PASS を確認した。残る保証の限界: 完全一致は「plan の文面が正しいこと」を前提にする。文面の正しさは実測表（TC-02）と V-3 の目視で担保する。

## ラウンド 5: V-3 RR review-team（実装、2026-12-24）

- 対象: `git diff origin/main...HEAD -- docs/ai/ai-loop-v2/preview-try.md`（head 43c2abe4）
- ロール: bug-hunter（`auto` 選択。差分が文書だけのため 1 ロール）。担当外: security-scanner / test-gap / dependency-reviewer / frontend-reviewer / ci-cd-reviewer
- 件数: critical 0 / major 0 / minor 1 / info 2。レビュアーは fixture の写し 31 通りを実行し、`repair-convergence.json` の写しを使う前提では追加文への反例なし。`verifier_id` / `kind` の変更は実行していない

| ID | severity | 指摘 | 採否 | 根拠と反映先 |
|----|----------|------|------|-------------|
| R-040 | minor | 必須 Verifier を実行できなかったときの書き方が、「実タスクへの手動適用」（試行は INCONCLUSIVE、停止理由は `VERIFIER_UNAVAILABLE` 相当）と追加文（手で `BLOCKED` と報告）でつながっていない。意味は両立する | 見送り | 直すには plan に固定した文面の変更（plan 改訂・再承認）が要る。minor のため V2 候補に残す |
| R-041 | info | id と行番号は `repair-convergence.json` だけのものだが、箇条書きにファイル名が無い。`no-progress-stop.json` では v2 が必須の `deterministic.tests` で、unavailable にすると `BLOCKED` になる | 見送り | 直前のコード例が `repair-convergence.json` を写している。文面の変更は R-040 と同じ理由で V2 候補 |
| R-042 | info | 「`fail` は組み直しが要る」は v3 には正しいが、v2 の `fail` は rc=0・`MERGE_READY` のまま | 見送り | 案内しないという結論は変わらない。文面の変更は R-040 と同じ理由で V2 候補 |

## 監査表

| R-NNN | status | reflected_in(commit) | notes |
|-------|--------|----------------------|-------|
| R-001〜R-003, R-005〜R-011, R-013〜R-015 | reflected | 配置時の commit で記入 | 改訂 2 に 1 回で反映 |
| R-004 | partially accepted | 配置時の commit で記入 | 実測に合わせて指摘を書き直した |
| R-012 | deferred | — | handoff の V2 候補 |
| R-016〜R-024 | reflected | 配置時の commit で記入 | 再承認の前に反映 |
| R-025〜R-027, R-029〜R-033, R-035〜R-039 | reflected | 改訂 3 の commit | R-029 は R-035 で置き換え |
| R-028, R-034 | partially accepted | 改訂 3 の commit | 理由は各行 |
| R-040〜R-042 | deferred | — | V-3 の minor / info。handoff の V2 候補 |
