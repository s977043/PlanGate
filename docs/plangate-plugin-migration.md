# PlanGate Claude Code Plugin 移行ガイド

> 最終更新: 2026-06-04
> 対象バージョン: `plugin/plangate/.claude-plugin/plugin.json` の `version`（正はこのファイル。本文に転記しない）
> 対象ツール: Claude Code / Codex（両対応）

## 背景・目的

PlanGate は当初、`.claude/` ディレクトリを含むリポジトリ配布前提の構成でした。この構成は単一リポジトリ内では十分機能しますが、他プロジェクトへの横展開に課題があります:

- 複数リポジトリに `.claude/` 設定を個別配布する手間
- アップデート時の整合性確保
- PlanGate 本体のカスタマイズと利用先プロジェクトの設定の混在

これらを解決するため、PlanGate の Claude Code 側機能を **plugin 形式**で配布可能にしました（`plugin/plangate/`）。本ドキュメントは、既存利用者と新規利用者双方に向けた移行・導入ガイドです。

## デュアル運用の前提

本 plugin は、既存の `.claude/` 構成と **併存可能**に設計されています:

- `.claude/` 側は削除せず温存
- plugin 側を追加導入することで、両方を並列利用可能
- 呼び出し時の優先順位は Claude Code の内部仕様に従う
- 明示的に plugin 側を呼ぶ場合: `plangate:<skill/agent>` prefix を使用

このため、**既存利用者は急いで移行する必要はありません**。plugin の安定性を確認してから段階的に移行できます。

## インストール方法

### Marketplace から 1 コマンド（推奨）

```bash
# Claude Code セッション内（インストール画面では local scope を選択）
/plugin marketplace add s977043/PlanGate
/plugin install plangate@plangate

# CLI から
claude plugin marketplace add s977043/PlanGate && claude plugin install plangate@plangate --scope local
codex plugin marketplace add s977043/PlanGate && codex plugin add plangate@plangate
```

> **Codex は 2 段階**: `marketplace add`（marketplace 登録）だけでは plugin はロードされません。`codex plugin add plangate@plangate` まで実行してください。`codex plugin list` が `installed, enabled` になれば完了です。`.codex/skills/` へ直接展開したい場合は clone 後に `sh install.sh --codex`（別経路。`codex plugin add` は実行されません）。

### install.sh を使う

```bash
git clone https://github.com/s977043/plangate.git ~/plangate
cd path/to/your-project
sh ~/plangate/install.sh   # .claude/ と .codex/ を自動検出
```

`install.sh` は、自分で作成したファイルだけを `plangate-owned-v2.json` に記録し、`--force` の更新と `--uninstall` の対象をそのファイルに限ります。`--target` に symlink を指定した場合は、解決後のディレクトリへ導入します。この所有の記録と保護は `.claude/` への導入（`--claude`）に限ります。`.codex/` への導入（`--codex`）は別のスクリプトが行い、既存の `SKILL.md` を上書きし、同梱リソースのディレクトリを作り直して同期します。`.codex/skills/` の中に自分のファイルを置いている場合は、先にバックアップしてください。

#### Migrating from a v1 manifest

旧版の `install.sh` が作った `plangate-manifest.json`（v1）は、導入前からあったファイルも記録しうるため、現在の installer は所有の根拠にしません（内容も読みません）。v1 だけがある導入先では次のように動きます。

| 操作 | 結果 |
| --- | --- |
| `--force` つきの導入 | 何も書かずに rc=1 で止まる |
| `--force` なしの導入 | 既存のファイルは `protected existing` のまま残し、新しい配布ファイルだけをコピーする（rc=0、警告あり） |
| `--uninstall` | 何も消さずに rc=1 で終わる |

v1 から移行する手順は次のとおりです。installer はファイルを自動では消しません。

