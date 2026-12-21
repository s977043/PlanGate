# EXECUTION TODO: TASK-1732

> 入力: [`plan.md`](./plan.md) / [`test-cases.md`](./test-cases.md) / [`review-external.md`](./review-external.md)

## 🤖 Agent タスク

### 計画レビュー（C-3 前）

- [ ] T-0 RR review-team（計画）と、改訂 2 への再レビュー 1 回。critical / major = 0 になってから H-1 を頼む（owner: agent / depends_on: なし / rollback: 不要）🚩

### 準備

- [ ] T-1 c3.json が APPROVED で、`plan_hash` が現在の plan.md の sha256 と一致することを確認。PR #1689 の状態も確認し、merge 済みなら最新の main を取り込む（owner: agent / depends_on: H-1 / rollback: 不要）🚩
- [ ] T-1b 変更前の版で TC スクリプトを実行し、TC-01〜06 がすべて FAIL することを確認（owner: agent / depends_on: T-1 / rollback: 不要）🚩
- [ ] T-2 実測: plan Step 1 の 7 通りを clone の外で実行し、rc・最後の `decision_made` 行・`=>` 行を `evidence/verification/` に記録。ローカルの絶対パスは `<scratchpad>` に置き換える（owner: agent / depends_on: T-1 / rollback: 不要）🚩 plan の実測表と一致

### 実装

- [ ] T-3 `docs/ai/ai-loop-v2/preview-try.md` に `## 自分のタスクで試す` 節を追加（plan A-1〜A-5）（owner: agent / depends_on: T-1b, T-2 / rollback: `git checkout -- docs/ai/ai-loop-v2/preview-try.md`）
- [ ] T-4 `docs/ai/ai-loop/README.md` に上流 `preview-try.md` への 1 行リンクを追加（owner: agent / depends_on: T-1b / rollback: `git checkout -- docs/ai/ai-loop/README.md`）
- [ ] T-5 `sh scripts/sync-plugin-plangate.sh` を実行し、追跡ファイルの差分が `plugin/plangate/skills/ai-loop-cycle/references/README.md` だけであることを確認。ほかの差分が出たら、捨てずに止まって報告（owner: agent / depends_on: T-4 / rollback: `git checkout -- plugin/plangate/skills/ai-loop-cycle/references/README.md`）🚩
- [ ] T-5b 名指しで `git add` し、ローカル commit（push しない）（owner: agent / depends_on: T-3, T-5 / rollback: `git revert <commit>`）🚩 `git show --stat HEAD` に 3 ファイルがある

### 検証

- [ ] T-6 TC-01〜06 を TC スクリプトで、TC-07 を関係する回帰テスト 4 本で実行。開始時刻・rc・JUnit を repo の外に残す（owner: agent / depends_on: T-5b / rollback: 不要）🚩 全 PASS
- [ ] T-6b V-3: RR review-team（`git diff origin/main...HEAD`）。結果を `review-external.md` に R-NNN で追記し、critical / major は直して commit、T-6 からやり直す（owner: agent / depends_on: T-6 / rollback: 不要）🚩 critical / major = 0
- [ ] T-7 RR QA: T-6b までの変更をすべて commit し、最終 commit で T-6 の TC スクリプトを実行し直してから監査する（`review-qa-only`。`--started-at`・`--map`・`--exit-code` は plan のとおり）。出力は repo の外に書く（owner: agent / depends_on: T-6b / rollback: 不要）🚩 `accepted: true`・4 AC とも `status: PASS`・`dirty: false`。`UNVERIFIED` は設計どおり

### 完了

- [ ] T-8 status.md / handoff.md / INDEX.md 更新（R-012 を V2 候補に書く）、名指し `git add`、commit（`Co-Authored-By`）、push、PR 作成（本文 `Refs #1732` のみ）、`user.login` 確認。CI は各 run を `gh run watch <id> --exit-status` で待ち、最後に `gh pr checks` で全チェックの成功を確認（owner: agent / depends_on: T-7 / rollback: PR close）

## 👤 Human タスク

- [ ] H-1 C-3: 改訂 2 の plan.md / todo.md / test-cases.md を確認し、`bin/plangate approve TASK-1732 --force` で承認し直す。改訂前の plan への承認記録が残っているため `--force` が要り、古い記録は上書きされる（owner: human / depends_on: T-0）
- [ ] H-2 C-4: PR レビュー・merge（owner: human / depends_on: T-8）

## ⚠️ 依存関係

- T-1 以降のすべての Agent タスクは H-1（C-3 APPROVED）に依存する
- H-2 は T-8 の CI 緑に依存する
