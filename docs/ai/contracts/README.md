# Phase Contract 索引

> **種別**: 規範（索引）
> **効力**: あり（各契約が規範。Stop rules のうち hook / CLI による機械強制は限られ、範囲は各契約に書く）
> **対象読者**: 上流リポジトリの運用者（本ディレクトリは plugin へ同期されない）
> **要約**: [`prompt-assembly.md`](../prompt-assembly.md) の phase_contract 層にあたる契約の入口。段の並びと、各段の Goal / Success criteria / Stop rules の所在を示す。

## 段の並び

次の図は、1 つの PBI が通る段の順番を示す。review は 1 つの契約だが、**承認前（C-1 / C-2）と実装後（V-3）の 2 箇所で呼ばれる**。approve-wait は Human の判断を待つ段で、AI は出力しない。

```mermaid
flowchart LR
  classify["classify<br/>mode 判定"] --> plan["plan<br/>plan / todo / test-cases"]
  plan --> reviewPre["review<br/>C-1 / C-2"]
  reviewPre --> approve["approve-wait<br/>C-3（Human）"]
  approve -->|APPROVED のみ| execute["execute<br/>実装"]
  approve -->|CONDITIONAL / REJECTED| plan
  execute --> verify["verify<br/>V-1 受け入れ検査"]
  verify -->|FAIL: fix loop| execute
  verify --> reviewPost["review<br/>V-3"]
  reviewPost --> handoff["handoff<br/>handoff.md"]
```

C-2 と V-3 をどの mode で実施するかは [`.claude/rules/mode-classification.md`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/mode-classification.md) のフェーズ適用マトリクスが正本。CONDITIONAL から exec までの手順（R-NNN 反映 → 簡易 C-1 → APPROVED の c3.json 発行）は [`.claude/rules/working-context.md`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/working-context.md) の C-3 ゲート節が正本。

## 契約の一覧

| 段 | 契約 | 役割 | 主な機械強制（範囲は各契約） |
|---|---|---|---|
| 1 | [classify.md](./classify.md) | mode 判定 | なし |
| 2 | [plan.md](./plan.md) | 計画策定 | なし（JSON を出すときは CI の schema 検証） |
| 3, 7 | [review.md](./review.md) | 承認前の計画レビュー（C-1 / C-2）と実装後の設計品質レビュー（V-3） | なし |
| 4 | [approve-wait.md](./approve-wait.md) | C-3 承認待ち | EH-2（Edit / Write のみ。既定は警告） |
| 5 | [execute.md](./execute.md) | 実装 | EH-1 / EH-3 / EH-9 ほか（[hook-enforcement.md](../hook-enforcement.md)） |
| 6 | [verify.md](./verify.md) | 受け入れ検査 | EH-4 / EH-5 / EHS-3（`bin/plangate verify` 実行時のみ） |
| 8 | [handoff.md](./handoff.md) | 引き継ぎ | EHS-2（`bin/plangate handoff --verify` 実行時のみ） |

hook と CLI がいつ発火するかの正本は [`hook-enforcement.md`](../hook-enforcement.md)。`bin/plangate` が無い環境（plugin 導入先など）では、CLI 層の強制は働かないため、各 Stop rule は規範として手で確認する。
