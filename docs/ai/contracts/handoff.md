# Phase Contract: handoff

> **種別**: 規範
> **効力**: 一部（EHS-2 の機械強制は `bin/plangate handoff --verify` 実行時のみ。それ以外は規範）
> **対象読者**: 上流リポジトリの運用者
> **要約**: WF-05 の出力段の契約。必須 6 要素を含む handoff.md を発行する。
>
> [`prompt-assembly.md`](../prompt-assembly.md) の phase_contract / 7 phase の 1 つ
> WF-05 Verify & Handoff の出力 phase

## Goal

PBI 完了時に **必須 6 要素** を含む `handoff.md` を発行する。次の担当者が 5 分で状況把握できるサマリ。

## Success criteria

必須 6 要素すべて記述（[`schemas/handoff-summary.schema.json`](../../../schemas/handoff-summary.schema.json) 準拠）:

1. **要件適合確認結果**（AC × 判定）
2. **既知課題一覧**（Severity / open or closed）
3. **V2 候補**（次 PBI への引き継ぎ）
4. **妥協点**（選んだ実装と諦めた代替）
5. **引き継ぎ文書**（5 分サマリ + 触らないファイル + 次のステップ）
6. **テスト結果サマリ**（layer × decision）

## Stop rules

- 必須 6 要素のいずれかが未記述 → 停止。`bin/plangate handoff --verify` を実行したときだけ EHS-2 が検査し、block するのは `validation_bias=strict` のとき（[`hook-enforcement.md`](../hook-enforcement.md) EHS-2）。CLI が無い環境では手で確認する
- AC FAIL が open のまま完了扱い → 停止（Iron Law #4: 失敗を隠さない）
- WARN が evidence なしで完了扱い → 停止

## Output discipline

- `docs/working/TASK-XXXX/handoff.md`（Markdown 本文）
- `handoff-summary.json`（現状は任意で、新規 PBI は併発行を推奨。移行方針は [`structured-outputs.md`](../structured-outputs.md) §8.3）
- JSON 出力時は [`schemas/handoff-summary.schema.json`](../../../schemas/handoff-summary.schema.json) 準拠、`schema-validate` CI で機械検証

## 関連

- [`docs/working/templates/handoff.md`](../../working/templates/handoff.md) — テンプレ
- [`schemas/handoff-summary.schema.json`](../../../schemas/handoff-summary.schema.json)
- [`.claude/rules/working-context.md`](../../../.claude/rules/working-context.md) — handoff 必須化（Rule 5）
