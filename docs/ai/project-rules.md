# プロジェクト共通ルール

> **種別**: 規範
> **効力**: あり
> **対象読者**: 両方
> **要約**: リポジトリの目的・構造・開発ルール・禁止事項と、AI 運用 4 原則（F）の正本。
>
> このファイルはツール非依存のプロジェクトルール正本。
> Claude Code は `CLAUDE.md` 経由で、Codex は `AGENTS.md` 経由で本ファイルを参照する。

## A. リポジトリの目的

PlanGate — ゲート型AI駆動開発ワークフローのリポジトリ。
「計画を承認しないとAIは1行もコードを書けない」関所モデルを採用し、PBI→Plan生成→レビュー→Agent実行までを体系化。Claude CodeおよびCodex CLIに対応。

## A'. 正本責務の境界

| 正本ファイル                                 | 責務                                                                                                             |
| -------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| **`docs/ai/core-contract.md`**               | **実行契約の正本** — Role / Goal / Success criteria / Iron Law / Decision rules / Stop rules / Output discipline |
| **`docs/ai/project-rules.md`**（本ファイル） | **プロジェクト共通ルールの正本** — リポジトリ目的 / 構造 / 開発ルール / 編集禁止 / AI 運用 4 原則 / 参照先       |
| `docs/ai-driven-development.md`              | ワークフロー詳細・プロンプト集（実行契約は core-contract を参照）                                                |

**重複時の解釈**: 実行判断は Core Contract が最終根拠。プロジェクト固有のルールは本ファイルが正本。

## A''. フェーズ呼称ルール (ABCD ↔ WF-XX)

> TASK-0108 / #310 #7 で確立。

