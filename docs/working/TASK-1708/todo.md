# EXECUTION TODO: TASK-1708

## 👤 Human

- [ ] H-1 C-3: plan を確認し `approvals/c3.json` を発行（exec の前提）
- [ ] H-2 C-4: PR レビュー・merge

## 🤖 Agent（C-3 後）

- [ ] T-1 準備: ta-124 の番号が空いていることを再確認（main / open PR）— rollback: 不要
- [ ] T-2 実装（テスト先行）: `tests/extras/ta-124-release-prep-empty-unreleased.sh` を作成（TC-01〜03）— depends_on: T-1 — rollback: ファイル削除
- [ ] T-3 検証 🚩: 変更前の `release-prep.sh` で ta-124 を実行し TC-01 FAIL を記録（AC-4）— depends_on: T-2 — rollback: 不要
- [ ] T-4 実装: `scripts/release-prep.sh:120` の正規表現を差し替え — depends_on: T-3 — rollback: `git checkout -- scripts/release-prep.sh`
- [ ] T-5 検証 🚩: ta-124（standalone / harness 経路）と ta-117 が PASS — depends_on: T-4 — rollback: 不要
- [ ] T-6 完了: status.md / INDEX.md / handoff.md 更新 — depends_on: T-5 — rollback: 不要

## ⚠️ 依存

H-1 → T-1。T-6 → PR 作成 → H-2。
