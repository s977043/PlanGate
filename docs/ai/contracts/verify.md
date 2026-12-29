# Phase Contract: verify

> **種別**: 規範
> **効力**: 一部（Stop rules の機械強制は `bin/plangate verify` 実行時のみ。それ以外は規範）
> **対象読者**: 上流リポジトリの運用者
> **要約**: V-1 受け入れ検査の契約。test-cases.md の各 TC を実行し、受入基準と突合する。
>
> [`prompt-assembly.md`](../prompt-assembly.md) の phase_contract / 7 phase の 1 つ
> Prompt Assembly で `review` から分離独立化（[`core-contract.md`](../core-contract.md) v1 では review に包含）

## Goal

`test-cases.md` の各 TC を実行し、**受入基準（AC）と機械突合** する。V-1 受け入れ検査。

## Success criteria

- 全 TC が PASS / WARN / FAIL / SKIP のいずれかに判定
- AC × TC マトリクスが [`schemas/acceptance-result.schema.json`](../../../schemas/acceptance-result.schema.json) 準拠
- fix loop は最大 5 回（超過時 ABORT、[`hook-enforcement.md`](../hook-enforcement.md) EHS-3）

## Stop rules

以下の EH / EHS は CLI 層（[`hook-enforcement.md`](../hook-enforcement.md) の層 C）で、`bin/plangate verify` を実行したときだけ発火する。`bin/plangate` が無い環境（plugin 導入先など）や CLI を通さない運用では発火しないため、各項目を手で確認する。

- TC FAIL の root cause 不明 → 停止（規範）
- fix loop が 5 回超過 → ABORT、ユーザー判断にエスカレーション。`verify` は V-1 FAIL ごとに回数を数え、block するのは `validation_bias=strict` のときだけ（EHS-3）
- test-cases.md なしで進行しようとした → `verify` が V-1 の前に block（EH-4）
- 検証ログなしで PR 作成しようとした → 停止（規範）。`verify` は V-1 の後に警告を出すだけで block しない（EH-5）

## Output discipline

- `evidence/verification.md` または `evidence/v1-acceptance-result.md`
- `acceptance-result.json`（現状は任意で、新規 PBI は併発行を推奨。移行方針は [`structured-outputs.md`](../structured-outputs.md) §8.3）
- JSON 出力時は [`schemas/acceptance-result.schema.json`](../../../schemas/acceptance-result.schema.json) 準拠、`schema-validate` CI で機械検証

## verbosity 継承

Prompt Assembly の verbosity 解決では本 phase は **`review` の verbosity を継承**（[`prompt-assembly.md`](../prompt-assembly.md) § 4 schema 互換参照）。

## 関連

- [`schemas/acceptance-result.schema.json`](../../../schemas/acceptance-result.schema.json)
- [`docs/ai/structured-outputs.md`](../structured-outputs.md) — V-1 出力の schema 化方針