1. 導入先の `.claude/` をバックアップする。
2. `plangate-manifest.json` の `files` を確認する。値は絶対パスで、ディレクトリも含まれる。**導入前からあったファイルも含まれうるので、記載されていても PlanGate のものとは限らない。**
3. 各ファイルを、manifest の `version` の tag の配布物と 1 件ずつ比較する。`files` のディレクトリは、中のファイルごとに比較する。`<clone>` は PlanGate の clone、`<相対パス>` は導入先の `.claude/` からの相対パス。

   ```sh
   git -C <clone> show "v<version>:plugin/plangate/<相対パス>" > "${TMPDIR:-/tmp}/plangate-v1.cmp" && cmp -s "${TMPDIR:-/tmp}/plangate-v1.cmp" <導入先のファイル>
   ```

   `<clone>` と `<導入先のファイル>` に空白などを含む場合は `'...'` で囲む。tag やファイルがなく `git show` が失敗したときは `cmp` を実行せず、終了コードは 0 にならない。

   終了コードが 0 のファイルだけを手で削除してよい。ただし削除の前に次の 2 点を確かめ、どちらかに当てはまるものは残す。
   - 導入前に、同じ内容のファイルを自分で置いていないか（内容が一致しても、旧版は導入前からあったファイルを記録している場合がある）
   - そのファイルから導入先の `.claude/` までの親ディレクトリに symlink がないか（`ls -ld` で確かめる。symlink があると、比較と削除が導入先の外のファイルに及ぶ）不一致のもの、tag やファイルが見つからないもの、判断できないものは残す。空になったディレクトリは `rmdir` で消す（`rm -r` は使わない）。
4. `plangate-manifest.json` を `plangate-manifest.json.bak` に改名する（削除しない）。
5. `sh <clone>/install.sh --claude --target <導入先の .claude>` を実行する。新しく置いたファイルは `plangate-owned-v2.json` で管理される。
6. 残したファイルは `protected existing` と表示され、**以後 `--force` でも更新されず、撤去もされない**。新しい版が欲しいファイルは、内容を確認してから手で削除し、再度導入する。すべて残した場合は `copied=0` で `plangate-owned-v2.json` は作られないが、導入は rc=0 で正常に終わる。このとき所有の記録がないので、`--uninstall` は rc=1 で何も消さない。

v1 と `plangate-owned-v2.json` が共存している導入先（`--force` なしで導入した場合など）では、installer は v2 に記録したファイルだけを更新・撤去し、v1 の時代に置かれたファイルは `--force` でも更新しません（rc=0）。v1 の時代のファイルも更新したい場合は、上の手順 2〜4 を行ってから導入し直してください。旧版の installer で撤去すると v1 を根拠に削除するため、使わないでください。

## 同梱範囲

> **版と件数の正**: 同梱物の version は `plugin/plangate/.claude-plugin/plugin.json` の
> `version` が正です（本文に版番号を転記しません）。各カテゴリの **全一覧の正は
> [`plugin/plangate/README.md`](../plugin/plangate/README.md) の `### Agents` /
> `### Skills` / `### Commands` / `### Rules`** にある再現コマンドの出力です。
> 本ページの表は**役割の説明を目的とした抜粋**であり、**件数は契約値として
> 扱わないでください**。

### Skills

全一覧は [`plugin/plangate/README.md`](../plugin/plangate/README.md) の `### Skills` を参照。以下は役割説明のための**抜粋**:

| Skill | 役割 |
|-------|------|
| `brainstorming` | アイデア → 設計書（PBI INPUT PACKAGE）への昇華 |
| `diff-audit` | 変更内容の体系的セルフレビュー（C-1 チェック項目一式 / 旧 self-review。項目定義の正本: [`docs/working/templates/review-self.md`](working/templates/review-self.md)） |
| `subagent-driven-development` | サブエージェント駆動の2段階レビュー開発 |
| `systematic-debugging` | エビデンスベースの体系的デバッグ |
| `codex-multi-agent` | Codex マルチエージェント連携 |
| `subagent-team-design` | タスク規模・モードに応じたマルチエージェントチーム設計（旧 setup-team、#800 で改名） |
| `intent-classifier` | User Request を 8 分類（feature/bug/refactor/exploratory 等） |
| `skill-policy-router` | Intent + Mode → GatePolicy（requiredSkills 等）決定 |
| `evidence-ledger` | 証拠記録・Completion Gate 連携 |
| `design-gate` | high-risk 以上での設計 Artifact 8 項目必須チェック |
| `review-gate` | 6 観点レビュー・critical finding → Completion Gate ブロック |
| `context-packager` | Allowed Context 6 要素の構造化出力 |
| `subagent-dispatch` | 依存関係グラフ生成・並列実行可能タスク特定・dispatch |
| `pr-decision` | Evidence Ledger + Review Gate から APPROVE/BLOCK/CONDITIONAL 判定 |

