# PlanGate

**AI駆動開発の品質を、計画からつくる。**

[![GitHub release](https://img.shields.io/github/v/release/s977043/plangate)](https://github.com/s977043/plangate/releases)
[![CI](https://github.com/s977043/plangate/actions/workflows/ci.yml/badge.svg)](https://github.com/s977043/plangate/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/s977043/plangate/badge)](https://securityscorecards.dev/viewer/?uri=github.com/s977043/plangate)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/13340/badge)](https://www.bestpractices.dev/projects/13340)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![English](https://img.shields.io/badge/lang-English-blue)](README_en.md)

PlanGate は、担当者と AI が実装前に「何を変えるか」「何を変えないか」「どう確かめるか」を決め、実装後にその条件を満たしたかを検証するための OSS です。計画や進捗、判断の根拠をファイルに残すので、作業を中断しても Claude Code と Codex の間で引き継げます。

承認付きの標準フローでは、必要な承認を得てから本番コードの実装に進みます。

[導入手順を見る](https://s977043.github.io/PlanGate/pages/guides/getting-started.html) · [導入済みの方は最初の計画を作る](https://s977043.github.io/PlanGate/pages/guides/first-plan.html) · [導入経路別の保護範囲（Hook Coverage）](https://s977043.github.io/PlanGate/pages/reference/hook-coverage.html)

## 最初の導入と撤去

検証用 Git プロジェクトのルートで、利用する CLI の手順だけを実行してください。Marketplace 版には承認を強制する Hook は同梱されません。

### Claude Code

```bash
claude plugin marketplace add s977043/PlanGate
claude plugin install plangate@plangate --scope local
claude plugin list
```

### Codex

```bash
codex plugin marketplace add s977043/PlanGate
codex plugin add plangate@plangate
codex plugin list --json
```

一覧で `plangate@plangate` が Claude Code では local・enabled、Codex では installed・enabled ともに true なら導入成功です。

### プラグインを撤去する場合のみ

導入した方の行だけを実行します。

```bash
claude plugin uninstall plangate@plangate --scope local --keep-data
codex plugin remove plangate@plangate
```

[Getting Started](docs/pages/guides/getting-started.md) · [Quickstart (日本語)](docs/pages/guides/first-plan.md) · [Architecture](docs/pages/explanation/product/architecture.md) · [Reference](docs/pages/reference/architecture-reference.md) · [minimal-node](examples/minimal-node/README.md) · [sample-task](examples/sample-task/plan.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Plugin README](plugin/plangate/README.md)

> PlanGate は OpenSSF Best Practices Passing バッジを取得しています。これは、OSS プロジェクトとしてのドキュメント、ライセンス、貢献フロー、品質管理、脆弱性報告手順などの基本的なベストプラクティスを満たしていることを示します。OpenSSF による安全性保証や脆弱性がないことの証明ではありません。

![PlanGate overview](docs/assets/harness-plangate-readme-dark-v2.png)

## 新規利用者: 最初に読む 3 ページ

PlanGate を初めて知った方は、以下の順に **15-30 分** で読むことを推奨します。

1. **[PlanGate ガイド](docs/plangate.md)** — 全体像・5 フェーズ・解決する問題（約 5 分）
2. **[段階的導入ガイド (Phase 0 = 正本)](docs/staged-adoption-guide.md#phase-0-体験day-1)** — Level 1 (Day 1) から始める **30 分初回体験の正本**（約 10 分）
3. **[10 分チュートリアル（本 README 後半）](#10-分チュートリアル)** — 実際に手を動かす **短縮版**（約 10 分、正本 #2 への導線）

「自分のチームに合うか」を判断したい方は [思想と問題設定](./docs/pages/explanation/product/philosophy.md) と [When NOT to use](docs/pages/explanation/product/when-not-to-use.md) を参照。略号 (EH-X / WF-XX / V-X / C-X) は [用語クイックリファレンス](docs/pages/reference/glossary.md) を参照。

## PlanGate の本質的価値

PlanGate が配布するのは **「AI 開発の安全な型」** です。AI に何でも自動でやらせる枠組みではありません。

- **AI 自身のチェックリスト**: `plan.md` で目的・スコープ・工程を、`todo.md` で作業順序と進捗を、`test-cases.md` で受入条件を確認します。AI が作成・更新し、担当者と共有する資料であり、人がすべての工程を実行するための表ではありません。ToDo のチェックは進捗の記録であり、合否は受入基準と最新の検証証拠で判定します。
- **復旧と引き継ぎ**: コンテキスト圧縮や中断後も、最新状態に更新した `INDEX.md` / `current-state.md` と必要な計画・ToDo・証拠から、現在地と残作業を確認できます。Claude Code と Codex CLI の間でも、共有された成果物から作業を引き継げます。再開時には所定の承認の有効性と計画との整合性を再確認します（[Context Lifecycle](docs/ai/context-lifecycle.md)）。
- **判断経緯の資産化**: 計画、変更経緯、判断根拠（`decision-log.jsonl` など）、レビュー、検証証拠を作業コンテキストに残すことで、人や別のエージェントが後から確認し、類似タスクに再利用できます。

**誰が承認するか**: 着手前の人間承認（Human C-3）が必要な場合、基本は承認権限を持つ作業担当者本人が判断します。テックリードによる全件承認を前提にせず、権限がない場合や追加承認が必要な場合は所定の承認者に委ねます。モード・委任条件・承認経路は [PlanGate ガイド](docs/plangate.md) と [Core Contract](docs/ai/core-contract.md) などの既存契約に従います。CLI / 会話による承認方法の違い（[設定契約](docs/ai/settings-wiring-contract.md)）も必要な承認記録を省略する理由にはなりません。

| PlanGate **がやること**                              | PlanGate **がやらないこと**                      |
| ---------------------------------------------------- | ------------------------------------------------ |
| 計画 → 承認 → 実装 → 検証 → 引き継ぎの型を提供する   | AI に勝手に skill / プロンプトを書き換えさせる   |
| C-3（Human）/ C-3'（Human が定めた [rollout 範囲](docs/workflows/ai-loop/rollout-policy.md)の eligible run に限る AI 裁定。対象外・判定不能・HO 接触・W チェック重大不一致などは Human C-3 へ escalate）/ C-4/merge（Human）の承認境界と、V-1〜V-4 の検証を明確化 | 承認・権限境界を越える無条件の自律実行           |
| 失敗・成功を後から説明可能にする（観測・再現基盤）   | 全実行ログを完璧に再現する durable engine になる |
| 段階的に採用できる導入レベル（Level 1〜5）を提供する | 全機能を最初から強制する                         |
| Markdown ベースで認知負荷を抑える                    | SaaS / 外部 store を前提にする                   |

> **設計の中心**: 観測 (Steering Loop) ではなく **評価 → 学習 → ガバナンス**。
> ここでいう Steering Loop とは「events.ndjson に全制御点を残し、後から replay 可能にする観測ループ」のこと。これは自己進化の「基盤」であって「中心」ではありません。
> 詳細: [docs/philosophy.md §「自己進化フレームの設計判断」](./docs/pages/explanation/product/philosophy.md#自己進化フレームの設計判断) / [`docs/working/discussions/`](docs/working/discussions/)（Claude × Codex × Gemini の 5 ディスカッションログ）

## OSS 開発・運用を進化させる考え方

PlanGate は安全な承認・検証の型を提供すると同時に、**その開発方法も固定された完成品とはみなしません**。アジャイルの価値観を基礎に、現場の実測と外部の知見を照合し、小さく試し、失敗を早く検知して回復し、必要なら手順そのものを改めます。効果が未検証の改善は、完了・成功と宣言しません。

- **価値観と実践の進化**: [Practice Evolution Policy](docs/ai/practice-evolution-policy.md) — Adopt / Adapt / Transform / Defer、Fast Feedback、Evidence に基づく改善（実行権限を新設する文書ではありません）
- **人間の判断とAIの継続作業**: [Decision-Ready Continuation Policy](docs/ai/decision-ready-continuation-policy.md) — 「Human の判断が必要」でも全作業を停止せず、**許可済みの範囲**で検証・資料準備を進める
- **OSS の運用ルール**: [Contributing](CONTRIBUTING.md) / [Issue Governance](docs/ai/issue-governance.md) — 貢献・Issue管理の現行契約。Issue Triage の改善履歴は [Issue Triage Playbook](docs/ai/issue-triage-playbook.md) を参照

**適用範囲**: 上記は PlanGate OSS の意思決定・改善のガイドです。Plugin 導入先への自動配布や Gate の動作変更を意味しません。C-3/C-3' の実行承認、C-4/merge の Human-owned 責務、HO などの安全境界は [Core Contract](docs/ai/core-contract.md) と既存の各正本に従います。

## 段階的導入レベル

PlanGate は **すべての機能を最初から使う必要はありません**。次の 5 段階で必要な分だけ採用できます。

| Level       | スコープ                   | 適用シーン                                                         |
| ----------- | -------------------------- | ------------------------------------------------------------------ |
| **Level 1** | plan 承認だけ              | AI に実装させる前に計画を承認したい                                |
| **Level 2** | + handoff まで             | 完了時の引き継ぎを標準化したい                                     |
| **Level 3** | + hooks / validate         | scope / approval / evidence の不変条件を hook で強制したい         |
| **Level 4** | + metrics / outcome review | 改善判断を計測ベースで行いたい（**自己進化軸はここから実質開始**） |
| **Level 5** | + eval / timeline          | dogfooding eval、experimental timeline などの上級機能              |

初回利用者は **Level 1 から始める** ことを推奨します。Level 4 以降は経験を積んでから検討してください。
詳細ガイド: [段階的導入ガイド](docs/staged-adoption-guide.md)（v8.7.0 でリリース済）

```mermaid
flowchart LR
    L1["Level 1<br/>plan 承認"] --> L2["Level 2<br/>+ handoff"]
    L2 --> L3["Level 3<br/>+ hooks/validate"]
    L3 --> L4["Level 4<br/>+ metrics/outcome review<br/><b>自己進化はここから</b>"]
    L4 --> L5["Level 5<br/>+ eval/timeline<br/><i>experimental</i>"]
    style L1 fill:#e1f5e1
    style L2 fill:#d4edda
    style L3 fill:#c3e6cb
    style L4 fill:#ffeaa7
    style L5 fill:#ffd6a5
```

## 最新状態

PlanGate は **v8.26.0**（Latest）です。更新前に [CHANGELOG](CHANGELOG.md) で過去の変更と検証判定への影響を確認してください。

## Requirements

| 種別            | ツール                                                    | 用途                                                                                                                   |
| --------------- | --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| **Required**    | git / POSIX sh (bash/zsh) / python3                       | `bin/plangate` CLI と hook の基盤                                                                                      |
| **Recommended** | [Claude Code](https://docs.claude.com/claude-code)        | plan 生成・exec の主導線（slash command 経由）                                                                         |
| **Optional**    | [gh CLI](https://cli.github.com/)                         | PR / issue 操作（C-4 ゲートの GitHub 連携）                                                                            |
| **Optional**    | [Codex CLI](https://github.com/openai/codex)              | exec 実装エージェント（既定） / C-2 / V-3 外部レビュー（**`scripts/codex-guarded.sh` による guarded execution 推奨**） |
| **Optional**    | [Gemini CLI](https://github.com/google-gemini/gemini-cli) | 並列外部レビュー                                                                                                       |
| **Optional**    | [Cursor](https://cursor.com/)                             | `PLANGATE_IMPL_AGENT=cursor`（部分対応・[docs/rfc/provider-cursor.md](docs/rfc/provider-cursor.md)）                   |

OS: macOS / Linux（POSIX shell が動作する環境）。Windows は WSL 推奨。Claude Code を使わない場合は `bin/plangate` CLI のみで PBI 文書管理 + ゲート検証は可能ですが、plan 生成は手動になります。

## インストール

### Option A: Marketplace から（推奨）

[最初の導入と撤去](#最初の導入と撤去) を参照してください。登録後にプラグインを追加します。

直接展開はオフライン利用などに限定し、既存ファイルをバックアップしてください。撤去時に既存ファイルを削除するおそれがあります ([#1636](https://github.com/s977043/PlanGate/issues/1636)).

### Option B: clone + install スクリプト

```bash
git clone https://github.com/s977043/plangate.git ~/plangate
cd path/to/your-project
sh ~/plangate/install.sh       # .claude/ と .codex/ を自動検出してインストール
```

オプション例:

```bash
sh ~/plangate/install.sh --claude    # Claude Code のみ
sh ~/plangate/install.sh --codex     # Codex のみ
sh ~/plangate/install.sh --dry-run   # 変更内容を確認（実行しない）
```

> **前提**: `install.sh` の manifest 生成・アンインストールには `python3` が必要です（未導入時は明示エラーで停止します）。
>
> Hook を配線する場合は、EH-13（承認トークン書き込みガード）のために **`jq` と `sed`** が PATH に必要です（v8.19.0 から fail-closed）。どちらかがないと Edit / Write と Bash が `exit 2` で止まります。プラグインを導入するだけなら不要です（Hook は同梱されません）。詳細は [段階的導入ガイド §1](docs/staged-adoption-guide.md) と [CHANGELOG](CHANGELOG.md) を参照してください。

### Option C: `.claude/` を直接コピー

```bash
git clone https://github.com/s977043/plangate.git ~/plangate
cp -r ~/plangate/.claude/ path/to/your-project/.claude/
```

> [!NOTE]
> **新規利用者は Option A（Marketplace）または Option B（install スクリプト）を推奨します。**
> 既存利用者や段階的移行を行う場合、plugin と `.claude/` のデュアル運用は技術的に可能ですが、同名 Skill / コマンドの解決順に注意してください。
> plugin 側を明示的に呼び出す場合は `plangate:<skill-or-agent>` prefix を使用します。詳細は [plugin 移行ガイド](docs/plangate-plugin-migration.md) を参照してください。

### Hook の確認

Plugin 単体では編集を強制停止できません。PlanGate 本体のルートで `bin/plangate doctor --fix --dry-run` を使うと、本体向けの設定案を確認できます。別の導入先の設定は修復されません。
承認を必須にする場合は、各プロジェクトの配線を確認し、隔離環境で承認済みの編集が通り、未承認の編集が止まることを実測してください。

## 仕組み

以下は Human C-3 を通る基本フローです。工程の進行と検証は主に AI が担い、適用される工程と人間の判断点は既存のモード・承認経路に従います。C-4/merge は Human-owned です。

| ゲート  | タイミング              | 判断                           |
| ------- | ----------------------- | ------------------------------ |
| **C-3** | 計画レビュー後、実装前  | APPROVE / CONDITIONAL / REJECT |
| **C-4** | AI 実装後、GitHub PR 上 | APPROVE / REQUEST CHANGES      |

```text
人間が PBI を書く → AI が計画を生成 → [C-3: 人間が承認]
→ AI が実装（TDD）→ 自動検証（L-0, V-1…V-4）
→ PR 作成 → [C-4: 人間が GitHub でレビュー] → マージ
```

計画先行を起点に、ゲート制御 / Hook 強制 / 検証内蔵がその計画品質を実装まで保ちます。各項目は等価ではなく、**計画先行が品質の発生源、ほかはその品質を漏らさない保全**という関係です。

| 中核アイデア | 内容                                                                                      |
| ------------ | ----------------------------------------------------------------------------------------- |
| 計画先行     | PBI から plan / todo / test-cases を作り、承認前の実装を禁止する                          |
| ゲート制御   | C-3（計画承認）と C-4（PR レビュー）で人間の判断点を固定する                              |
| Hook 強制    | 配線すると plan / approval / evidence / scope / review の不変条件を hook と CLI で検査する（block か警告かは hook ごとに異なる） |
| 検証内蔵     | L-0 / V-1〜V-4 により、実装後の検証をワークフローに組み込む                               |
| 状態の永続化 | `docs/working/TASK-XXXX/` に計画、レビュー、検証、handoff を残す                          |
| 実行層の分離 | v7 では Workflow / Skill / Agent を分け、再利用性と拡張性を高める                         |
| Control OS   | v7.2 以降は Intent / Mode / GatePolicy / Evidence Ledger / Completion Gate を持つ         |

## クイックスタート

```bash
# 1. 作業コンテキスト作成
/working-context TASK-XXXX

# 2. Plan + ToDo + Test Cases 生成、セルフレビュー
/ai-dev-workflow TASK-XXXX plan

# 3. [C-3 ゲート] 人間がレビュー後、実行
/ai-dev-workflow TASK-XXXX exec
```

詳細: [docs/plangate.md](docs/plangate.md)

## 10 分チュートリアル

この例は Human C-3 が必要な承認経路を使います。実際の作業で適用されるゲートは、[PlanGate ガイド](docs/plangate.md)のモードと承認経路に従います。

### ステップ 1: 作業コンテキストを作成する

```bash
/working-context TASK-0001
```

`docs/working/TASK-0001/pbi-input.md` と関連する成果物ファイルが作成されます。

### ステップ 2: PBI INPUT PACKAGE を記入する（人間作業）

`docs/working/TASK-0001/pbi-input.md` を編集します。

- **Why** — ビジネスコンテキスト、解決する問題
- **What** — スコープの内外
- **受入基準** — 検証可能・テスト可能な条件

### ステップ 3: 計画を生成する

```bash
/ai-dev-workflow TASK-0001 plan
```

AI が `plan.md`、`todo.md`、`test-cases.md`、`review-self.md` を生成します。

### ステップ 4: C-3 ゲート — 人間がレビューして承認する（人間作業）

承認権限を持つ作業担当者（または所定の承認者）が `plan.md`、`todo.md`、`test-cases.md` とレビュー結果を確認し、判断します。

- **APPROVE** → 所定の承認記録を発行して exec に進む
- **CONDITIONAL** → 指摘を反映し、簡易 C-1 を再実行して、確定後の計画に対する APPROVED の承認記録を発行してから exec に進む
- **REJECT** → PBI を修正して計画を再生成する

承認者は [C-3 承認モードの設定契約](docs/ai/settings-wiring-contract.md#c-3-approval-mode-設定eh-3-conversation-経路-task-0144) で既定の CLI モードまたは設定済みの会話モードの手順を確認します。承認記録が `APPROVED` になってからステップ 5 に進みます。

### ステップ 5: 実行する

```bash
/ai-dev-workflow TASK-0001 exec
```

AI が TDD で実装し、lint 修正（L-0）、受け入れ検査（V-1）、外部レビュー（V-3）を実行して PR を作成します。

### ステップ 6: C-4 ゲート — GitHub で PR レビューする（人間作業）

GitHub 上で PR をレビューし、準備ができたらマージします。完了です。

全成果物ファイルの完成例は `examples/sample-task/` を参照してください。

## Plugin vs `.claude/` の違い

|                  | Plugin（plugin 登録経由）                                       | `.claude/` コピー                      |
| ---------------- | --------------------------------------------------------------- | -------------------------------------- |
| **用途**         | 複数プロジェクトのベースレイヤー                                | 単一プロジェクトまたは完全カスタマイズ |
| **更新**         | 再 clone と再登録                                               | 手動 `git pull`                        |
| **カスタマイズ** | プロジェクトの `.claude/` が plugin を上書き                    | 直接編集                               |
| **競合リスク**   | 名前空間化により低い。ただし同名 command / skill の解決順に注意 | なし                                   |

新規導入ではどちらか一方を選びます。既存利用者の段階移行や高度なカスタマイズでは、Plugin をベースレイヤー、プロジェクトの `.claude/` を override として併用できます。
登録手順は [plugin/plangate/README.md](plugin/plangate/README.md) を参照してください。

## リポジトリ構成

```text
/bin                     — plangate CLI（init / doctor / status / validate / validate-schemas / review / exec / eval / abort / timeline / resume）
/docs                    — ナレッジ・ワークフロードキュメント
  /ai                    — 共通ルール・役割分担・実行契約・Model Profile・Prompt Assembly・Eval framework（v8.3+）
    /contracts           — phase 別 contract × 7（plan / classify / approve-wait / execute / review / verify / handoff）
    /adapters            — profile 別 adapter × 4（outcome_first / outcome_first_strict / explicit_short / legacy_or_unknown）
    /eval-cases          — model migration eval 観点 × 8（v8.3+）
  /workflows             — v7 Workflow 定義（WF-01〜WF-05 + Orchestrator）
  /working               — チケット単位の作業コンテキスト（TASK-XXXX/, PBI-XXX/）
/schemas                 — JSON Schema（plan / handoff / status / approval / model-profile / Structured Outputs / eval-result 等）
/workflows               — v8 Workflow DSL（5 mode YAML: ultra-light / light / standard / high-risk / critical）
/.claude                 — Claude Code 設定
/.codex                  — Codex CLI 設定
/plugin/plangate         — Claude Code plugin パッケージ
/scripts                 — ヘルパースクリプト、hook、parser、CI 補助
/examples                — PlanGate 成果物の完成例
/tests                   — CLI / hook テストスイート（fixtures + hooks + extras + run-tests.sh）
```

## Claude Code + Codex CLI

PlanGate は Claude Code と Codex CLI の併用を前提にしています。共通ルールは [docs/ai/project-rules.md](docs/ai/project-rules.md) に一元化し、ツール固有の入口ファイルは薄く保ちます。

| ツール      | 入口ファイル                                         | 固有設定            |
| ----------- | ---------------------------------------------------- | ------------------- |
| Claude Code | [CLAUDE.md](CLAUDE.md)                               | `.claude/`          |
| Codex CLI   | [AGENTS.md](AGENTS.md)                               | `.codex/`           |
| 共通        | [docs/ai/project-rules.md](docs/ai/project-rules.md) | `docs/`、`scripts/` |

役割分担の詳細: [docs/ai/tool-roles.md](docs/ai/tool-roles.md)

### 初期セットアップ（`/plangate-setup`）

新規プロジェクト導入時の不足項目検知・提示・再検証を**対話的に実行**するための三層構成（TASK-0107）:

| 環境        | 起動方法                                                   |
| ----------- | ---------------------------------------------------------- |
| Claude Code | `/plangate-setup` slash command                            |
| Codex CLI   | `setup_coordinator` agent（`.codex/config.toml` に登録済） |

設計原則（両環境共通）:

- **AI は提示のみ、実行しない**: settings 適用などの Human-owned 操作は AI 不可（grep negative test で固定）
- **`bin/plangate doctor --json` を単一検証源**とする
- **Workflow-owned 永続ロック**（`status.md` + `decision-log.jsonl` + `doctor --check-settings PASS` ゲート）で Shadow Configuration を構造的防止
- **解消不能 FAIL の脱出経路**（フォローアップ PBI 起票誘導 / 承知スキップ）

実装ファイル:

- Claude Code: `.claude/commands/plangate-setup.md` / `.claude/agents/setup-coordinator.md` / `.claude/skills/plangate-setup/SKILL.md`
- Codex CLI: `.agents/skills/plangate-setup/SKILL.md`（共用 skill 正本）/ `.codex/agents/setup_coordinator.toml`

## CLI

`bin/plangate` はローカルの作業コンテキストを検証・実行補助する POSIX sh ベースの CLI です。

```bash
bin/plangate init TASK-XXXX
bin/plangate status TASK-XXXX
bin/plangate validate TASK-XXXX --mode high-risk
bin/plangate validate-schemas TASK-XXXX
bin/plangate eval TASK-XXXX --no-write
PLANGATE_EXTERNAL_REVIEWER=gemini bin/plangate review TASK-XXXX --phase c2
PLANGATE_IMPL_AGENT=opencode bin/plangate exec TASK-XXXX --mode standard
```

- `validate --mode <mode>` は `workflows/<mode>.yaml` の `gate_enforcement.c3.required_artifacts` を読み込みます。
- `validate-schemas` は task artifact の JSON Schema 準拠を検証します。
- `eval` は 8 観点の評価結果を `eval-result.{md,json}` として生成し、release blocker を検知します。
- `review` は外部 reviewer provider を呼び出し、`review-external.md` を生成します。
- `exec` は C-3 gate が `APPROVED` でない場合に実行をブロックします。

## テスト

CLI / hook テストスイートをローカルで実行:

```bash
sh tests/run-tests.sh
sh tests/hooks/run-tests.sh
```

テスト状況（最新）:

| スイート                   |               件数 | 主な検証対象                                                                                     |
| -------------------------- | -----------------: | ------------------------------------------------------------------------------------------------ |
| `tests/run-tests.sh`       | 全 PASS（CI 検証） | CLI、Workflow DSL、schema validate、eval、metrics v1、reporting、provider dispatch、fixture 検証 |
| `tests/hooks/run-tests.sh` | 全 PASS（CI 検証） | Hook スクリプトの default / strict / bypass の 3 mode 挙動                                       |

主な検証対象:

- `plangate validate --dir` — complete-task / missing-approval / stale-plan-hash / broken-pbi の fixture
- `plangate validate --mode <mode>` — Workflow DSL に基づく artifact 動的決定
- `plangate validate-schemas` — task artifact の JSON Schema 準拠
- `plangate eval` — 8 観点評価、baseline 比較、release blocker 検知
- `plangate metrics` — workflow event collect / report（v8.6.0 初出）
- `plangate review` — 外部 reviewer provider dispatch
- `plangate exec` — C-3 gate 未通過時の実行ブロック
- hook enforcement — plan / approval / hash / test-cases / evidence / forbidden_files / merge approvals / V-3 review の検査

CI は同じ CLI / hook スイートを全 PR で `.github/workflows/test.yml` を通じて実行します。

## Metrics v1 — 5 分クイックスタート（v8.6.0 初出）

PlanGate v8.6.0 から、ワークフロー event を構造化して保存・集計できます（v8.9.0 で Reporting & Retrospective v1 を追加）。
opt-in: 既存の workflow には影響しません。

```bash
# 1. TASK 完了後に event を収集（append-only NDJSON）
bin/plangate metrics TASK-XXXX --collect

# 2. その TASK の summary を表示
bin/plangate metrics TASK-XXXX --report

# 3. 全 TASK 集約（hook violation / C-3 / V-1 / C-4 / mode 別 集計）
bin/plangate metrics --report --aggregate

# 4. JSON 出力（baseline 比較や CI に流す場合）
bin/plangate metrics TASK-XXXX --report --json
```

サンプル成果物:

- [`examples/sample-task/metrics-events.ndjson`](examples/sample-task/metrics-events.ndjson) — 8 event の最小例
- [`examples/sample-task/metrics-summary.md`](examples/sample-task/metrics-summary.md) — `--report` 出力例

| 項目                | 場所 / 仕様                                                                                                                            |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Event schema        | [`schemas/plangate-event.schema.json`](schemas/plangate-event.schema.json) — 11 events、`additionalProperties: false`                  |
| Event log           | `docs/working/_metrics/events.ndjson` — **`.gitignore` で除外、commit 禁止**                                                           |
| Privacy policy      | [`docs/ai/metrics-privacy.md`](docs/ai/metrics-privacy.md) — §3 Allowed のみ emit、§4 Forbidden は schema レベルで物理的に阻止         |
| Privacy enforcement | Hook EH-8 (`scripts/hooks/check-metrics-privacy.sh`) — staging に events.ndjson / Forbidden field がないか検査                         |
| Baseline            | [`docs/ai/eval-baselines/2026-05-04-baseline.{md,json}`](docs/ai/eval-baselines/) — v8.5.0 直後の固定 snapshot（後続改善との比較起点） |
| Operational guide   | [`docs/ai/metrics.md`](docs/ai/metrics.md) — 9 章運用 guide                                                                            |

> [!NOTE]
> **`docs/working/_metrics/events.ndjson` は public repo に commit しません。** `.gitignore` + Hook EH-8 + schema `additionalProperties:false` の三層で privacy を強制しています。

## Provider サポート

PlanGate のガバナンスワークフローはプロバイダに依存しない設計です。
ゲート機構・Artifact スキーマ・`run.ndjson` ログ形式は、利用する AI ツールに関わらず動作します。

| Provider    | 役割                                                                     | 状態                                                                                                                 |
| ----------- | ------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------- |
| Claude Code | 計画生成、exec オーケストレーション                                      | 完全対応                                                                                                             |
| Codex CLI   | 外部レビュー（既定、C-2 / V-3）、exec 実装エージェント（既定）、並列実行 | 対応（ただし Codex 側の Hook は[登録 0 件で発火しない](docs/ai/settings-wiring-contract.md)、2026-08-13 実測） |
| Gemini CLI  | 外部レビュー                                                             | 対応済み — `PLANGATE_EXTERNAL_REVIEWER=gemini plangate review`                                                       |
| OpenCode    | 実装エージェント                                                         | 対応済み — `PLANGATE_IMPL_AGENT=opencode plangate exec`                                                              |
| Cursor      | 実装エージェント                                                         | 部分対応 — [RFC](docs/rfc/provider-cursor.md) / [クイックスタート](docs/cursor/quickstart.md) / `.cursor/hooks.json` |

新しい Provider のサポート追加は [CONTRIBUTING.md](CONTRIBUTING.md#adding-a-new-provider) を参照してください。

## Read Next

| ドキュメント                                                                                           | 内容                                                                                       |
| ------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------ |
| [docs/pages/explanation/product/philosophy.md](./docs/pages/explanation/product/philosophy.md)         | 思想、問題設定、ハーネスエンジニアリング上の位置づけ                                       |
| [docs/index.md](docs/index.md)                                                                         | GitHub Pages 用の公開ドキュメント入口                                                      |
| [docs/plangate.md](docs/plangate.md)                                                                   | PlanGate ガイド、運用手順、フェーズ説明                                                    |
| [docs/plangate-v7-hybrid.md](docs/plangate-v7-hybrid.md)                                               | v7 ハイブリッドアーキテクチャ                                                              |
| [docs/orchestrator-mode.md](docs/orchestrator-mode.md)                                                 | Parent-Child PBI Orchestrator Mode 仕様                                                    |
| [docs/workflows/README.md](docs/workflows/README.md)                                                   | WF-01〜WF-05 の Workflow 定義                                                              |
| [docs/ai/core-contract.md](docs/ai/core-contract.md)                                                   | 実行契約の正本（Iron Law / Stop rules / Output discipline）                                |
| [docs/ai/model-profiles.yaml](docs/ai/model-profiles.yaml)                                             | 実行モデル別 4 profile 設定（v8.3）                                                        |
| [docs/ai/prompt-assembly.md](docs/ai/prompt-assembly.md)                                               | プロンプト 4 層組み立て（v8.3）                                                            |
| [docs/ai/structured-outputs.md](docs/ai/structured-outputs.md)                                         | Structured Outputs / JSON Schema 適用方針（v8.3+）                                         |
| [docs/ai/eval-plan.md](docs/ai/eval-plan.md)                                                           | model migration eval framework（8 観点）                                                   |
| [docs/ai/eval-runner.md](docs/ai/eval-runner.md)                                                       | `bin/plangate eval` による機械評価 CLI 仕様                                                |
| [docs/ai/responsibility-boundary.md](docs/ai/responsibility-boundary.md)                               | CLAUDE.md / Skill / Hook の責務境界                                                        |
| [docs/ai/tool-policy.md](docs/ai/tool-policy.md)                                                       | phase 別 allowed_tools 定義                                                                |
| [docs/ai/hook-enforcement.md](docs/ai/hook-enforcement.md)                                             | Hook ごとの既定挙動（warn / block）と配線状態                                              |
| [docs/cursor/quickstart.md](docs/cursor/quickstart.md)                                                 | Cursor 向け導入（Level 1–3）                                                               |
| [docs/rfc/provider-cursor.md](docs/rfc/provider-cursor.md)                                             | Cursor Provider RFC                                                                        |
| [docs/plangate-plugin-migration.md](docs/plangate-plugin-migration.md)                                 | Claude Code plugin としての利用・移行                                                      |
| [docs/pages/guides/governance/oss-governance.md](./docs/pages/guides/governance/oss-governance.md)     | OSS 公開設定・運用判断                                                                     |
| [docs/pages/reference/glossary.md](docs/pages/reference/glossary.md)                                   | **用語クイックリファレンス** — EH-X / WF-XX / V-X / C-X / mode 5 段階等の略号 (#310)       |
| [docs/pages/explanation/product/when-not-to-use.md](docs/pages/explanation/product/when-not-to-use.md) | **When NOT to use / Trade-offs** — PlanGate を採用しない方が良いケース (#310)              |
| [docs/release-process.md](docs/release-process.md)                                                     | リリースプロセス（Tag-Main Parity Iron Law / `scripts/check-tag-main-parity.sh` 必須手順） |
| [CHANGELOG.md](CHANGELOG.md)                                                                           | 主要リリース履歴                                                                           |
| [docs/working/discussions/](docs/working/discussions/)                                                 | Claude × Codex × Gemini の戦略ディスカッションログ（5 ラウンド、v8.7.0 主軸の根拠）        |

## ライセンス

MIT — [LICENSE](LICENSE) を参照
