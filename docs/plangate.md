# PlanGate -- ゲート型AI駆動開発ガイド

**AI駆動開発の品質を、計画からつくる。**

PlanGate では、担当者と AI が実装前に目的と変更範囲を確認し、何をもって完了とするかを決めます。たとえば「保存ボタンの文言を変える」なら、保存処理は変更せず、表示と送信内容の両方を確かめると計画に書きます。

AI は計画と ToDo を参照しながら作業します。ToDo に残すのは進捗です。完了の判断には、受入条件に対応する最新の検証結果を使います。着手前の人間承認（C-3）が必要な場合は、原則として承認権限を持つ担当者本人が判断し、権限が足りない場合は所定の承認者に委ねます。

> **v7 ハイブリッドアーキテクチャ**: 本書の統制層を維持しつつ、実行層を Workflow / Skill / Agent 3 層で再構築したのが v7。詳細は [docs/plangate-v7-hybrid.md](./plangate-v7-hybrid.md) 参照。

## スクラムとの関係

PlanGateは**スクラムのDone定義の中で「AIにコードを書かせるフェーズ」を安全に回す仕組み**です。スクラムのイベント(リファインメント・プランニング・レトロスペクティブ)を置き換えるものではありません。

| 責務 | 担当 |
| --- | --- |
| PBIの情報管理・更新 | スクラムイベント(リファインメント・プランニング) |
| Done条件の確認・判定 | PO / スクラムチーム |
| ベロシティ計測・スループット管理 | スクラムチーム |
| **AIへの計画承認 → 実装 → PR作成** | **PlanGate(C-3承認ゲート以降)** |

---

## なぜPlanGateが必要か

AIコーディングエージェントは強力ですが、放っておくと以下の問題を起こします。

- **スコープの暴走**: 指示を拡大解釈して、頼んでいない機能を勝手に追加する
- **テストの省略**: 「テストは後で」と合理化して、テストなしでコードを書く
- **失敗の隠蔽**: エラーが出ても別のアプローチに迂回し、完了を宣言する
- **セッション間のブレ**: 同じプロダクトでもセッションが変わると判断基準がブレる

PlanGateはこれらを**構造的に防止**します。ルールや注意力ではなく、仕組みで解決するアプローチです。

---

## 全体像

### フロー(3コマンドで完結)

```mermaid
graph TD
    Start["Ready"] --> A["人間 A: PBI INPUT PACKAGE 作成"]
    A --> B["AI B: Plan + ToDo + TestCases 生成"]
    B --> C1["AI C-1: セルフレビュー（全25項目）"]
    C1 --> C2["AI C-2: 外部AIレビュー"]
    C2 --> C3{"人間 C-3: 人間レビュー（三値ゲート）"}
    C3 -->|"APPROVE"| D["AI D: Agent実行（TDD）"]
    C3 -->|"CONDITIONAL"| Fix["人間 指摘をplan.mdに反映 + 簡易C-1再実行"]
    Fix --> D
    C3 -->|"REJECT"| B
    D --> L0["AI L-0: リンター自動修正ループ"]
    L0 --> V1["AI V-1: 受け入れ検査"]
    V1 -->|"PASS"| Mode{"モード判定"}
    V1 -->|"FAIL"| FixLoop["AI fix → exec再実行"]
    FixLoop --> L0re["AI L-0: リンター再実行"]
    L0re --> V1
    FixLoop -->|"5回超過"| Abort["ABORT → 人間判断"]
    Mode -->|"high-risk/critical"| V2["AI V-2: コード最適化 + テスト再実行"]
    Mode -->|"ultra-light〜standard"| V3L["AI V-3: 外部モデルレビュー"]
    V2 --> V3["AI V-3: 外部モデルレビュー"]
    V3 --> V4["AI V-4: リリース前チェック"]
    V4 --> PR["AI PR作成"]
    V3L --> PRL["AI PR作成"]
    PR --> C4["人間 C-4: 人間レビュー"]
    PRL --> C4
    C4 -->|"APPROVE"| Merge["マージ → Done"]
    C4 -->|"REQUEST CHANGES"| D
    C4 -->|"REJECT"| B
```

> **図の見方**: 人間 = 人間タスク / AI = AIタスク / C-3がゲート(通過するまでAgent実行禁止) / V系 = 実装段階の検証ステップ / L-0 = リンター自動修正

### 各フェーズの役割

