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

![PlanGate overview](docs/assets/harness-plangate-readme-dark-v2.png)

## どんな問題を解くのか

たとえば「同じ通知が 2 回届く」という相談を、そのまま AI に渡したとします。同じ ID の通知が 1 回の処理に複数回現れたらまとめるのか、別々の処理にまたがってもまとめるのか。この違いで、期待する結果は変わります。

PlanGate では、こうした分かれ目を実装前に受入条件として書き出し、人が確認できる形にします。たとえば次の条件です（[この例を手元で試す](docs/pages/guides/first-plan.md)）。

- 1 回の呼び出しに `A, A` を渡すと、届くのは `A` だけ
- 別々の呼び出しに `A` を渡すと、毎回 `A` が届く

次のような心当たりがある場合にも向いています（詳しくは [Why PlanGate](docs/pages/explanation/product/why-plangate.md)）。

- AI がスコープ外まで先回りし、間違ったものを速く作ってしまう
- 全ステップの監視は重いが、フル自律は怖い
- 作業の経緯が会話ログにしか残らず、後から説明できない

単発の使い捨てスクリプトのように、向かない場面もあります（[When NOT to use](docs/pages/explanation/product/when-not-to-use.md)）。

## 仕組みを 30 秒で

```text
人間が PBI を書く → AI が計画を生成 → [C-3: 人間が承認]
→ AI が実装（TDD）→ 自動検証（L-0, V-1…V-4）
→ PR 作成 → [C-4: 人間が GitHub でレビュー] → マージ
```

| ゲート  | タイミング              | 判断                           |
| ------- | ----------------------- | ------------------------------ |
| **C-3** | 計画レビュー後、実装前  | APPROVE / CONDITIONAL / REJECT |
| **C-4** | AI 実装後、GitHub PR 上 | APPROVE / REQUEST CHANGES      |

上は Human C-3 を通る基本フローです。工程の進行と検証は主に AI が担い、適用される工程と人間の判断点は既存のモード・承認経路に従います。C-4/merge は Human-owned です。略号は [用語クイックリファレンス](docs/pages/reference/glossary.md) を参照してください。

計画先行が品質の発生源で、ゲート制御や検証はその品質を実装まで漏らさないための保全です。

**誰が承認するか**: 着手前の人間承認（Human C-3）が必要な場合、基本は承認権限を持つ作業担当者本人が判断します。テックリードによる全件承認を前提にせず、権限がない場合や追加承認が必要な場合は所定の承認者に委ねます。モード・委任条件・承認経路は [PlanGate ガイド](docs/plangate.md) と [Core Contract](docs/ai/core-contract.md) などの既存契約に従います。会話で承認を伝えるだけでは承認記録にならず（[設定契約](docs/ai/settings-wiring-contract.md)）、必要な承認記録は省略できません。

## やること / やらないこと

PlanGate が配布するのは **「AI 開発の安全な型」** です。AI に何でも自動でやらせる枠組みではありません。

| PlanGate **がやること** | PlanGate **がやらないこと** |
| --- | --- |
| 計画 → 承認 → 実装 → 検証 → 引き継ぎの型を提供する | AI に勝手に skill / プロンプトを書き換えさせる |
| C-3 / C-3' / C-4 の承認境界と V-1〜V-4 の検証を明確化する | 承認・権限境界を越える無条件の自律実行 |
| 失敗・成功を後から説明可能にする（観測・再現基盤） | 全実行ログを完璧に再現する durable engine になる |
| 段階的に採用できる導入レベルを提供する | 全機能を最初から強制する |
| Markdown ベースで認知負荷を抑える | SaaS / 外部 store を前提にする |

C-3（Human）と C-4/merge（Human）が人の判断点です。C-3' は、Human が定めた [rollout 範囲](docs/workflows/ai-loop/rollout-policy.md)の eligible run に限る AI 裁定で、対象外・判定不能・HO 接触・W チェック重大不一致などは Human C-3 へ escalate します。

成果物は次の目的で使います。

- **AI 自身のチェックリスト**: `plan.md` で目的・スコープ・工程を、`todo.md` で作業順序と進捗を、`test-cases.md` で受入条件を確認します。AI が作成・更新して担当者と共有する資料で、ToDo のチェックは進捗の記録です。合否は受入基準と最新の検証証拠で判定します。
- **復旧と引き継ぎ**: 中断後も、最新状態に更新した `INDEX.md` / `current-state.md` と必要な計画・ToDo・証拠から現在地と残作業を確認でき、Claude Code と Codex CLI の間でも引き継げます。再開時には承認の有効性と計画との整合性を再確認します（[Context Lifecycle](docs/ai/context-lifecycle.md)）。
- **判断経緯の資産化**: 計画、変更経緯、判断根拠（`decision-log.jsonl` など）、レビュー、検証証拠が残るので、後から確認し、類似タスクに再利用できます。

## 試す

### 最初の導入と撤去

検証用 Git プロジェクトのルートで、利用する CLI の手順だけを実行してください。Marketplace 版には承認を強制する Hook は同梱されません。

#### Claude Code

