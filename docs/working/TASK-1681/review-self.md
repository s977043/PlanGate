# TASK-1681 セルフレビュー（予備）

> 2026-12-08 JST。正式 C-1 全項目は未実施。暫定 WARN。独立レビューではない。

| 観点 | Finding | 対応 |
| --- | --- | --- |
| 安全境界 | command / conductor は HO、C-3 前に実装できない | plan-only、Human patch 適用 |
| 受入基準 | #1681 AC-1〜3 はマッピング済み | test-cases.md、補足 AC は提案 |
| root / CLI | PATH 存在は対象 root の証明でない | --project-root 明示、TA-112 |
| 検証の独立性 | CLI 欠落拒否は既に存在し、修正前 GREEN になりうる | plugin 入口の RED を別に要求 |
| 既知欠陥 | #1646 の4件が残る | 別集計、許容扱いせず BLOCK |
| C-3' | validate は HEAD を照合しない | P09、正規 verifier、preflight |
| 副作用 | CLI exec は session_started / runner あり | read-only と混同しない、隔離、番兵 |
| 配布 | 生成物のみ変更では sync drift | 正本→Human apply→正規 sync |
| 未確認 | macOS / full checkout / 正式 C-2 未実施 | readiness 保留、Human 判断 |

### 残タスク

正式 C-1 テンプレート全項目の照合、C-2 独立レビュー、実装ファイルの確定（test helper 追加の要否含む）、ローカルの E2E 実行条件、#1646 prerequisite の最終判断。PASS marker は発行しない。
