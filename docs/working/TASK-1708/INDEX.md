# INDEX: TASK-1708

- Issue: #1708 release-prep.sh が空の Unreleased 節を検出できない
- Mode: light
- 現在フェーズ: C-3 待ち
- C-1: PASS（[`review-self.md`](./review-self.md)）
- 次のアクション: Human が plan を確認し `approvals/c3.json` を発行 → exec（todo.md T-1〜）
- c3.json: 未発行

## ファイルマップ

| ファイル | 内容 |
|---------|------|
| [`pbi-input.md`](./pbi-input.md) | 背景・AC |
| [`plan.md`](./plan.md) | 方針・正規表現候補の実測・Stop / Replan |
| [`todo.md`](./todo.md) | タスク |
| [`test-cases.md`](./test-cases.md) | TC-01〜03 |
| [`status.md`](./status.md) | フェーズ履歴 |
| [`decision-log.jsonl`](./decision-log.jsonl) | 判断履歴 |

## 変更予定ファイル（exec）

- `scripts/release-prep.sh`
- `tests/extras/ta-124-release-prep-empty-unreleased.sh`（新規）
