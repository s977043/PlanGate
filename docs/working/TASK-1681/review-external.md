# TASK-1681 外部AIレビュー（未実施）

> 2026-12-08 JST。WARN（外部レビュー未実施を明示）。独立レビュー済みとは扱わない。

## 外部レビュー実行可否

| 項目 | 内容 |
| --- | --- |
| 実行状態 | unavailable |
| 実行不可の理由 | この調査環境では独立 Codex / Claude レビュアーを起動できない |
| 代替レビュー観点 | 同一担当による予備セルフレビュー（review-self.md） |
| 未充足リスク | major: gate の到達性、#1646 との境界、negative oracle の十分性 |

## 独立レビューの依頼内容

- Security: conversation/status/CLI error/unknown kind/direct/resume の bypass、C-3' の HEAD・artifact 束縛、HO 逸脱の確認。
- QA: 本来落ちる変更前の RED、正例、fixture 汚染・timeout の区別、#1646 の個別集計、mutation の検出力。
- Distribution / UX: CLI-only と plugin-only の責務、Human 発行案内、正本と配布差分、#1689 との競合。

各 reviewer は根拠と severity を報告し、採否は担当者・Human が判断する。外部レビューの PASS / C-2 marker は未発行。実装開始可否の最終判断は行っていない。


## 2026-12-19 JST 独立 C-2（最新）

実行状態 executed。対象 2402ff1 の計画3文書、PBI。会話履歴を引き継がない Codex 2セッション。異種モデル間の比較や第三者の GitHub Approve は行っていない。上記 unavailable は12月8日の履歴。

| review_id | lane | severity | 指摘と採用理由 | reflected_in | status |
|---|---|---|---|---|---|
| R-001 | 設計妥当性 | High | CLI 不在時の実挙動が静的検査だけでは不明。R05 に対し hash・TASK・成果物の単一変異を追加 | test-cases.md R15〜17、todo.md H-03 | 反映・再確認済 |
| R-002 | 設計妥当性 | High | CLI 限定 D04 は plugin 降格を検出しない。入口と実挙動に対照を追加 | test-cases.md R14/R18、todo.md T-03/H-03 | 反映・再確認済 |
| R-003 | 設計妥当性 | Medium | #1646 既知不一致を待機と再計画に二重分類。解消後 T-01 から再照合 | plan.md Replan Triggers、todo.md T-02 | 反映・再確認済 |
| R-004 | コードベース整合 | High | main 73d7128 の bin/plangate cmd_exec は codex で案内のみ。runner 到達を要求せず rc、イベント増分、案内、起動0を検査 | plan.md Verification Plan、test-cases.md 共通 fixture | 反映・再確認済 |

各担当が同一レーンの修正を再読し、設計3件、整合1件の解消を確認。採用判断は統合担当。計画上の未解消指摘0。R18 の省略根拠、#1646、実機・費用は未確認。Human 判断を代替しない。

再確認対象 SHA-256（UTF-8）
- plan.md 0ed8ec88de54eb6969380858edbc29b91718b4a4b21ecd4c97c7b06d7f601875
- todo.md e16a50c91f436b41476f962a86b61d409707a66d06e7df15206b27dc760126c2
- test-cases.md ef5c96eaf3477bc99ea9ded8c5e56600a8081e0c60293c19fd679a3ba1332cbd
