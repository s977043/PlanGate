# EXECUTION PLAN: TASK-1732

> Issue #1732 / 入力: [`pbi-input.md`](./pbi-input.md)。関連: #1731（preview 卒業条件・区分 C）
> 改訂 3（2026-12-22）: #1734 で AC-1〜3 が main に入ったため AC-4 の残りに絞った（Human 決定 2026-12-22: 足りない分だけで再計画）。改訂 2 までの経緯は [`review-external.md`](./review-external.md) の R-001〜R-024 と git 履歴を参照

## Goal

`preview-try.md` の「変種を試す」で fixture の写しを書き換える利用者が、受け付けられる書き換えと結果の読み方を事前に分かるようにする（AC-4 の残り: fixture の書き換えの決まり）。runtime・fixture・テストは変えず、文書 1 ファイルだけで行う。

## AC の充足状況（main `origin/main` 取り込み後の実物で確認、2026-12-22）

| AC | 状態 | 根拠（main の該当箇所） |
|----|------|------------------------|
| AC-1 | #1734 で充足（Human 確認待ち。下の Questions） | `preview-try.md` の `## 実タスクへの手動適用`。「preview は実タスクを実行しません」(a) と、停止条件・Verifier ごとの記入欄・`NO_PROGRESS` / `VERIFIER_UNAVAILABLE` の書き分け (b)。節名は pbi-input の「自分のタスクで試す」と異なるが内容で充足と扱う |
| AC-2 | #1734 で充足 | `docs/ai/ai-loop/README.md` 7 行目と `plugin/plangate/skills/ai-loop-cycle/references/README.md` 7 行目に `https://github.com/s977043/PlanGate/blob/main/docs/ai/ai-loop-v2/preview-try.md`。pbi-input の URL とは `PlanGate` の大文字小文字だけが違う（GitHub はリポジトリ名の大文字小文字を区別しない） |
| AC-3 | #1734 で充足（Human 確認待ち。下の Questions） | 手動記録テンプレートの「Verifier 名・必須/任意・コマンド・成功条件」「CI job・設定ファイル・対象/除外・CI との差」「前提・利用不能時の代替手段」。表ではなく記入欄の形 |
| AC-4 | 一部充足 | `## 変種を試す` に `--fixture` の手順・v3 を unavailable にする例・`outcome=BLOCKED stop=['VERIFIER_UNAVAILABLE']`・受け付けない入力の列挙がある。**書き換えの決まり（どの値を変えてよいか・runtime が計算し直すイベント）が無い** → 本改訂の対象 |

## Constraints / Non-goals

- 変更対象は `docs/ai/ai-loop-v2/preview-try.md` の 1 ファイルのみ。`docs/ai/ai-loop/README.md` と plugin 同期は対象外（#1734 で済）
- runtime（`scripts/ai-loop-v2/**`）・`scripts/ai-loop-v2-preview/try_delivery.py`・同梱 fixture・`tests/extras/ta-123-*` を変えない
- HO パスに触れない
- TA-123 が見る箇所（先頭のバナー・期待出力ブロック・FEEDBACK URL）を動かさない
- 社外非公開のリポジトリ名・PR を書かない

## Approach Overview

`## 変種を試す` の `上の例では outcome=BLOCKED stop=['VERIFIER_UNAVAILABLE'] に変わります。` の行の直後（「受け付けない入力」の前）に、次の箇条書きを足す。既存の行は変えない（追加のみ）。

```markdown
書き換えの決まり:

- 止まり方を変えるために書き換えるのは、必須の `deterministic.tests`（id が v1 / v3）の `status` です。`unavailable` と `inconclusive` はどちらも `BLOCKED` になります
- `verifier_id` / `kind` / `required_verifiers` は変えないでください。値によっては受け付けられません
- `specification.plan`（id が pv1）は `pass` 以外を受け付けません
- `independent.review`（id が v2）はこの fixture では必須でないため、`unavailable` にしても `MERGE_READY` のままです。自分の手動記録で必須にした Verifier を実行できなかったときは、この結果を合格と読まず、手で `BLOCKED` と報告してください
- 止まる判定の後のイベントは消します。v1 を書き換えるなら seq 7 以降を削除します（判定は 7 行目に出ます）。`decision_made` / `progress_assessed` は runtime が計算し直すので、省いてもかまいません
- `fail` への書き換えは、後に続くイベントの組み直しが要るため案内しません。同じ失敗が続いて止まる例は同梱の `no-progress-stop.json` を見てください
```

- 1 項目めは「だけ」と限定しない（4・5 項目めで v2 の書き換えやイベントの削除も案内するため。R-025）
- 「自分の表」ではなく「自分の手動記録」と書く（#1734 のテンプレートは表ではなく記入欄のため）
- 受け付けない入力の一般論は既存の列挙に任せ、重複して書かない

### 計画段階の実測（2026-12-22、`origin/main` 取り込み後）

