# EXECUTION TODO: TASK-1732

> 入力: [`plan.md`](./plan.md) / [`test-cases.md`](./test-cases.md)

## 🤖 Agent タスク

### 準備

- [ ] T-1 c3.json が APPROVED で、`plan_hash` が現在の plan.md の sha256 と一致することを確認（owner: agent / depends_on: H-1 / rollback: 不要）🚩
- [ ] T-2 実測: fixture の写し 3 通り（(i) 必須 Verifier を unavailable、(ii) `decision_made` / `progress_assessed` を除去、(iii) 両方）を scratchpad で clone 外 `TMPDIR` で実行し、rc と `=>` 行を `evidence/verification/` に記録（owner: agent / depends_on: T-1 / rollback: 不要）🚩 (ii) の受理可否で節 A-4 の書き方を確定

### 実装

- [ ] T-3 `docs/ai/ai-loop-v2/preview-try.md` に `## 自分のタスクで試す` 節を追加（今できること / 手で真似ること / Verifier 表テンプレート / fixture を書いて流す）（owner: agent / depends_on: T-2 / rollback: `git checkout -- docs/ai/ai-loop-v2/preview-try.md`）
- [ ] T-4 `docs/ai/ai-loop/README.md` に上流 `preview-try.md` への 1 行リンクを追加（owner: agent / depends_on: T-1 / rollback: `git checkout -- docs/ai/ai-loop/README.md`）
- [ ] T-5 `sh scripts/sync-plugin-plangate.sh` を実行し、差分が `plugin/plangate/skills/ai-loop-cycle/references/README.md` だけであることを確認（owner: agent / depends_on: T-4 / rollback: `git checkout -- plugin/plangate`）🚩

### 検証

- [ ] T-6 TC-01〜TC-07 を実行（owner: agent / depends_on: T-3, T-5 / rollback: 不要）🚩 全 PASS
- [ ] T-7 V-3: 別エージェントによる差分レビュー（owner: agent / depends_on: T-6 / rollback: 不要）

### 完了

- [ ] T-8 status.md / handoff.md / INDEX.md 更新、名指し `git add`、commit（`Co-Authored-By`）、push、PR 作成（本文 `Refs #1732` のみ）、`user.login` 確認、`gh run watch --exit-status`（owner: agent / depends_on: T-7 / rollback: PR close）

## 👤 Human タスク

- [ ] H-1 C-3: plan.md / todo.md / test-cases.md を確認し、Q-1〜Q-3 に回答のうえ `bin/plangate approve TASK-1732`（owner: human）
- [ ] H-2 C-4: PR レビュー・merge（owner: human / depends_on: T-8）

## ⚠️ 依存関係

- T-1 以降のすべての Agent タスクは H-1（C-3 APPROVED）に依存する
- H-2 は T-8 の CI 緑に依存する
