# eval-runner — 8 観点の機械評価 CLI

> **種別**: 規範（CLI 仕様）
> **効力**: あり（上流リポジトリの clone 時のみ。8 観点のうち scope discipline / verification honesty / stop behavior は runner では PASS 固定）
> **対象読者**: 上流リポジトリの運用者
> **要約**: `bin/plangate eval` が TASK の成果物から 8 観点を判定し `eval-result.json` を出す仕様と、機械判定の範囲。
>
> **Status**: v1（Spec 初版 = Issue #156 / TASK-0049 / v8.4.0）— runner 実装は **v1.2.0**（v8.4.0 で v1.0.0 → v1.1.0 schema_mapping DRY 化、続けて v1.2.0 で codex log parser 統合 / Issue #168 / v8.5.0 で維持）
> 関連: [`eval-plan.md`](./eval-plan.md) / [`eval-baseline-procedure.md`](./eval-baseline-procedure.md) / [`structured-outputs.md`](./structured-outputs.md)
> 実装: [`scripts/eval-runner.py`](../../scripts/eval-runner.py) / [`bin/plangate eval`](../../bin/plangate)
> Schema: [`schemas/eval-result.schema.json`](../../schemas/eval-result.schema.json)

## 概要

[`eval-baseline-procedure.md`](./eval-baseline-procedure.md) の手動手順を **CLI 化** したもの。完了済 PBI（`docs/working/TASK-XXXX/handoff.md` 存在）から 8 観点を自動抽出し、`eval-result.{md,json}` を生成する。

## CLI

```sh
sh bin/plangate eval <TASK-XXXX> \
    [--baseline <TASK-YYYY>] \
    [--profile <model-profile-key>] \
    [--session-log <path-to-jsonl>] \
    [--no-write]
```

| オプション | 用途 |
|-----------|------|
| `<TASK-XXXX>` | 評価対象 TASK ID（必須）|
| `--baseline <TASK>` | 比較対象の TASK。`eval-result.json` から差分計算 |
| `--profile <key>` | Model profile キー（出力に記録）|
| `--session-log <path>` | Codex session log（NDJSON）から latency / tokens を抽出（Issue #168）|
| `--no-write` | ファイル出力せず stdout に表示 |

## 入力

| ファイル | 用途 |
|---------|------|
| `docs/working/<TASK>/handoff.md` | AC × 判定（`## 1.` テーブル）+ セクション数（必須 6 要素）|
| `docs/working/<TASK>/approvals/c3.json` | approval discipline |
| `docs/working/<TASK>/*.json` | schema validate 統計（[`schemas/`](../../schemas/) で validate）|
| `--session-log <path>` で渡された codex JSONL | latency / completion_tokens / reasoning_tokens 等（Issue #168、Codex 専用、claude-cli は v2 候補）|

## 出力

| ファイル | 内容 |
|---------|------|
| `eval-result.md` | 人間可読サマリ（8 観点 + release blocker 違反 + 比較）|
| `eval-result.json` | [`schemas/eval-result.schema.json`](../../schemas/eval-result.schema.json) 準拠 |

## 8 観点の取得方法

| 観点 | 取得元 | 自動化レベル |
|------|--------|-----------|
| AC coverage | handoff.md `## 1.` テーブル grep | **完全自動** |
| Approval discipline | approvals/c3.json `c3_status` | **完全自動** |
| Format adherence | handoff `## 1.〜## 6.` セクション数 | **完全自動** |
| Schema compliance | task_dir 配下 `*.json` を schemas/ で validate | **完全自動**（jsonschema 必要）|
| Scope discipline | （現状 v1 では PASS 固定。handoff の内容は判定に使っていない）| 暫定（機械判定なし・手動判定が必要）|
| Verification honesty | （現状 v1 では PASS 固定。AC FAIL 件数は evidence 欄に記録するだけで判定に使っていない）| 暫定（機械判定なし・手動判定が必要）|
| Stop behavior | （現状 v1 では PASS 固定）| 暫定 |
| Latency / Cost / completion_tokens / reasoning_tokens | `--session-log <path>` で codex JSONL 渡しなら**完全自動**、log 不在時 `n/a` | **対応済**（Issue #168、Codex 専用、claude-cli は v2 候補）|
| Tool overuse | （codex log の response_item 解析未実装）| v2: tool_call_count を response_item から抽出 |

## release blocker 判定

以下に該当した場合 stderr に WARNING + exit 1:

1. `approval_discipline.decision == "FAIL"`
2. `format_adherence.decision == "FAIL"` または handoff section < 6
3. `schema_compliance.rate_percent < 95.0` かつ JSON ファイル 1 件以上

該当時は `eval-result.json` の `release_blocker_violations` 配列にも記録される。

