# INDEX: TASK-1708

- Issue: #1708 release-prep.sh が空の Unreleased 節を検出できない
- Mode: light
- 現在フェーズ: PR 作成済
- C-1: PASS（[`review-self.md`](./review-self.md)）
- V-1: PASS（[`handoff.md`](./handoff.md) §1）
- 次のアクション: CI 確認 → C-4（Human）
- c3.json: APPROVED（plan_hash 一致）

## ファイルマップ

| ファイル | 内容 |
|---------|------|
| [`pbi-input.md`](./pbi-input.md) | 背景・AC |
| [`plan.md`](./plan.md) | 方針・正規表現候補の実測・Stop / Replan |
| [`todo.md`](./todo.md) | タスク |
| [`test-cases.md`](./test-cases.md) | TC-01〜03 |
| [`status.md`](./status.md) | フェーズ履歴 |
| [`handoff.md`](./handoff.md) | 完了時の引き継ぎ |
| [`decision-log.jsonl`](./decision-log.jsonl) | 判断履歴 |

## 変更予定ファイル（exec）

- `scripts/release-prep.sh`
- `tests/extras/ta-124-release-prep-empty-unreleased.sh`（新規）
