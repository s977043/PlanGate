# Why PlanGate

> **Status**: Stable
> **Review cadence**: Monthly
> **Owner**: Product / Maintainer
> **これは何**: PlanGate 導入検討者が最初に読む 1 ページ。3 分で「自分に必要か」を判断し、5 分で導入を始められるように構成しています。

**AI駆動開発の品質を、計画からつくる。**

PlanGate は、担当者と AI が実装前に「何を変えるか」「何を変えないか」「どう確かめるか」を決め、実装後にその条件を満たしたかを検証するための OSS です。計画や進捗、判断の根拠をファイルに残すので、作業を中断しても Claude Code と Codex の間で引き継げます。

たとえば通知の重複を防ぐ場合、同じ ID が 1 回の処理で複数回現れたらまとめるのか、別の処理でもまとめるのかで、期待する結果は変わります。[導入済みの方は最初の計画を作る](../../guides/first-plan.md) で、この違いを受入条件にする例を試せます。

承認付きの標準フローでは、必要な承認を得てから本番コードの実装に進みます。Marketplace 版には承認を強制する Hook は同梱されません。

---

## こんな課題、ありませんか

AI 開発で次のいずれかに心当たりがあれば、PlanGate が効きます。

- AI が「良かれと思って」スコープ外まで先回りし、**間違ったものを速く作ってしまう**
- 全ステップを監視するのは重い。かといって **フル自律は怖い**。中間がない
- レビューしたいのに、AI の作業が **会話ログにしか残らず**、後から説明できない
- OSS は入れてみたが **「どこまで使えばいいか」が不明** で定着しない
- 複数の AI ツールを併用していて、**特定 SaaS にロックインされたくない**

---

## PlanGate が固定する 3 つの価値

| 価値 | 何が起きるか | 主に効く人 |
| --- | --- | --- |
| **間違ったものを速く作るリスクを止める** | 承認付きの標準フローでは、C-3 承認を得てから本番コードの実装に進む。何を作るか・Done は何かを実装前に成果物として固定し、AI の先回りをワークフローで抑える（技術的に止まる範囲は[導入経路](../../reference/hook-coverage.md)と Hook の設定で異なる） | PM / PO / EM |
| **承認境界を 2 ゲートに集約** | 人間判断を C-3（実装前の計画承認）と C-4（PR 最終レビュー）の 2 点に集約。APPROVE / CONDITIONAL / REJECT の三値で残す。過剰監視でもフル自律でもない中間設計 | EM / CTO / Tech Lead |
| **会話ログでなく成果物で監査できる** | plan / review / verification / handoff を `docs/working/` に残す。Hook を配線して対象 TASK を指定すると、承認後の plan 改変（plan_hash）を検知できる（既定は警告。[Hook ごとの既定挙動](../../../ai/hook-enforcement.md)） | CTO / 監査・規制対応チーム |

さらに、

- **段階的に採用できる**: Phase 0（ultra-light で 1 タスク体験）から Phase 3（フル運用）まで、必要な分だけ。「全部使わないと意味がない」を避ける設計。
- **ロックインなし**: 成果物は全て Markdown で provider 非依存。Claude Code / Codex 両対応、SaaS 前提なし。

> **損益分岐点の目安**: 3 人以上 & 3 ヶ月以上続くプロジェクトで効果が出ます。単発の使い捨てスクリプトには過剰です。

---

## 自律エージェントフレームワークとの違い

| 観点 | 自律エージェントフレームワーク | PlanGate |
| --- | --- | --- |
| 最適化する対象 | 自律性・速度・タスク完遂 | 承認境界・監査可能性・スクラム親和性 |
| 人間の関与 | 最小化する | C-3 / C-4 の 2 点に**集約して固定**する |
| AI ツールとの関係 | それ自体が実行主体 | 実行エージェントの**上位ハーネス**（代替ではなく接続） |
| 成果物 | 主にコード | plan / review / verification / handoff（全て Markdown） |

PlanGate は「AI をどれだけ自由に走らせるか」ではなく、**「どこで人間が止め、何を証跡として残すか」** を設計するためのレイヤーです。

---

## 3 ステップで始める

手順は次の 3 ステップです。

### 1. Marketplace から導入

**Claude Code セッション内:**

```text
/plugin marketplace add s977043/PlanGate
/plugin install plangate@plangate
```

**CLI から（Claude Code / Codex 両対応, v8.11.0〜）:**

```bash
# Claude Code
claude plugin marketplace add s977043/PlanGate
claude plugin install plangate@plangate --scope local

# Codex（marketplace 登録 → プラグイン追加）
codex plugin marketplace add s977043/PlanGate
codex plugin add plangate@plangate
```

> **次のステップ 2・3 を実行するには、PlanGate リポジトリの clone が必要です。** Marketplace 導入はスキル / コマンドを配布しますが、承認を強制する Hook は同梱されません。`bin/plangate` と Hook スクリプトは PlanGate リポジトリに含まれます。clone してそのルートで作業してください。
>
> ```bash
> git clone https://github.com/s977043/PlanGate.git
> cd PlanGate   # 以降のコマンドはこのルートで実行
> ```
>
> **前提**: `python3`（hook / doctor が使用）。`python3 --version` で確認できます。Hook を配線する場合は `jq` と `sed` も必要です。

### 2. Hook を配線する（承認の強制を試す場合）

Phase 0 の体験だけなら不要です。`bin/plangate doctor --fix` は PlanGate 本体リポジトリの Claude Code 向け設定（`.claude/settings.json`）に Hook を追加します。別の導入先プロジェクトや Codex の Hook は配線しません。