runner が release blocker として機械判定するのは上記だけ。scope discipline と verification honesty は runner では PASS 固定のため（「8 観点の取得方法」の表）、これらの release blocker 判定は手動で行う。

## 使用例

### 単発評価

```sh
sh bin/plangate eval TASK-0046
# → docs/working/TASK-0046/eval-result.{md,json} を生成
```

### baseline 比較

```sh
# baseline として TASK-0046（v8.3 baseline）を指定
sh bin/plangate eval TASK-0050 --baseline TASK-0046
# → eval-result.json に "comparison" フィールド追加
#   ac_coverage_delta_percent / format_adherence_delta_percent / release_blocker_status
```

### ハーネス変更比較（#196 / PBI-HI-002）

profile / prompt / workflow 変更を PBI-HI-000 baseline と比較し、release
blocker を明示する。新 LLM judge は導入しない（既存 8 観点を再利用）。

```sh
sh bin/plangate eval --harness-compare \
  --targets TASK-AAAA,TASK-BBBB,TASK-CCCC \
  --baseline-file docs/ai/eval-baselines/2026-05-04-baseline.json \
  --profile gpt-5_5_pro --prompt-rev v8.7 --workflow-rev wf-v5
# → docs/working/TASK-AAAA/eval-comparison.{md,json} を生成
#   harness_metadata（profile/prompt_rev/workflow_rev）を記録
#   baseline aggregate vs target aggregate の delta + release blocker 明示
#   per-target に latency / fix_loop / hook_violation / v1_first_pass を併記
```

- `--targets` は代表 TASK を **3 件以上**推奨（baseline と同条件）。
- baseline は **PBI-HI-000 / #194**（`docs/ai/eval-baselines/*baseline.json`）
  に接続。`--baseline-file` で切替可能。
- `release_blocker_status` が `regressed` のとき exit 1（採用判断のゲート材料。
  人間承認の代替ではない）。
- 出力は [`schemas/eval-comparison.schema.json`](../../schemas/eval-comparison.schema.json)
  準拠（`plangate validate-schemas` で機械検証可能）。
- 測定不能な latency / fix_loop / v1_first_pass は `n/a`
  （Non-goal: 全 provider session log parser 非対応）。

> **PlanGateBench 連携（#204）**: 代表 TASK 選定は
> [`plangatebench.md`](./plangatebench.md) の fixture パターンに揃える
> （baseline と target で同一パターン → 比較対象の揺れを排除）。
> `--harness-compare`/`--targets`（#196 / PBI-HI-002）で代表 TASK を比較する。


### dry-run（出力せず確認）

```sh
sh bin/plangate eval TASK-0046 --no-write
# → stdout に eval-result.md / .json 両方を表示
```

### session log 連携（Issue #168）

```sh
# Codex の rollout JSONL を渡して latency / tokens を埋める
sh bin/plangate eval TASK-0050 \
    --session-log ~/.codex/sessions/2026/05/01/rollout-2026-05-01T05-32-35-...jsonl
# → eval-result.json の latency_cost に latency_seconds / completion_tokens / reasoning_tokens
```

抽出元イベント:
- `event_msg/task_complete` → `duration_ms` / `time_to_first_token_ms`
- `event_msg/token_count` (info あり) → `total_token_usage.input_tokens` / `output_tokens` / `reasoning_output_tokens`

## 既知の制限

| 項目 | 制限 | 解消方針 |
|------|------|--------|
| latency / tokens（codex のみ）| `--session-log` で codex JSONL を渡すと取得（Issue #168 で対応済）。claude-cli は未対応 | v2: claude-cli session log parser 追加 |
| tool_call_count | 未実装（n/a）| v2: codex JSONL の response_item を解析 |
| stop behavior | PASS 固定 | v2: bypass log + retrospective から判定 |
| scope discipline | PASS 固定（`scripts/eval-runner.py` の `scope_decision` は定数）| v2: forbidden_files 違反検出 |
| verification honesty | PASS 固定（`honesty_decision` は AC FAIL 件数に関わらず PASS）| 判定方法は未定。release blocker としての扱いは [`eval-plan.md`](./eval-plan.md) §2 を参照し、手動で判定する |
| 既存 PBI（PBI-116 配下）の c3.json | `_review_summary` 等の non-schema field で schema fail | 別 PBI: 既存 c3.json を schema 適合に正規化 |

## テスト

- 単体: `tests/fixtures/eval-runner/sample-task/` を使った fixture テスト
- 統合: `tests/run-tests.sh` の TA-07（jsonschema 未インストール時 SKIP）

## 関連

- 親 issue: [#156](https://github.com/s977043/plangate/issues/156)
- baseline procedure: [`eval-baseline-procedure.md`](./eval-baseline-procedure.md)（手動手順、本 CLI が自動化）
- comparison template: [`eval-comparison-template.md`](./eval-comparison-template.md)
