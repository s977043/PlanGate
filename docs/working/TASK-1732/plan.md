# EXECUTION PLAN: TASK-1732

> Issue #1732 / 入力: [`pbi-input.md`](./pbi-input.md)。関連: #1731（preview 卒業条件・区分 C）
> 改訂 2（2026-12-18）: 計画レビュー 2 ラウンドの R-001〜R-024 を反映（[`review-external.md`](./review-external.md)）。変更対象の 3 ファイルと Q-1〜Q-3 の決定は変えていない

## Goal

ai-loop v2 preview を自分の実タスクに当てはめたい利用者が、(1) plugin からも v2 の入口にたどり着け、(2) 今は何を手で真似ればよいかが分かり、(3) Verifier の対象範囲と unavailable 時の扱いを plan に書く型を持ち、(4) 自分の状況を fixture に書いて runtime に通せるようにする。runtime・fixture・テストは変えず、文書だけで行う。

## Constraints / Non-goals

- runtime（`scripts/ai-loop-v2/**`）・`scripts/ai-loop-v2-preview/try_delivery.py`・同梱 fixture・`tests/extras/ta-123-*` を変えない
- HO パスに触れない（本 TASK の変更対象はすべて HO 外: `docs/ai/ai-loop-v2/preview-try.md` / `docs/ai/ai-loop/README.md` / `plugin/plangate/skills/ai-loop-cycle/references/README.md`）
- `plugin/plangate/` は手編集しない。正本を直して `sh scripts/sync-plugin-plangate.sh` で同期し、`git add` は名指し
- 全 PBI 共通テンプレート（`docs/working/templates/plan.md`）は変えない（Q-1）
- 社外非公開の利用者リポジトリ名・PR を書かない。例は言語・ツール中立の書き方にし、#1732 本文にある範囲（静的解析・テストといった一般名）に留める

## Approach Overview

### A. `preview-try.md` に「自分のタスクで試す」節を追加（AC-1 / AC-3 / AC-4）

「変種を試す」の後、「やめ方」の前に `## 自分のタスクで試す` を置く。TA-123 が見る箇所（先頭 5 行のバナー・期待出力ブロック・FEEDBACK URL）は動かさない。構成:

1. **今できること・できないこと**（AC-1 (a)）: 「自分のリポジトリで Verifier を実行して判定することはできません（#1395 以降の予定）」と書く。今できるのは「考え方を手で真似る」ことと「自分の状況を fixture に書いて runtime の判定を見る」こと
2. **手で真似ること**（AC-1 (b)）: 短い箇条書き
   - 実装前に、plan に Verifier 一覧（下の表）と停止条件を書く
   - Verify が FAIL したら直し、同じ Verifier で再検証する。対象範囲外の違反は直さない
   - 停止条件の例: 修復の上限回数、同じ Verifier が同じ内容で続けて失敗したら `NO_PROGRESS` として人に渡す、必須 Verifier が実行できなければ `VERIFIER_UNAVAILABLE` として止める（PASS 扱いにしない）
   - 報告は終端の語彙（`MERGE_READY` / `HUMAN_ESCALATED` / `BLOCKED` + 理由）で、「通ったもの」と「未検証のもの」を分けて書く