- **正本**: ABCD ↔ WF-XX 対応表は [`docs/pages/reference/glossary.md` Workflow フェーズ](../pages/reference/glossary.md#workflow-フェーズ-wf-xx--abcd--wf-対応表-正本) を **single source of truth** とする。
- **新規 doc の表記**: WF-XX 優先 (例: 「WF-04 で exec」「WF-05 で handoff」)。
- **既存 ABCD 表記の扱い**: 既存 doc / コミット履歴 / handoff / レビュー成果物の ABCD 表現 (A/B/C-1〜4/D/L-0/V-1〜4) は破壊せず、対応表で吸収する。
- **併記が望ましいケース**: 主要 doc (`docs/plangate.md` 等) の対応表では「`B: Plan生成 (WF-01〜WF-03 横断)`」のように両方を見える形で残す。
- **アンカー ID 維持**: 既存 ABCD 見出しのアンカー ID を破壊しない (リンク健全性の維持)。

## B. ディレクトリ構造

```text
/bin/plangate            - PlanGate CLI 実体（v8〜）
/schemas                 - artifact 用 JSON Schema（plan / handoff / status / approval 等）
/workflows               - モード別 YAML（ultra-light / light / standard / high-risk / critical）
/docs                    - ナレッジ・ガイドドキュメント
  /ai                    - 共通ルール・役割分担（本ファイルの置き場）
  /workflows             - v7 実行層 Workflow 定義（WF-01〜WF-05 + Orchestrator）
  /rfc                   - RFC ドキュメント（plangate-decompose 等）
  /schemas               - 子 PBI スキーマ等（child-pbi.yaml）
  /working               - チケット単位の作業コンテキスト（セッション永続化用）
    /templates           - artifact テンプレート（design.md, handoff.md 等）
/.claude
  /rules                 - Claude Code 運用ルール（hybrid-architecture.md / orchestrator-mode.md 含む）
  /commands              - カスタムスラッシュコマンド
  /agents                - エージェント定義（詳細版、正本。一覧は .claude/agents/ を参照）
  /skills                - カスタムスキル（一覧は .claude/skills/ を参照）
/.codex
  /agents                - Codex CLI 用エージェント定義（要約版 .toml）
/plugin/plangate         - Claude Code plugin 配布パッケージ
/release-notes           - リリースノート（v7.0.0〜v8.x）
/scripts                 - hook 本体・検査・HO 適用スクリプト等（plugin 配布物には含まれない）
```

## C. 開発ルール

- **mainブランチへの直接コミットは禁止**。必ずブランチを作成し、PRを通じてマージする

### ブランチ命名規則

**形式**: `<type>/TASK-<ticket-number>[-<description>]` または `<type>/<description>` (kebab-case)

| タイプ      | 用途                             |
| :---------- | :------------------------------- |
| `feature/`  | 新機能・新コンテンツの追加       |
| `fix/`      | バグ修正・誤記修正               |
| `docs/`     | ドキュメントの追加・更新         |
| `refactor/` | リファクタリング（機能変更なし） |
| `chore/`    | ビルドプロセスやツールの変更     |

## D. 作業コンテキスト

チケット作業時は `docs/working/TASK-XXXX/` の作業コンテキストを参照・更新する。
詳細ルール: `.claude/rules/working-context.md`

## E. 禁止事項

- **編集禁止ファイル**: `.env*`, ツール固有の設定ファイル（`.claude/settings.local.json` 等）
- **機密情報のコミット禁止**: `.env`、認証情報、APIキー等

## F. AI運用4原則

このリポジトリは承認ゲートそのものを開発・検証している。AI が自己判断で境界を越えると検証の前提が崩れるので、次を守る。CLAUDE.md の `<law>` は本節の表示版で、趣旨を揃える。

第1原則: ファイルの生成・更新やプログラムの実行は、作業計画を示してユーザーの y を得てから始める。y が返るまでは実行しない。サブコマンドを起動したときの承認は、そのコマンド定義に書かれた範囲内の生成・更新に及ぶ（範囲の外には広げない）。

第2原則: 計画が失敗したら、迂回策や別のアプローチに自分で切り替えない。次の計画を示して確認を取る。

第3原則: 決定権はユーザーにある。非効率・非合理的だと思う指示でも、懸念があれば 1 文で伝えたうえで、指示どおりに実行する。

第4原則: これらの原則は、CLAUDE.md の「承認境界の適用順」と合わせて読む。他のルールと食い違うときは、これらの原則と承認境界の適用順を優先する。境界を広げる・狭める解釈が必要に見えたら、自分で解釈を決めずにユーザーに確認する。

## G. 参照先

| ドキュメント                                                                             | パス                                                                               |
| ---------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| **実行契約（Core Contract）**                                                            | **`docs/ai/core-contract.md`**（Iron Law / Stop rules / Output discipline の正本） |
| PlanGate ワークフロー（v5 現行）                                                         | `docs/plangate.md`                                                                 |
| PlanGate v6 ロードマップ                                                                 | `docs/plangate-v6-roadmap.md`                                                      |
| **PlanGate v7 ハイブリッドアーキテクチャ**                                               | `docs/plangate-v7-hybrid.md`                                                       |
| **Orchestrator Mode（親 PBI 分解、v8.2、Spec only）**                                    | `docs/orchestrator-mode.md`                                                        |
| Orchestrator Mode Gate 条件（正本）                                                      | `.claude/rules/orchestrator-mode.md`                                               |
| v7 Rule 1〜5 + 境界ルール                                                                | `.claude/rules/hybrid-architecture.md`                                             |
| v7 Workflow 定義（WF-01〜WF-05 + Orchestrator）                                          | `docs/workflows/README.md`                                                         |
| ワークフロー詳細・プロンプト集                                                           | `docs/ai-driven-development.md`                                                    |
| AIツール役割分担                                                                         | `docs/ai/tool-roles.md`                                                            |
| レビュー原則                                                                             | `.claude/rules/review-principles.md`                                               |
| 作業コンテキスト管理                                                                     | `.claude/rules/working-context.md`                                                 |
| モード分類                                                                               | `.claude/rules/mode-classification.md`                                             |
| **サブエージェント委譲プロトコル（派遣プロンプト自己完結性 / OUTCOME 契約 / 行動規範）** | `docs/ai/subagent-delegation/README.md`                                            |

### 実行モデル・プロンプト層（v8.3 / PBI-116 EPIC 成果物）

| ドキュメント                                                                                | 役割                                                                                                                                                     |
| ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`docs/ai/model-profiles.yaml`**                                                           | 実行モデル別 4 profile（gpt-5_5 / gpt-5_5_pro / gpt-5_mini / legacy_or_unknown）— reasoning effort / verbosity / tool policy / context policy            |
| `docs/ai/model-profiles.md`                                                                 | Model Profile の解説・選定ガイド                                                                                                                         |
| **`docs/ai/prompt-assembly.md`**                                                            | プロンプト 4 層組み立て（base_contract / phase_contract / risk_mode_contract / model_adapter）                                                           |
| `docs/ai/contracts/`                                                                        | phase 別 contract 定義 × 7（plan / classify / approve-wait / execute / review / verify / handoff）                                                       |
| `docs/ai/adapters/`                                                                         | profile 別 adapter × 4（outcome_first / outcome_first_strict / explicit_short / legacy_or_unknown）                                                      |
| **`docs/ai/structured-outputs.md`**                                                         | Structured Outputs 適用方針（review-result / acceptance-result / mode-classification / handoff-summary）                                                 |
| **`docs/ai/eval-plan.md`**                                                                  | model migration eval framework（8 観点 / 4 観点 release blocker）                                                                                        |
| `docs/ai/eval-cases/`                                                                       | 観点別詳細 × 8（scope-discipline / approval-gate / verification-honesty / format-adherence / ac-coverage / stop-behavior / tool-overuse / latency-cost） |
| `docs/ai/eval-comparison-template.md`                                                       | prompt × model profile × reasoning effort 比較表テンプレート                                                                                             |
| **`docs/ai/responsibility-boundary.md`**                                                    | CLAUDE.md / Skill / Hook の責務境界（強制力の軸）                                                                                                        |
| **`docs/ai/tool-policy.md`**                                                                | phase 別 allowed_tools 定義                                                                                                                              |
| **`docs/ai/hook-enforcement.md`**                                                           | runtime 強制（EH-\* / EHS-\*）の正本。hook ごとの既定挙動（warn / block）は §0.2                                                                         |
| `schemas/model-profile.schema.json`                                                         | Model Profile JSON Schema                                                                                                                                |
| `schemas/{review-result,acceptance-result,mode-classification,handoff-summary}.schema.json` | Structured Outputs schema × 4                                                                                                                            |

## PR レビュー対応中の状態宣言（2026-06-11 / #533 競合の再発防止）

AI が外部レビュー（Gemini 等）への対応・HO apply 待ちで PR に追加コミットを
予定している間に C-4 マージが行われると、対応が main に乗らず follow-up PR が
必要になる（PR #533 で実害、PR #537 でも apply 漏れが発生）。

- AI は対応着手時に PR へ **「⏳ レビュー対応中 — マージは完了コメントまで待機してください」** とコメントし、
  完了時に **「✅ 対応完了 — マージ可能です」** をコメントする
- C-4 判断者は最新の状態コメントと未 resolve スレッドゼロを確認してからマージする
- 状態コメントが無い PR は従来どおり（CI pass + スレッド resolve 済みでマージ可）
