# TASK-1673 EXECUTION TODO

> 生成日: 2026-11-30
> Mode: high-risk（実装タスクは `rollback:` 必須）

## 🤖 Agent タスク

### 準備フェーズ

- [ ] T-01 🚩 Scope / AC-1〜AC-6 を再掲し、変更ファイルを plan の 3 ファイル + working context に固定する [Owner: agent] depends_on: C-3 / 完了条件: status.md に固定範囲を記録 / rollback: 不要
- [ ] T-02 🚩 `env | grep PLANGATE_` で `PLANGATE_HOOK_TASK=TASK-1673` を実測し、`git rev-parse HEAD` と `origin/main` の差を記録する [Owner: agent] depends_on: T-01 / 完了条件: 実測値を status.md に記録 / rollback: 不要
- [ ] T-03 🚩 `scripts/check-git-add-scope.sh`・`tests/extras/ta-119-eh3-plan-create.sh`・`tests/extras/_extra-contract.sh` を読み、引数・出力・bootstrap の型を確定する [Owner: agent] depends_on: T-02 / 完了条件: 差分なしを status.md に記録 / rollback: 不要

### 実装フェーズ（TDD: RED → GREEN → REFACTOR）

- [ ] T-04 🚩 TA-120 の bootstrap（ta-119 型）・sandbox 生成・fake gh（ta-17 型。引数と cwd を記録）・gh だけを除いた symlink bin を書く。trap 不使用・`register_cleanup`・開始時の冪等掃除・`rc=0; out=$(...) || rc=$?` 書法 [Owner: agent] depends_on: T-03 / 完了条件: `sh tests/extras/ta-120-dispatch-preflight.sh` が standalone で起動する / rollback: `git rm tests/extras/ta-120-dispatch-preflight.sh`
- [ ] T-05 🚩 TC-01〜TC-06（AC-1）を書き RED を確認 [Owner: agent] depends_on: T-04 / 完了条件: スクリプト不在で該当 TC が FAIL / rollback: 当該 TC 削除
- [ ] T-06 🚩 TC-07〜TC-12（AC-2）を書き RED を確認 [Owner: agent] depends_on: T-04 / 完了条件: 同上 / rollback: 当該 TC 削除
- [ ] T-07 🚩 TC-13〜TC-19・TC-23・TC-24（AC-3）を書き RED を確認 [Owner: agent] depends_on: T-04 / 完了条件: 同上 / rollback: 当該 TC 削除
- [ ] T-08 🚩 TC-20〜TC-22（AC-4 / AC-6）を書き RED を確認 [Owner: agent] depends_on: T-04 / 完了条件: 同上 / rollback: 当該 TC 削除
- [ ] T-09 🚩 `scripts/check-dispatch-preflight.sh` の引数解析・`--help`・ヘッダ（Exit codes）を実装 [Owner: agent] depends_on: T-08 / 完了条件: TC-21 GREEN / rollback: `git rm scripts/check-dispatch-preflight.sh`
- [ ] T-10 🚩 検査 1（worktree・字句正規化）を実装 [Owner: agent] depends_on: T-09 / 完了条件: TC-01〜TC-06 GREEN / rollback: 当該関数を revert
- [ ] T-11 🚩 検査 2（open PR。worktree を cwd に `gh ... </dev/null`・limit 201）を実装 [Owner: agent] depends_on: T-09 / 完了条件: TC-07〜TC-12 GREEN / rollback: 当該関数を revert
- [ ] T-12 🚩 検査 3（抽出・開き引用符規則・スキーム規則・字句正規化・コマンドパス除外〔正規化後・定数・別関数〕・空ルート検出）を plan の判定順序どおりに実装 [Owner: agent] depends_on: T-09 / 完了条件: TC-13〜TC-19・TC-23・TC-24 GREEN / rollback: 当該関数を revert
- [ ] T-13 🚩 違反集約と rc 決定（2 優先）を実装し、冒頭コメントに残存脅威モデルを書く [Owner: agent] depends_on: T-10, T-11, T-12 / 完了条件: TC-20 GREEN・全 TC GREEN / rollback: 当該関数を revert
- [ ] T-14 🚩 dispatch-template.md 要素 6 の制約表に 2 行追記 [Owner: agent] depends_on: T-13 / 完了条件: TC-22 GREEN・既存行の変更 0 / rollback: `git checkout origin/main -- docs/ai/subagent-delegation/dispatch-template.md`（自分の変更のみの場合に限る）

### 検証フェーズ

- [ ] T-15 🚩 `sh tests/run-tests.sh` を実行し全体 PASS・回帰なしを記録 [Owner: agent] depends_on: T-14 / 完了条件: `evidence/test-runs/` にログ / rollback: 不要
- [ ] T-16 🚩 新規 2 ファイルに `shellcheck -S error`（テストは `-s sh`）で findings 0。commit 後に `sh scripts/lint-shell.sh --list` で対象入りを確認 [Owner: agent] depends_on: T-15 / 完了条件: ログ保存 / rollback: 不要
- [ ] T-17 🚩 変異注入 M1〜M12 を mktemp 複製で実施（AC-5）[Owner: agent] depends_on: T-15 / 完了条件: `evidence/test-runs/mutation.md` に各変異で対応 TC FAIL の実測 / rollback: 不要
- [ ] T-18 🚩 実 gh で本 worktree に対し 1 回実行（実環境 1 周）[Owner: agent] depends_on: T-15 / 完了条件: `evidence/verification/real-run.md` / rollback: 不要
- [ ] T-19 🚩 AC-1〜AC-6 を test-cases.md と突合 [Owner: agent] depends_on: T-16, T-17, T-18 / 完了条件: 全 AC に PASS 根拠 / rollback: 不要

### 完了フェーズ

- [ ] T-20 🚩 明示パスで stage してコミット（`Refs #1673`）[Owner: agent] depends_on: T-19 / 完了条件: `git diff --cached --stat` が想定ファイルのみ / rollback: `git reset --soft HEAD^`
- [ ] T-21 🚩 status.md / current-state.md / INDEX.md / handoff.md を更新 [Owner: agent] depends_on: T-20 / 完了条件: 現在フェーズの整合 / rollback: 不要

> 注: L-0〜V-4, PR 作成は workflow-conductor が自動制御するため、todo.md には含めない。

## 👤 Human タスク

- [ ] C-3: Plan / ToDo / Test Cases の人間レビュー（exec 前ゲート。high-risk のため autonomous APPROVE 不可）。Q-001〜Q-006 は 2026-11-30 回答済み、Q-007〜Q-009 の回答 [Owner: human]
- [ ] C-3: `bin/plangate approve`（c3.json 発行）[Owner: human]
- [ ] C-4: PR レビュー・merge [Owner: human]

## ⚠️ 依存関係

- Agent 実装（T-01 以降）→ Human C-3 承認（APPROVED c3.json）後に開始
- PR merge → Human C-4
