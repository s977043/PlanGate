# PlanGate

> 「承認なし、コードなし」― AI コーディングエージェントのためのゲート型ワークフロー  
> English: A lightweight governance harness for safe AI coding agents.

[![GitHub release](https://img.shields.io/github/v/release/s977043/plangate)](https://github.com/s977043/plangate/releases)
[![CI](https://github.com/s977043/plangate/actions/workflows/ci.yml/badge.svg)](https://github.com/s977043/plangate/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/s977043/plangate/badge)](https://securityscorecards.dev/viewer/?uri=github.com/s977043/plangate)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/13340/badge)](https://www.bestpractices.dev/projects/13340)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![English](https://img.shields.io/badge/lang-English-blue)](README_en.md)

> PlanGate は OpenSSF Best Practices Passing バッジを取得しています。これは、OSS プロジェクトとしてのドキュメント、ライセンス、貢献フロー、品質管理、脆弱性報告手順などの基本的なベストプラクティスを満たしていることを示します。OpenSSF による安全性保証や脆弱性がないことの証明ではありません。

PlanGate は、AI が計画・ToDo を自ら作成し、確認しながら進めるためのガバナンス優先ワークフローハーネスです。
作業の状態と判断根拠を会話の外に残し、セッションやエージェントをまたいで作業を継続できるようにします。
計画先行の承認付きフローでは、計画・タスク・受入テストを揃え、所定の着手前承認が成立するまで、AI にプロダクションコードを書かせません。
計画の精度が実装品質を方向づけ、承認ゲートと検証がその品質を実装まで漏らさず着地させます（品質は計画で生まれ、後段で保全される）。

一般的なエージェントフレームワークが「自律性」を重視するのに対し、PlanGate は **承認境界・監査可能性・スクラム親和性** を重視します。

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

> **画像更新について**: 既存の [`docs/assets/harness-plangate-readme-dark-v2.png`](docs/assets/harness-plangate-readme-dark-v2.png) は v7〜v8.6 期の overview で、現時点でも有効です。v8.7.0 でリリースした段階的導入レベルと自己進化フレームを反映した新画像は、デザイン作業として別途検討します（実装フェーズ外）。

## 最新状態

PlanGate は **v8.26.0**（Latest）で、ai-loop v2 を「非正式の preview」として上流 clone で試せるようにし（`python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py`、手順は `docs/ai/ai-loop-v2/preview-try.md`）、意見を受ける Issue テンプレート `ai-loop v2 preview feedback` を追加しました（#1690。Plugin では配布していません）。**v8.25.0** では、EH-3 が `PLANGATE_HOOK_TASK` 未設定（no-task）のセッションでも、条件をすべて満たす `Write` による未承認 TASK の `plan.md` の**初回作成だけ**を許可するようにしました（#1649。既存 plan.md の改変は従来どおり block。hook を配線した上流リポジトリが対象で、plugin 配布物に hook は含まれません）。plugin skill の検証規約も強化しました — 変更前のコードでも満たされる期待値は変更の証拠として無効（WARN、置換できなければ FAIL）、lint / test は CI が実際に呼ぶコマンド経由で実行、導入先の settings タスクロックは `N/A` ではなく停止と degrade の記録（#1631 / #1638）。plugin README は導入経路・成功確認・撤去手順を経路ごとに整理し、Codex では `codex plugin marketplace add` の後に `codex plugin add plangate@plangate` が要ることを明記しました（#1625 / #1628 / #1637）。**`bin/plangate` と `schemas/` は本リリースで変更ゼロ**です。**V-1 / handoff の判定が変わりうるため、更新前に [CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)をご確認ください**。v8.24.0 で、計画レビューの回答を機械可読に受け取る経路を **opt-in** で追加しました — `plangate render` が任意の `review-questions.json` から自己完結の対話 HTML を生成し、回答を plan / questions の SHA-256 つき JSON にエクスポートします（#1527。**フィードバック専用で承認ではありません**。質問を渡さない従来の出力は byte 同一）。エクスポートした JSON は fail-closed の検証器 `scripts/validate_plan_feedback.py` で照合します（#1534）。ai-loop V2 は Ratchet の delta を repository の実差分から観測する deterministic scope observer へ移しました（#1516）。plugin の案内文（rules / agents / commands / skills の Markdown 13 ファイル）は導入先 project root の決定順（#1497）に合わせて更新しました（#1512 ほか。**文面のみで挙動は不変**ですが、**version bump が無いと `/plugin update` で届かない**ため本リリースで bump します）。opt-in の pre-push ガードは、マージ済みブランチ名への新規 push を checkout 中の HEAD ではなく **push 先 ref** で判定します（#1552）。**`bin/plangate` と `schemas/` は本リリースで変更ゼロ**です。v8.23.0 で、Context の受け渡しを**「会話の持ち越し」から「正本 artifact の参照」へ**移しました — **Intent Context Package v1** の契約（#1396。新規 schema `intent-context-package.schema.json`）・Dynamic Context Engine からの参照（#1404）・**Context Lifecycle の fresh-context 方針**（#1411。worker / model / runtime の切り替えや独立レビューの開始時は、会話を持ち越さず正本の state を checkpoint してから再開する。standard 以上で必須）。ai-loop V2 は **Delivery runtime・verification-skipped Ratchet・Runtime Evidence** を最初の縦切りとして実装しました（#1402 / #1409 / #1466）。**`bin/plangate` は status / validate / exec の C-3 判定を共通化し、壊れた承認記録や dispatch の想定外 rc を fail-closed で止めます**（#1481 / #1492）。**`bin/plangate` の既定の対象 repo は、CLI 本体の置き場所から cwd の git root に変わります**（#1497。決定順は `--project-root` > `PLANGATE_PROJECT_ROOT` > cwd の git root > CLI 本体の root。従来の挙動に戻すには `--project-root <clone>`）。`schemas/` は追加と任意フィールド・enum 値の追加のみ（削除行 0）で、**`validate-schemas` は `intent-context.json` / `plan-contract.json` / `plan-deliberation.json` を新たに検証します（従来は SKIP）**。**plugin の `working-context` skill の運用規則も変わります。更新前に [CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)をご確認ください**。v8.22.0 で、承認境界のガードを**「文字列で近似する」実装から「トークン列で判定する」実装へ**作り直しました — **EH-3 が linked worktree 配下の Hardening Override を素通りさせていた穴**の解消（#1277。本リポジトリでは linked worktree が 60 本以上あり、**承認境界が最も使われる経路で外れていました**）・**EH-12 が破壊的でない git コマンドを block していた誤検知**の解消（#1326。`git push` のトークン列に属さない `--force` / `+` を拾っており、`echo` の引数やコミットメッセージのような**実行されない文字列**でも発火していました。実 hook 44 ケースの対照で**本物の破壊的操作 32 件は是正前後とも 32/32 BLOCK**・非破壊 12 件が 6 件の誤 block → 0 件）・**承認の適用順の明示**（#1318。各層を弱めず順序だけを定める 5 段）・**version bump ゲートのリリース時配線**（#1257。bump しないと `/plugin update` は no-op で consumer に 1 件も届かない）。ai-loop V2 は **Phase 0.1 を完了**しました（#1275。canon docs 自身の Independence Level は I1 を明示的な例外とし、**失効条件を判定コマンド + baseline つきで定義**）。**`bin/plangate` は本リリースで変更ゼロ**、`schemas/` は説明文 1 行のみです。**`scripts/hooks/` / `scripts/check-git-destructive.sh` を配線している利用者は block 挙動が変わります（plugin 経由の導入には影響しません）。更新前に [CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)をご確認ください**。v8.21.0 で「参照はあるが解決されない」「ガードはあるが迂回できる」構造を実測で潰しました — skill の参照解決順から**構造上必ず空振りする plugin root 段**を除去（#954。最終 PR #1158 だけで 41 ファイル。`docs/**` は plugin の配布対象外のため常に解決されない手順だった）・不在 rules 参照の張り替えと正本宣言の 4 root 統一（#1123/#1125/#1126/#1127）・クラス A（rules 参照）の解決梯子を 4 skill へ追加（#1159。plugin 経由で判定正本が引けない状態の解消）・**EH-3 の Hardening Override 迂回の解消**（#1089。`PLANGATE_HOOK_TASK` を設定したセッションでは HO 9 カテゴリすべてが block されなかった）・**EH-13 承認トークンガードの迂回 2 クラスの封鎖**（#1115/#1110。実測で 21 コマンドが素通りしていた）・C-1 セルフレビュー項目数の実体（全 25 項目）への是正（#960）。あわせて **`sh` で `.py` を起動すると `gh pr merge` / `gh pr review --approve` が実際に走ってしまう経路**（NO MERGE BY AI の迂回）を封鎖しました（#1169。隔離 sandbox 実測で `gh` 12 回 + `git` 3 回発火 → 是正後 0 件。`scripts/` 直下 27 本 + `scripts/ai-loop/` 30 本 + 配布ミラー 30 本に polyglot ガードを適用し、`sh`/`bash`/`zsh` 起動は `exit 2` で停止。**この分は plugin 配布物にも入ります**）。さらに plugin 配布 allowlist を実体照合するようにして配布漏れ 2 件（`discovery.py` / `test_discovery.py`）を是正しました（#1173）。**`scripts/hooks/` を配線している利用者は block 挙動が強化されます（plugin 経由の導入には影響しません）。加えて `sh` 誤起動ガードは plugin 経由の導入にも影響します。更新前に [CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)を必ずご確認ください**。`schemas/*.json` / `bin/plangate` は本リリースで変更ゼロです。v8.20.0 で「緑を出していた検出器が実際には別のものを測っていた」箇所を実測で潰しました — Codex plugin の `registered: YES` false green の解消（#1085/#1090）・Codex 用 plugin マニフェスト `.codex-plugin/plugin.json` の新設と parity 機械検出・skill frontmatter 破損の 4 root 同時是正（#1084。導入先で skill が読み込まれない状態の解消）・Codex CLI parity 記述の「強制力 0/11」への再是正（#1078 系）。`schemas/*.json` / `bin/plangate` / `scripts/hooks/*.sh` は同リリースでは変更ゼロでした（**EH-3 の HO 迂回 #1089 は v8.20.0 タグ時点では未解消のまま出荷。v8.21.0 で解消**）。v8.19.0 で「黙って素通りしていた失敗を止まる形に変える」ハードニングを行いました — 承認トークン直書きガード **EH-13 の fail-closed 化**（**`jq` が実質必須になります。更新前に [CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)を必ずご確認ください**）・protected branch 上の破壊的 git 操作ガード **EH-12**・テスト extras の共有 exit 契約による「静かに通る失敗」の封鎖・plugin skill の参照解決是正（Codex 経由導入で常に解決不能だった相対リンクを 3 段フォールバック化）。v8.18.0 で実 PR 収束（`MERGE_READY`）の一気通貫を実現しました — delivery 決定論判定エンジン・GitHub Collector / Action Executor / Reconciler・実行境界検査器 + gh/git 実行ラッパ（allowlist 方式・NO MERGE BY AI をソース走査と実走 spawn ledger で実証）・Plan-first C-3' 束縛・判定基盤 carve-out。実 PR 1 周の実走証跡付きで EPIC #870 の close blocker を解消しています。v8.17.1 で ai-loop の Phase 1 移行（導入先実リポジトリ検証の正式化）・fail-closed + allowed_paths の機械層配線・計測基盤の実データ稼働（metrics.py / run メタ刻印）・LoopSpec cost_cap・HOTL 境界正本化を plugin 配布に反映しました。v8.16.0 で ai-loop（旧 Arbiter）を自身の開発プロセスへの dogfooding として初実運用（Run-001〜021 の摩擦是正閉ループを確立。PlanGate 本番フロー WF-00〜07 は不変・ai-loop は PoC）、`ai-loop-cycle` スキルを plangate プラグインへ同梱、Hook Enforcement 物理配線を 11/12 に前進、サブエージェント委譲プロトコル正本を新設しました。v8.15.0 で Review Gate 機械化・EH-3 doc-light・approve ハードニング・CLI テスト完備・OpenSSF Scorecard 対応を導入しました。v8.14.0 で C-3 レビュー HTML 出力（`plangate render`）と人間ワンアクション C-3 承認（`plangate approve`）を導入しました。v8.13.0 で全体監査駆動の健全化（docs 鮮度・テスト隔離・スリム化）、エージェント model tier、Hook enforcement の実態整合を実施しました。v8.12.0 で並列レビューア実行・Plugin sync 品質ガード・導入促進（Why PlanGate）・運用ガードを整備しました。v8.11.0 で Claude Code / Codex Plugin の正式配布に対応し、v8.10.0 までに Hook enforcement・Metrics v1・Harness Improvement Governance の上に **Reporting & Retrospective v1** を載せ、events.ndjson から sprint retrospective を決定論的に導出できるガバナンスハーネスへ到達しました。これにより [EPIC #193 Harness Improvement Roadmap](https://github.com/s977043/plangate/issues/193) は **完遂（CLOSED / COMPLETED）** しています。

v8.7.0〜v8.10.0 はリリース済みで、外部 OSS 利用者の **「どこまで使えばよいか不明」問題** に応える OSS 整備（段階的導入ガイド / Plugin 成熟化 / バージョニング安定性ポリシー）と、自己評価・context 分離・モデル特性対応・reporting の各基盤を順次投入しました。

| 項目             | 状態                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 最新リリース     | **v8.26.0**（Latest）— **ai-loop v2 preview を上流 clone で試す手順と意見用の Issue テンプレート**（#1690。非正式・Plugin 配布なし）+ 派遣前 preflight 検査（#1674）+ CLI tests の 2 shard 化（#1685 / #1694）。**`plugin/`・`bin/plangate`・`schemas/`・`scripts/hooks/` は変更ゼロ** / **v8.25.0**（2026-11-26）— **EH-3 の no-task セッションでの plan.md 初回作成許可**（#1649。hook 配線利用者のみ）+ **plugin skill の検証規約の強化**（#1631 / #1638。変更前でも成立する期待値の無効化・CI と同じ経路での実行）+ plugin README の導入・成功確認・撤去手順（#1625 / #1628 / #1637）+ plugin 同期スクリプトの fail-open 是正（#1582 / #1584 / #1610）+ `release-prep.sh --check` の書き込み副作用の解消（#1580）。**`bin/plangate` / `schemas/` は変更ゼロ** — [CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)を参照 / **v8.24.0**（2026-10-12）— **計画レビューの対話フィードバック HTML と fail-closed 検証器**（#1527 / #1534。opt-in・承認ではない）+ **ai-loop V2 Ratchet の deterministic scope observer**（#1516）+ plugin 案内文の project root 追従（#1512 ほか。文面のみ）+ **pre-push ガードの push 先 ref 判定**（#1552）+ CI Test job の ta-61 並列化（#1555。kill-switch `PG_T61_PARALLEL=1`）。**`bin/plangate` / `schemas/` は変更ゼロ** — [CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)を参照 / **v8.23.0**（2026-10-07）— **Intent Context Package v1**（#1396）+ **Context Lifecycle の fresh-context 方針**（#1411。plugin を含む）+ **ai-loop V2 の Delivery runtime / Ratchet / Runtime Evidence**（#1402 / #1409 / #1466）+ 外部レビュー結果の正規化境界（#1413）+ **`bin/plangate` の C-3 判定共通化**（#1481 / #1492）+ **`validate-schemas` の対象拡大** + **`bin/plangate` の既定の対象 repo を cwd の git root に**（#1497）。**plugin の `working-context` skill の運用規則が変わり、`validate-schemas` / C-3 判定 / 対象 repo の挙動が変わります** — [CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)を参照 / **v8.22.0**（2026-09-23）— **EH-3 の linked worktree 素通りの解消**（#1277）+ **EH-12 の誤検知の解消**（#1326。block 対象は不変・32/32 BLOCK を維持）+ **承認の適用順の明示**（#1318）+ **version bump ゲートのリリース時配線**（#1257）+ **ai-loop V2 Phase 0.1 完了**（#1275）。**hook 配線利用者は block 挙動が変わります** — [CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)を参照 / **v8.21.0**（2026-08-19）— skill 参照解決順の空振り段の除去（#954）+ **EH-3 の HO 迂回の解消**（#1089）+ **EH-13 承認トークンガードの迂回 2 クラス封鎖**（#1115/#1110）+ C-1 項目数の実体化（#960）+ **`sh` 誤起動から `gh pr merge` へ到達する経路の封鎖**（#1169。plugin 配布物を含む）。**hook 配線利用者は block 挙動が強化され、plugin 導入先でも該当 `.py` の `sh` 起動が `exit 2` になります** — [CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)を参照 / **v8.20.0**（2026-08-14）— 配布経路の false green 是正（Codex plugin の `registered` 判定 / skill frontmatter 破損の 4 root 同時是正）+ Codex 用 plugin マニフェスト新設と parity 機械検出 + Codex CLI parity の実測化（強制力 0/11）。**EH-3 の HO 迂回（#1089）はタグ時点では未解消 / v8.21.0 で解消** / **v8.19.0**（2026-08-13）— 承認トークンガード EH-13 の fail-closed 化（**`jq` が実質必須。[CHANGELOG の「更新前に必ずお読みください」](CHANGELOG.md)を参照**）+ protected branch 破壊的 git 操作ガード EH-12 + テスト「静かに通る失敗」の封鎖 + plugin skill 参照解決の是正                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| リリース済       | **v8.7.0** OSS 整備 3 主軸 + Run Outcome Review v1 (#228) + Trace Timeline v1 (Experimental, #229) / **v8.8.0** Keep Rate v1・Dynamic Context Engine v1・Model Profile v2・Gate Event Normalization・Dogfooding Eval v1 / **v8.9.0** Reporting & Retrospective v1 / **v8.10.0** Codex CLI parity・Hook/Guard 拡充・Skill 整備 / **v8.11.0** Claude Code / Codex Plugin 正式配布対応 / **v8.12.0** 並列レビューア実行・Plugin sync 品質ガード / **v8.13.0** 全体健全化（docs 鮮度・テスト隔離・スリム化）+ エージェント model tier / **v8.14.0** C-3 レビュー HTML 出力 + 人間ワンアクション approve / **v8.15.0** Review Gate 機械化 + EH-3 doc-light + approve ハードニング + CLI テスト完備 + OpenSSF Scorecard 対応 / **v8.16.0** ai-loop 初実運用（Run-001〜021）+ plugin 同梱 + サブエージェント委譲プロトコル正本 / **v8.17.0〜v8.17.1** ai-loop Phase 1 移行 + fail-closed / allowed_paths の機械層配線 + 計測基盤の実データ稼働 + LoopSpec cost_cap + HOTL 境界正本化 / **v8.18.0** 実 PR 収束（MERGE_READY）の一気通貫 — delivery 決定論判定エンジン + GitHub Collector / Action Executor / Reconciler + 実行境界検査器 + Plan-first C-3' 束縛 / **v8.19.0** 承認境界ガードの fail-closed 化（EH-13）+ protected branch 破壊的 git 操作ガード（EH-12）+ tests/extras 共有 exit 契約 / **v8.20.0** 配布経路の false green 是正（Codex plugin registered 判定 / skill frontmatter 4 root）+ Codex 用 plugin マニフェストと parity 機械検出 |
| Roadmap          | **EPIC #193 完遂（CLOSED / COMPLETED）** — Phase 0〜6 + Governance + Lightweight Plan Quality Checks 全 Done、子 PBI 12/12 CLOSED                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| Hook enforcement | **12/12 hooks 実装済み**（EH-1〜EH-9 + EHS-1〜EHS-3。物理配線は 11/12（残り EH-7 のみ・[#500](https://github.com/s977043/plangate/issues/500) で配線予定）、詳細は [`docs/ai/hook-enforcement.md`](docs/ai/hook-enforcement.md)）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| Metrics v1       | `bin/plangate metrics` による workflow event 集計（v8.6.0 初出）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| Reporting v1     | events.ndjson から sprint retrospective を導出（v8.9.0）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| Baseline         | v8.5.0 直後の baseline を `docs/ai/eval-baselines/` に固定（v8.6.0 初出）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| Governance       | Issue / Label / Milestone Governance + Metrics Privacy Policy（v8.6.0 初出）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| CLI テスト       | `sh tests/run-tests.sh`（全 PR を CI で検証。件数は実行結果が正）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| Hook テスト      | `sh tests/hooks/run-tests.sh`（同上）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| Eval             | `bin/plangate eval` による 8 観点評価と release blocker 検知                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| Schema           | `validate-schemas` + CI による JSON artifact 検証                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

PlanGate では、以下のような不変条件を hook / CLI で検査できます。

- `plan.md` なしの production code 編集を検知する
- C-3 承認なしの実装をブロックする
- 承認後の `plan.md` 改変を `plan_hash` で検知する
- `test-cases.md` なしの V-1 実行を検知する
- 検証 evidence なしの PR 作成を検知する
- `forbidden_files` による scope 外編集を検知する
- C-3 / C-4 承認なしのマージを検知する
- standard / high-risk / critical で V-3 外部レビューを必須化する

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

### Option A: Marketplace から 1 コマンド（最推奨）

**Claude Code（セッション内スラッシュコマンド）:**

```text
/plugin marketplace add s977043/PlanGate
```

その後、セッション内で:

```text
/plugin install plangate
```

**CLI から:**

```bash
# Claude Code
claude plugin marketplace add s977043/PlanGate
claude plugin install plangate

# Codex（marketplace 登録 → plugin 導入の 2 段階）
codex plugin marketplace add s977043/PlanGate
codex plugin add plangate@plangate
```

> **`marketplace add` は marketplace を登録するだけで、plugin はまだロードされません。** 続けて `codex plugin add plangate@plangate` を実行してください（Codex のサブコマンド名は `install` ではなく `add` です）。導入後は `codex plugin list` が `installed, enabled` を示し、`bin/plangate doctor` の Codex Plugin セクションが `registered: YES` になります。`marketplace add` だけで止めると `registered: NO` のままです。
>
> スキルを `.codex/skills/` に直接展開する場合は **Option B**（clone + `install.sh --codex`）を使用してください。**`install.sh --codex` は `.codex/skills/` へのコピーのみを行い、`codex plugin add` は実行しません**（Option A と Option B は別経路です）。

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

> **導入後**: hook 強制を有効化するには `~/plangate/bin/plangate doctor --fix` を実行してください。
>
> **前提**: `install.sh` の manifest 生成・アンインストールには `python3` が必要です（未導入時は明示エラーで停止します）。

### Option C: `.claude/` を直接コピー

```bash
git clone https://github.com/s977043/plangate.git ~/plangate
cp -r ~/plangate/.claude/ path/to/your-project/.claude/
```

> [!NOTE]
> **新規利用者は Option A（Marketplace）または Option B（install スクリプト）を推奨します。**
> 既存利用者や段階的移行を行う場合、plugin と `.claude/` のデュアル運用は技術的に可能ですが、同名 Skill / コマンドの解決順に注意してください。
> plugin 側を明示的に呼び出す場合は `plangate:<skill-or-agent>` prefix を使用します。詳細は [plugin 移行ガイド](docs/plangate-plugin-migration.md) を参照してください。

### 導入後: hook 強制を有効化する 🚨 必須

> ⚠️ **重要**: clone / plugin 導入だけでは **hook 強制（EH-1〜EH-9 のゲート不変条件検査）が配線されません**。本コマンドを実行しないと PlanGate の核となる承認境界保護が無効状態のままになります。

clone / plugin 導入直後に、必ず次の 1 コマンドを実行して `.claude/settings.json` への hook 配線を確立してください:

```bash
bin/plangate doctor --fix
```

> **前提コマンド**: 本コマンドが配線する EH-13（承認トークン書き込みガード）は **`jq` と `sed` を必須**とします（v8.19.0 で fail-closed 化）。いずれかが PATH に無いと **Edit / Write と Bash が `exit 2` で止まります**。詳細と適用境界は [段階的導入ガイド §1](docs/staged-adoption-guide.md)、回避策は [CHANGELOG](CHANGELOG.md) を参照してください。

- `--fix` は `.claude/settings.example.json` を正本に hooks を **merge-only**（既存キー温存）で適用し、EH-8 スクリプトに実行ビットを付与し、`.gitignore` に必要な除外を追記し、`docs/working/` を作成します。実行前に確認を求めます。
- 事前に変更計画だけ確認したい場合は `bin/plangate doctor --fix --dry-run`（一切書き換えません）。
- CI など非対話環境では `bin/plangate doctor --fix --yes` で確認をスキップします（`--yes` 無しの非対話実行は安全のため中断します）。
- `bin/plangate doctor` 単体は配線状態を検査するのみで、何も書き換えません。
- gh / codex は自動インストールしません。未導入時は案内のみ表示します。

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
| Hook 強制    | v8.5 では plan / approval / evidence / scope / review の不変条件を hook と CLI で検査する |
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
| `tests/hooks/run-tests.sh` | 全 PASS（CI 検証） | EH-1〜EH-9 / EHS-1〜EHS-3、default / strict / bypass の 3 mode 挙動                              |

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
| Codex CLI   | 外部レビュー（既定、C-2 / V-3）、exec 実装エージェント（既定）、並列実行 | 完全対応 (**物理 hook parity 達成済**)                                                                               |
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
| [docs/ai/hook-enforcement.md](docs/ai/hook-enforcement.md)                                             | v8.5 の Hook enforcement 10/10 実装状態                                                    |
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