3. **Verifier 表テンプレート**（AC-3）: plan に貼る Markdown 表。見出し行は `| Verifier | 種別 | 実行コマンド | 対象範囲 | CI と同じか | 必須か | unavailable 時の扱い |` に固定する。記入例 2 行（範囲が CI に限られる静的解析・ローカルで動かないテスト）と空の行 1 行を付ける。`種別` は deterministic / independent_model の 2 つを案内し、計画の検証専用の specification は選ばせない
4. **自分の状況を fixture に書いて流す**（AC-4）: そのまま実行できる例を 1 つ置く（sh のコードブロック 1 つと、期待する 2 行の text ブロック 1 つ）。例は「最初の検証を実行できなかった場合」で、既存の「変種を試す」（v3 を unavailable）とは別のもの:

   ```sh
   work=$(mktemp -d)
   python3 -I -B - "$work/my.json" <<'PY'
   import json, sys
   d = json.load(open("tests/fixtures/ai-loop-v2/delivery/repair-convergence.json", encoding="utf-8"))
   d["events"] = [e for e in d["events"] if e["seq"] <= 6]
   d["events"][3]["verification"]["status"] = "unavailable"
   json.dump(d, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
   PY
   python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py --fixture "$work/my.json"
   ```

   ```text
   7 decision_made action=stop outcome=BLOCKED stop=['VERIFIER_UNAVAILABLE']
   => outcome=BLOCKED evidence_status=terminal_unready
   ```

   例の後に、書き換えるときの決まりを書く:
   - 変えるのは、必須の `deterministic.tests`（id が v1 / v3）の `status` だけ。`unavailable` と `inconclusive` はどちらも `BLOCKED` になる。`verifier_id` / `kind` / `required_verifiers` は、値によって受け付けられないので変えない
   - `specification.plan`（pv1）は `pass` 以外を受け付けない。`independent.review`（v2）はこの fixture では必須でないため、`unavailable` にしても `MERGE_READY` のまま。自分の表で必須にした Verifier を実行できなかったときは、この `MERGE_READY` を合格と読まず、手で `BLOCKED` と報告する
   - runtime が判定するのは `failure_recorded` か `pr_convergence_recorded` を読んだとき。止まる判定が出た後のイベントは消す
   - `fail` への書き換えは案内しない（後に続くイベントの組み直しが要るため）。同じ失敗が続いて止まる例は、同梱の `no-progress-stop.json` を見てもらう
   - 「`decision_made` と `progress_assessed` は省けます」と書く（runtime が計算し直し、書いた値は使わない）
   - 写しは clone の外（`mktemp -d`）に置く
   - その他の受け付けない入力は、既存の「変種を試す」の列挙に任せ、重複して書かない
5. **公開前の注意**: Verifier 表・fixture・出力を issue に貼るときは、非公開のリポジトリ名・パス・ログの値を消す

### B. Legacy README から 1 行リンク（AC-2）

`docs/ai/ai-loop/README.md` の冒頭 notice 群（Distribution boundary の直後）に、次の趣旨の 1 行を足す:

> **ai-loop v2 を試すには**: 上流リポジトリの [preview の試し方](https://github.com/s977043/plangate/blob/main/docs/ai/ai-loop-v2/preview-try.md)（clone して fixture を流す。plugin には同梱しない）

絶対 URL にするのは、同期時のリンク変換（`scripts/_ai_loop_link_rewrite.py`）が `https://` を変換しないため。正本を直したあと `sh scripts/sync-plugin-plangate.sh` で plugin 側へ反映する。

### 計画段階の実測（2026-12-18）

同梱 fixture の写しを `try_delivery.py --fixture` に渡した結果。断りが無い行は `repair-convergence.json`。exec の Step 1 で取り直す。

| 書き換え | rc | 結果 |
|---------|----|------|
| なし | 0 | `MERGE_READY` |
| `decision_made` を削除 | 0 | `MERGE_READY`（出力は同じ） |
| `no-progress-stop.json` から `decision_made` / `progress_assessed` を削除 | 0 | `HUMAN_ESCALATED stop=['NO_PROGRESS']`（出力は同じ） |
| pv1 を unavailable | 1 | `plan verification failed` |
| v2 を unavailable | 0 | `MERGE_READY`（必須でないため結果に出ない） |
| v3 を unavailable（`decision_made` の有無は問わない） | 0 | `BLOCKED stop=['VERIFIER_UNAVAILABLE']` |
| v3 を inconclusive | 0 | 同上 |
| v3 を skipped | 1 | `verification enum` で拒否 |
| v1 を unavailable（後のイベントを残す） | 1 | `unconsumed input events after terminal decision: 3` |
| v1 を unavailable + seq 7 以降を削除（A-4 の例） | 0 | `BLOCKED stop=['VERIFIER_UNAVAILABLE']`（判定は 7 行目） |
| `deterministic.tests` の kind を specification / independent_model に変更 | 1 | 拒否 |
| `required_verifiers` に `independent.review` / 記録の無い id を追加 | 1 | 拒否 |

## Work Breakdown

| Step | Output | Owner | Risk | 🚩 |
|------|--------|-------|------|----|
| 0. 変更前の版で TC スクリプトを実行 | TC-01〜06 がすべて FAIL のログ | agent | 低 | 🚩 1 件でも PASS ならテストを直す |
| 1. 実測: 上の「計画段階の実測」のうち 7 通り（(i) **id が v3** の検証を unavailable、(ii) 同梱 fixture 2 本から `decision_made` / `progress_assessed` を削除、(iii) (i)+(ii)、(iv) **id が v1** を unavailable + seq 7 以降を削除、(v) v3 を inconclusive、(vi) pv1 を unavailable、(vii) v2 を unavailable）を clone 外で実行 | 各 rc・最後の `decision_made` 行・`=>` 行（`evidence/verification/`。ローカルの絶対パスは `<scratchpad>` に置き換える） | agent | 低 | 🚩 上の表と一致 |
| 2. `preview-try.md` に節を追加 | 差分 | agent | 低 | |
| 3. `docs/ai/ai-loop/README.md` に 1 行追加 → `sh scripts/sync-plugin-plangate.sh` | 正本と plugin の差分 | agent | 低 | 🚩 追跡ファイルの差分が `references/README.md` だけ |
| 4. 3 ファイルと、この時点の TASK 文書を名指しで add し、**ローカル commit**（push しない） | 実装 commit | agent | 低 | 🚩 `git show --stat HEAD` に plugin 側を含む |
| 5. TC-01〜06（スクリプト）と TC-07（関係する回帰テスト 4 本） | ログ・JUnit（repo の外） | agent | 低 | 🚩 全 PASS |
| 6. V-3: RR review-team（実装の差分）→ critical / major を直す → commit → Step 5 から再実行 | `review-external.md` に R-NNN を追記 | agent | 低 | 🚩 critical / major = 0 |
| 7. RR QA: 追跡ファイルに未コミットの変更が無い状態で、**最終 commit で TC スクリプトを実行し直してから**監査（監査は JUnit と commit のずれを検出しない） | 監査結果の要約（`evidence/verification/`） | agent | 低 | 🚩 `accepted: true` |
| 8. status / handoff / INDEX 更新、commit、push、PR 作成（`Refs #1732`）、CI 待ち | PR | agent | 低 | |
| C-3 / C-4 | 承認 / merge | human | — | |

## Testing Strategy（Verifier 一覧。本 TASK で提案する表の形で書く）

TC スクリプトは共有ノートの `TASK-1732-tc.py`（repo には入れない）。使い捨ての clone で、変更前は TC-01〜06 がすべて FAIL、下書きを当てて commit した後はすべて PASS になることを確認済み。

| Verifier | 種別 | 実行コマンド | 対象範囲 | CI と同じか | 必須か | unavailable 時の扱い |
|----------|------|-------------|---------|------------|-------|--------------------|
| TC スクリプト（TC-01〜06） | deterministic | `python3 TASK-1732-tc.py --repo . --base <実装前の commit> --junit <repo の外>/tc.xml` | 追加する節・リンク・同期・例の実行 | CI に無い | 必須 | 止める |
| 回帰テスト（TC-07） | deterministic | `env PG_EXTRAS_INCLUDE="ta-123-ai-loop-v2-preview-try.sh ta-54-ai-loop-link-selfcontained.sh ta-26-plugin-sync.sh ta-77-approval-surface-gate.sh" sh tests/run-tests.sh` | この変更が関係する 4 本（preview 試用・リンクの自己完結・plugin 同期・承認面の台帳）と base テスト | 狭い（全体は CI の `test.yml` が 2 シャードで実行する。macOS では ta-100 が変更前の版でも symlink の検査で止まり、シャード全体が完走しない） | 必須 | 止める |
| CI の全テスト | deterministic | PR の `test.yml`（main / ta-61 の 2 シャード） | 回帰全体 | 同じ | 必須 | C-4 に渡さない |
| plugin 同期 drift（TC-03 に含む） | deterministic | commit 後に `sh scripts/sync-plugin-plangate.sh` → `git diff --quiet -- plugin/plangate/` | `plugin/plangate/**` の追跡ファイル | 同じ（`sync-plugin-plangate.yml` の drift-check） | 必須 | 止める |
| markdownlint | deterministic | — | — | CI の対象外（`ci.yml` の globs に `docs/ai/**` が無い） | 対象外 | — |
| RR review-team（計画） | independent_model | `/river-review:review-team docs/working/TASK-1732`（plan の全文を含む） | plan パッケージ | CI に無い | 必須（Human 指示 2026-12-18） | 止める。critical / major は C-3 前に直す |
| RR review-team（実装）= V-3 | independent_model | `/river-review:review-team`（`git diff origin/main...HEAD`） | 差分 | CI に無い | 必須（Human 指示 2026-12-18） | 止める。critical / major は直して再実行 |
| RR QA | deterministic（証拠の監査） | `/river-review:qa` の手順 4〜5 と同じ 2 コマンドを、出力先だけ repo の外に変えて実行。入力は `--junit <repo の外>/tc.xml`、`--map`（下記）、`--tasks docs/working/TASK-1732/todo.md`、`--entry review-qa-only`、`--started-at <TC 実行の直前の時刻>`、`--command`、`--exit-code <TC スクリプトの rc>` | AC-1〜4 と TC の対応 | CI に無い | 必須（Human 指示 2026-12-18） | 止める |

RR QA の `--map`:

```json
{"AC-1":["TASK-1732 > TC-01"],"AC-2":["TASK-1732 > TC-02","TASK-1732 > TC-03"],"AC-3":["TASK-1732 > TC-04"],"AC-4":["TASK-1732 > TC-05","TASK-1732 > TC-06"]}
```

RR QA の合格条件は、監査が `accepted: true`、4 つの AC がすべて `status: PASS`、`revision.observedHead` が実装の最終 commit、`dirty: false`。初版の RR QA では `verified: false` と完了判定 `UNVERIFIED` が設計どおりの結果で、失敗とは扱わない。PASS の根拠は TC の実行結果とする。

## Stop Condition

- AC-1〜4 を満たし、上表の必須 Verifier がすべて合格、Step 1 の実測ログがある → exec 完了

## Replan Triggers

- Step 1 の結果が「計画段階の実測」の表と 1 件でも違う → 停止して再計画
- 同期で `references/README.md` 以外の追跡中の plugin ファイルに差分が出る → 停止（差分は捨てずに報告）
- 変更ファイルが plan の 3 ファイル（+ `docs/working/TASK-1732/**`）を超える必要が出る → 停止し Mode 再判定
- TC-07 か CI の全テストが FAIL → `origin/main` の結果と比べる。変更が原因なら停止
- RR review-team で同じ critical / major が修正後も 2 回続けて出る（同じ箇所・同じ指摘）→ `NO_PROGRESS` として停止し Human に渡す
- RR QA の監査が `accepted: false` → 停止（証拠の作り方か AC→TC の対応の誤り）

## Risks & Mitigations

- 案内が runtime の実際の受理条件とずれる → 例をコードブロックから取り出して実行し、記載の 2 行と照合する（TC-05）
- Legacy namespace の freeze 方針との衝突 → 1 行の入口案内に留め、V2 の挙動・契約は書かない（Q-3）
- 将来 #1395 で呼び方が変わると節が古くなる → 既存の「非正式の範囲と既知の制約」に従い、#1395 merge 後の更新対象に含まれる（節内で #1395 を参照）
- PR #1689 が `docs/ai/ai-loop/README.md` の冒頭を書き換えている → exec 開始時に #1689 の状態を確認し、merge 済みなら最新の main を取り込んでから 1 行を足す

## Questions / Unknowns

- **Q-1**: 提案 3 のテンプレートの置き場所。推奨 = `preview-try.md` の新節内（preview 利用者向けで、全 PBI 共通の `docs/working/templates/plan.md` に入れると preview を使わない PBI にも列が増える）。代案 = `docs/working/templates/plan.md` の Testing Strategy に任意の表として追加
- **Q-2**: 節 A-4 のコード例を CI で守るか。推奨 = 守らない（TA-123 を変えず、exec での実行照合のみ。#1395 で書き直す前提の preview 文書のため）。代案 = TA-123 に「節の例を流して `=>` 行を照合する」TC を足す（テスト変更が入り Mode が上がる）
- **Q-3**: freeze 中の Legacy README（`docs/ai/ai-loop/README.md`）への 1 行追加を、同 notice の「migration support」の範囲として扱ってよいか。推奨 = よい（V2 への入口案内のみで、V2 の挙動・契約は書かない）
- Unknown: なし（`decision_made` を省いた fixture は受理されると実測済み）

## Mode判定

**モード**: standard

**判定根拠**:
- 変更ファイル数: 3（`docs/ai/ai-loop-v2/preview-try.md` / `docs/ai/ai-loop/README.md` / 同期生成の `plugin/plangate/skills/ai-loop-cycle/references/README.md`）→ standard
- 受入基準数: 4 → standard
- 変更種別: doc（`.md` のみ）。doc-light は AC 数が light を超えるため選ばない
- リスク: 低（runtime・テスト・HO パスに触れない。外部作用層・承認境界・セキュリティ境界に触れないため `review-principles.md` §7-quater の 2 ラウンド下限は非該当）
- **最終判定**: standard。C-2 はフェーズ適用マトリクス上スキップだが、Human 指示（2026-12-18）により RR review-team を計画段階でも実施する。V-3 は RR review-team で実施。進め方は ai-loop v2 の考え方を手で当てはめる（Human 指示 2026-12-18）。C-3 は Human が発行する（autonomous APPROVE は使わない）