### Commands

全一覧は [`plugin/plangate/README.md`](../plugin/plangate/README.md) の `### Commands` を参照。

| Command | 役割 |
|---------|------|
| `/working-context` | チケット単位の作業コンテキスト管理 |
| `/ai-dev-workflow` | PlanGate ワークフロー起動（plan → exec 等） |
| `/ai-loop-workflow` | ai-loop-workflow（human-on-the-loop 裁定ループ）の明示起動 |
| `/codex-mvp-split` | Codex 向け MVP / バックログ分割 |
| `/plangate-setup` | PlanGate セットアップ（setup-coordinator へ委譲） |

### Agents

責務別エージェント定義を同梱（全一覧は [`plugin/plangate/README.md` の `### Agents`](../plugin/plangate/README.md) を参照）。主要なもの:

| Agent | 役割 |
|-------|------|
| `workflow-conductor` | PlanGate 全フェーズの制御 |
| `spec-writer` | PBI → plan/todo/test-cases 生成 |
| `implementer` | TDD 実装 |
| `linter-fixer` | L-0 リンター自動修正 |
| `acceptance-tester` | V-1 受入検査 |
| `code-optimizer` | V-2 コード最適化 |
| `orchestrator` | 親 PBI 分解・統合の最終統括 |
| `qa-reviewer` | handoff 中核作成・要件適合確認 |

上表以外にも同梱エージェントがあります。**同梱されている全エージェント名の正**は
[`plugin/plangate/README.md`](../plugin/plangate/README.md) の `### Agents` に置いた再現コマンドの出力です
（このページに名前を再掲すると、追加・削除のたびに片側だけ腐るため再掲しません）。

### Rules

全一覧は [`plugin/plangate/README.md`](../plugin/plangate/README.md) の `### Rules` を参照。

| Rule | 内容 |
|------|------|
| `hybrid-architecture.md` | v7 ハイブリッドアーキテクチャ Rule 1〜5（配置責務） |
| `mode-classification.md` | 5 段階モード分類基準（ultra-light/light/standard/high-risk/critical） |
| `orchestrator-mode.md` | Orchestrator Mode の Gate 条件・AI 自己完結禁止条項 |
| `responsibility-classes.md` | 責務 4 分類（AI/Human/CI/Workflow-owned） |
| `review-principles.md` | CI/ローカル共通のレビュー判定フレーム |
| `working-context.md` | `docs/working/` 配下の作業コンテキスト管理ルール |

> 注: `design-gate` / `review-gate` / `evidence-ledger` 等は **rules ではなく skills** として `plugin/plangate/skills/` に同梱されています。

## 対象外の理由

### プロジェクト固有 agents (plugin 未同梱)

以下は特定プロジェクトのインフラ/フレームワーク前提を持つため、汎用配布には不適合です:

| Agent | 固有前提 |
|-------|---------|
| `backend-specialist` | Laravel 11、クリーンアーキテクチャ |
| `frontend-specialist` | TypeScript、特定フレームワーク |
| `database-architect` | PostgreSQL 16、Eloquent ORM |
| `devops-engineer` | AWS ECS + CodeBuild + CodeDeploy + Terraform |

**入手方法**: 必要に応じ、plangate リポジトリから個別にコピー:

```bash
git clone https://github.com/s977043/plangate.git
cp plangate/.claude/agents/backend-specialist.md your-project/.claude/agents/
```

### 専門用途 agents (plugin 未同梱)