同梱 fixture の写しを `try_delivery.py --fixture` に渡した結果。断りが無い行は `repair-convergence.json`。改訂 2 の表（2026-12-18）と全件一致した（main で `scripts/ai-loop-v2/run_event.py` が変わった後も同じ）。スクリプトと出力は repo の外（`<scratchpad>/v1732/rev3/`）、要約は [`evidence/verification/rev3-step1-measure.txt`](./evidence/verification/rev3-step1-measure.txt)。

| # | 書き換え | rc | 最後の `decision_made` / `=>` |
|---|---------|----|------------------------------|
| (i) | v3 を unavailable | 0 | 11 行目 `BLOCKED stop=['VERIFIER_UNAVAILABLE']` |
| (ii) | 同梱 2 本から `decision_made` / `progress_assessed` を削除 | 0 / 0 | `MERGE_READY` / `HUMAN_ESCALATED stop=['NO_PROGRESS']`（削除前と同じ） |
| (iii) | (i) + (ii) | 0 | 11 行目 `BLOCKED stop=['VERIFIER_UNAVAILABLE']` |
| (iv) | v1 を unavailable + seq 7 以降を削除 | 0 | 7 行目 `BLOCKED stop=['VERIFIER_UNAVAILABLE']` |
| (iv 対照) | v1 を unavailable、後のイベントを残す | 1 | `unconsumed input events after terminal decision: 3` |
| (v) | v3 を inconclusive | 0 | 11 行目 `BLOCKED stop=['VERIFIER_UNAVAILABLE']` |
| (v-b) | v1 を inconclusive + seq 7 以降を削除 | 0 | 7 行目 `BLOCKED stop=['VERIFIER_UNAVAILABLE']` |
| (vi) | pv1 を unavailable | 1 | `plan verification failed` |
| (vii) | v2 を unavailable | 0 | `MERGE_READY` |
| (viii) | v3 を fail（他は変えない） | 1 | `blocking failure lacks FailureRecord` |
| (対照) | 書き換えなし | 0 | 11 行目 `MERGE_READY`（(ii) の「削除前と同じ」の比較元） |

照合の単位は**この表の全行（12 区分: 対照・(i)・(ii) の 2 本・(iii)・(iv)・(iv 対照)・(v)・(v-b)・(vi)・(vii)・(viii)）**。(v-b) と (viii) は計画レビュー（R-026 / R-028）を受けて追加した。`verifier_id` / `kind` / `required_verifiers` を変えたときの拒否・受理は改訂 2 の実測（R-004）による。値によって結果が変わるため「変えない」とだけ案内し、TC-02 の対象にしない。

## Work Breakdown

| Step | Output | Owner | Risk | 🚩 |
|------|--------|-------|------|----|
| 0. 変更前の版で TC スクリプトを実行。あわせて、意味を逆にした箇条書き（`<scratchpad>/v1732/rev3/draft-negative.md` ほか）を当てた使い捨て clone で TC-01 が FAIL することを確認（陰性対照）。`git fetch origin` の後に実行する（3 ドット比較の基準を最新にするため） | TC-01 / TC-03 が FAIL、TC-02 が PASS。逆記述版で TC-01 FAIL | agent | 低 | 🚩 TC-01 / TC-03 が PASS、または逆記述版で TC-01 が PASS ならテストを直す |
| 1. 実測表の全行（12 区分）を clone 外で取り直す | rc・最後の `decision_made` 行・`ERROR` 行（TC-02 が兼ねる） | agent | 低 | 🚩 全行一致 |
| 2. `preview-try.md` に箇条書きを追加 | 差分（追加のみ） | agent | 低 | |
| 3. 名指しで add し、ローカル commit | 実装 commit | agent | 低 | 🚩 TASK 文書以外の変更が `preview-try.md` 1 件 |
| 4. TC-01〜03（スクリプト）と TC-04（ta-123） | ログ（repo の外） | agent | 低 | 🚩 全 PASS |
| 5. V-3: RR review-team（`git diff origin/main...HEAD`）→ critical / major を直して commit → Step 4 から | `review-external.md` に R-NNN | agent | 低 | 🚩 critical / major = 0 |
| 6. RR QA: 最終 commit で TC を実行し直してから監査（`--map` は下記） | 監査結果の要約（`evidence/verification/`） | agent | 低 | 🚩 `accepted: true` |
| 7. status / handoff / INDEX 更新、commit、push、PR 作成（`Refs #1732`）、CI 待ち | PR | agent | 低 | |
| C-3 / C-4 | 承認 / merge | human | — | |

## Testing Strategy（Verifier 一覧）

TC スクリプトは repo の外（`<scratchpad>/v1732/rev3/tc.py` と `measure.py`）。計画時（2026-12-22）に次を確認済み: 変更前の版で TC-01 / TC-03 が FAIL・TC-02 が PASS、上の箇条書きを当てて commit した使い捨て clone で 3 件 PASS、意味を逆にした箇条書き・組の語句を残して後ろで打ち消す版・矛盾する行を足す版のいずれでも TC-01 が FAIL。

