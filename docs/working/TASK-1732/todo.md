# EXECUTION TODO: TASK-1732（改訂 3）

> 入力: [`plan.md`](./plan.md) / [`test-cases.md`](./test-cases.md) / [`review-external.md`](./review-external.md)

## 🤖 Agent タスク

### 計画レビュー（C-3 前）

- [x] T-0 RR review-team（改訂 3 の計画）。critical / major = 0 になってから H-1 を頼む（owner: agent / depends_on: なし / rollback: 不要）🚩

### 準備

- [ ] T-1 c3.json が APPROVED で、`plan_hash` が現在の plan.md の sha256 と一致することを確認。main が先行していれば `git merge --no-edit origin/main` で取り込む（owner: agent / depends_on: H-1 / rollback: 不要）🚩
- [ ] T-1b 変更前の版で TC スクリプトを実行し、TC-01 / TC-03 が FAIL、TC-02 が PASS であることを確認。test-cases の陰性対照 3 版で TC-01 が FAIL することも確認。`git fetch origin` の後に実行する（owner: agent / depends_on: T-1 / rollback: 不要）🚩
- [ ] T-2 実測表の全行（12 区分）を clone の外で取り直し、plan の表と照合（TC-02 が兼ねる）（owner: agent / depends_on: T-1 / rollback: 不要）🚩 全行一致

### 実装

- [ ] T-3 `docs/ai/ai-loop-v2/preview-try.md` の「変種を試す」に、plan の箇条書きを追加（既存行は変えない）（owner: agent / depends_on: T-1b, T-2 / rollback: `git checkout -- docs/ai/ai-loop-v2/preview-try.md`）
- [ ] T-4 名指しで `git add` し、ローカル commit（owner: agent / depends_on: T-3 / rollback: `git revert <commit>`）🚩 TASK 文書以外は `preview-try.md` 1 件

### 検証

- [ ] T-5 TC-01〜03（TC スクリプト）と TC-04（ta-123）を実行。rc とログを repo の外に残す（owner: agent / depends_on: T-4 / rollback: 不要）🚩 全 PASS
- [ ] T-6 V-3: RR review-team（`git diff origin/main...HEAD`）。結果を `review-external.md` に R-NNN で追記し、critical / major は直して commit、T-5 からやり直す（owner: agent / depends_on: T-5 / rollback: 不要）🚩 critical / major = 0
- [ ] T-7 RR QA: 最終 commit で TC スクリプトを実行し直してから監査（`review-qa-only`、`--map` は plan のとおり、出力は repo の外）（owner: agent / depends_on: T-6 / rollback: 不要）🚩 `accepted: true`・`dirty: false`

### 完了

- [ ] T-8 status.md / handoff.md / INDEX.md 更新（R-012 を V2 候補に書く）、名指し `git add`、commit、push、PR 作成（本文 `Refs #1732` のみ）。CI は `gh pr checks` で全チェックの成功を確認（owner: agent / depends_on: T-7 / rollback: PR close）

## 👤 Human タスク

- [ ] H-1 C-3: 改訂 3 の plan.md / todo.md / test-cases.md を確認し（前回承認からの差分は `git diff 4b00ab1a -- docs/working/TASK-1732/` で見られる）、plan の Questions にある AC-1 / AC-3 の扱いを判断したうえで、`bin/plangate approve TASK-1732 --force` で承認し直す（改訂前の plan への承認記録が残っているため `--force` が要る）（owner: human / depends_on: T-0）
- [ ] H-2 C-4: PR レビュー・merge（owner: human / depends_on: T-8）

## ⚠️ 依存関係

- T-1 以降のすべての Agent タスクは H-1（C-3 APPROVED）に依存する
- H-2 は T-8 の CI 緑に依存する
