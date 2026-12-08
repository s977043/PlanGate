# TASK-1681 Implementation Plan

> Status: 計画案。C-3 未発行、exec 未着手。基準 main: `5977359b31d409976a23223249a5090bddd2b866`（2026-12-08 JST 再取得）。

## Goal

C-3 が必要な実装入口は、有効な承認記録の検証を通るまで実装しない。会話・status・CLI インストールを承認の代替としない。

## Context

Issue #1681 の報告と現在の規範の不一致を解消する。実際の12月2日のルーティングは全ログ未取得のため仮説と区別する。詳細は evidence/baseline.md。

## Scope

### In Scope

plan 終了時の案内、exec router、conductor、direct-implementer、status 表示、plugin-only fallback、配布 README、テスト。対象は C-3 必須 run。

### Out of Scope

#1646 の bin/plangate 修正、HO 設定変更、C-4、hook 同梱、approval schema、公開・リリース。正規の ultra-light 等の C-3 省略条件自体は変更しない。

## Global Constraints

- HO: .claude/commands/*.md、.claude/agents/*.md、bin/plangate 等を AI が直接編集しない。Human が適用する patch と検証手順を用意する。
- 実 TASK の approvals は Human-owned。合成 fixture は一時 Git repo のみに作る。実承認を作成・上書きしない。
- mode high-risk、lite_eligible=false。C-3 同期固定。C-4 / merge は Human-owned。
- 既存 CLI / verifier / test helper を再利用。新規依存、CI wiring、モデル起動を deterministic suite に追加しない。
- CLI の target root と implementation root は #1497 の契約を維持。非ゼロ・不明・検証不能は停止。

## 前提の実測検証（#786）

| 前提 | 検証 | 結果 |
| --- | --- | --- |
| CLI 欠落拒否 | 固定 SHA の cmd_exec と抽出評価器を照合 | 評価器 1、実 CLI 未実行 |
| router の会話承認分岐 | 固定 SHA の command L284-287、L331-336 | APPROVE / CONDITIONAL から exec へ直接誘導 |
| conductor の status 分岐 | 固定 SHA の plugin conductor L79-88 | status.md のみで開始する記述 |
| C-3' の HEAD 束縛 | 契約 §4、cmd_exec / cmd_validate | validate は静的、exec は HEAD 照合 |
| legacy の残課題 | #1646、抽出評価器15ケース | 4件の既知の拒否漏れを再現 |
| CI 資産 | tests/extras/README.md、TA-111/55/112/26 | 既存テストを再利用できる。TA-122 は固定 main で未使用 |

## Questions / Unknowns（#786）

- Q1: #1646 未解消で plugin preflight を作る場合、legacy task_id / hash の厳密検査を fallback と同様に行うか、先に #1646 の Human 適用を待つか。推奨は既存評価器の修正を別 PBI とし、修正未適用で曖昧な legacy は停止する。
- Q2: CLI 不在時の有効な Human 発行済み record の配備方法。AI 生成は禁止。配備できなければ BLOCK。C-3' は正規 verifier が利用不能なら BLOCK。
- Q3: 配布 CLI / plugin の互換性と実モデル E2E 実施環境。版・SHA を実測し、能力不明は停止。
- Q4: #1689 / #1694 の最新状態、全 CI の実行可否。重複と競合を実装前に確認する。
- Q5: CLI の read-only preflight を既存 validate + 正規 C-3' verifier と必要な厳密 legacy 検査で構成できるか。CLI に新 subcommand が必要なら別 PBI として再計画する。

## Approach Comparison

| 案 | Evidence | Cost / abstraction | Trade-off | 判断案 |
| --- | --- | --- | --- | --- |
| A: 既存入口と検証契約の整合 | #1492 / #889、現行 skill | 小・新しい承認機構なし | 既存 CLI の限界を露出して扱う必要 | 推奨 |
| B: README のみ | #1681 の案内不足 | 最小 | bypass を防げない | 不採用 |
| C: 新規 gate / hook 配布 | hook 非同梱 | 大・配布運用追加 | 強制力は向上しうるが別設計・HO | 今回不採用 |

### Recommended Approach

router が C-3 必須 run の実装前に承認 record を検証する。委譲可否より先に gate を通し、conductor / direct-implementer / 再開・直接呼出しでも独立して前提を確認する。status は正規 record から派生する表示とする。C-3' の正規経路を会話による再承認に置換しない。

1. CLI を対象 root で検出し、実在・版・互換性を確認。存在しない場合のみ fallback。破損・実行エラーを不在として扱わない。
2. APPROVE は Human-owned 発行の案内へ。record が未発行なら停止。CONDITIONAL は指摘反映・再レビュー後に Human が最終承認。REJECT / 未回答は停止。
3. c3.json を JSON object として読み、approval_kind が物理的に存在しない legacy と c3-prime を分ける。未知値・型違い・欠落・読取不能は拒否。legacy は APPROVED、plan.md 存在、sha256 prefix と実 bytes 一致、task binding を要求する。現 CLI の #1646 は別件であり、validate の WARN を許可根拠にしない。
4. c3-prime は正規 verifier に selected project HEAD を渡して全束縛を検証。validate の静的 PASS 単独では不足。reviewer / package / evidence の再検証を独自 grep 等で置き換えない。
5. CLI がある場合は validate を対象 root で実行。必要な mode の artifact 検査を維持する。CLI 不在の場合は現行 fallback の契約を守り、完全に検証できない場合は停止する。機械強制と運用規範は区別する。
6. plangate exec は session_started を記録し runner を起動しうるので read-only preflight として無条件に呼ばない。検証結果は実装開始直前に再確認する。BLOCK では Agent/Task、direct 実装、commit、approval 書込を許さない。

#### Why this is the minimum sufficient design

CLI の受理機構は存在し、欠落拒否は評価器で再現した。欠落しているのは plugin の入口契約とその回帰網。新規承認形式や配布 hook を設計する前に、現行経路の不一致を最小限解消する。プロンプト遵守のみは OS レベルの強制ではない。

## Change Type / Verification Strategy

Bug fix。変更前に #1681 の E2E 反例または経路検査の RED を観測する。CLI の既存拒否が GREEN でも plugin 修正の証拠としない。#1646 は既知 FAIL レーンに分け、正常性を偽装しない。変異注入は sandbox のみ。

## Files / Interfaces

| ファイル | 操作 / owner | 目的 |
| --- | --- | --- |
| tests/extras/ta-122-plugin-c3-entry.sh（番号は再確認） | create / AI after C-3 | standalone / harness の deterministic suite |
| docs/working/TASK-1681/patches/ | create / AI after C-3 | HO 適用提案、再現可能な検証 |
| .claude/commands/ai-dev-workflow.md | modify / Human only | plan / exec / status 入口 |
| .claude/agents/workflow-conductor.md | modify / Human only | status-only 判定解消 |
| .agents/skills/ai-dev-exec/SKILL.md | modify if needed / AI after C-3 | 検証不能停止を既存契約に整合 |
| plugin/plangate/README.md | modify / AI after C-3 | 配布条件と導入手順 |
| plugin の同期対象 command / agent / skill | generated / approved sync | 正本と一致 |

テスト実装で Python helper の新規ファイルが必要なら具体パスを確定して plan 再レビュー。現時点で追加ファイルを無制限に許可しない。bin/plangate / hooks / schemas / settings / CI 定義は触らない。

## Work Breakdown

- T-01: main / 関連 PR / source contract と既存テストを再確認。
- T-02: #1681 / #1646 を分けた synthetic CLI baseline と副作用観測を作成。
- T-03: router / conductor / direct / resume の RED を観測するテスト作成。
- T-04: HO patch 提案と README / skill の最小差分を作成。H-02 の Human 適用後に同期。
- T-05: positive / negative、macOS / Linux、mutation と全件検証を実施。
- T-06: 証跡・残課題・status / INDEX を更新。

## Verification Plan

test-cases.md を正本とする。TA-111 / TA-55 / TA-112 / TA-25 / TA-26 を利用し、追加テストは extras 規約と set -eu / bash / dash の互換性を守る。実 CLI は clean checkout と外部 mktemp repo、明示 --project-root、PLANGATE_IMPL_AGENT=codex、偽 runner の番兵で実モデル起動を防ぐ。現行 codex 分岐は案内のみだが候補版の副作用は再監査する。

### レビューレーン計画（#786）

C-1 全項目、C-2 独立モデルによる (1) authority / fail-open、(2) テスト検出力・環境差、(3) 配布 UX / scope を実施。現時点のセルフレビューは独立 C-2 ではない。C-2 実行不可は理由と残存リスクを記録し Human が判断。

## Plan Review Readiness

AC-01〜05 に対応するケース、前提の実測と未確認、HO 境界、rollback が提示されている。正式レビュー・Human の計画判断はまだ必要。

### Success Criteria

#1681 の AC を満たす証跡、実装入口 RED→GREEN、BLOCK 時副作用ゼロ、正例が通ること、該当 mutation 検出。#1646 は別集計し、残存リスクを明示。実モデル E2E 未実施を完了にしない。

### Review Criteria

機械検証と自然言語の遵守、判定と承認、validate と exec HEAD 束縛の分離。証拠に基づく判断。根拠なく gate を緩和しない。

### Required Context

pbi-input.md、test-cases.md、todo.md、evidence/baseline.md、関連正本。

### Non-goals and Scope Boundary

Out of Scope と Global Constraints を維持。

## Replan Triggers

既存 CLI で検証不能、#1646 が prerequisite になる、#1689/#1694 の変更と競合、HO 適用範囲拡張、テストで新しい bypass を発見、実モデル E2E で結果が揺れる場合。

## Stop Condition

C-3 が無い / 不正 / stale、HO 未適用、検証不能、予定外 scope、#1646 を理由に検査を弱める必要がある場合。FAIL の原因を特定しないまま迂回しない。

## Human Approval Boundary

H-01: 正式 C-1/C-2 と計画確認後に Human C-3。H-02: HO patch の確認と適用。H-03: 実モデル試験の実行環境確認。H-04: C-4 / merge。今回の PR は plan のみで H-01 の代用ではない。

## Mode判定

**モード**: high-risk。承認境界を扱い HO パスに触れる計画のため最低 high-risk、lite_eligible=false。

## C-1 Self Review Checklist

review-self.md 参照。正式 C-1 未完了。
