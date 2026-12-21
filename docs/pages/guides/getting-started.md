# はじめる（Getting Started）

> **Status**: Stable
> **Review cadence**: Monthly
> **Owner**: Product / Maintainer

## PlanGate とは

**AI駆動開発の品質を、計画からつくる。**

PlanGate は、担当者と AI が実装前に「何を変えるか」「何を変えないか」「どう確かめるか」を決め、実装後にその条件を満たしたかを検証するための OSS です。計画や進捗、判断の根拠をファイルに残すので、作業を中断しても Claude Code と Codex の間で引き継げます。

承認付きの標準フローでは、必要な承認を得てから本番コードの実装に進みます。

詳しくは [Product Overview](../explanation/product/overview.md) を参照してください。

## 前提条件

- Claude Code または Codex CLI
- Git リポジトリ
- GitHub アカウント

## インストール

### Marketplace から（推奨）

検証用 Git プロジェクトのルートで、`plugin` に対応する CLI を一つ選びます。GitHub への接続が必要です。Marketplace の登録だけでは導入は完了しません。プラグインには承認を強制する Hook は同梱されません。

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

一覧で `plangate@plangate` が Claude Code では local・enabled、Codex では installed・enabled ともに true なら導入成功です。続けて [Claude Code・Codex で最初の計画を作る](./first-plan.md) に進みます。

#### プラグインを撤去する場合のみ

導入した方の行だけを実行します。

```bash
claude plugin uninstall plangate@plangate --scope local --keep-data
codex plugin remove plangate@plangate
```

撤去後は同じ一覧で導入状態を再確認してください。配布元の登録や生成した計画は残ります。詳細は [Plugin README](https://github.com/s977043/PlanGate/blob/main/plugin/plangate/README.md) を参照してください。

### 代替手段（直接展開）

オフライン用に事前取得する場合などに限り、プラグインとの併用を避けてください。撤去時に既存ファイルを削除するおそれがあるため、事前にバックアップしてください（[#1636](https://github.com/s977043/PlanGate/issues/1636)）。

```bash
git clone https://github.com/s977043/plangate.git ~/plangate
cd path/to/your-project
sh ~/plangate/install.sh
```

---

## 3ステップで始める（Phase 0 体験）

Phase 0 は「Day 1 で体験する」フェーズです。ultra-light モードで 1 タスクを最後まで完了し、PlanGate の基本的な流れを体感します。plan / C-1〜C-4 / V-1〜V-4 / エージェント / フック / metrics はすべて不要です。まず動かすことが目的です。

以下はプラグイン単体の手順とは別です。Git、POSIX シェル、Python 3 を用意し、PlanGate 本体を clone した検証用リポジトリのルート（`bin/plangate` がある場所）で実行してください。例の番号は未使用のものに置き換えます。

### ステップ 1: リポジトリに PlanGate を設定する

```bash
bin/plangate init TASK-9876
```

`init` コマンドは `docs/working/TASK-<番号>/` ディレクトリを作成し、作業コンテキスト管理の起点となるファイルを配置します。Phase 0 では `.claude/settings.json` の hooks 未配線でも問題ありません。

### ステップ 2: 最初のタスクを ultra-light で実行する

ultra-light モードは typo 修正・設定値変更・コメント修正など、影響範囲が最小のタスクに使います。

1. 変更したいファイルを直接編集する（plan.md は任意）
2. 変更をコミットする
3. `bin/plangate doctor` でハーネスの健全性を確認する

```bash
# doctor で現在の設定状態を確認する
bin/plangate doctor
```

Phase 0 では plan.md や C-1〜C-4 のゲートはスキップして構いません。成果物は変更そのものです。

### ステップ 3: plan → exec → PR の流れを確認する

ultra-light での体験後、次の流れが PlanGate の基本サイクルです。

```text
PBI INPUT → plan.md 生成 → C-3 人間承認 → exec（実装）→ PR → C-4 レビュー → Done
```

この流れを意識した上で、次のフェーズ（Phase 1: 計画導入）へ進むと、`pbi-input.md → plan.md` の生成を体験できます。

## 次のステップ

- [導入経路ごとの承認ゲートと Hook の保護範囲を確認する](../reference/hook-coverage.md)
- **段階的導入ガイド**: [https://github.com/s977043/PlanGate/blob/main/docs/staged-adoption-guide.md](https://github.com/s977043/PlanGate/blob/main/docs/staged-adoption-guide.md) — Phase 0 〜 Phase 3 の成長パスと、各フェーズで使うコンポーネントの詳細
- **高品質な実行計画ができるまで**: [../explanation/product/plan-creation-process.md](../explanation/product/plan-creation-process.md) — PBI INPUT から C-3 承認まで、計画を生むプロセスの解説
- **Product Overview**: [../explanation/product/overview.md](../explanation/product/overview.md) — PlanGate の概要、対象ユーザー、価値、仕組み

## 関連ページ

- [Product Overview](../explanation/product/overview.md)
- [高品質な実行計画ができるまで](../explanation/product/plan-creation-process.md)
- [Demo Script](./product-demo-script.md)
- [Product FAQ](../reference/product-faq.md)
- [段階的導入ガイド（GitHub）](https://github.com/s977043/PlanGate/blob/main/docs/staged-adoption-guide.md)