TC-01 は、範囲の中の非空行が**本 plan の Approach にある ```markdown ブロック（「書き換えの決まり:」と 6 項目）と完全一致**することを確かめる（R-029 / R-035）。語句や禁止語による照合は、言い換えの否定を防げなかったため主判定にしない。文面は plan に固定されるので、exec や V-3 で文面を変える必要が出たら plan を改訂して再承認を取る（Replan Triggers）。TC-03 は `origin/main...HEAD`（merge-base 基準）で、追加行がアンカー行と「受け付けない入力」の間に収まり、既存行の変更が無いことを hunk の位置で確かめる（R-031 / R-032）。

| Verifier | 種別 | 実行コマンド | 対象範囲 | CI と同じか | 必須か | unavailable 時の扱い |
|----------|------|-------------|---------|------------|-------|--------------------|
| TC スクリプト（TC-01〜03） | deterministic | `python3 -I -B tc.py --repo .`（`--base` の既定は `origin/main`、3 ドットで比較） | 追加する箇条書き・runtime の実測・変更範囲 | CI に無い | 必須 | 止める |
| 回帰（TC-04） | deterministic | `env PG_EXTRAS_INCLUDE="ta-123-ai-loop-v2-preview-try.sh" sh tests/run-tests.sh` | preview 試用の期待出力と base テスト | 狭い（全体は PR の `test.yml`） | 必須 | 止める |
| CI の全テスト | deterministic | PR の `test.yml` | 回帰全体 | 同じ | 必須 | C-4 に渡さない |
| markdownlint | deterministic | — | — | CI の対象外（`ci.yml` の globs に `docs/ai/**` が無い。exec の T-5 で globs を再確認し、対象に入っていれば同じコマンドを対象ファイルに実行する） | 対象外 | — |
| RR review-team（計画） | independent_model | `/river-review:review-team docs/working/TASK-1732` | plan パッケージ | CI に無い | 必須（Human 指示） | 止める。critical / major は C-3 前に直す |
| RR review-team（実装）= V-3 | independent_model | `/river-review:review-team`（`git diff origin/main...HEAD`） | 差分 | CI に無い | 必須（Human 指示） | 止める |
| RR QA | deterministic（証拠の監査） | `/river-review:qa`（`review-qa-only`、出力は repo の外） | AC-4 と TC の対応 | CI に無い | 必須（Human 指示） | 止める |

RR QA の `--map`（AC-1〜3 は #1734 で充足済みのため対象外）:

```json
{"AC-4":["TASK-1732 > TC-01"]}
```

TC-02 は文書を読まない（runtime の事実確認）ため、AC-4 には対応させない（R-030）。

## Stop Condition

- 箇条書きを追加し、上表の必須 Verifier がすべて合格 → exec 完了

## Replan Triggers

- Step 1 の結果が実測表と 1 件でも違う → 停止して再計画
- 変更ファイルが `preview-try.md`（+ `docs/working/TASK-1732/**`）を超える必要が出る、または既存行の変更が要る → 停止し Mode 再判定
- 追加する文面を plan の ```markdown ブロックから変える必要が出る（V-3 の指摘を含む）→ 停止し、plan を改訂して再承認
- TC-04 か CI が FAIL → `origin/main` と比べ、変更が原因なら停止
- RR review-team で同じ critical / major が修正後も 2 回続けて出る → `NO_PROGRESS` として停止し Human に渡す
- RR QA が `accepted: false` → 停止

## Risks & Mitigations

- 案内が runtime の受理条件とずれる → TC-02 で実測表の全行を取り直す（`verifier_id` / `kind` / `required_verifiers` の主張は改訂 2 の実測による。TC-02 の対象外）
- #1395 で runtime の受理条件が変わると古くなる → 既存の「非正式の範囲と既知の制約」の #1395 後の更新対象に含まれる
- 箇条書きが「受け付けない入力」の列挙と重複・矛盾する → 一般的な拒否条件は書かず、fixture の値の書き換えに限る

## Questions / Unknowns（決着済み）

- **Q-1**（テンプレートの置き場所）: 決着。#1734 で `preview-try.md` の「実タスクへの手動適用」に置かれた
- **Q-2**（節の例を CI で守るか）: 本改訂では対象外。新しいコード例を足さず、既存の例は #1734 の範囲
- **Q-3**（Legacy README への 1 行追加）: 本改訂では対象外。#1734 で追加済み
- Unknown: なし
- **C-3 で Human に確認したいこと（R-033）**: AC-1 の節名（「自分のタスクで試す」ではなく「実タスクへの手動適用」）と AC-3 の形（表ではなく記入欄）を、#1734 の実物で充足とみなしてよいか。plan は内容で充足と判断したが、pbi-input の AC 文言は改めていない

## Mode判定

**モード**: light

**判定根拠**:
- 変更ファイル数: 1（`docs/ai/ai-loop-v2/preview-try.md`）→ ultra-light〜light
- 受入基準数: 1（AC-4 の残り）→ light
- 変更種別: doc（HO パスなし）。doc-light も満たすが、Human 指示により V-3（RR review-team）と RR QA を残すため light とする
- リスク: 低（外部作用層・承認境界・セキュリティ境界に触れない）
- **最終判定**: light。計画レビューは Human 指示により RR review-team で実施。C-3 は Human が発行する（autonomous APPROVE は使わない）
