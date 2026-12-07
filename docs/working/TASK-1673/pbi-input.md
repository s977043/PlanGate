# TASK-1673 PBI INPUT PACKAGE

> 作成日: 2026-11-30
> 正本: Issue [#1673](https://github.com/s977043/plangate/issues/1673)「委託の派遣前 preflight 検査を追加する（並行セッション・作業ディレクトリ外参照の検知）」
> 転記方針: Issue の Why / What / AC / Non-goals をそのまま構造化する。AC は増減しない。
> Labels: `governance` / `priority:P2` / Milestone: Backlog

## Context / Why

ターミナルで別セッションのワーカーを派遣する運用で、2026-11-27 に派遣が 3 回止まった（TASK-1623 の C-3 記録と exec）。

- 確認ダイアログで止まった（2 回）。1 回目は連結コマンド、2 回目は作業ディレクトリ外の worktree の読み取り（`blockReadsOutsideWorkingDirectories`）が原因
- 派遣直前に同じ TASK の open PR と worktree の HEAD を測り直さなかった。そのため、並行セッションが別ブランチへ切り替えて作業中だった worktree にワーカーを出した（ワーカーは前提確認で止まり、実害は無かった）

どちらも既知の注意事項（「派遣直前にピアと open PR を測る」「作業ディレクトリ外は読めない」）の再発で、文書に書いてあっても派遣のたびに人が思い出す必要がある。派遣前に 1 コマンドで機械的に検査できるようにする。

## What（Scope）

### In scope

- 派遣前検査スクリプト `scripts/check-dispatch-preflight.sh` の新設。次のいずれかで非 0 終了する
  - 派遣先 worktree の HEAD ブランチが期待値と異なる、または tracked な未 commit 変更がある
  - 同じ TASK 番号を title / head ブランチに含む open PR が、許可したもの以外にある
  - 委託文に、派遣先 worktree・scratchpad・`/tmp` 以外の絶対パスが含まれる
- 上記の検査ごとのテスト（`tests/extras/` の既存規約に従う。各検査の陽性コントロールを含む）
- `docs/ai/subagent-delegation/dispatch-template.md` の制約表に 2 行を追記（作業ディレクトリ外を読ませない／派遣直前に本スクリプトを実行する）

### Out of scope

- hook への組み込み・settings の配線（HO 対象のため）
- Agent ツールでの派遣（isolation: worktree）への適用
- 派遣そのものの自動化

### Suggested files（Issue 記載）

- `scripts/check-dispatch-preflight.sh`（新規）
- `tests/extras/ta-1xx-dispatch-preflight.sh`（新規）
- `docs/ai/subagent-delegation/dispatch-template.md`

## 受入基準（Issue から転記・増減なし）

- AC-1: HEAD ブランチの不一致・tracked 変更ありで、それぞれ非 0 終了し、理由と対象パスを出力する
- AC-2: 許可外の同 TASK open PR があると非 0 終了し、PR 番号を出力する（`gh` が使えない・失敗したときは検査不能として非 0 にし、通過扱いにしない）
- AC-3: 委託文に許可範囲外の絶対パスがあると非 0 終了し、該当パスを出力する
- AC-4: すべて満たすときだけ 0 終了する
- AC-5: AC-1〜AC-4 のテストがあり、各検査を壊すと対応するテストが落ちる（変異注入で確認）
- AC-6: dispatch-template.md の制約表に 2 行が追記され、スクリプトの使い方を参照している

## Non-goals

- 既存の派遣手順の書き換え
- 並行セッションの検知の完全性（open PR と worktree の状態から分かる範囲だけを扱う）

## Notes from Refinement

- Issue 本文以外の議論なし。発生元: TASK-1623（#1623）の C-3 記録・exec の派遣（2026-11-27）
- 関連: `docs/ai/subagent-delegation/README.md`（サブエージェント委譲プロトコル）

## Estimation Evidence

### Risks

- 絶対パス抽出の偽陽性・偽陰性（URL・コード片・`~` 展開等）
- `gh` 依存部のテストで実 GitHub に依存すると CI が flake する
- テストが「検査を壊しても通る」素通りになる（P-7 / P-4 違反）

### Unknowns

- 許可パスの指定方法（引数で渡すか、既定値を持つか）→ plan の Q-001 で扱う
- TASK 番号照合の境界（`TASK-1673` と `TASK-16730` 等）→ plan の Q-002 で扱う

### Assumptions

- 実行環境は POSIX sh（`/bin/sh`）・git・（PR 検査時のみ）`gh`
- 上流リポジトリでの利用を主とし、plugin 配布物への同梱は範囲外（Issue に記載なし）
