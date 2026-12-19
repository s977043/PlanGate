# TASK-1681 INDEX

> 最終更新: 2026-12-19 JST

## チケット概要

Issue #1681: plugin の会話承認・status 記録のみで exec へ進む欠陥の回帰防止。#1646 と分離。

## 現在のフェーズ

C-1 再検証 WARN（22 PASS、1 WARN、2 N/A）。独立 C-2 で4件を反映し両担当が再確認済み。Q1〜5 は Human 判断待ち。C-3 未発行、実装未着手。

## 次のアクション

Q1〜5 の判断 → 変更時は再レビュー → Human C-3。実装・HO 適用・実モデル検証は未着手。

## ファイルマップ

| ファイル | 内容 |
| --- | --- |
| pbi-input.md | 要件・根拠・スコープ |
| plan.md | 計画案・制約・Human 境界 |
| todo.md | C-3 後の作業と依存 |
| test-cases.md | R/L/P/D/M 回帰ケース |
| review-self.md | 初回指摘の再検証 |
| review-external.md | 独立2レーンの結果・再確認 |
| status.md | 状態・実測・未完了 |
| current-state.md | 次の行動 |
| evidence/baseline.md | 固定 main と隔離検証 |
| decision-log.jsonl | 提案判断履歴 |

## 変更ファイル一覧

今回の差分は docs/working/TASK-1681/ 配下の計画・証跡のみ。runtime / tests / settings / approvals の変更なし。
