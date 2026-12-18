# EXECUTION PLAN: TASK-1732

> Issue #1732 / 入力: [`pbi-input.md`](./pbi-input.md)。関連: #1731（preview 卒業条件・区分 C）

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

1. **今できること・できないこと**（AC-1 (a)）: runtime は記録済み fixture しか受け付けず、自分のリポジトリで Verifier を実行して判定する機能は無い（#1395 以降）。今できるのは「考え方を手で真似る」ことと「自分の状況を fixture に書いて runtime の判定を見る」こと
2. **手で真似ること**（AC-1 (b)）: 短い箇条書き
   - 実装前に、plan に Verifier 一覧（下の表）と停止条件を書く
   - Verify が FAIL したら Repair し、同じ Verifier で再検証する。対象範囲外の違反は Repair しない
   - 停止条件の例: Repair の上限回数、同じ失敗（同じ Verifier・同じ失敗内容）が続いたら `NO_PROGRESS` として人に渡す、必須 Verifier が実行できなければ `VERIFIER_UNAVAILABLE` として止める（PASS 扱いにしない）
   - 報告は終端の語彙（`MERGE_READY` / `HUMAN_ESCALATED` + 理由 / `BLOCKED` + 理由）で、「通ったもの」と「未検証のもの」を分けて書く
3. **Verifier 表テンプレート**（AC-3）: plan に貼る Markdown 表。列は `Verifier` / `種別`（fixture の `kind` に対応: deterministic / specification / independent_model）/ `実行コマンド` / `対象範囲` / `CI と同じか`（同じ・狭い・広い・CI に無い）/ `必須か` / `unavailable 時の扱い`（止める / 人に渡す / CI の結果で代える）。空の行と記入例 2 行（範囲が CI に限られる静的解析・ローカルで動かないテスト）を付ける
4. **自分の状況を fixture に書いて流す**（AC-4）:
   - 同梱 fixture の写しから始め、`loop_contract.required_verifiers` と各 `verification_recorded` の `verifier_id` / `kind` / `status`（`pass` / `fail` / `unavailable`）を自分の Verifier 表に合わせて書き換える
   - 書くのは「起きたこと」（`worker_completed` / `verification_recorded` / `failure_recorded` / `artifact_changed` / `repair_attempted` / `pr_convergence_recorded`）。`decision_made` と `progress_assessed` は runtime が再計算し、fixture に書いた値は表示に使われない（`try_delivery.py` の `ORACLE_TYPES`）
   - 例: 必須 Verifier（ローカルで動かないテスト）を `unavailable` にすると `outcome=BLOCKED stop=['VERIFIER_UNAVAILABLE']` になる
   - 制約（受け付けない入力）は既存の「変種を試す」の列挙を参照させ、重複して書かない
   - Step 1 の実測で、`decision_made` を省いた入力が受理されないと分かった場合は、「判定イベントは写しのまま残す（値は無視される）」と書く（Replan Triggers 参照）

### B. Legacy README から 1 行リンク（AC-2）

`docs/ai/ai-loop/README.md` の冒頭 notice 群（Distribution boundary の直後）に、次の趣旨の 1 行を足す:

