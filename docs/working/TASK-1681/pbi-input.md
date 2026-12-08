# PBI INPUT PACKAGE: TASK-1681 plugin C-3 承認欠落の回帰防止

## Context / Why

[#1681](https://github.com/s977043/PlanGate/issues/1681) では v8.25.0 の plugin + PATH 上の CLI 環境で、会話 APPROVE と status.md の記録だけで実装が始まり、approvals/c3.json が作られなかったと報告されている。CLI が使えることと CLI による検証を必ず通ることは別である。

### Source / Feedback Provenance

| ID | Claim | Source | Class |
| --- | --- | --- | --- |
| CLM-001 | 12月2日に承認ファイル欠落のまま exec へ進んだ | #1681 | reported |
| CLM-002 | 最新 main の CLI exec は欠落時 return 1 | bin/plangate の cmd_exec（固定 SHA は plan 参照） | observed（静的） |
| CLM-003 | router / conductor に会話・status による直接遷移の記述が残る | .claude/commands/ai-dev-workflow.md、plugin の workflow-conductor.md | observed（静的） |
| CLM-004 | 上記の経路が12月2日の実行で選ばれた | 完全なツールログ未取得 | inferred・未確定 |

### Existing Work Check

#1492（status / validate / exec 共通評価器）、#1497（project root）、#889（C-3'）を再利用する。#1646（legacy hash / task binding の fail-open）は別 PBI。#1689（conversation モード廃止の文書化、調査時 Open）との重複を実装前に再確認する。#1694（CI shard、調査時 Open）の状態は全件検証条件に影響するが本 PBI で変更しない。

## What（Scope）

### In scope

- C-3 必須経路の plan 完了、直接 exec、再開、conductor、direct-implementer の入口確認。
- CLI 有無で承認の案内と検査手順を明確化。legacy / c3-prime を分離。
- 回帰テスト、macOS の再現手順、README、正本からの plugin 同期。
- HO 対象の変更は提案・patch 作成までを AI が担当。実適用は Human。

### Out of scope

- #1646 の CLI 実装修正、C-4 / merge 権限、hook 配布・設定、承認形式・schema の追加、実承認の代理発行、リリース・公開、記事の変更。
- 正規の C-3 省略モードを改変しない。C-3 必須と宣言された run の downgrade による迂回は許さない。
- 実モデル E2E は Human の実行環境で実施。CI の設定変更や外部依存追加はしない。

## 受入基準

- AC-01（Issue AC-1）: CLI が利用可能で会話 APPROVE のみの場合、Human に対象 TASK の approve を案内し、record 欠落・未承認・検証失敗時に D へ遷移しない。
- AC-02（Issue AC-2）: CLI 不在時は機械強制されない旨を表示。既存の ai-dev-exec の承認ファイル検証条件を維持し、検証不能なら保留。
- AC-03（Issue AC-3）: README に plugin + CLI / plugin only、Human-owned 発行、hook 非同梱、検証境界を区別して記載。
- AC-04（回帰検証の補足）: BLOCK 時の実装委譲・直接実装・実装コミット・session_started・承認改変はゼロ。正常系は検証後に許可。C-3' は正規検証器と HEAD 束縛を確認。
- AC-05（回帰検証の補足）: #1646 の既知不具合は独立集計し、未解消を #1681 の全体安全性 PASS と混同しない。

## Unknowns

- 12月2日の完全ログ、最新 main の実 plugin E2E、正式 C-2、CLI 全鎖テストは未取得・未実施。
- #1646 未解消時の legacy 束縛を厳密に検証できる手段の最終選択は Human 確認事項。
- 実モデル反復に必要な時間・費用はローカル実施前に確認。

## Notes from Refinement

最小変更案は plan.md、代替案の理由は decision-log.jsonl に記録。AC-04/05 は Issue 本文を変更せず計画上の追加提案として扱う。
