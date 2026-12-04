# Metrics v1 — Operational Guide

> **種別**: ガイド
> **効力**: あり（opt-in。`bin/plangate metrics` を呼んだときのみ動く。CLI は上流リポジトリの clone 時のみ）
> **対象読者**: 上流リポジトリの運用者
> **要約**: TASK の成果物と hook ログから workflow event を `events.ndjson` に集め、TASK 別・mode 別に集計する手順。
>
> **Status**: v1
> **Review cadence**: On change
> **Owner**: Engineering / Governance
> **Issue**: [#195 PBI-HI-001](https://github.com/s977043/plangate/issues/195)
> **Related**: [docs/ai/metrics-privacy.md](./metrics-privacy.md), [docs/ai/eval-baselines/2026-05-04-baseline.md](./eval-baselines/2026-05-04-baseline.md)

## 1. 目的

PlanGate workflow event を構造化 metrics として保存・集計可能にする。Hook violation / C-3 / V-1 / C-4 の最小集計から始め、後続の Eval expansion (#196) / Model Profile v2 (#197) / Keep Rate (#198) / Dynamic Context Engine (#199) の効果測定基盤として機能させる。

**opt-in**: 既存 workflow を壊さず、`bin/plangate metrics` を呼んだときのみ動く。

## 2. 構成

| ファイル | 役割 |
|---------|------|
| `schemas/plangate-event.schema.json` | event の JSON Schema |
| `scripts/metrics_collector.py` | TASK ディレクトリから event を導出して NDJSON へ append |
| `scripts/metrics_reporter.py` | events.ndjson から TASK 別 / aggregate summary を生成 |
| `bin/plangate metrics` | 上記のラッパ CLI |
| `docs/working/_metrics/events.ndjson` | append-only metrics log（**.gitignore 対象、commit 禁止**）|

### 2.1 metrics・振り返りのデータフロー

次の図は、本書（metrics）と [`keep-rate.md`](./keep-rate.md) / [`eval-runner.md`](./eval-runner.md) / [`reporting.md`](./reporting.md) / [`retro-phase.md`](./retro-phase.md) / [`seeds-hygiene.md`](./seeds-hygiene.md) に分かれて書かれているデータの流れを 1 枚にまとめたもの。各ノードの詳細は各文書が正本。

```mermaid
flowchart LR
  ART["TASK artifact<br/>pbi-input / plan / c3.json / handoff 等"]
  HEL["_audit/hook-events.log"]
  GIT["git log"]

  subgraph M["metrics（本書）"]
    COL["metrics_collector.py<br/>--collect"]
    EV[("events.ndjson<br/>gitignore・EH-8")]
    REP["metrics_reporter.py<br/>--report / --validate"]
    OUT["TASK 別・aggregate・by_mode<br/>handoff §7（--markdown-section）"]
  end

  ART --> COL
  HEL --> COL
  GIT --> COL
  COL --> EV --> REP --> OUT

  ART --> EVR["eval-runner<br/>eval-result.json"]
  ART --> KR["keep-rate<br/>keep-rate-result.json"]
  GIT --> KR

  subgraph R["期間集計（reporting.md）"]
    PR["plangate report<br/>--from / --to"]
    RPT["_reports/report-*.md"]
  end

  ART --> PR
  HEL --> PR
  EVR --> PR
  KR -. 任意入力 .-> PR
  PR --> RPT --> RT["retrospective-template<br/>KPT → PBI 候補（人間判断）"]

  ART -. "WF-06 retro（opt-in・人間 confirm）" .-> SEEDS["improvement-seeds.md<br/>追記専用"]
  SEEDS -. "seeds hygiene（仕様のみ）" .-> DIG["digest"]
```

## 3. 使い方

### 3.1 Collect（TASK の現在状態から event を導出）

```bash
bin/plangate metrics TASK-0061 --collect
```

実行内容: `docs/working/TASK-0061/` の以下ファイル群を読み、event を抽出して `docs/working/_metrics/events.ndjson` に append する。

| 対象ファイル / ソース | 導出 event |
|------------|----------|
| `pbi-input.md` | `task_initialized` |
| `plan.md` | `plan_generated` (plan_hash 含む、mode 自動検出) |
| `approvals/c3.json` | `c3_decided` (verdict: APPROVED/CONDITIONAL/REJECTED) |
| `evidence/` | `exec_started` (最初の evidence 作成時刻) |
| `handoff.md` | `v1_completed` (AC PASS/FAIL カウント) + `handoff_completed` |
| `review-external.md` | `external_review_completed` |
| `docs/working/_audit/hook-events.log` | `hook_violation` (v8.6.0 PR3、A-1: VIOLATION/WARNING を自動変換、PASS/BYPASS は emit せず、message column は privacy §4 のため emit せず)|
| `git log` on `handoff.md` | `pr_created` (v8.6.0 PR3、A-2: squash-merge subject 末尾の `(#NN)` から PR 番号抽出、`pr_number` のみ emit)|

**dry-run** で append 前に内容確認:

```bash
bin/plangate metrics TASK-0061 --collect --dry-run
```

### 3.2 Report（summary 表示）

```bash
# TASK 単位
bin/plangate metrics TASK-0061 --report

# 全 TASK 集約
bin/plangate metrics --report --aggregate

# JSON 出力（baseline 比較用）
bin/plangate metrics TASK-0061 --report --json
```

### 3.3 hook_violation の自動取得（v8.6.0 PR3 / A-1）

`bin/plangate metrics --collect` 実行時、`docs/working/_audit/hook-events.log` を自動的に読み込み、対象 TASK の **VIOLATION / WARNING** ログを `hook_violation` event に変換して emit する。

| audit log level | hook_result |
|----------------|-------------|
| `VIOLATION` / `BLOCK` | `block` |
| `WARNING` / `WARN` | `warn` |
| `PASS` / `BYPASS` | emit しない（success / bypass はノイズ） |

hook script 名は schema 準拠の hook_id に変換される（例: `check-c3-approval` → `EH-2`、`check-merge-approvals` → `EH-7`、`check-metrics-privacy` → `EH-8`）。**audit log の message 列は metrics-privacy.md §4 違反を避けるため emit しない**。

手動 append が必要な場合は schema 準拠 NDJSON を `>>` で追記可能：

```bash
echo '{"schema_version":"1.0","ts":"2026-05-04T07:00:00Z","task_id":"TASK-0061","event":"hook_violation","hook_id":"EH-1","hook_result":"block"}' \
  >> docs/working/_metrics/events.ndjson
```

### 3.4 pr_created の自動取得（v8.6.0 PR3 / A-2）

`handoff.md` をタッチした最新 git commit を対象に、subject 末尾の `(#NN)` パターン（squash-merge convention）から PR 番号を抽出し、`pr_created` event を emit する。`pr_number` のみ記録され、commit ハッシュ・ブランチ名・著者・本文は emit しない（privacy §4 準拠）。

git が無い / commit が見つからない場合は silent に skip。

### 3.5 mode 別集計（v8.6.0 PR6 / H-3）

`bin/plangate metrics --report --aggregate` または `--report --json` の出力に `By mode` セクション / `by_mode` フィールドが追加される。

- TASK ごとに plan_generated event の `mode` を解決して、各 mode の C-3 / V-1 / C-4 verdict と hook violation を別々に集計
- V-1 PASS rate (%) も自動計算
- harness 変更が mode 別にどう効いたかを比較可能（後続 PBI-HI-002 / #196 Eval expansion でフル活用予定）

出力例（aggregate text）：

```text
## By mode (H-3)
- **light**: V-1 12/14 PASS (85.71%) / C-3 APPROVED=10 / hook_violations=2
- **standard**: V-1 5/5 PASS (100.0%) / C-3 APPROVED=5 / hook_violations=0
```

### 3.6 整合性検証（v8.6.0 PR5 / H-1）

`bin/plangate metrics --validate` で `events.ndjson` 全行を `plangate-event.schema.json` で validate。違反は line:reason 形式で最大 20 件報告、exit 1。jsonschema 未導入時は SKIP（exit 0）。

### 3.7 機械可読化と時刻フィルタ（v8.6.0 PR7）

#### K-1: `--markdown-section`（handoff §7 用）

```bash
bin/plangate metrics TASK-XXXX --report --markdown-section
```

handoff template §7 に直接貼り付けられる markdown 表（events / modes / C-3 / V-1 / C-4 / hook violations / fix_loop_max + by_mode 表 + privacy 注記）を出力する。

#### K-2: `--since <date>`

```bash
bin/plangate metrics --report --aggregate --since 2026-05-04
bin/plangate metrics --report --aggregate --since 2026-05-04T12:00:00Z
```

ts >= 指定 ISO 日時の event のみで集計する。`YYYY-MM-DD` 略記時は `T00:00:00Z` 補完。改善前後の比較や週次レポートに利用。

#### K-3: `bin/plangate doctor --json`

```bash
bin/plangate doctor --json
# {
#   "scope": "v8.6.0 Metrics & Privacy",
#   "checks": [...],
#   "failures": 0,
#   "warnings": 0,
#   "passed": true
# }
```

CI 統合用。v8.6.0 metrics & privacy セクションの各 check の結果を JSON で返す。`failures > 0` で exit 1。

### 3.8 tool_error の記録方針（#203 PBI-HI-010）

ツール失敗は `tool_error` event（schema 1.1 additive）として記録する。
category は [tool-error-taxonomy.md](./tool-error-taxonomy.md) §2 の enum
（`tool_error_category`）。Privacy（[metrics-privacy.md](./metrics-privacy.md)
§4）に従い **message / stack trace / command output は emit しない**
（`tool_error_category` と `tool_name` / `phase` のみ）。`unknown_tool_error`
は harness improvement backlog 還流の入力（taxonomy §6）。

```sh
echo '{"schema_version":"1.1","ts":"2026-05-17T00:00:00Z","task_id":"TASK-XXXX","event":"tool_error","tool_error_category":"edit_patch_failure","tool_name":"Edit","phase":"D"}' \
  >> "$EVENTS_LOG"
```

## 4. Privacy

[`metrics-privacy.md`](./metrics-privacy.md) 準拠。`metrics_collector.py` は §3 (Allowed) のフィールドのみ emit する。

| 保存される | 例 |
|-----------|-----|
| event 種別、phase、mode | `task_initialized`, `B`, `light` |
| TASK ID | `TASK-0061` |
| plan_hash | `sha256:...` (内容そのものは保存しない) |
| AC count | `ac_total: 6, ac_pass: 6, ac_fail: 0` |
| verdict | `APPROVED`, `PASS`, `FAIL`, `WARN` |
| timestamp | UTC ISO 8601 |

| 保存されない | 理由 |
|-------------|-----|
| ファイルパス、ファイル名 | privacy §4 Forbidden |
| stack trace、command output | 同上 |
| user prompt、handoff 本文 | 同上 |
| provider raw response | 同上 |

`docs/working/_metrics/events.ndjson` は **.gitignore で除外**。commit されない。

## 5. Schema 検証

§3.6 の `bin/plangate metrics --validate` を使う（`events.ndjson` 全行を `schemas/plangate-event.schema.json` で検証する）。

```bash
bin/plangate metrics --validate
```

## 6. Baseline 比較

[`docs/ai/eval-baselines/2026-05-04-baseline.json`](./eval-baselines/2026-05-04-baseline.json) と互換のフィールド命名:

| baseline.json | metrics summary |
|--------------|-----------------|
| `tasks[].ac_coverage_pct` | `summary.v1` から算出 (PASS/FAIL/WARN ratio) |
| `tasks[].approval_discipline` | `summary.c3` の APPROVED 有無 |
| `aggregate.release_blocker_total` | hook_violations.total + c3 REJECTED + v1 FAIL |

baseline と metrics summary を組み合わせると、改善前後の差分が機械比較可能。

## 7. Non-goals (Metrics v1)

- ダッシュボード UI（v2+ 候補）
- LLM judge による満足度判定
- Keep Rate 算出（PBI-HI-004 / #198）
- Dynamic Context Engine（PBI-HI-005 / #199）
- 外部 DB（DataDog 等）への保存
- Hook 側からの自動 emit（v8.7+ 候補、scope 外）
- 暗号化ストレージ

## 8. 後続改善の接続点

| Roadmap | metrics v1 への接続 |
|--------|-------------------|
| **#196 Eval expansion** | `summary.v1` / `summary.hook_violations` を mode 別に判定 |
| **#197 Model Profile v2** | event に `model_profile` 追加で profile 別比較 |
| **#198 Keep Rate v1** | `plan_hash` 履歴と handoff 後の差分で算出 |
| **#199 Dynamic Context** | `task_initialized` 時に context manifest 識別子を記録 |

## 9. 関連

- [Issue #195 PBI-HI-001 Metrics v1](https://github.com/s977043/plangate/issues/195)
- [docs/ai/metrics-privacy.md](./metrics-privacy.md) — §3 Allowed / §4 Forbidden / §10 違反検出（privacy 強制の層）
- [docs/ai/eval-baselines/2026-05-04-baseline.md](./eval-baselines/2026-05-04-baseline.md) — 比較起点 baseline
- [docs/ai/harness-improvement-roadmap.md](./harness-improvement-roadmap.md) — Phase 1 (#195) を含むロードマップ
- [docs/ai/issue-governance.md](./issue-governance.md) — Issue / Label / Milestone Governance（v8.6.0 governance trio の一角）
- [schemas/plangate-event.schema.json](../../schemas/plangate-event.schema.json)
- [scripts/hooks/check-metrics-privacy.sh](../../scripts/hooks/check-metrics-privacy.sh) — EH-8 privacy 強制 hook
- [examples/sample-task/metrics-events.ndjson](../../examples/sample-task/metrics-events.ndjson) / [metrics-summary.md](../../examples/sample-task/metrics-summary.md) — 利用例

## Trace Timeline v1（experimental / #229 PBI-HI-013・v8.7.0）

> **experimental**: debug / audit 用途限定。quickstart / README には掲載しない。
> 自己進化機能を OSS 利用者に押し付けない方針（v8.7.0）。

events.ndjson は `schema_version` 1.0（baseline）に加え **1.1**（additive）を
受理する。1.1 で追加される optional top-level field:

- `gate_id`（Gate event 識別子。語彙正規化は #230 v8.8.0）
- `parent_event_id`（因果リンク）
- `phase`（1.0: A..C-4 / 1.1 additive: WF-01..WF-06, handoff）

`additionalProperties: false` と Metrics Privacy Policy（#202）は維持。
1.0 event は 1.1 schema でも後方互換で valid。

```bash
# experimental: phase / gate / ts 順に正規化した timeline JSON
bin/plangate metrics TASK-XXXX --timeline --json
```

出力は `{task_id, schema_version:"1.1", experimental:true, count, timeline[]}`。
Run Outcome Review v1（#228）の補助・Dogfooding Eval v1（#231 v8.8.0）の入力。
