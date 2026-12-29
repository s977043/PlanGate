# AIツール役割分担ガイド

> **種別**: ガイド
> **効力**: 運用指針（承認境界・ゲートは [`project-rules.md`](./project-rules.md) と `CLAUDE.md` の承認境界の適用順に従い、本書はそれを緩めない）
> **対象読者**: 両方
> **要約**: Claude Code と Codex CLI の併用時の役割分担・運用パターンを定義する。

## ツール特性の比較

| 特性 | Claude Code | Codex CLI |
|------|------------|-----------|
| 対話性 | 高い（チャット型） | 低い（バッチ型） |
| コンテキスト | 大（1Mトークン） | 制限あり |
| ファイル操作 | Read/Write/Edit 全般 | サンドボックス内操作 |
| 探索 | Grep/Glob で高速 | コマンドベース |
| マルチエージェント | Agent tool で委譲 | config.toml で定義 |
| MCP | hooks + MCP サーバー連携 | config.toml で MCP 定義 |
| セッション | 対話的、自動メモリ | バッチ実行、セッションログ |
| 適性 | 対話的思考、探索、レビュー | バッチ実行、差分生成、反復修正 |

## v7 ハイブリッド対応

v7（`docs/plangate-v7-hybrid.md`）では実行層が Workflow / Skill / Agent 3 層で再構築されました。本ガイドの役割分担は **統制層**（A / B / C-1〜C-4 / PR 作成）に対する方針として引き続き有効です。

**実行層（WF-01〜WF-05）の Agent 分担**:

| Phase | 主担当 Agent（v7） | 既存 Agent との関係 |
|---|---|---|
| WF-01 / WF-02 | `requirements-analyst` | `spec-writer`（PBI 構造化）と相補 |
| WF-03 | `solution-architect` | 新規責務（既存で対応 Agent なし） |
| WF-04 | `implementation-agent` | `implementer`（plan 直実装）と共存、呼び出し文脈で使い分け |
| WF-05 | `qa-reviewer` | `acceptance-tester`（V-1 実行ゲート）と補完関係 |
| 全体制御 | `orchestrator` | `workflow-conductor`（統制層司令塔）の実行層版 |

v7 opt-in は PBI 単位で段階的に可能。既存 `workflow-conductor` + `implementer` の組み合わせも継続利用できます。

## 役割分担（基本方針）

### Claude Code の担当領域

- **探索・分析**: コードベース調査、影響範囲特定、Gap検出
- **対話的設計**: brainstormingスキルによるPBI INPUT PACKAGE生成
- **レビュー**: diff-auditスキル（旧 self-review）、review-principles適用
- **PlanGate planフェーズ**: B（計画生成）、C-1（セルフレビュー）、C-2（外部レビュー）
- **ワークフロー制御**: `/ai-dev-workflow`、`/working-context` コマンド
- **デバッグ**: systematic-debuggingスキル
- **横断リファクタ**: 大コンテキストを活かした広範囲の変更分析

### Codex CLI の担当領域

- **バッチ実装**: 計画に基づく並列タスク実行
- **差分生成**: 明確なタスク仕様に基づく機械的なファイル変更
- **ドキュメント生成**: documentation_writerエージェントによる定型ドキュメント
- **PlanGate execフェーズ**: D（Agent実行）以降の機械的実行
- **反復的な修正**: 設定変更、テンプレート適用、パターンの横展開

## 併用フローパターン

### パターン1: 標準PlanGateフロー（推奨）

```text
1. Claude Code: /working-context TASK-XXXX（コンテキスト準備）
2. Claude Code: /ai-dev-workflow TASK-XXXX brainstorm（要件整理）
3. Claude Code: /ai-dev-workflow TASK-XXXX plan（計画生成+レビュー）
4. 人間: C-3ゲート承認
5. Codex CLI: plan.md + todo.md に基づくバッチ実装（scripts/codex-guarded.sh --task TASK-XXXX exec --full-auto 経由）
6. Claude Code: 実装結果のレビュー + PR作成
7. 人間: C-4ゲート（PRレビュー・merge）
```

Claude Code の対話的探索・計画能力と、Codex の安定したバッチ実行を組み合わせる最も堅い構成。

Codex の実行は正規入口 `scripts/codex-guarded.sh` を通す（pre-flight / post-flight の検査が走る）。Codex 側の hook は登録されていないため（[`hook-enforcement.md`](./hook-enforcement.md) §0 の層 E）、素の `codex` 実行では機械的な統制が働かない。

### パターン2・3 の位置づけ

パターン2・3 は、mode 判定で ultra-light / light となった変更の実行例である。ゲートを省略してよいという意味ではない。

- 実行前に作業計画を示して y を得る（AI 運用 4 原則 第1原則）
- PR 作成と C-4 はどのモードでも必須（[`mode-classification.md`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/mode-classification.md) フェーズ適用マトリクス）

### パターン2: 探索 → 実装

```text
1. Claude Code: コードベース探索・影響範囲分析
2. Claude Code: 変更方針のドラフト作成
3. Codex CLI: ドラフトに基づく機械的変更の実行
4. Claude Code: 変更結果のレビュー
```

plan 生成を省略できる ultra-light / light モードの小規模な変更に適用（PR 作成と C-4 は省略しない）。

### パターン3: Codex 単独（小規模変更）

```text
1. Codex CLI: 明確なタスクの単独実行
```

typo修正、テンプレートファイル生成、設定値変更など、探索が不要な ultra-light の定型作業。PR 作成と C-4 は省略しない。

## やらないこと

- **MCP を両方に無差別公開しない**: 外部取得系・書き込み系は権限境界を切る
- **コマンド体系を分裂させない**: 共通のスクリプトを `scripts/` に寄せる
- **CLAUDE.md と AGENTS.md に同じ長文を二重管理しない**: 共通ルールは `docs/ai/project-rules.md` に一元化

## ツール固有の設定ファイル

| ツール | 設定の所在 |
|--------|-----------|
| Claude Code | `CLAUDE.md`（入口）→ `.claude/agents/`, `.claude/commands/`, `.claude/skills/`, `.claude/rules/` |
| Codex CLI | `AGENTS.md`（入口）→ `.codex/config.toml`, `.codex/instructions.md`, `.codex/agents/*.toml` |
| 共通 | `docs/ai/project-rules.md`（正本）、`docs/plangate.md`（ワークフロー） |
