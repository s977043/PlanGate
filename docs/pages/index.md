# PlanGate Documentation

**AI駆動開発の品質を、計画からつくる。**

PlanGate は、担当者と AI が実装前に「何を変えるか」「何を変えないか」「どう確かめるか」を決め、実装後にその条件を満たしたかを検証するための OSS です。計画や進捗、判断の根拠をファイルに残すので、作業を中断しても Claude Code と Codex の間で引き継げます。

承認付きの標準フローでは、必要な承認を得てから本番コードの実装に進みます。Marketplace 版には承認を強制する Hook は同梱されません。

[導入済みの方は最初の計画を作る](./guides/first-plan.md)

## はじめに読むもの

| ドキュメント | 内容 |
| --- | --- |
| [**Why PlanGate（最初に読む）**](./explanation/product/why-plangate.md) | 導入検討者向け。3 分で「自分に必要か」判断、5 分で導入開始 |
| [はじめる（Getting Started）](./guides/getting-started.md) | 3 ステップで PlanGate の基本的な流れを体験する |
| [Product Overview](./explanation/product/overview.md) | PlanGate の概要、対象ユーザー、価値、仕組み |
| [PM / PO Elevator Pitch](./explanation/product/pm-po-elevator-pitch.md) | PM / PO 向けの短い説明、タグライン、月次見直し観点 |
| [Before / After](./explanation/product/before-after.md) | PlanGate 導入前後で何が変わるか |
| [Positioning](./explanation/product/positioning.md) | 競合・代替手段との差別化、ポジショニング |
| [Product FAQ](./reference/product-faq.md) | 導入検討時の FAQ / 反論処理 |
| [Demo Script](./guides/product-demo-script.md) | 5分 / 15分のデモ手順 |
| [Value Proposition Canvas](./explanation/product/value-proposition-canvas.md) | Customer Jobs / Pains / Gains の整理 |
| [高品質な実行計画ができるまで](./explanation/product/plan-creation-process.md) | PBI INPUT から C-3 承認まで、計画を生むプロセスの解説 |
| [アーキテクチャ解説](./explanation/product/architecture.md) | 統制層・実行層・計画・検証・ai-loop を図解で理解する |
| [日本語リファレンス](./reference/architecture-reference.md) | Gate・Workflow・CLI・配布定義の索引 |
| [Documentation Management](./guides/governance/documentation-management.md) | River-Reviewerを参考にしたドキュメント管理方針 |

## ドキュメント配置方針

PlanGate の公開説明ドキュメントは River-Reviewer を参考に `docs/pages/` 配下で管理する。

- `docs/pages/explanation/`: 背景、思想、プロダクト説明、ポジショニング
- `docs/pages/guides/`: 操作手順、導入手順、デモ手順、運用ガイド
- `docs/pages/reference/`: FAQ、仕様、スキーマ、用語集
- `docs/`: 開発者向け runbook、内部運用、作業ログ、移行メモ

## Main message

PlanGate は、AI が速くコードを書く時代に、PM / PO が守るべき「何を作るか」「なぜ作るか」「Done とは何か」を失わないためのゲート型ハーネスである。

AI は実装前に計画と受入条件を出し、人間が承認してからコードを書く。実装後は検証と handoff を残す。

だから PlanGate は、AI 開発を単なる自動化ではなく、プロダクト価値に接続された開発プロセスに変える。

## 使い始める

> **最短導入**: Claude Code セッションで `/plugin marketplace add s977043/PlanGate` → `/plugin install plangate`。Codex は `codex plugin marketplace add s977043/PlanGate`。

PlanGate を初めて導入する場合は、以下のガイドから始めてください。

- [はじめる（Getting Started）](./guides/getting-started.md) — 3 ステップで PlanGate の基本的な流れを体験する
- [段階的導入ガイド（GitHub）](https://github.com/s977043/PlanGate/blob/main/docs/staged-adoption-guide.md) — Phase 0 〜 Phase 3 の成長パスと、各フェーズで使うコンポーネントの詳細