以下は opt-in 想定のため、本 plugin には含めません。必要時に手動追加、または将来的に別 plugin として提供予定:

- `security-auditor`, `penetration-tester`, `performance-optimizer`

### 補助 agents (plugin 未同梱)

運用熟成後に追加検討:

- `migration-agent`, `research-analyst`, `explorer-agent`, `project-planner`, `retrospective-analyst`, `scrum-master`, `agile-coach`, `documentation-writer`, `debugger`, `prompt-engineer`, `orchestrator`, `claude-code-reviewer`, `skill-designer`, `test-engineer`, `release-manager`

※ `test-engineer` と `release-manager` は現時点で `.claude/agents/` に存在しません（implementer が兼務、release-manager は critical モード時のみ必要）。

### Codex CLI 対応

本 plugin は **Claude Code と Codex の両方に対応**しています。

- **Claude Code**: `plugin/plangate/` 配下の agents / skills / commands / rules を使用
- **Codex**: `codex plugin marketplace add s977043/PlanGate` **＋** `codex plugin add plangate@plangate`（2 段階。marketplace 登録だけでは plugin はロードされない）。または `install.sh --codex` で `.codex/skills/` へ直接展開

詳細は [plugin/plangate/README.md の Codex インストール手順](../plugin/plangate/README.md) を参照してください。

## Plugin 内 Rules 参照規則

plugin 内 agents から rules を参照する場合、plugin ルート相対パスを使用:

```markdown
> 判定基準の正本: `plugin/plangate/rules/mode-classification.md`
```

従来の `.claude/rules/` 参照は legacy 側で有効、plugin 側では書き換え済み。

## Plugin 内 Agent/Skill 呼び出し規則

### Skills

```text
# 基盤系（5）
plangate:brainstorming
plangate:diff-audit
plangate:subagent-driven-development
plangate:systematic-debugging
plangate:codex-multi-agent

# Control OS / 統制系（plugin 同梱の統制スキル群）
plangate:subagent-team-design
plangate:intent-classifier
plangate:skill-policy-router
plangate:evidence-ledger
plangate:design-gate
plangate:review-gate
plangate:context-packager
plangate:subagent-dispatch
plangate:pr-decision
```

### Agents

```python
Task(subagent_type="plangate:workflow-conductor", ...)
Task(subagent_type="plangate:spec-writer", ...)
# ...他も同様
```

### Commands

Commands は `/command-name` 形式でそのまま呼び出し可能。解決順（plugin vs legacy）は Claude Code 内部仕様に従う。

## 手動コピー版からの移行（#224）

`.claude/commands/` 等を手動コピー / 派生して運用している消費側
（ai-agent-template / growth-lab 等）向けの **手動コピー起点の移行手順**・
**Plugin 安定性宣言**・**バージョン同期メカニズム（release archive 方式）**・
**カスタマイズ API（overlay precedence）** の正本は
[`docs/ai/plugin-stability-and-sync.md`](ai/plugin-stability-and-sync.md)。
本ドキュメント（段階移行・FAQ）と併用する。

## 既存利用者向け段階的移行手順

### Phase 1: 評価（推奨: 1 週間程度）

```bash
# 1. plugin/plangate/ の存在を確認
ls plugin/plangate/

# 2. 既存の .claude/ と並行稼働させ、違和感なく使えるかテスト
# plugin 経由と legacy 経由の両方を使ってみる
```

### Phase 2: 部分移行

特定プロジェクトで plugin 側に切り替えたい場合、Claude Code の plugin 有効化設定を変更:

- このプロジェクトだけに適用する場合: 上の「インストール方法」のとおり local scope で導入する（scope と有効状態は `claude plugin list` で確認）
- プロジェクトで共有する場合: project scope にして、対象プロジェクトの `.claude/settings.json` で plugin を有効化する
- プロジェクト固有の拡張（backend-specialist 等）は `.claude/agents/` に残す