```bash
claude plugin marketplace add s977043/PlanGate
claude plugin install plangate@plangate --scope local
claude plugin list
```

#### Codex

```bash
codex plugin marketplace add s977043/PlanGate
codex plugin add plangate@plangate
codex plugin list --json
```

一覧で `plangate@plangate` が Claude Code では local・enabled、Codex では installed・enabled ともに true なら導入成功です。

#### プラグインを撤去する場合のみ

導入した方の行だけを実行します。

```bash
claude plugin uninstall plangate@plangate --scope local --keep-data
codex plugin remove plangate@plangate
```

### 最初の一歩（クイックスタート）

Claude Code のセッション内で入力するスラッシュコマンドです。Codex での進め方は[最初の計画を作る](docs/pages/guides/first-plan.md)を参照してください。

```bash
# 1. 作業コンテキスト作成
/working-context TASK-XXXX

# 2. Plan + ToDo + Test Cases 生成、セルフレビュー
/ai-dev-workflow TASK-XXXX plan

# 3. [C-3 ゲート] 人間がレビュー後、実行
/ai-dev-workflow TASK-XXXX exec
```

手順と例: [最初の計画を作る](docs/pages/guides/first-plan.md) · [PlanGate ガイド](docs/plangate.md) · [minimal-node](examples/minimal-node/README.md) · [成果物の完成例](examples/sample-task/plan.md)

### 10 分チュートリアル