配線しても、すべての操作が止まるわけではありません。plan.md がない・C-3 未承認の編集は既定では警告だけで通り（`PLANGATE_HOOK_STRICT=1` で block）、Hook の対象外の経路もあります。子 PBI の forbidden_files の検査は、対象 TASK と対象ファイルを環境変数で渡したときだけ動き、配線しただけでは動きません。何が止まるかは [Hook ごとの既定挙動](../../../ai/hook-enforcement.md)（§0.1・§0.2）で確認してください。PlanGate リポジトリのルートで実行します。

```bash
bin/plangate doctor --fix
# 事前に差分を確認したい場合
bin/plangate doctor --fix --dry-run
# CI など非対話環境
bin/plangate doctor --fix --yes
```

### 3. Phase 0 を体験 — ultra-light で 1 タスク完了

同じく PlanGate リポジトリのルートで実行します。

```bash
bin/plangate init <TASK-番号>   # 例: bin/plangate init TASK-0001
# 対象ファイルを直接編集してコミット
bin/plangate doctor             # ハーネスの健全性を確認
```

ultra-light モードでは計画フェーズを省略し、**1 タスクを最後まで通す体験** に集中できます。ステップ 2 を省いた場合、`bin/plangate doctor` は Hook 未配線の項目を FAIL と表示します。Phase 0 では想定どおりの結果です。ステップ 2 の Hook を配線したあとに Claude Code で編集すると、対象 TASK の指定（`PLANGATE_HOOK_TASK`）がない編集は、doc-light などの例外を除いて止められます。

---

## 段階的に広げる

最初から全部使う必要はありません。チーム合意の上で、フェーズ境界ごとに強度を上げていきます。

| Phase | やること | ゲート強度 |
| --- | --- | --- |
| **Phase 0** | ultra-light で 1 タスクを最後まで完了。ツールに慣れる | なし（Hook 未配線でも可） |
| **Phase 1** | 計画を書く習慣をつける。`PBI INPUT → plan.md` を light モードで運用 | C-1 簡易（EH-1 は warning） |
| **Phase 2** | standard モードで、C-3 承認を得てから exec する運用を確立する | C-1 + C-3（EH-1〜EH-3 は warning） |
| **Phase 3** | Hook を strict へ昇格し、外部レビューとメトリクスを回す | C-1〜C-4 + V-3（strict。[止まらない経路もある](../../../ai/hook-enforcement.md)） |

### 成功イメージ

- **導入 1 週間後**: 「何を作るか」が plan.md として残る。レビューが会話ログ追跡から成果物確認に変わる。
- **導入 1 ヶ月後**: C-3 / C-4 の 2 ゲートがチームの標準リズムになり、Hook を配線していれば承認後の計画の改変に気づける。AI 作業の成功・失敗を後から説明できる状態が定着する。

> Phase の詳細・各コンポーネントの昇格手順は [段階的導入ガイド][staged-adoption] を参照してください。

---

## まず試す

迷ったら **Phase 0 を 1 タスクだけ** 試してください。チーム全体の合意も、フル運用の決断もまだ要りません。`git clone` → `bin/plangate init TASK-0001` → 編集してコミット → `bin/plangate doctor` で、基本の流れを体験できます。合わなければ捨てるだけ、コストはほぼゼロです。

---

## 導入後も「育つ」— 継続的に改善されるハーネス

ツールは導入した瞬間が完成形になりがちで、半年後には現場とずれていきます。PlanGate は固定されたワークフローではなく、**製品自身を測りながら改善し続けるハーネス**です。だから、今効くだけでなく、使い続けるほど現場に合っていきます。

### 思いつきでなく、測って決める

PlanGate には製品自身を育てる改善ループが組み込まれています。「感覚で仕様を足す」のではなく「測って判断する」ため、機能は思いつきで膨らまず、現場に効いたものだけが残ります。

```text
仮説 → 変更 → eval（評価）→ 計測 → 採用 / rollback → 振り返り
```

- **変更を評価で検証する**: 改善仮説を立てて変更し、良くなったかを評価と実利用シグナルで測る
- **効いたものだけ残す**: 良ければ採用、悪ければ巻き戻す
- **学びを次へ回す**: AI の成果物が本当にチームに残ったか（Keep Rate）まで指標として追う

改善ロードマップの Phase 0〜6 と、ガバナンス・計画品質チェックの項目は完了しています。一方で、Codex CLI の Hook 強制のように、完了扱いを取り消して「未達成」に訂正した項目もあります。こうした訂正もロードマップに残します。

### 進化しても、承認境界は動かさない

継続改善は「なんでも自動化して暴走させる」ことではありません。**C-3 / C-4 の人間ゲートと検証は弱めず、LLM の判定を最終ゲートにもしません。** 守るべき承認境界は固定したまま、使い心地と品質だけを磨き続けます。これが「速度を落とさず統制を保つ」という本ページの主張を、リリースを重ねても裏切らない理由です。

> 改善ループとロードマップ、およびこれまでの実績の詳細は [Harness Improvement Roadmap][roadmap] を参照してください。

---

## 次に読むもの

| ドキュメント | 内容 |
| --- | --- |
| [はじめる（Getting Started）](../../guides/getting-started.md) | 3 ステップで基本的な流れを手を動かして体験する |
| [段階的導入ガイド][staged-adoption] | Phase 0 〜 Phase 3 の成長パスと各フェーズで使うコンポーネント |
| [Product FAQ](../../reference/product-faq.md) | 導入検討時の FAQ / 反論処理 |
| [Product Overview](./overview.md) | 概要、対象ユーザー、価値、仕組み |
| [Positioning](./positioning.md) | 競合・代替手段との差別化 |
| [Harness Improvement Roadmap][roadmap] | 継続改善ループとロードマップ、および実績の詳細 |

[staged-adoption]: ../../../staged-adoption-guide.md
[roadmap]: ../../../ai/harness-improvement-roadmap.md