撤去方法は導入した scope で異なります。[Plugin README の「やめ方と残るもの」](https://github.com/s977043/PlanGate/blob/main/plugin/plangate/README.md#やめ方と残るもの) を参照してください。

### Phase 3: 完全移行（将来、オプション）

plugin の安定性を十分確認後、以下を段階的に実施:

- プロジェクトローカルの `.claude/{skills,commands,agents,rules}/` のうち、plugin で代替可能なものを削除
- プロジェクト固有のカスタマイズは `.claude/` に残す
- plugin は読み取り専用の base layer、`.claude/` は project-specific override として使い分け

**注意**: 完全移行は必須ではありません。デュアル運用のままでも問題ありません。

## 将来計画

### 完了済み（〜2026-04）

- [x] Plugin の runtime 検証（統合）完了
- [x] Plugin バージョン 0.5.0（Gate 基盤・エージェント統制スキル追加）
- [x] plugin 利用例の collection（`examples/` に追加）
- [x] 多言語化（`README.md` 日本語化、英語版を `README_en.md` として分離）
- [x] CLI テストスイート（`tests/run-tests.sh`）と CI workflow
- [x] Workflow DSL (YAML) を `bin/plangate validate --mode` から参照（v8.0.0 / v8.1.0）
- [x] Provider CLI 統合: Gemini review (`bin/plangate review`) / OpenCode exec (`bin/plangate exec`)（v8.1.0）

### 短期（〜3 ヶ月）

- [ ] Hooks の実装本体（deterministic hooks: lint 自動実行、C-1 トリガー等）
- [ ] Workflow DSL を実行層に接続（現在は CLI 検証のみ。ランタイム実行ループ未統合）

### 長期（6 ヶ月〜）

- [ ] Marketplace 公開の検討（Claude Code 公式 marketplace）
- [ ] Codex CLI との統合 plugin（別 package として）

※ 上記は現時点の構想であり、確約ではありません。

## FAQ

### Q. plugin を入れると既存の `.claude/` は動かなくなりますか？

**A.** いいえ。デュアル運用により、既存の `.claude/` はそのまま動作します。

### Q. plugin 版と `.claude/` 版で挙動に違いはありますか？

**A.** 同梱されている skills / commands / agents / rules の **内容は原本と完全一致**（rules 参照パスのみ plugin 内パスに書き換え）です。挙動の差はありません。

### Q. 自分のプロジェクト固有 agents を plugin に追加したい

**A.** 本 plugin 自体の改変は推奨しません。代わりに、利用先プロジェクトの `.claude/agents/` に配置してください。Claude Code は plugin 側と project 側を統合して認識します。

### Q. Codex CLI でも使える？

**A.** はい。`codex plugin marketplace add s977043/PlanGate` **に続けて** `codex plugin add plangate@plangate` を実行してください（marketplace 登録だけでは plugin はロードされません）。`.codex/skills/` へ直接展開する場合は `sh install.sh --codex` を使います。Claude Code と Codex 両対応の `.claude-plugin/marketplace.json` と、Codex 用の `plugin/plangate/.codex-plugin/plugin.json` が含まれています。

### Q. 既存の `ai-dev-workflow` command がどう動くか分からない

**A.** plugin 導入前: `.claude/commands/ai-dev-workflow.md` が呼ばれる。plugin 導入後: Claude Code の解決順に依存（plugin 優先 or 同名の後勝ち）。明示的に plugin 側を呼ぶ場合は `plangate:ai-dev-workflow` 形式を試してください（runtime 検証推奨）。

## 参考リンク

- 親 Issue: [#16](https://github.com/s977043/plangate/issues/16)
- 子 Issues:
  - [#17 skeleton](https://github.com/s977043/plangate/issues/17)
  - [#18 skills + commands](https://github.com/s977043/plangate/issues/18)
  - [#19 agents + rules](https://github.com/s977043/plangate/issues/19)
  - [#20 README + migration note (this doc)](https://github.com/s977043/plangate/issues/20)
- Plugin manifest: [plugin/plangate/.claude-plugin/plugin.json](../plugin/plangate/.claude-plugin/plugin.json)
- Plugin README: [plugin/plangate/README.md](../plugin/plangate/README.md)