Human C-3 が必要な承認経路の例です。詳しい説明は [PlanGate ガイドの運用の流れ](docs/plangate.md#運用の流れ実際の手順)にあります。

1. **作業コンテキストを作る**: `/working-context TASK-0001` で `docs/working/TASK-0001/pbi-input.md` などができます。
2. **PBI を書く（人間）**: `pbi-input.md` に Why、スコープの内外、検証できる受入基準を書きます。
3. **計画を生成する**: `/ai-dev-workflow TASK-0001 plan` で `plan.md`・`todo.md`・`test-cases.md`・`review-self.md` ができます。
4. **C-3 で判断する（人間）**: 計画とレビュー結果を確認します。
   - APPROVE: 所定の承認記録を発行する
   - CONDITIONAL: 指摘を反映して簡易 C-1 を再実行し、確定後の計画に対する APPROVED の承認記録を発行する
   - REJECT: PBI を直して計画を作り直す
5. **実行する**: 承認記録が `APPROVED` になってから `/ai-dev-workflow TASK-0001 exec` を実行します。AI が TDD で実装し、L-0・V-1・V-3 を経て PR を作ります。
6. **C-4 で PR をレビューする（人間）**: GitHub 上でレビューし、マージします。

承認記録の発行手順は [C-3 承認コマンド](docs/c3-approval-command.md)を参照してください。発行し直す場合と、Plugin だけを導入した環境での注意は [PlanGate ガイド](docs/plangate.md)の「運用の流れ」にあります。

### インストール（その他の方法）

- **Option A: Marketplace から（推奨）** — 上の[最初の導入と撤去](#最初の導入と撤去)の手順です。
- **Option B: clone して `install.sh` を使う** — `.claude/` と `.codex/` に展開します。
- **Option C: `.claude/` を直接コピーする**

Option B / C の手順とオプションは [Plugin README](plugin/plangate/README.md) と [plugin 移行ガイド](docs/plangate-plugin-migration.md) を参照してください。直接展開はオフライン利用などに限定し、既存ファイルをバックアップしてください。撤去時に既存ファイルを削除するおそれがあります ([#1636](https://github.com/s977043/PlanGate/issues/1636)).

> **前提**: `install.sh` の manifest 生成・アンインストールには `python3` が必要です（未導入時は明示エラーで停止します）。
>
> Hook を配線する場合は、EH-13（承認トークン書き込みガード）のために **`jq` と `sed`** が PATH に必要です（v8.19.0 から fail-closed）。どちらかがないと Edit / Write と Bash が `exit 2` で止まります。プラグインを導入するだけなら不要です（Hook は同梱されません）。詳細は [段階的導入ガイド §1](docs/staged-adoption-guide.md) と [CHANGELOG](CHANGELOG.md) を参照してください。

### Plugin vs `.claude/` の違い

<!-- markdownlint-disable-next-line MD033 -->
<a id="plugin-vs-claude--which-to-use"></a>

新規導入ではどちらか一方を選びます。Plugin は複数プロジェクトのベースレイヤー向けで、更新は再 clone と再登録です。`.claude/` コピーは単一プロジェクトや完全カスタマイズ向けで、更新は手動 `git pull` です。既存利用者の段階移行や高度なカスタマイズでは、プロジェクトの `.claude/` を override として併用できます。同名 command / skill の解決順に注意し、plugin 側を明示するときは `plangate:<skill-or-agent>` を使います（[plugin 移行ガイド](docs/plangate-plugin-migration.md)）。

### `/plangate-setup`

導入時の不足項目の検知・提示・再検証は、Claude Code では `/plangate-setup`、Codex CLI では `setup_coordinator` agent で対話的に進めます。AI は提示のみで、settings 適用などの Human-owned 操作は実行しません。`bin/plangate doctor --json` を検証源にします（[skill 定義](.agents/skills/plangate-setup/SKILL.md)）。

## 何が強制され、何が運用規範か

- **Marketplace 版に Hook は同梱されません。** Plugin 単体では編集を強制停止できません。
- **Hook を配線した場合**: plan / approval / evidence / scope / review の不変条件を hook と CLI で検査します。block か警告かは hook ごとに異なります（[Hook ごとの既定挙動と配線状態](docs/ai/hook-enforcement.md)）。
- **CLI**: `bin/plangate exec` は C-3 gate が `APPROVED` でない場合に実行をブロックします。
- 導入経路ごとに何が止まるかは [Hook Coverage](docs/pages/reference/hook-coverage.md) を参照してください。

PlanGate 本体のルートで `bin/plangate doctor --fix --dry-run` を使うと、本体向けの設定案を確認できます。別の導入先の設定は修復されません。承認を必須にする場合は、各プロジェクトの配線を確認し、隔離環境で承認済みの編集が通り、未承認の編集が止まることを実測してください。

`bin/plangate` は PlanGate リポジトリに含まれる CLI です（Plugin には含まれません）。

```bash
bin/plangate init TASK-XXXX
bin/plangate status TASK-XXXX
bin/plangate validate TASK-XXXX --mode high-risk
bin/plangate exec TASK-XXXX --mode standard
```

そのほかのサブコマンドは [日本語リファレンス](docs/pages/reference/architecture-reference.md#cli-の入口)、評価は [`bin/plangate eval` の仕様](docs/ai/eval-runner.md)、計測は [Metrics v1 運用ガイド](docs/ai/metrics.md)（プライバシーは [metrics-privacy](docs/ai/metrics-privacy.md)）を参照してください。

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
詳細ガイド: [段階的導入ガイド](docs/staged-adoption-guide.md)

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

Claude Code と Codex CLI の併用では、共通ルールを [project-rules](docs/ai/project-rules.md) に一元化し、入口の [CLAUDE.md](CLAUDE.md) / [AGENTS.md](AGENTS.md) は薄く保ちます（[役割分担](docs/ai/tool-roles.md)）。新しい Provider の追加は [CONTRIBUTING.md](CONTRIBUTING.md#adding-a-new-provider) を参照してください。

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

## 最新状態

PlanGate は **v8.26.0**（Latest）です。更新前に [CHANGELOG](CHANGELOG.md) で過去の変更と検証判定への影響を確認してください。

## 次に読むもの

### 導入を検討する人

- [Why PlanGate](docs/pages/explanation/product/why-plangate.md) — 自分に必要かを判断する
- [When NOT to use](docs/pages/explanation/product/when-not-to-use.md) — 採用しない方が良いケース
- [思想と問題設定](docs/pages/explanation/product/philosophy.md) — 設計の中心（評価 → 学習 → ガバナンス）
- [Product FAQ](docs/pages/reference/product-faq.md) — 導入検討時の質問

### 使う人

- [Getting Started](docs/pages/guides/getting-started.md) — 導入と Phase 0 体験
- [段階的導入ガイド](docs/staged-adoption-guide.md#phase-0-体験day-1) — 30 分の初回体験の正本
- [PlanGate ガイド](docs/plangate.md) — 全体像・フェーズ・運用手順
- [Troubleshooting](TROUBLESHOOTING.md) — 導入時の困りごと

### 貢献する人

- [Contributing](CONTRIBUTING.md) — 貢献フローと開発環境
- [プロジェクトルール](docs/ai/project-rules.md) — リポジトリ構成と開発ルール
- [アーキテクチャ解説](docs/pages/explanation/product/architecture.md) — 統制層・実行層の全体像
- [公開ドキュメント入口](docs/index.md) — ドキュメント全体の索引

## コントリビュート・セキュリティ・ライセンス

貢献の手順は [CONTRIBUTING.md](CONTRIBUTING.md)、参加時の行動規範は [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) を参照してください。CLI / hook のテストは次のコマンドで実行します。CI は `.github/workflows/test.yml` で PR ごとに実行します。

```bash
sh tests/run-tests.sh
sh tests/hooks/run-tests.sh
```

開発方法も固定された完成品とはみなさず、実測と根拠に基づいて改善します（[Practice Evolution Policy](docs/ai/practice-evolution-policy.md) / [Decision-Ready Continuation Policy](docs/ai/decision-ready-continuation-policy.md) / [Issue Governance](docs/ai/issue-governance.md)）。これは Plugin 導入先への自動配布や Gate の動作変更を意味せず、承認境界は [Core Contract](docs/ai/core-contract.md) と既存の各正本に従います。

脆弱性の報告は [SECURITY.md](SECURITY.md) の手順に従ってください。

> PlanGate は OpenSSF Best Practices Passing バッジを取得しています。これは、OSS プロジェクトとしてのドキュメント、ライセンス、貢献フロー、品質管理、脆弱性報告手順などの基本的なベストプラクティスを満たしていることを示します。OpenSSF による安全性保証や脆弱性がないことの証明ではありません。

ライセンスは MIT です（[LICENSE](LICENSE)）。
