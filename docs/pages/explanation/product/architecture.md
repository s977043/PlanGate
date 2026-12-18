# PlanGate のアーキテクチャ

[English quickstart and approval boundaries](../../guides/first-plan-en.md)

> **Status**: Draft
> **Review cadence**: Quarterly
> **Owner**: Engineering / Maintainer
> **Source revision**: [e8d977f](https://github.com/s977043/PlanGate/commit/e8d977fd5a496134af6a79d20ec76544f791c8fd)（2026-12-07 JST 確認）

AI がコードを書く速さと、意図した成果を得られることは別の問題です。PlanGate は、実装前に目的・変更範囲・受入基準を明確にし、計画の品質を承認と検証で実装まで保つためのガバナンス優先ハーネスです。

このページは設計を理解するための解説です。既存の契約・ルール・実行権限を変更しません。詳細を調べるときは [日本語リファレンス](../../reference/architecture-reference.md) を使用してください。

## 1. 何を解決するか

| AI 開発で起きること | PlanGate の考え方 |
| --- | --- |
| 要求の解釈が実装中に変わる | PBI、計画、受入基準を実装前に揃える |
| 頼んでいない変更が増える | 変更範囲と承認対象を明確にし、逸脱時は止まる |
| 「できました」と報告するが動かない | 実行証拠と受入条件を照合し、失敗・未実行も残す |
| セッションを変えると判断が変わる | 会話履歴だけでなく正本 artifact を引き継ぐ |

スクラムのイベントや PO の価値判断を置き換える仕組みではありません。PBI の実現と PR の最終承認までを支えます。マージ後の本番リリース、デプロイ、公開告知は別の運用責務です。

「No approved plan, no code」は標準の guarded flow の原則です。導入初日の Phase 0（ultra-light）には省略可能な工程があり、ai-loop には条件付きの別経路があります。例外の適用を Mode 名だけで判断してはいけません。

出典: [Product Overview](./overview.md)、[Core Contract](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/core-contract.md)、[段階的導入ガイド](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/staged-adoption-guide.md)。

## 2. 統制層と実行層

v7 で文書化されたハイブリッド設計の基本は、統制を保ちながら実行を組み替えられることです。

```text
Intent / PBI
    ↓
統制層：GATE / STATUS / APPROVAL / ARTIFACT
    │ 進行可否・承認・正本・状態
    ↓
実行層：Workflow ─ Skill ─ Agent
    │   工程       手順    担当責務
    ↓
成果物・検証証拠・handoff → 次の判断
```

| 層 | 決めること | 決めないこと |
| --- | --- | --- |
| 統制 | 承認境界、状態、成果物契約 | 個別の実装手順 |
| Workflow | 工程の順序と完了条件 | 手順や個別 Agent の詳細 |
| Skill | 再利用可能な作業手順・検証観点 | 権限の新設 |
| Agent | タスクを担う責務 | 自分の権限の拡張 |

委譲が利用できない場合は、Core Contract の定める direct-implementer-mode が正規の経路です。実行トポロジの変更は、承認・スコープ・検証の緩和ではありません。

出典: [v7 ハイブリッドアーキテクチャ](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/plangate-v7-hybrid.md)、[Workflow 定義](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/workflows/README.md)、[Core Contract](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/core-contract.md)。

### 指示とコンテキストの構造

Prompt Assembly の設計では、プロンプト内の構造を base contract、phase contract、risk mode contract、model adapter の 4 層に分けます。各実行環境での組み立て方は実装側で扱います。Hook、Tool Policy、CLI validate はプロンプトとは別の責務です。

```text
base contract      不変の実行契約
+ phase contract   工程ごとの成功条件
+ risk mode        リスクに応じた検証深度
+ model adapter    モデル特性に合わせた補正
= プロンプトの構成（設計）
```

Context Lifecycle は、長い会話をそのまま引き継ぐのでなく、計画・状態・判断・証拠を checkpoint にして必要な情報を読み直す方針です。standard 以上の規定された切り替えでは fresh context を使用します。セッションの変更は承認状態や RunState のリセットではありません。

出典: [Prompt Assembly](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/prompt-assembly.md)、[Context Lifecycle](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/context-lifecycle.md)、[Dynamic Context Engine](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/context-engine.md)。

## 3. 実行可能な計画をつくる

標準的な計画フローでは、人間が目的とスコープを定義し、AI が確認質問・事前メトリクス検証・代替案比較を経て計画を構造化します。

```text
PBI → 確認質問・事前検証 → アプローチ比較
              ↓
    plan / todo / test-cases
              ↓
    C-1 → C-2（適用時）→ C-3（着手判断）
              ↓
    実装・検証 → PR → 人間の C-4
```

| 成果物 | 役割 |
| --- | --- |
| `plan.md` | Goal、制約、アプローチ、変更対象、テスト、リスク、Mode |
| `todo.md` | 作業単位、依存関係、担当、ファイル |
| `test-cases.md` | 受入基準（AC）とテストケース（TC）の対応 |
| `handoff.md` | 要件適合、検証結果、既知の課題、引き継ぎ |

C-1 の現行テンプレートは全 25 項目（UI 項目には適用条件あり）。C-2 は適用条件に従って外部 AI がレビューします。レビュー結果を得ることと、実装の承認を得ることは別です。

出典: [高品質な実行計画ができるまで](./plan-creation-process.md)、[Plan Contract](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/contracts/plan.md)、[C-1 テンプレート](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/working/templates/review-self.md)。

## 4. 具体例：通知が二重に届く

以下は説明用に作った架空例です。実際の PlanGate 実行ログではありません。Mode と Gate の適用は実際の変更範囲・リスク・契約で判断します。

| 計画項目 | 記載例 |
| --- | --- |
| Goal | 同一イベントを再処理しても通知を重複送信しない |
| In scope | 重複の原因調査、原因箇所の修正、回帰テスト |
| Out of scope | 通知 API の互換性変更、通知チャネル追加、無関係なリファクタ |
| リスク | 重複排除が正常な別イベントの通知まで抑制する |
| 受入基準 AC-1 | 同一イベントの再処理で送信結果は 1 件 |
| 受入基準 AC-2 | 異なるイベントはそれぞれ従来どおり通知される |

| AC | TC | 必要な証拠 | 結果（例示） |
| --- | --- | --- | --- |
| AC-1 | 同じイベント ID を再処理 | 実行ログ、送信回数 | 未実行 |
| AC-2 | 異なるイベント ID を処理 | 実行ログ、各送信結果 | 未実行 |

実装後に合格条件を作るのでなく、先に検証条件を決めます。原因調査で別サービスの変更が必要になれば、承認済み範囲に含まれると自己判断せず、別 PBI または再計画・再承認へ戻します。

## 5. タスクに応じて統制を選ぶ

Task Mode はタスクのリスク・複雑さ、Level は導入する能力の範囲、導入 Phase は習熟の時間軸です。

| Task Mode | 対象例 | 検証の概要 |
| --- | --- | --- |
| ultra-light | 誤字・コメント修正 | 簡易 V-1 |
| light | 小規模な修正 | V-1 |
| standard | 小規模機能追加 | V-1 / V-3 |
| high-risk | 複数レイヤーに影響 | V-1 / V-2 / V-3 |
| critical | アーキテクチャ・破壊的変更 | V-1〜V-4 |

分類は定量と定性の高い側を採用します。HO、DB スキーマ、公開 API の破壊的変更などの例外規定があります。この表は承認を省略する条件の一覧ではありません。

```text
導入 Level（Task Mode とは別）
1 計画承認
  → 2 handoff
    → 3 hooks / validate
      → 4 metrics / outcome review
        → 5 eval / timeline（一部 experimental）
```

出典: [Mode 分類](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/rules/mode-classification.md)、[段階的導入ガイド](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/staged-adoption-guide.md)、[README](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/README.md)。

## 6. レビュー・検証・承認を分ける

レビューは問題の発見、検証は条件と実際の結果の照合、承認は権限のある主体による次工程の許可です。

| 活動 | 問うこと |
| --- | --- |
| C-1 / C-2 | 計画は要件、スコープ、設計、検証の観点から妥当か |
| V-1 | 受入条件を実際に満たしたか |
| V-3 | 実装の設計品質に問題がないか |
| C-3 / C-3' | 適用される契約に従い実行を許可できるか |
| C-4 | 人間が PR を最終承認できるか |

問題を指摘しただけで、修正の採用や承認が確定するわけではありません。ai-loop の Delivery では指摘を採用するか、根拠付きで不採用とするかを記録します。

Core Contract は承認前の production code 変更禁止、スコープ規律、fresh evidence、検証の誠実性、計画整合、原因調査、二段階レビュー、事実主張の出典突合を Iron Law の 8 項目として定義しています。旧ガイドの 6 項目表記で実行契約を上書きしません。

出典: [Core Contract](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/core-contract.md)、[ai-loop 概念正本](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/workflows/ai-loop/00_concept.md)。

## 7. 書いたルールが本当に効くか

Markdown の規範、Hook の実装、runtime への配線、実際の発火確認は区別します。プラグインをインストールしただけでは Hook 強制は有効になりません。

```text
実装の存在 → 設定・配線・登録 → 発火実測
                                  ├─ 禁止操作を止める
                                  └─ 許可操作を通す
```

### 失敗から得た知見

README の v8.22.0 説明には、linked worktree で EH-3 の Hardening Override が効かなかった問題（[#1277](https://github.com/s977043/PlanGate/issues/1277)）と、EH-12 が非破壊的な Git 操作を誤って止めた問題（[#1326](https://github.com/s977043/PlanGate/issues/1326)）が記録されています。

EH-12 の報告値は次のとおりです。この解説を作成する際に再実行した数値ではありません。

| 対照ケース | 是正前 | 是正後 |
| --- | --- | --- |
| 禁止対象の BLOCK | 32/32 | 32/32 |
| 非破壊的操作の誤 BLOCK | 6/12 | 0/12 |

禁止対象を止めるだけでなく、許可対象を止めないことも確かめる必要があります。利用環境や runtime ごとの強制力は別途検証してください。

出典: [README のリリース説明](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/README.md)、[Hook Enforcement](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/hook-enforcement.md)、[Settings Wiring Contract](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/settings-wiring-contract.md)、[Plugin README](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/README.md)。

## 8. ai-loop：自律性を広げる境界

ai-loop は PlanGate Core を共用し、eligible run に限定した C-3' の裁定と PR 作成後の CI・AI レビュー対応を扱います。

```text
計画 → C-1/C-2（適用時）
  ├─ ai-dev：Human C-3
  │    → 承認 → 実装・検証
  │    → PR_CREATED
  └─ ai-loop：C-3' 裁定
       ├─ AUTO_APPROVED
       │    → provenance を記録
       │    → 実行へ
       ├─ HUMAN_ESCALATED
       │    → Human C-3 で承認
       │    → 実行へ
       └─ BLOCKED → 停止

ai-loop の実行が許可された後
  実装・検証
    ↓
  宣言と実差分の照合（必須）
  強化セルフレビュー（必須）
    ↓
  PR_CREATED
    ↓
  CI・レビュー対応 → MERGE_READY

Human C-4 → マージ → MERGED
```

| 責務 | 範囲・終点 |
| --- | --- |
| PlanGate Core | artifact / gate / validation / evidence / stop rule |
| ai-dev | 計画から `PR_CREATED` |
| ai-loop Delivery | CI とレビュー対応を含む `MERGE_READY` |
| ai-loop Evolution | 完了 run の評価、実験、改善 PR の `MERGE_READY` |
| Human | 例外 C-3、HO・policy、C-4 / merge |

概念上の `MERGE_READY` の完了条件は、CI 全 job green と AI レビュー指摘ゼロまたは全件対応完了（採用・理由付き不採用の記録）です。`MERGE_READY` に達すると人間の C-4 を待ちます。

Delivery の実装は、最新 head の CI と承認済みレビューを照合します。CI の `neutral` と `skipped` は非ブロッキングです。先行する判定で状態が確定せず、最新 head の承認済みレビューがない場合に限り `WAITING_FOR_REVIEW` になります。他の条件を満たしていても、DoD の評価前なら `MERGE_READY_CANDIDATE` に留まります。

出典: [C-3' 裁定表](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/workflows/ai-loop/decision-table.md)、[Delivery の判定実装](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/scripts/ai-loop/delivery.py)。

Phase 1 の rollout policy は lite、clean、reversible、独立 W チェックなどの条件を定め、実機能 auto-approve には #780 slice C の機械算出の順序制約があります。提供元の判定基盤は carve-out され、HO 接触・判定不能・重大な不一致は人間へ escalate します。carve-out には規範層の制約もあり、全条件の機械強制や順序制約の充足を本書は認定しません。

Delivery Loop は一つの run を進め、Evolution Loop は完了 run をもとに別の TASK・Plan・PR で改善を試します。active run のハーネス自己変更は禁止です。人間の判断待ちでも、既に許可された独立作業は継続できます。

出典: [ai-loop 概念正本](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/workflows/ai-loop/00_concept.md)、[rollout policy](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/workflows/ai-loop/rollout-policy.md)、[Decision-Ready Continuation Policy](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/decision-ready-continuation-policy.md)。

## 9. 小さく導入し、設計を応用する

初めは [Getting Started](../../guides/getting-started.md) と [段階的導入ガイド](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/staged-adoption-guide.md) から始め、計画承認、handoff、機械的な強制、評価の順に必要な能力を追加します。Hook の有効化と動作確認は [Plugin README](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/plugin/plangate/README.md) を参照してください。

他のエージェントシステムに応用するなら、実行前の意図とスコープの固定、受入条件と証拠の接続、リスク別の統制、権限者による最終判断、実行と自己改善の分離が候補です。業務領域への適用は提案であり、PlanGate がそれらを実装済みという意味ではありません。

## 10. 確認範囲と次の読み物

本書は上記 Source revision の正本文書と Git tree を参照した解説の初版です。README / Plugin README のバージョン表記は v8.25.0 ですが、公開タグの状態、利用先の Hook 発火、CLI 実走、独立レビュー、サイトビルドはこの解説では確認済みとしません。

- [日本語リファレンス](../../reference/architecture-reference.md)：識別子、主要コマンド、配布資産の索引
- [用語クイックリファレンス](../../reference/glossary.md)：既存の略号・対応表
- [思想と問題設定](./philosophy.md)：背景と設計判断
- [Core Contract](https://github.com/s977043/PlanGate/blob/e8d977fd5a496134af6a79d20ec76544f791c8fd/docs/ai/core-contract.md)：実行時の正本

構成の参考: [pstack のアーキテクチャ解説と日本語リファレンス](https://llyql57e4w.artifactshare.link/)。本文・図は PlanGate の正本に基づき独自に構成しています。
