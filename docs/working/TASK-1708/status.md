# STATUS: TASK-1708

## モード判定

light

## フェーズ履歴

| 日時 | フェーズ | 内容 |
|------|---------|------|
| 2026-12-15 16:45 | plan | pbi-input / plan / todo / test-cases 作成 |
| 2026-12-15 16:55 | C-1 | PASS（Plan 項目のみ） |
| 2026-12-15 16:56 | C-3 待ち | Human の c3.json 発行待ち |

## 全体構成

- ブランチ: `fix/release-prep-empty-unreleased`（PR 未作成）

## 残タスク

- [ ] C-3（Human）
- [ ] exec T-1〜T-6（todo.md）

## 計画からの変更点

なし

## 次回セッション用プロンプト

TASK-1708 の exec を進めてください。`approvals/c3.json` が APPROVED で plan_hash が `docs/working/TASK-1708/plan.md` と一致することを確認してから、todo.md T-1〜T-6 を順に行う。T-3 で変更前コードの TC-01 FAIL を記録すること。
