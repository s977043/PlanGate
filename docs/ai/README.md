# docs/ai 索引

> **種別**: ガイド
> **効力**: なし（索引。規範は各リンク先の正本が持つ）
> **対象読者**: 両方
> **要約**: docs/ai 配下の文書を、種別・効力・対象読者で引くための入口。迷ったら「この索引の使い方」から読む。

## この索引の使い方

- **plugin 導入者**: 先に「[plugin だけで効くもの / 効かないもの](#plugin-だけで効くもの--効かないもの)」を読む。docs/ai の大半は上流リポジトリでだけ効く。
- **上流の運用者**: 「[承認境界の層図](#承認境界の層図)」の後、[実行契約](#実行契約) と [承認と hook](#承認と-hook) の表から読む。
- **AI 実行者**: 効力が「あり」の文書だけを規範として扱う。「仕様のみ」「履歴」は判断の根拠にしない。

効力の読み方:

| 値 | 意味 |
|---|---|
| あり | 現行の規範。従う |
| 一部 | 一部だけ効く（括弧内が効かない部分） |
| 仕様のみ | 書かれているが未実装・未適用。現行の挙動ではない |
| 履歴 | 時点の記録。参照のみ |

## 承認境界の層図

承認が要るかを判断するときの適用順を示す図。上の層ほど優先する。正本は [`CLAUDE.md`](https://github.com/s977043/PlanGate/blob/main/CLAUDE.md) の「承認境界の適用順（迷ったら上が勝つ）」と [`.claude/rules/responsibility-classes.md`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/responsibility-classes.md) で、この図はその要約。

```mermaid
flowchart TB
  L1["1. HO 対象パス<br/>例外なく Human が適用。C-3 承認や plan_hash 一致があっても AI は編集しない"]
  L2["2. 不可逆・対外操作<br/>merge / 強制 push / 削除 / tag・Release は個別に名指しで承認"]
  L3["3. 自己設置 Gate<br/>AI が宣言した再承認点は、ユーザーが明示解除するまで有効"]
  L4["4. サブコマンド承認<br/>起動したコマンドの定義に書かれた範囲内の生成・更新だけ"]
  L5["5. 上のどれにも当たらない<br/>第 1 原則どおり y/n を取る"]
  L1 --> L2 --> L3 --> L4 --> L5
```

C-3 Autonomous APPROVE は 5 の枠内の運用で、1〜3 を上書きしない（正本: [`.claude/rules/working-context.md`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/working-context.md)）。HO 対象パスの一覧は [`.claude/rules/mode-classification.md`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/mode-classification.md) の例外ルール節が正本。

## plugin だけで効くもの / 効かないもの

`plugin/plangate/` に入っているのは `agents/` `commands/` `rules/` `skills/` と導入用スクリプトだけ。`hooks/` は空（reserved）で、`bin/plangate` と `scripts/hooks/` は入っていない（実測: `ls plugin/plangate/`、`ls -a plugin/plangate/hooks/`）。

| 仕組み | plugin だけで効くか | 補足 |
|---|---|---|
| rules（`.claude/rules/` の写し） | 効く（読み物として） | AI が読んで従う規範。機械では止まらない |
| skills / commands / agents | 効く | 手順と観点。一部は `bin/plangate` を呼ぶ（[plugin README](https://github.com/s977043/PlanGate/blob/main/plugin/plangate/README.md) の前提条件節） |
| docs/ai のうち同梱される文書 | 効く（読み物として） | `core-contract.md` / `settings-wiring-contract.md` / `plan-metrics-verification.md` と `ai-loop/` の一部が、各 skill の `references/` に写される |
| docs/ai のその他の文書 | 届かない | 上流リポジトリを clone したときだけ読める |
| hook（EH-N） | 効かない | 導入先で `.claude/settings.json` に手で配線したときだけ動く。手順は [plugin README](https://github.com/s977043/PlanGate/blob/main/plugin/plangate/README.md) の「Hooks の設定について」 |
| `bin/plangate`（exec / verify / doctor ほか） | 効かない | 上流を clone して PATH に通したときだけ。C-3 承認の機械チェックもここに含まれる |
| git hook（pre-commit / pre-push） | 効かない | 上流の `scripts/` を導入したときだけ |
| CI 検査 | 効かない | 上流リポジトリの GitHub Actions でだけ動く |

同梱の範囲と安定性は [`plugin-stability-and-sync.md`](./plugin-stability-and-sync.md) が正本。

## 文書の一覧

列の意味: **種別** = 規範 / 設計 / 計画 / 履歴 / ガイド / テンプレート。**効力** = 上の表の 4 値。**対象読者** = 上流（上流リポジトリの運用者）/ plugin（plugin 導入者）/ 両方。

### 実行契約

| 文書 | 種別 | 効力 | 対象読者 | 1 行要約 |
|---|---|---|---|---|
| [core-contract.md](./core-contract.md) | 規範 | あり | 両方 | Iron Law・制約・停止条件の正本。全実行モデルが従う |
| [project-rules.md](./project-rules.md) | 規範 | あり | 上流 | ツール非依存のプロジェクトルールと AI 運用 4 原則の正本 |
| [contracts/](./contracts/README.md) | 規範 | 一部（Stop rules の機械強制は CLI 実行時のみ） | 上流 | phase ごとの成功条件と停止条件 |
| [prompt-assembly.md](./prompt-assembly.md) | 設計 | 一部（組立処理は擬似コード） | 上流 | Core / Phase / Risk / Model Adapter の 4 層でプロンプトを組む |
| [adapters/](https://github.com/s977043/PlanGate/tree/main/docs/ai/adapters) | 規範 | あり | 上流 | モデル系統ごとの補正 |
| [model-profiles.md](./model-profiles.md) | 規範 | あり | 上流 | Model Profile の項目定義とマトリクス |
| [structured-outputs.md](./structured-outputs.md) | 設計 | 一部（必須化は段階的） | 上流 | 機械判定向け成果物を JSON Schema で形式保証する方針 |
| [responsibility-boundary.md](./responsibility-boundary.md) | 設計 | 履歴（PBI-116 時点） | 上流 | Prompt / Tool Policy / Hook / CLI validate の責務境界 |
| [tool-policy.md](./tool-policy.md) | 設計 | 履歴（PBI-116 時点） | 上流 | phase ごとの許可ツールと Model Profile への射影 |
| [tool-roles.md](./tool-roles.md) | ガイド | あり | 上流 | Claude Code と Codex CLI の役割分担 |
| [tool-error-taxonomy.md](./tool-error-taxonomy.md) | 規範 | あり | 上流 | ツール失敗の分類・severity・回復方針 |
| [context-engine.md](./context-engine.md) | 規範 | あり（opt-in） | 上流 | phase / mode / profile に応じた context の解決 |
| [context-lifecycle.md](./context-lifecycle.md) | 設計 | あり（新しい正本は作らない対応表） | 上流 | 長いセッションの fresh-context checkpoint と既存契約の対応 |

### 承認と hook

| 文書 | 種別 | 効力 | 対象読者 | 1 行要約 |
|---|---|---|---|---|
| [hook-enforcement.md](./hook-enforcement.md) | 規範 | あり（上流で配線したときのみ） | 上流 | runtime で強制する不変条件（EH-N）と各層の分担 |
| [settings-wiring-contract.md](./settings-wiring-contract.md) | 規範 | あり（上流で配線したときのみ） | 両方 | `.claude/settings.json` が満たすべき hook 配線の契約 |
| [approval-token-guard.md](./approval-token-guard.md) | 規範 | あり | 上流 | 承認トークン（c3.json 等）への AI 書き込みを止める二重ガード |
| [ho-change-workflow.md](./ho-change-workflow.md) | 規範 | あり | 上流 | HO パスを変更するときの仕様 + apply 分割の手順 |
| [maintenance-cli.md](./maintenance-cli.md) | ガイド | あり | 上流 | TASK に紐づかない編集を Human がセッション内で許可する手順 |
| [skip-acknowledge-cli.md](./skip-acknowledge-cli.md) | ガイド | あり | 上流 | EH-3 skip 記録を Human が一括追認する手順 |
| [direct-push-prevention.md](./direct-push-prevention.md) | ガイド | あり（pre-push hook 導入時） | 上流 | protected branch への直接 push を止める |
| [git-add-scope-guard.md](./git-add-scope-guard.md) | ガイド | あり（pre-commit 導入時） | 上流 | scope 外ファイルの混入を検知する |
| [repo-guard.md](./repo-guard.md) | 設計 | あり（pre-push 導入時） | 上流 | pre-push guard と gh アカウント検証の実装記録と手順 |
| [github-account-pinning.md](./github-account-pinning.md) | ガイド | あり | 上流 | gh の active アカウントを固定する |
| [ai-memory-pollution-guard.md](./ai-memory-pollution-guard.md) | ガイド | あり（pre-commit 導入時） | 上流 | AI memory ツールによる正本文書の汚染を検知する |
| [precompact-memory-guard.md](./precompact-memory-guard.md) | 規範 | 仕様のみ（hook 本体はあるが Human 配線待ち） | 上流 | コンテキスト圧縮前の memory 保全 |
| [secret-management-policy.md](./secret-management-policy.md) | テンプレート | あり | 両方 | secret 管理方針の宣言テンプレートと判定手順 |
| [w6-autonomous-approve-introduction.md](./w6-autonomous-approve-introduction.md) | ガイド | あり | 上流 | C-3 Autonomous APPROVE マトリクスを下流へ導入する手順 |
| [autonomous-degraded-gates-spec.md](./autonomous-degraded-gates-spec.md) | 設計 | 仕様のみ（merge と C-4 は現行どおり Human） | 上流 | 自律・縮退時のゲート挙動の仕様案 |

### レビューとゲート

| 文書 | 種別 | 効力 | 対象読者 | 1 行要約 |
|---|---|---|---|---|
| [external-reviewer-interface.md](./external-reviewer-interface.md) | 規範 | あり | 上流 | C-2 / V-3 外部レビューアの接続 IF |
| [reviewer-silence-fallback.md](./reviewer-silence-fallback.md) | 規範 | 一部（rules 側への反映は未適用） | 上流 | レビュアーが沈黙したときの代替レビューと証跡 |
| [review-gate-decision-mapping.md](./review-gate-decision-mapping.md) | 規範 | 一部（c3.json の受け皿は未接続） | 上流 | 外部レビューの Decision を C-3 判定に対応づける |
| [review-feedback-c4-extension.md](./review-feedback-c4-extension.md) | 設計 | 仕様のみ（Human 適用待ち） | 上流 | R-NNN 監査表を C-4（PR 段階）へ広げる |
| [gate-checks.md](./gate-checks.md) | 規範 | あり | 上流 | c3.json の `gate_checks` 拡張 |
| [gate-event-normalization.md](./gate-event-normalization.md) | 規範 | あり | 上流 | gate / hook / workflow event の表記ゆれの正規化 |
| [quality-command-evidence.md](./quality-command-evidence.md) | 設計 | 仕様のみ（未適用） | 上流 | 品質コマンドの実行証跡を PR / handoff で必須にする |

### plan

| 文書 | 種別 | 効力 | 対象読者 | 1 行要約 |
|---|---|---|---|---|
| [plan-design-principles.md](./plan-design-principles.md) | 規範 | あり（Draft） | 上流 | Evidence に基づき最小十分な設計を選ぶための判断ガイド |
| [plan-metrics-verification.md](./plan-metrics-verification.md) | 規範 | あり | 両方 | plan 前の事前メトリクス検証 |
| [codex-mvp-split.md](./codex-mvp-split.md) | 規範 | あり | 上流 | 規模の大きい PBI を MVP に分割する手順 |
| [plan-review-readiness-gate.md](./plan-review-readiness-gate.md) | 規範 | あり | 上流 | plan 生成直後・C-1 前の実行準備ゲート |
| [plan-quality-checks.md](./plan-quality-checks.md) | 規範 | あり（advisory） | 上流 | 計画品質を軽量に構造化する補助チェック |
| [plan-normalization-gate.md](./plan-normalization-gate.md) | 設計 | あり（正本は skill 側） | 上流 | レビュー済み plan を現行の正規状態へ揃える概要 |
| [design-ui-addendum.md](./design-ui-addendum.md) | 規範 | あり | 上流 | UI / デザイン PBI 向けの pbi-input 追記セクション |

### 評価と metrics

| 文書 | 種別 | 効力 | 対象読者 | 1 行要約 |
|---|---|---|---|---|
| [eval-plan.md](./eval-plan.md) | 規範 | あり | 上流 | モデル移行を eval 結果で判断する枠組み |
| [eval-runner.md](./eval-runner.md) | 規範 | あり | 上流 | 8 観点の機械評価 CLI |
| [eval-cases/](https://github.com/s977043/PlanGate/tree/main/docs/ai/eval-cases) | 規範 | あり | 上流 | eval の観点ごとの定義 |
| [eval-baseline-procedure.md](./eval-baseline-procedure.md) | ガイド | あり（手動手順は履歴） | 上流 | baseline の集計手順 |
| [eval-comparison-template.md](./eval-comparison-template.md) | テンプレート | あり | 上流 | profile / prompt 変更時の比較表 |
| [eval-baselines/](https://github.com/s977043/PlanGate/tree/main/docs/ai/eval-baselines) | 履歴 | 履歴 | 上流 | 計測スナップショット |
| [plangatebench.md](./plangatebench.md) | 規範 | あり | 上流 | 回帰検出用の固定 fixture suite |
| [dogfooding-eval.md](./dogfooding-eval.md) | 規範 | あり | 上流 | PlanGate 自身を評価する eval |
| [keep-rate.md](./keep-rate.md) | 規範 | あり | 上流 | AI 成果物の残存率の測り方 |
| [metrics.md](./metrics.md) | ガイド | あり | 上流 | metrics v1 の運用 |
| [metrics-privacy.md](./metrics-privacy.md) | 規範 | あり | 上流 | metrics の公開範囲と禁止フィールド |
| [reporting.md](./reporting.md) | 規範 | あり | 上流 | 期間集計と retrospective 用 Markdown の生成 |
| [retro-phase.md](./retro-phase.md) | 規範 | 一部（§5 は未実装の提案） | 上流 | opt-in の Retro フェーズと improvement-seeds |
| [seeds-hygiene.md](./seeds-hygiene.md) | 設計 | 仕様のみ（未実装） | 上流 | improvement-seeds の統合フェーズ |

### 運用ガイド

| 文書 | 種別 | 効力 | 対象読者 | 1 行要約 |
|---|---|---|---|---|
| [issue-governance.md](./issue-governance.md) | 規範 | あり | 上流 | Issue / Label / Milestone の必須セクションと分類 |
| [issue-triage-playbook.md](./issue-triage-playbook.md) | ガイド | あり（運用仮説） | 上流 | Issue 棚卸しの living playbook |
| [decision-ready-continuation-policy.md](./decision-ready-continuation-policy.md) | ガイド | あり（権限は付与しない） | 上流 | 判断の準備と前進を分ける横断ガイド |
| [practice-evolution-policy.md](./practice-evolution-policy.md) | ガイド | あり（価値観ガイド。Gate ではない） | 上流 | 実践知と外部知識から最適解を探す方針 |
| [versioning-stability-policy.md](./versioning-stability-policy.md) | 規範 | あり | 両方 | バージョニングと互換性 |
| [plugin-stability-and-sync.md](./plugin-stability-and-sync.md) | 規範 | あり | 両方 | plugin の安定性・同期・カスタマイズ API |
| [skill-collision-detection.md](./skill-collision-detection.md) | 規範 | あり | 両方 | plugin と repo-local のスキル名重複の検出と優先順位 |
| [stale-ref-detection.md](./stale-ref-detection.md) | 規範 | あり | 上流 | skill / command / agent の古いパス参照の検出 |
| [migration-grep-checklist.md](./migration-grep-checklist.md) | 規範 | あり | 上流 | 用語・ラベル改称時の grep チェックリスト |

### 設計と計画

| 文書 | 種別 | 効力 | 対象読者 | 1 行要約 |
|---|---|---|---|---|
| [ai-loop/](./ai-loop/README.md) | 規範・設計・履歴 | あり（V1・配布中・freeze） | 両方 | ai-loop V1（C-3' 裁定）の思想・仕様層 |
| [ai-loop-v2/](./ai-loop-v2/README.md) | 規範（canon）・設計 | 一部（上流で開発中・未配布） | 上流 | ai-loop V2 の canon と設計ガイド |
| [ai-loop-v2-delivery-adapter.md](./ai-loop-v2-delivery-adapter.md) | 設計 | 一部（V2 実装の境界メモ） | 上流 | V2 Delivery adapter と RunEvent 層の境界 |
| [subagent-delegation/](./subagent-delegation/README.md) | 規範 | あり | 上流 | サブエージェント委譲の派遣プロンプトと OUTCOME 契約 |
| [growth-harness.md](./growth-harness.md) | 設計 | 仕様のみ（未実装） | 上流 | run を重ねて同型の失敗を減らす配線設計 |
| [e2e-verification-adoption.md](./e2e-verification-adoption.md) | 設計 | 仕様のみ（提案・非正本） | 上流 | AI のブラウザ探索と決定論 E2E の境界 |

### 履歴

| 文書 | 種別 | 効力 | 対象読者 | 1 行要約 |
|---|---|---|---|---|
| [harness-improvement-roadmap.md](./harness-improvement-roadmap.md) | 計画 | 履歴（完了済み。§13.5 だけ現行の方針） | 上流 | EPIC #193 のロードマップ |
| [issue-triage-design-history-2026-10-10.md](./issue-triage-design-history-2026-10-10.md) | 履歴 | 履歴 | 上流 | Issue triage 運用の設計議論の記録 |

## 用語

| 用語 | 意味 | 正本 |
|---|---|---|
| HO（Hardening Override） | Human だけが適用するパス群。AI は承認があっても編集しない | [mode-classification.md](https://github.com/s977043/PlanGate/blob/main/.claude/rules/mode-classification.md) |
| EH-N / EHS-N | hook で強制する不変条件の番号（EHS は CLI 層） | [hook-enforcement.md](./hook-enforcement.md) |
| C-1〜C-4 | ゲート名。C-1 セルフレビュー / C-2 外部 AI レビュー / C-3 計画承認（Human）/ C-4 PR レビュー（Human） | [working-context.md](https://github.com/s977043/PlanGate/blob/main/.claude/rules/working-context.md) |
| WF-00〜07 | PlanGate 本番フローの phase（00 Intent Intake 〜 07 Exploratory Debug） | [docs/workflows/README.md](../workflows/README.md) |
| HOTL | human-on-the-loop。Human が事前に止めず、事後に監督する運用 | [ai-loop/design-philosophy.md](./ai-loop/design-philosophy.md) |
| canon | ai-loop V2 の規定文書群。規定を変えるには I4 の独立レビューが要る | [ai-loop-v2/phase0-migration.md](./ai-loop-v2/phase0-migration.md) |

### 取り違えやすい ID

- **C-1〜C-6（readiness gate の観点 ID）** はゲート名の C-1〜C-4 とは別物。同じ記号で別の概念を指す（[plan-review-readiness-gate.md](./plan-review-readiness-gate.md)）。metrics-privacy の検証項目 ID も同様。
- **「Phase」は複数の系統で使われる**。文脈で区別する。

| 系統 | 値 | 出典 |
|---|---|---|
| V1 構築 Phase | Phase 0（哲学抽出）〜 Phase 5（解禁判定） | [ai-loop/concept.md](./ai-loop/concept.md) |
| デプロイ（rollout）Phase | Phase 0（上流内の隔離 PoC）/ Phase 1（導入先適用。#807 で移行） | [docs/workflows/ai-loop/rollout-policy.md](../workflows/ai-loop/rollout-policy.md) |
| HOTL Phase | Phase A〜D（#733 の段階計画。Phase D が解禁判定） | [ai-loop/hotl-merge-entry-criteria.md](./ai-loop/hotl-merge-entry-criteria.md) |
| V2 Phase | Phase 0 / 0.1 / 1 | [ai-loop-v2/README.md](./ai-loop-v2/README.md) |
