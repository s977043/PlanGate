# EXECUTION TODO: TASK-1733

> 入力: [`plan.md`](./plan.md) / [`test-cases.md`](./test-cases.md) / [`review-external.md`](./review-external.md)

## 👤 Human

- [x] H-1: C-3。plan の Q-1〜Q-3 を判断し、`bin/plangate approve TASK-1733` で承認する
- [ ] H-2: PR-1 の C-4 と merge（T-7 の前提）
- [ ] H-3: PR-2 の C-4 と merge（T-12 の前提）
- [ ] H-4: PR-3 の C-4 と merge

## 🤖 Agent

### 準備（depends_on: H-1）

- [x] T-1: `c3.json` の `plan_hash` が `plan.md` と一致することを確認。owner: agent / rollback: 不要
- [x] T-2: 変更前の `test_arbiter.py` の結果と、代表入力の裁定・理由を `--timestamp` を固定して保存。owner: agent / rollback: 不要 🚩 TC-05 の比較元

### PR-1（depends_on: T-2）

- [x] T-3: `.agents` と `.claude` の SKILL.md に開始時 TODO・PR 作成前チェック（Step 5.5 の後）・W チェックの 3 条件を追加し、チェックの中に証跡の形式（`head_sha:` と `verdict:` を 1 行ずつ）と、run 記録か PR 本文に残すことを書く。Step 5 の exit 0 の行に grader とチェックを足す。owner: agent / rollback: PR-1 を revert
- [x] T-4: `execution-runbook.md` §2 に参照を追加し、`phase0-migration.md` §2 に承認された例外の実例を追加。owner: agent / rollback: 同上
- [ ] T-5: `install-plangate-skills-to-codex.sh --force` と `sync-plugin-plangate.sh` で生成し、名指しで commit してから TC-01〜03・10・12 を実行。owner: agent / rollback: 同上 🚩 rubric・(6) の複製なし
- [ ] T-6: V-3 の後に PR-1 を作成し、CI を待つ。owner: agent / rollback: PR を close 🚩 merge は H-2

### PR-2（depends_on: H-2）

- [ ] T-7: 新しい `origin/main` から branch を作り、`declarations` のテストを先に追加。owner: agent / rollback: branch を破棄 🚩 変更前は FAIL
- [ ] T-8: `arbiter.py` を変更し `@v5` にする。record に `declarations` と `changed_files` を刻む。既存テストは `_base_input()` に有効な `declarations` を足し、record の期待値に 2 項目と `@v5` を反映。owner: agent / rollback: PR-2 を revert 🚩 TC-05 で裁定の変化を確認。既存テストの期待する `decision` と理由は変えない
- [ ] T-9: `decision-table.md`（§5 の record の項目と `target_sha` の説明を含む）・`lite-criteria.md`・runbook・SKILL.md 2 部（Step 1 の入力例と `declarations` の作り方）を更新。owner: agent / rollback: 同上
- [ ] T-10: T-5 と同じ手順で生成・commit し、敵対レビューを 2 ラウンド以上行って回避クラス台帳を残す。owner: agent / rollback: 同上 🚩 TC-04・05・08・10〜12・E01・E02 が PASS
- [ ] T-11: PR-2 を作成し、CI を待つ（`tests/run-tests.sh` の全体は CI の 2 シャードで確かめる）。owner: agent / rollback: PR を close 🚩 merge は H-3

### PR-3（depends_on: H-3）

- [ ] T-12: 新しい `origin/main` から branch を作り、`test_pre_pr_check.py`（`run_git` を差し替え）→ `pre_pr_check.py` → 実 git で確かめる TA（sh）の順で追加。2 つの `.py` に PG-SH-GUARD ヘッダを付ける。owner: agent / rollback: PR-3 を revert 🚩 条件を 1 つ外すと exit 2
- [ ] T-13: SKILL.md 2 部と runbook に実行方法と守れない範囲を書き、`sync-plugin-plangate.sh` の for ループと case の両方に新しい 2 ファイルを足して、T-5 と同じ手順で生成・commit。owner: agent / rollback: 同上 🚩 TC-06・07・09〜12・E03・E04 が PASS
- [ ] T-14: 敵対レビューを 2 ラウンド以上行い、PR-3 を作成して CI を待つ。owner: agent / rollback: PR を close 🚩 merge は H-4

### 完了

- [ ] T-15: PR-3 に `handoff.md` を含める。owner: agent / rollback: 不要

## ⚠️ 依存関係

- T-1 以降は H-1 の後。T-7 以降は H-2 の後、T-12 以降は H-3 の後（同じ SKILL.md を触るため）
- 社外非公開の名前が無いことを、各 commit の前に確認する