> **ai-loop v2 を試すには**: 上流リポジトリの [preview の試し方](https://github.com/s977043/plangate/blob/main/docs/ai/ai-loop-v2/preview-try.md)（clone して fixture を流す。plugin には同梱しない）

絶対 URL にするのは、同期時のリンク変換（`scripts/_ai_loop_link_rewrite.py`）が `https://` を変換しないため。正本を直したあと `sh scripts/sync-plugin-plangate.sh` で plugin 側へ反映する。

## Work Breakdown

| Step | Output | Owner | Risk | 🚩 |
|------|--------|-------|------|----|
| 1. 実測: scratchpad で fixture の写しを 3 通り流す（(i) 必須 Verifier を `unavailable` に、(ii) `decision_made` / `progress_assessed` を除いた入力、(iii) (i) と (ii) の組み合わせ）。clone 外の `TMPDIR` で実行 | 各 rc と `=>` 行のログ（`evidence/verification/`） | agent | 低 | 🚩 (ii) の受理可否で節 A-4 の書き方を確定 |
| 2. `preview-try.md` に節を追加 | 差分 | agent | 低 | |
| 3. `docs/ai/ai-loop/README.md` に 1 行追加 → `sh scripts/sync-plugin-plangate.sh` | 正本と plugin の差分 | agent | 低 | 🚩 同期の差分が `references/README.md` だけ |
| 4. 検証（下表の Verifier） | ログ | agent | 低 | 🚩 全 PASS / 範囲外の明記 |
| 5. status / handoff / INDEX 更新、PR 作成（`Refs #1732`）、CI 待ち | PR | agent | 低 | |
| C-3 / C-4 | 承認 / merge | human | — | |

## Testing Strategy（Verifier 一覧。本 TASK で提案する表の形で書く）

| Verifier | 種別 | 実行コマンド | 対象範囲 | CI と同じか | 必須か | unavailable 時の扱い |
|----------|------|-------------|---------|------------|-------|--------------------|
| TA-123（preview 試用の回帰） | deterministic | `sh tests/extras/ta-123-ai-loop-v2-preview-try.sh` と CI 経路 `sh tests/run-tests.sh`（extras 選択） | `preview-try.md` の先頭バナー・期待出力ブロック・FEEDBACK URL、`try_delivery.py` | 同じ（CI `test.yml` が `tests/run-tests.sh` で実行） | 必須 | 止める |
| plugin 同期 drift | deterministic | `sh scripts/sync-plugin-plangate.sh` を 2 回目に実行し、`git status --porcelain plugin/plangate` が空 | `plugin/plangate/**` | 同じ（CI `sync-plugin-plangate.yml` の drift-check と同じコマンド） | 必須 | 止める |
| 案内コマンドの実行 | deterministic | 節 A-4 に書くコマンド・fixture 例を scratchpad で実行し、記載の rc と `=>` 行を照合 | 追加する節のコード例 | CI に無い | 必須 | 止める |
| 相対リンクの到達性 | deterministic | 追加・変更した相対リンク / アンカーの実在確認（`ls` / `grep` で照合） | 変更 2 ファイル | CI に無い | 必須 | 止める |
| markdownlint | deterministic | — | — | CI の対象外（`ci.yml` の globs に `docs/ai/**` が無い） | 対象外 | — |
| V-3 外部レビュー | independent_model | 別エージェントで差分を読む（C-2 は Mode 上不要） | 差分 | CI に無い | 必須（standard） | 実行不可なら `external-reviewer-interface.md` §10 に従い unavailable を記録 |

## Stop Condition

- AC-1〜4 を満たし、上表の必須 Verifier がすべて PASS、Step 1 の実測ログがある → exec 完了

## Replan Triggers

- Step 1 (ii) で `decision_made` を省いた入力が受理されない → 節 A-4 の書き方を「判定イベントは残す」に切り替える（plan 内の分岐であり再計画ではない）。**ただし (i) が `BLOCKED stop=['VERIFIER_UNAVAILABLE']` にならない**場合は、案内の前提が崩れるため停止して再計画
- 同期で `references/README.md` 以外の plugin ファイルに差分が出る → 停止（他変更の取り込み・同期スクリプトの問題の切り分けが要る）
- 変更ファイルが plan の 3 ファイル（+ `docs/working/TASK-1732/**`）を超える必要が出る → 停止し Mode 再判定
- TA-123 が FAIL → 停止（期待出力ブロック等を動かした可能性）

## Risks & Mitigations

- 案内が runtime の実際の受理条件とずれる → Step 1 の実測と、記載したコマンドの実行照合（Verifier 3 行目）
- Legacy namespace の freeze 方針との衝突 → 1 行の入口案内に留め、V2 の挙動・契約は書かない（Q-3）
- 将来 #1395 で呼び方が変わると節が古くなる → 既存の「非正式の範囲と既知の制約」に従い、#1395 merge 後の更新対象に含まれる（節内で同節を参照）

## Questions / Unknowns

- **Q-1**: 提案 3 のテンプレートの置き場所。推奨 = `preview-try.md` の新節内（preview 利用者向けで、全 PBI 共通の `docs/working/templates/plan.md` に入れると preview を使わない PBI にも列が増える）。代案 = `docs/working/templates/plan.md` の Testing Strategy に任意の表として追加
- **Q-2**: 節 A-4 のコード例を CI で守るか。推奨 = 守らない（TA-123 を変えず、exec での実行照合のみ。#1395 で書き直す前提の preview 文書のため）。代案 = TA-123 に「節の例を流して `=>` 行を照合する」TC を足す（テスト変更が入り Mode が上がる）
- **Q-3**: freeze 中の Legacy README（`docs/ai/ai-loop/README.md`）への 1 行追加を、同 notice の「migration support」の範囲として扱ってよいか。推奨 = よい（V2 への入口案内のみで、V2 の挙動・契約は書かない）
- Unknown: `decision_made` を省いた fixture の受理可否 → Step 1 で実測

## Mode判定

**モード**: standard

**判定根拠**:
- 変更ファイル数: 3（`docs/ai/ai-loop-v2/preview-try.md` / `docs/ai/ai-loop/README.md` / 同期生成の `plugin/plangate/skills/ai-loop-cycle/references/README.md`）→ standard
- 受入基準数: 4 → standard
- 変更種別: doc（`.md` のみ）。doc-light は AC 数が light を超えるため選ばない
- リスク: 低（runtime・テスト・HO パスに触れない。外部作用層・承認境界・セキュリティ境界に触れないため `review-principles.md` §7-quater の 2 ラウンド下限は非該当）
- **最終判定**: standard。C-2 はフェーズ適用マトリクス上スキップ、V-3 は実施。C-3 は Human が発行する（autonomous APPROVE は使わない）
