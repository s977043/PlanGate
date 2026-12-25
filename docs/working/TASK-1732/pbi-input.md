# PBI INPUT PACKAGE: TASK-1732

> 出典: Issue #1732（ai-loop v2 preview への利用者フィードバック）。関連: #1731（preview 卒業条件・区分 C「利用者が自分のリポジトリで回せる」）
> provenance: AI 作成（#1732 本文と現行 `docs/ai/ai-loop-v2/preview-try.md`・`scripts/ai-loop-v2-preview/try_delivery.py`・`scripts/sync-plugin-plangate.sh` の実物を根拠に起こした）

## Context / Why

v8.26.0 で出した ai-loop v2 preview（`try_delivery.py` + `preview-try.md`）を、利用者が自分の実タスクに**手動で**当てはめた。分かったこと（#1732 本文の要約）:

- plugin の `ai-loop-cycle` は Legacy 表示で、plugin 側から v2 の入口（`preview-try.md`）にたどり着けない
- preview は fixture 専用なので自タスクは回せない。利用者は「Verify FAIL → Repair → Verify PASS」「同じ失敗が続いたら NO_PROGRESS で人に渡す」を手動の規律として plan に書いて使った
- Verifier ごとに「対象範囲が CI と同じか」を決めないと、範囲外の違反を Repair してしまう（実際は CI 設定を読んで範囲外と判定した）
- ローカルで動かせない Verifier（テスト DB が無い PHPUnit）を `VERIFIER_UNAVAILABLE` に当てはめる手段が preview に無かった
- `MERGE_READY` / `NO_PROGRESS` / INCONCLUSIVE の語彙は「何が通って何が未検証か」を書き分ける軸として役立った

区分 C（自分のリポジトリで回せる）への橋渡しとして、**runtime を変えずに文書だけで**、自タスクへの当てはめ方を案内する。

## What（Scope）

### In scope

1. `docs/ai/ai-loop-v2/preview-try.md` に「自分のタスクで試す」節を足し、今は何を手で真似ればよいか（plan に Verifier 一覧と停止条件を書く等）を短く書く（提案 1）
2. plugin に同梱される Legacy README の正本 `docs/ai/ai-loop/README.md` から、`preview-try.md` の上流 URL へ 1 行リンクを張り、`sh scripts/sync-plugin-plangate.sh` で `plugin/plangate/skills/ai-loop-cycle/references/README.md` へ同期する（提案 2）
3. 実タスク用に、Verifier ごとの「対象範囲（CI と同じか）」と「unavailable 時の扱い」を plan に書くための表テンプレートを、上記節の中に置く（提案 3）
4. 自分で fixture を書いて自タスクの状況（例: Verifier が unavailable）を runtime に通す使い方を案内する（提案 4）。案内する手順・例は exec で実際に流して確かめる

### Out of scope

- runtime（`scripts/ai-loop-v2/**`）・`try_delivery.py`・fixture・TA-123 の変更
- 自分のリポジトリで runtime を実際に回す機能（#1395 以降）
- `docs/working/templates/plan.md` など全 PBI 共通テンプレートの変更（Q-1）
- HO パス（`.claude/**` の対象・`CLAUDE.md`・`AGENTS.md`・`bin/plangate`・`schemas/`・`.github/workflows/*` ほか）の変更
- 社外非公開の利用者リポジトリ名・PR の記載

## 受入基準

- AC-1: `preview-try.md` に「自分のタスクで試す」節があり、(a) 今の preview では自タスクを回せないこと、(b) 手で真似ること（Verifier 一覧・停止条件・終端語彙での報告）が書かれている
- AC-2: `docs/ai/ai-loop/README.md` と、同期後の `plugin/plangate/skills/ai-loop-cycle/references/README.md` の両方に、`https://github.com/s977043/plangate/blob/main/docs/ai/ai-loop-v2/preview-try.md` へのリンクが 1 行ある。同期後に `sh scripts/sync-plugin-plangate.sh` を再実行しても `plugin/plangate/` に差分が出ない（CI の drift-check と同じ判定）
- AC-3: 同節に、Verifier ごとに「対象範囲」「CI と同じか」「unavailable 時の扱い」を記入する表テンプレートがある
- AC-4: 同節に、自分で fixture を書いて `--fixture` で渡す手順と、runtime が再計算する（fixture に書いても表示に使われない）イベント種別の説明がある。手順中のコマンド・例は exec で実際に実行して、記載どおりの結果（終了コード・`=>` 行）になる

## Notes from Refinement

- 提案 2 のリンク先は plugin の `references/README.md`。その正本は `docs/ai/ai-loop/README.md`（`scripts/sync-plugin-plangate.sh` の `_ai_loop_spec_files`）。HO パス非該当
- 同期時のリンク変換（`scripts/_ai_loop_link_rewrite.py`）は `https://` を変換しないため、上流の絶対 URL で書けば plugin 側でもリンクとして残る
- `docs/ai/ai-loop/README.md` には「Legacy / Freeze notice」があり、V2 の新機能をこの namespace に追加しない方針。今回は機能ではなく入口への 1 行の案内であり、同 notice の「migration support」の範囲と解釈する（Q-3 で Human 確認）

## Estimation Evidence

- Risks: 案内した fixture の書き方が runtime の実際の受理条件とずれる（→ exec で実行して確かめる）／Legacy freeze 方針との衝突（→ Q-3）
- Unknowns: runtime が `decision_made` / `progress_assessed` を含まない入力を受け付けるか（plan では未実測。exec の最初に測る）
- Assumptions: TA-123 は `preview-try.md` の先頭 5 行・期待出力ブロック・FEEDBACK URL だけを見るため、節の追加では壊れない
