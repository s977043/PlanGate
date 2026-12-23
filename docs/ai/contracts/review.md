# Phase Contract: review

> **種別**: 規範
> **効力**: あり（機械強制なし）
> **対象読者**: 上流リポジトリの運用者
> **要約**: 設計品質レビューの契約。承認前の計画レビュー（C-1 / C-2）と実装後のレビュー（V-3）の 2 箇所で呼ばれる。段の位置は [contracts/README.md](./README.md) の図。
>
> [`prompt-assembly.md`](../prompt-assembly.md) の phase_contract / 7 phase の 1 つ
> Prompt Assembly では `verify`（受入確認）から分離し、**設計品質レビュー** に特化

## Goal

**設計品質**（可読性 / 保守性 / 拡張性 / セキュリティ / Plugin 同期）をレビューする。受入基準の機械突合は `verify` phase で実施。

呼ばれる時点は 2 つある:

- **承認前**（plan の後、approve-wait の前）: C-1 セルフレビューと C-2 外部 AI レビューで計画をレビューする
- **実装後**（verify の後、handoff の前）: V-3 外部レビューで実装をレビューする

## Success criteria

- 設計品質の判定（PASS / WARN / FAIL）が記録
- findings が [`schemas/review-result.schema.json`](../../../schemas/review-result.schema.json) 準拠
- C-1 セルフレビュー（全項目。項目定義の正本: [`docs/working/templates/review-self.md`](../../working/templates/review-self.md)）
- C-2 / V-3 は mode に応じて実施する。どの mode で実施するかは [`.claude/rules/mode-classification.md`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/mode-classification.md) のフェーズ適用マトリクスに従う（C-3 Autonomous APPROVE の条件として C-2 が必須になる場合は [`.claude/rules/working-context.md`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/working-context.md) に従う）

## Stop rules

- C-2 で critical 発生 → C-3 ゲート前に即修正 or REJECT
- レビュー対象に Iron Law 違反検知 → block

## Output discipline

- `review-self.md` / `review-external.md`（Markdown 詳細）
- `review-result.json`（schema 準拠メタ。現状は任意で、新規 PBI は併発行を推奨。移行方針は [`structured-outputs.md`](../structured-outputs.md) §8.3）
- JSON 出力時は [`schemas/review-result.schema.json`](../../../schemas/review-result.schema.json) 準拠、`schema-validate` CI で機械検証

## 関連

- [`schemas/review-result.schema.json`](../../../schemas/review-result.schema.json) — phase: C-1 / C-2 / V-3
- [`.claude/rules/review-principles.md`](../../../.claude/rules/review-principles.md)
- [`structured-outputs.md`](../structured-outputs.md)（schema validate CI 統合 / Issue #158）
- [`external-reviewer-interface.md`](../external-reviewer-interface.md) — C-2/V-3 外部レビューア接続 IF 正本（#227）