> ABCD ↔ WF-XX 対応の正本: [`docs/pages/reference/glossary.md` Workflow フェーズ](./pages/reference/glossary.md#workflow-フェーズ-wf-xx--abcd--wf-対応表-正本) (TASK-0108 / #310 #7)。下表は WF-XX 列で **併記**。

| フェーズ | 対応 WF | 誰が | 何をする | 成果物 |
| --- | --- | --- | --- | --- |
| **A**: PBI INPUT | WF-01 / WF-02 | 人間 | 要件・スコープ・受入基準を記入 | `pbi-input.md` |
| **B**: Plan生成 | WF-01〜WF-03 横断 | AI | 計画・タスク分解・テストケース定義を同時生成 | `plan.md` `todo.md` `test-cases.md` |
| **C-1**: セルフレビュー | (WF 外) | AI | 全25項目のPASS/WARN/FAILチェック | `review-self.md` |
| **C-2**: 外部AIレビュー | (WF 外) | AI | 別AIモデルによる独立チェック | `review-external.md` |
| **C-3**: 人間レビュー | (WF 外) | **ゲート** | C-1/C-2の結果を踏まえて三値判断 | APPROVE / CONDITIONAL / REJECT |
| **D**: Agent実行 | **WF-04** Build & Refine | AI | TDDで実装(テスト全パスが完了条件) | 実装コード |
| **L-0**: リンター自動修正 | WF-04 内 | AI | autofix → AI修正最大3回 → 抑制+V-3申し送り | リンター通過済みコード |
| **V-1**: 受け入れ検査 | **WF-05** Verify | AI | test-cases.mdの完了条件を1つずつ機械的に突合 | PASS / FAIL(FAIL時はfix loop最大5回) |
| **V-2**: コード最適化 | WF-04 延長 / WF-05 入口 | AI | 冗長コード削減・可読性向上(high-risk/criticalモード) | 最適化済みコード+テスト再実行 |
| **V-3**: 外部モデルレビュー | WF-05 内 | AI | 外部AI(Gemini等)による設計品質チェック | レビュー結果 |
| **V-4**: リリース前チェック | WF-05 Handoff 前 | AI | PR作成前の最終品質ゲート(criticalモード) | チェック結果 |
| **PR作成** | WF-05 Handoff | AI | GitHubにPull Request作成 | PR |
| **C-4**: 人間レビュー | (WF 外) | **ゲート** | PRの最終レビュー(GitHub上) | APPROVE / REQUEST CHANGES / REJECT |

### タスク規模による分岐（5 モード）

判定基準の正本: [`plugin/plangate/rules/mode-classification.md`](../plugin/plangate/rules/mode-classification.md) / [`.claude/rules/mode-classification.md`](../.claude/rules/mode-classification.md)。

| モード | 対象 | 検証ステップ | Gate / TDD / Review / Evidence Ledger / human approval |
| --- | --- | --- | --- |
| **ultra-light** | typo 修正・コメント修正・README 軽微更新 | L-0 → V-1（簡易確認）→ PR → C-4 | TDD/Review/承認なし。Completion Gate 簡易のみ |
| **light** | バグ修正・1〜2 ファイルの小修正・設定追加 | L-0 → V-1 → PR → C-4 | TDD/Review なし、Completion Gate あり、承認任意 |
| **standard** | 小規模機能追加・3〜5 ファイル変更 | L-0 → V-1 → V-3 → PR → C-4 | Design Gate + Completion Gate、TDD 推奨、人間承認推奨 |
| **high-risk** | 機能追加・リファクター・複数レイヤー変更 | L-0 → V-1 → V-2 → V-3 → PR → C-4 | Design + TDD + Review + Completion Gate、worktree 必須、人間承認必須、Evidence Ledger 必須 |
| **critical** | アーキ変更・横断リファクター・破壊的変更 | L-0 → V-1 → V-2 → V-3 → V-4 → PR → C-4 | 全 Gate、Rollback Plan + セキュリティレビュー + 段階的デプロイ、人間承認必須 |

各 Mode の詳細な GatePolicy は [`plugin/plangate/skills/skill-policy-router/SKILL.md`](../plugin/plangate/skills/skill-policy-router/SKILL.md) を参照してください。

---

## 段階的に導入する

全部入りは前提ではない。チーム / プロジェクトへ段階導入する場合は
[段階的導入ガイド](./staged-adoption-guide.md)を参照（Phase 0 体験 ->
Phase 1 計画 -> Phase 2 ゲート -> Phase 3 フル運用。各段階で「使わなくて
よいもの」を明示）。

## PlanGateの3つの核心

### 1. Wチェック(二重検証)

Planが人間の目に届く前に、2段階の自動チェックが走ります。

#### C-1 セルフレビュー(全25項目)

AI自身が「この計画で本当に大丈夫か」を Plan 9項目 + Plan品質追加 2項目 + ToDo 6項目 + TestCases 3項目 + B-1/B-2結合 2項目 + セキュリティ/スコープ規律/UI 各1項目 の計25項目で自己検証します。受入基準の網羅性、スコープ制御、テスト戦略などを自動チェック。

> 項目定義の正本は [`docs/working/templates/review-self.md`](./working/templates/review-self.md)。
> 旧称の「17」は `C1-PLAN-01`〜`C1-B1B2-17` のコア番号帯（連番17個）を指す通称であり、現行の総数ではない。

#### C-2 外部AIレビュー

別のAIモデル(Gemini等)がorchestrator経由で独立チェック。同一AIの盲点を別のAIで補完する構造です。

この2段階フィルターにより、**人間のレビュー負荷が大幅に軽減**されます。C-1/C-2で問題が検出されたPlanは人間の目に届く前に差し戻されます。

#### 実装段階のWチェック

実装段階にもV系ステップとしてWチェックが拡張されています。V-1(仕様適合性)とV-3(設計品質)の2観点で実装を検証します。

| 段階 | 計画品質 | 実装品質 |
| --- | --- | --- |
| 仕様適合性 | C-1(セルフレビュー) | V-1(受け入れ検査) |
| 設計品質 | C-2(外部AIレビュー) | V-3(外部モデルレビュー) |

> **品質の発生源は計画側にある**: 計画品質(C-1 / C-2)は実装品質(V-1 / V-3)の**上流(前提)**です。計画段階で受入基準・スコープ・テスト観点・リスクを作り込むほど、実装段階のV系は「計画で定めた品質を逸脱・漏れなく満たしているか」の**保全(検出)** に専念できます。**Planが品質を生み、exec以降の多層防御(L-0 / V-1〜V-4)がそれを実装まで保全する** — これがPlanGateの価値の因果方向です(この因果定義を本書の正本とし、他ページから参照します)。

### 2. Iron Law(絶対ルール)

違反したら即停止する不可侵ルールが6つ設定されています。

| ルール | 意味 |
| --- | --- |
| `NO EXECUTION WITHOUT REVIEWED PLAN FIRST` | 承認なしにコードを書くな |
| `NO SCOPE CHANGE WITHOUT USER APPROVAL` | 勝手にスコープを変えるな |
| `NO CODE WITHOUT APPROVED DESIGN FIRST` | 設計なしにコードを書くな |
| `NO MERGE WITHOUT TWO-STAGE REVIEW` | 2段階レビューなしにマージするな |
| `NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE` | 証拠なしに完了と言うな |
| `NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST` | 原因調査なしに修正するな |

### 3. 多層防御(exec以降の自動検証)

execコマンド実行後、PR作成までに複数の自動検証ステップが走ります。どれか1つの防御壁で守るのではなく、複数を重ねて効かせる設計です。

- **L-0(リンター自動修正)** -- コード品質のベースラインを自動で揃える
- **V-1(受け入れ検査)** -- 仕様通りに実装されているかを機械的に検証
- **V-2(コード最適化)** -- 冗長コード削減・可読性向上(high-risk/criticalモード)
- **V-3(外部モデルレビュー)** -- 仕様に書かれていない設計品質の問題を検出
- **V-4(リリース前チェック)** -- PR作成前の最終品質ゲート(criticalモード)
- **C-4(人間レビュー)** -- GitHub上での最終承認

承認付きの標準フローでは、**C-3（計画承認）** と **C-4（PRレビュー）** が人の主な判断点です。途中で停止条件に該当した場合は、その時点で判断を求めます。

---

## 運用の流れ(実際の手順)

### Step 1: PBI INPUT PACKAGEを書く(人間)

`docs/working/TASK-XXXX/pbi-input.md`に以下を記入:

- **Context / Why** -- なぜやるか
- **What(Scope)** -- In scope / Out of scope
- **受入基準** -- 検証可能な条件
- **Notes from Refinement** -- 議論で決まったこと
- **Estimation Evidence** -- Risks / Unknowns / Assumptions

> 記入にかかる時間の目安: 15〜30分

### Step 2: Plan生成(AI)

```bash
/ai-dev-workflow TASK-XXXX plan
```

このコマンド1つで以下が自動実行されます:

1. pbi-input.mdを読み込み
2. plan.md + todo.md + test-cases.mdを同時生成
3. C-1セルフレビュー(全25項目)を自動実行
4. C-2外部AIレビューを自動実行

> 計画を生むプロセス（B-1 確認質問・事前メトリクス検証・B-2 アプローチ比較・B-3 同時生成）の詳細は [高品質な実行計画ができるまで](./pages/explanation/product/plan-creation-process.md) を参照。

### Step 3: 人間レビュー → 承認(人間)

C-1/C-2の結果を参考にしながら、plan.md / todo.md / test-cases.mdを確認し、三値で判断します。

- **APPROVE** → 承認記録を発行してStep 4へ(指摘なし or 軽微な改善提案のみ)
- **CONDITIONAL** → 指摘をplan.mdに反映+簡易C-1再実行 → 確定後のplan.mdに対する`APPROVED`の承認記録を発行してStep 4へ(計画の骨格は有効だが修正が必要)
- **REJECT** → Step 2に戻る(根本的な問題あり)

承認記録は`docs/working/TASK-XXXX/approvals/`に置かれます。人間が対話TTYで`bin/plangate approve TASK-XXXX`を実行して発行します。`bin/plangate exec`は、承認記録が無い場合や`APPROVED`でない場合に実行を拒否します(`bin/plangate`はPlanGate本体のCLIで、Pluginには含まれません)。既に承認記録がある場合(`--conditional` / `--reject`で記録した後など)は、`bin/plangate approve TASK-XXXX --force`で発行し直します。手順は [C-3 承認コマンド](./c3-approval-command.md) と [C-3 Approval Mode 設定](./ai/settings-wiring-contract.md#c-3-approval-mode-設定eh-3-conversation-経路--task-0144) を参照。

> レビュー時間の目標: 15分以内/PBI(C-1/C-2で事前フィルター済みのため)

#### 自律実行委任時の Autonomous APPROVE（#353）

ユーザーが「自律的に進めて」等の**自律実行指示**を明示した場合、以下の条件下では AI が C-3 を autonomous APPROVE できます。

| 条件 | autonomous APPROVE 可否 |
|------|------------------------|
| Mode = ultra-light / light | ✅ 可 |
| Mode = standard + 受入基準 ≤ 5 + 影響範囲が plan Files に閉じる | ✅ 可 |
| Mode = standard + 受入基準 > 5 または影響範囲が plan Files を超える | ⚠️ C-2 必須・重大指摘なし |
| Mode = high-risk / critical | ❌ 人間 C-3 必須 |
| Hardening Override 対象パスを含む | ❌ 人間 C-3 必須 |
| スキーマ変更 / 破壊的変更 / セキュリティ関連 | ❌ 人間 C-3 必須 |

autonomous APPROVE 時は `status.md` に `## C-3 Gate: AUTONOMOUS APPROVED` とユーザー指示の verbatim を記録します。想定外の規模拡大・影響範囲拡大が判明した時点で即停止し人間判断を仰ぎます。

詳細は [`.claude/rules/working-context.md § C-3 Autonomous APPROVE`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/working-context.md) を参照。

### Step 4: Agent実行(AI)

```bash
/ai-dev-workflow TASK-XXXX exec
```

workflow-conductor(司令塔エージェント)がtodo.mdにしたがってタスクを順次実行します。停止条件に該当しなければ、**C-4（GitHub 上の PR レビュー）** まで進みます。

**exec以降の自動フロー:**

1. **exec(TDD実装)** -- RED → GREEN → REFACTOR。テスト全パスが完了条件
2. **L-0(リンター自動修正)** -- autofix実行 → autofix不可の違反はAIが最大3回修正ループ → 解消しなければ明示的抑制(noqa等)してV-3に申し送り
3. **V-1(受け入れ検査)** -- test-cases.mdの完了条件を1つずつ機械的に突合。FAILなら fix → L-0再実行 → V-1再実行のループ(最大5回。超過時はABORT → 人間が原因を判断)
4. **V-2(コード最適化・high-risk/criticalモード)** -- 冗長コード削減・可読性向上。動作を変えない改善に限定。最適化後にテスト再実行
5. **V-3(外部モデルレビュー)** -- 外部AI(Gemini等)が設計品質をチェック。V-1の「仕様に書いた通りか」を補完する「仕様に書かれていない問題はないか」の検査
6. **V-4(リリース前チェック・criticalモード)** -- PR作成前の最終品質ゲート
7. **PR作成** -- GitHubにPull Requestを自動作成
8. **C-4(人間レビュー)** -- GitHub上でPRをレビュー。APPROVE → マージ → Done / REQUEST CHANGES → execから再実行 / REJECT → planからやり直し(稀)

> **カスタム静的解析には false-positive canary を必須化する**: プロジェクト独自の静的解析(例: デザイントークンの生値検出 `design:drift`)を L-0 に組み込んだら、**既知の誤検出パターンを集めた canary テストの追加を必須**とします。canary がないと、誤検出を一度修正しても再発したことに気づけません。
>
> - **実例**: `design:drift` が issue 参照表記 `#373` を HEX カラーと誤検出 → lookbehind で修正し、さらに `#388` / JSDoc `* #406` 等の既知誤検出を集めた canary テストを追加して恒久回帰防止とした。
> - **AI レビューと静的解析の責務分界**: canary が機械的に守る領域(構文的・パターン的に判定できる誤検出)は AI レビューで重複指摘しない。AI レビューは意味的整合性(設計・スコープ・受入基準の妥当性)に集中する。静的解析は「決定論的に守れるものを 100% 守る」、AI レビューは「決定論で守れない判断」を担う、という多層防御の役割分担を保つ。
>
> モードに応じてフェーズをスキップします。判定基準の正本: `.claude/rules/mode-classification.md`
>
> - **ultra-light**: plan/C-1〜C-3スキップ、直接実装 → L-0 → 簡易V-1 → PR → C-4
> - **light**: 簡易plan → 簡易C-1 → TDD → L-0 → V-1 → PR → C-4
> - **standard**: 標準plan → C-1(全25項目) → TDD → L-0 → V-1 → V-3 → PR → C-4
> - **high-risk**: 標準plan → C-1 → C-2 → TDD+並列 → L-0 → V-1 → V-2 → V-3 → PR → C-4
> - **critical**: 詳細plan → C-1 → C-2(複数観点) → TDD+並列+段階的 → L-0 → V-1 → V-2 → V-3 → V-4 → PR → C-4

---

## 他のアプローチとの違い

### vs Vibe Coding(自然言語で直接コーディング)

| 観点 | Vibe Coding | PlanGate |
| --- | --- | --- |
| 計画 | なし(直接実装) | 必須(承認ゲート) |
| 品質管理 | 人間が都度確認 | Wチェック+Iron Law |
| 再現性 | セッション依存 | チケット単位で全記録 |
| 向いている場面 | プロトタイプ・実験 | プロダクション開発 |

### vs Spec-Driven Development(仕様駆動開発)

| 観点 | Spec-Driven | PlanGate |
| --- | --- | --- |
| 核心 | 永続化ドキュメントでAIにガードレール | 承認ゲートでAIの実行を制御 |
| 仕様の扱い | 最初に仕様を固める | PBI単位で軽量に定義 |
| アジャイル適性 | やや弱い(文書が重い) | 高い(3コマンドで完結) |
| 人間の役割 | 仕様を書く | 要件を書く＋計画を承認する |

### vs obra/superpowers(スキル駆動開発)

| 観点 | Superpowers | PlanGate |
| --- | --- | --- |
| 核心 | AIにシニア開発者の規律を注入 | 計画承認ゲートで品質担保 |
| スキル数 | 14スキル | 3コマンド+conductor |
| 認知負荷 | やや高い(スキル体系の理解が必要) | 低い(plan → 承認 → exec) |
| 関係性 | PlanGateのIron Lawはsuperpowersから取り込み | 思想を内在化して再構成 |

### vs ハーネスエンジニアリング(環境設計思想)

AIモデルの能力を上げるのではなく、AIが動く環境全体を設計する思想。馬の脚力ではなく馬具で方向を制御する、という発想に近い。PlanGateはこの思想の一実装パターンとして位置づけられます。

| 観点 | ハーネスエンジニアリング | PlanGate |
| --- | --- | --- |
| 性質 | 設計思想・方法論(特定のワークフローを規定しない) | 具体的なワークフロー定義(3コマンド+ゲート) |
| 制御方式 | 環境設計による暗黙的制約+ガードレール内での自律実行 | 計画承認ゲートによる明示的制御 |
| フィードバック | 連続的・反復的(テスト・リンター・レビューが自動で回り続ける) | ステップ単位のゲート(C-1→C-2→V-1→V-3)+L-0リンターループ |
| ルール強制 | ゴールデンプリンシプル(アーキテクチャ不変条件をリンターで機械的強制) | Iron Law(プロセス制約を人間承認で強制) |
| スクラム適性 | 言及なし(開発プロセスに非依存) | スプリント単位のPBIを前提に設計 |
| 関係性 | PlanGateはハーネスエンジニアリングの4領域のうち3領域をカバー | v5でフィードバック設計を強化、v6で運用設計を予定 |

**ハーネスエンジニアリング4領域とPlanGateのカバレッジ:**

| 領域 | PlanGate v5での対応 | 状態 |
| --- | --- | --- |
| 1. コンテキスト設計(AIに何を見せるか) | CLAUDE.md+Iron Law+PBI INPUT PACKAGE | 対応済 |
| 2. 行動設計(AIに何をさせるか) | workflow-conductor+3コマンド+C-3ゲート | 対応済 |
| 3. フィードバック設計(出力をどう評価するか) | C-1/C-2+V-1〜V-4+L-0リンターループ | v5で強化 |
| 4. 運用設計(セッション横断の品質保持) | status.md+セッション復旧 | 部分的(v6でガベージコレクション等を予定) |

---

## チケット単位の作業コンテキスト

1つのPBI(チケット)に対して1つの自己完結したディレクトリが生成されます。

```text
docs/working/TASK-XXXX/
├── pbi-input.md         # A: 人間が記入する入力
├── plan.md              # B: AIが生成する実行計画
├── todo.md              # B: AIが生成するタスクリスト(2〜5分粒度)
├── test-cases.md        # B: AIが生成するテストケース
├── review-self.md       # C-1: セルフレビュー結果
├── review-external.md   # C-2: 外部AIレビュー結果
└── status.md            # D: リアルタイム進捗
```

この構造により:

- **セッション復旧**: Claude Codeが切れてもstatus.md+todo.mdから再開できる
- **監査性**: plan.mdと実装の差分で計画と実行の乖離がわかる
- **再利用性**: 過去のTASK-XXXXディレクトリが類似PBIの参考になる

---

## workflow-conductor(司令塔エージェント)

フェーズDの実行を管理する専用エージェント(`.claude/agents/workflow-conductor.md`)。

| # | 役割 | 概要 |
| --- | --- | --- |
| 1 | フェーズ遷移管理 | C-3承認なしにexecに進まないゲートキーパー。exec → L-0 → V-1〜V-4の遷移も制御 |
| 2 | 並列タスク実行判断 | todo.mdのdepends_onを分析し、独立タスクを並列委譲 |
| 3 | 変更伝播 | todo/test-cases変更時に後続タスク・レビューに反映。L-0/V-2でのコード変更もテスト確認対象に含める |
| 4 | チェック漏れ防止 | 証拠なしにタスク完了を受理しない。V-1/V-2の結果、L-0の完了ログを証拠として記録 |
| 5 | セッション復旧 | status.md/todo.mdから現在地を復元。V系ステップの進行状況も記録し、中断時にV-Nから再開可能 |
| 6 | fix loop管理 | V-1 FAIL時のfix loop回数カウント。最大5回でABORT → 人間判断へエスカレーション |
| 7 | モード分岐制御 | plan.md のタスク規模に基づき 5 モード（ultra-light / light / standard / high-risk / critical）を判定し、V-2/V-3/V-4 のスキップを自動制御 |
| 8 | L-0管理 | exec完了後にリンター自動実行。autofix → AI修正ループ → 抑制の3段階を制御 |

---

## 評価指標

PlanGateの効果を測定する指標が組み込まれています。

| 指標 | 目標 |
| --- | --- |
| Lead time(In Progress → PR ready) | 計測中 |
| Planレビュー差し戻し回数 | 1回以内/PBI |
| PRレビュー差し戻し回数 | 1回以内/PBI |
| 人間のPlanレビュー負荷 | 15分以内/PBI |
| 動作検証自動化率 | 80%以上 |
| Plan Review Agent精度 | 70%以上(Agent指摘と人間指摘の一致率) |
| チェックポイント遵守率 | 90%以上 |

---

## 導入に必要なもの

| 必要なもの | 説明 |
| --- | --- |
| Claude Code | AnthropicのAIコーディングエージェント(Pro/Team/Enterprise) |
| GitHubリポジトリ | `.claude/`ディレクトリとコマンド定義を配置 |
| Notionワークスペース | テンプレート・ガイドの社内共有用(任意) |

### ファイル構成

```text
.claude/
├── commands/
│   ├── ai-dev-workflow.md        # メインコマンド(plan/exec/brainstorm/status)
│   └── working-context.md        # 作業コンテキスト初期化
├── agents/
│   └── workflow-conductor.md     # フェーズD司令塔エージェント
└── rules/
    ├── working-context.md        # 作業コンテキスト管理ルール
    └── review-principles.md      # レビュー判定フレーム

docs/
├── plangate.md                   # PlanGateガイド(本ドキュメント)
├── ai-driven-development.md      # ワークフロー詳細・プロンプト集
└── working/
    ├── templates/                # テンプレート群
    └── TASK-XXXX/                # チケット単位の作業ディレクトリ
```

---

## 導入を検討するチームへ

PlanGateが向いているのは:

- AIコーディングエージェントを**プロダクション開発**に使いたいチーム
- AIの出力品質を**仕組みで担保**したいチーム
- アジャイル開発で**スプリント単位のPBI**を回しているチーム
- 「AIに任せたいけど、暴走が怖い」と感じているチーム

PlanGateが向いていないのは:

- プロトタイプや実験的な開発(Vibe Codingの方が速い)
- 1人で完結する個人プロジェクト(オーバースペック)
- AI開発をまだ試したことがないチーム(まずはVibe Codingで体験するのが先)

---

## よくある質問

**Q: 既存の「ステージ・ゲート法」と何が違うの?**

ステージ・ゲート法(Robert Cooper, 1990年代)は、製品開発プロジェクト全体のライフサイクル(企画→開発→テスト→ローンチ)にゲートを置き、経営層やステークホルダーがGo/Kill判断をする手法です。スパンは週〜月単位。

PlanGateのゲートは**PBI(チケット)1枚の中**に置きます。着手前の人間承認は原則として承認権限を持つ担当者本人が行い、必要に応じて所定の承認者に委ねます。スパンは分〜時間単位です。AIの「暴走」を防ぐためのゲートであり、ビジネス判断のゲートではありません。

| 観点 | ステージ・ゲート法 | PlanGate |
| --- | --- | --- |
| スケール | プロジェクト全体 | PBI 1枚 |
| 判断者 | 経営層・ステークホルダー | 承認権限を持つ担当者または所定の承認者 |
| 判断内容 | このプロジェクトを続けるか | この計画でAIを走らせてよいか |
| スパン | 週〜月 | 分〜時間 |
| 目的 | ビジネスリスクの管理 | AIの暴走防止・実装品質の担保 |

共通点は「ゲートを通過しないと次に進めない」という構造的な品質管理の考え方です。ただしスケールがまったく異なるため、ステージ・ゲート法とPlanGateは競合ではなく、併用が可能です(プロジェクトレベルではステージ・ゲート法、PBIレベルではPlanGate)。

**Q: アジャイル開発と相性は良い?**

はい。PlanGateはスプリント単位のPBIを前提に設計されています。重い仕様書を事前に用意する必要はなく、PBI INPUT PACKAGE(15〜30分で記入)を起点にAIが計画を自動生成します。「仕様を固めてから開発」ではなく「PBIごとに計画→承認→実行を高速に回す」モデルです。

**Q: 導入コストは?**

技術的な導入は`.claude/`ディレクトリの配置のみ。チームの学習コストは`plan → 承認 → exec`の3ステップを理解するだけです。最初の1PBIを一緒にやれば、2PBI目からは自走できるレベルです。

**Q: Vibe Codingから移行すべき?**

必ずしもそうではありません。プロトタイプや実験にはVibe Codingの方が速いです。PlanGateは**プロダクションコードをAIに書かせるとき**に威力を発揮します。チーム内でVibe CodingとPlanGateを使い分けるのが現実的です。

---

## バージョン進化の系譜

| バージョン | 主な追加 | 統合した外部知見 |
| --- | --- | --- |
| v3 | Wチェック+Iron Law+workflow-conductor | obra/superpowers, Spec-Driven Starter |
| v4 | C-3三値化+V-1〜V-4+ライト/フルモード+C-4（v5 で 5 モードに置換） | takt(マルチエージェント協調) |
| v5 | L-0リンター自動修正ループ | ハーネスエンジニアリング(フィードバック設計) |
| v6(予定) | 決定論的フック+ガベージコレクション+段階的ルール昇格 | ハーネスエンジニアリング(運用設計) |
| v8.9 | **Reporting & Retrospective v1 — events.ndjson 由来のスプリントレトロスペクティブ導出 (#200)** | — |
| v8.10 | ~~**Codex CLI 物理 hook 等価達成 (PR #347)**~~ **❌ 未達成（#1078 実測: 登録 0 件）** | OpenAI Codex CLI PreToolUse hook API |

---

## 関連資料

- [ワークフロー詳細・プロンプト集](ai-driven-development.md) -- 実装者向けリファレンス
- [PlanGate v4設計 -- takt知見統合](archive/plangate-v4-design.md) -- フェーズD拡張設計の詳細
- [PlanGate v5設計 -- L-0リンター自動修正](archive/plangate-v5-design.md) -- ハーネスエンジニアリング知見統合
- [PlanGate v6ロードマップ](plangate-v6-roadmap.md) -- ハーネスエンジニアリング差分解消
- [workflow-conductor定義](../.claude/agents/workflow-conductor.md) -- フェーズD司令塔エージェント
- [メインコマンド定義](../.claude/commands/ai-dev-workflow.md) -- `/ai-dev-workflow`コマンド
- [作業コンテキスト管理ルール](../.claude/rules/working-context.md) -- セッション管理
- [レビュー判定フレーム](../.claude/rules/review-principles.md) -- レビュー原則

## 関連環境変数

### plan フェーズ (`scripts/ai-dev-plan.sh`)

| 変数 | 既定 | 動作 |
|------|------|------|
| `PLANGATE_PLAN_LEGACY` | `0` | `1` で旧挙動（C-2 同パス作成 + Cloud handoff draft 強制）に切替（後方互換）|
| `PLANGATE_CLOUD_HANDOFF` | `0` | `1` で新挙動でも Cloud handoff draft (`.codex/manual-cloud-task.md`) を生成 |

詳細: `.agents/skills/ai-dev-plan/SKILL.md` と `scripts/ai-dev-plan.sh`。

### Codex CLI / Claude Code 共用 skill

`.agents/skills/` 配下に PlanGate ワークフロー専用 skill を配置:

- `ai-dev-brainstorm` / `ai-dev-plan` / `plan-review-gate`: brainstorm → plan → C-1/C-2/C-3 gate
- `ai-dev-exec`: exec phase (c3.json APPROVED + plan_hash 整合が前提)
- `ai-dev-verify`: V-1〜V-4 + handoff.md 発行 (settings タスクロックは本 phase で検証)
- `working-context`: L0〜L3 Progressive Disclosure
- `manual-cloud-task`: Codex Cloud 利用時の handoff packet (optional)
- `local-exec-handoff`: ローカル exec 再開パケット

skill 一覧は `.agents/skills/README.md` を参照。

## Codex CLI parity ~~(PR #347 達成済)~~ — **未達成（Codex 側 hook は 1 件も登録されていない）**

> **是正（2026-08-13 / [#1078](https://github.com/s977043/plangate/issues/1078)）**: 本節は
> PR #347 以来「達成済」と記載していたが、**実測で `.codex/hooks.json` が parse 拒否されており、
> PlanGate の hook が 1 件も登録されていない**ことが判明した（**強制力 0 / 11**）。
> **EH-1/2/3/6/9 は Codex セッションで一度も発火していない。**
> **注記キー 2 行を消すだけの是正は禁止**: 消すと `hooks/list` 上は 5 件が登録され
> 「parity 回復」に見えるが、bridge の stdin 非転送により hook は空入力で PASS し続け
> **強制力は 0 のまま**（実測: HO パスを含む 12/12 が `allow`）。**bridge の stdin 転送を
> 先に実装し、実際に block される証跡を得てから**除去すること。
> 3 軸の数え方・根本原因・後続スライスの正本は
> [settings-wiring-contract.md](ai/settings-wiring-contract.md) §Codex CLI parity を参照。

Claude Code の `.claude/settings.json` hooks (EH-1〜EH-9) と等価な強制力を、Codex CLI session でも実現~~する~~**しようとした設計**（**現況は未達成**）:

- **`.codex/hooks.json`** + **`.codex/hooks/eh-bridge.sh`**: PreToolUse hook bridge。~~`apply_patch|Edit|Write` で EH-1/2/3/6、`Bash` で EH-9 が Codex session 中にも発火。~~ **← 実際には登録されておらず発火しない。** また `Edit` / `Write` は Codex に存在しないツール名で、matcher 中では死に文字列。
- **`scripts/codex-guarded.sh --task TASK-XXXX exec --full-auto`**: Codex CLI の正規入口。pre-flight (validate + doctor) / post-flight (plan_hash drift 検知) を自動実行。

OpenAI Codex CLI 公式 hook 仕様: <https://developers.openai.com/codex/hooks>

### 強制マトリクス

> ⚠️ Codex 列の記号は **「設定ファイルに書かれているか」** を表す。**「効いているか」ではない。**

| 強制 | Claude Code | Codex CLI（記述） | Codex CLI（実際の登録・強制力） |
|------|-------------|------------------|------------------------------|
| EH-1 plan-exists / EH-2 c3-approval / EH-3 plan_hash / EH-6 forbidden_files | ✅ `.claude/settings.json` PreToolUse | 記述あり `.codex/hooks.json` | ❌ **未登録・発火 0**（parse 拒否） |
| EH-9 delegation-commit-boundary | ✅ PreToolUse Bash | 記述あり 同上 | ❌ **未登録・発火 0**（同上） |

詳細: [docs/ai/settings-wiring-contract.md](ai/settings-wiring-contract.md) §Codex CLI parity。
