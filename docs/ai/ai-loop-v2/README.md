# ai-loop V2

> **Status**: Phase 0 **MERGED**（PR #1273・Human C-4 DONE）/ Independent Review **DONE（R1 I1 ×2 + R2 I1 / `reviewed_at_sha` = `f8f1e8b8`。[`phase0-migration.md`](./phase0-migration.md) §7 が正本）** / Phase 0.1 **CANON_HARDENING**（#1275）
> **Canon exception**: I1 例外は 2026-09-29（UTC）に失効した（[`phase0-migration.md`](./phase0-migration.md) §7、TASK-1408）。以後の canon 7 本の規定変更は I4 を要する
> **North Star**: [`north-star.md`](./north-star.md)
> **Migration**: [`phase0-migration.md`](./phase0-migration.md)
> **Responsibility model**: [`loop-graph-harness.md`](./loop-graph-harness.md)

ai-loop V2 は、既存 ai-loop の増築ではなく、**Verifier-driven Delivery Loop + Evidence-driven Evolution Loop** として再構築する。Loop は feedback / convergence、Graph は coordination topology、Harness は両者を信頼可能に実行する環境として責務を分離し、Graph は coordination complexity が必要な箇所にのみ導入する。

このディレクトリは V2 の思想・境界・移行判断の正本を置く。既存 `docs/ai/ai-loop/` と `docs/workflows/ai-loop/` は PoC / Legacy evidence として保持し、V2 へ暗黙継承しない。

## 参照順

V2 の Issue / Plan / PR は次の順に参照する。

1. [`north-star.md`](./north-star.md) — 目的、不変原則、自己進化境界
2. [`phase0-migration.md`](./phase0-migration.md) — Legacy freeze と既存資産の移行分類
3. Phase 0.1 canon（#1275）
   - [`taxonomy.md`](./taxonomy.md) — Lifecycle State / Terminal Outcome / Stop Reason / Policy Verdict の 4 軸
   - [`harness-manifest.md`](./harness-manifest.md) — Harness identity と Runtime Activation 6 段階
   - [`evaluation-trust-boundary.md`](./evaluation-trust-boundary.md) — Candidate 不可侵 authority / Independence Level / `INCONCLUSIVE`
   - [`artifact-responsibilities.md`](./artifact-responsibilities.md) — artifact 責務分離 / event projection / revision CAS
4. [`loop-graph-harness.md`](./loop-graph-harness.md) — Loop / Graph / Harness の責務解釈。**North Star と companion canon に従属し、新しい正本・Graph runtime を作らない**
5. [`production-feedback-loop.md`](./production-feedback-loop.md) — Production signal / Runtime Evidence / event-triggered Agent Work の接続ガイド。**non-canon かつ provider-neutral**
6. Phase 1 以降で作る Architecture / Contract / State / Verification 文書

非正式の試用手順（clone して同梱シナリオを実行し、意見を返す）: [`preview-try.md`](./preview-try.md)

## Phase 0 / 0.1 rule

Phase 0 / 0.1 中は V2 実装を開始しない。North Star と移行境界、次いで語彙・identity・Trust Boundary を先に固定し、その後の設計・Issue 分割を North Star に照らしてレビューする。

## Legacy との関係

`docs/ai/ai-loop/**` と `docs/workflows/ai-loop/**` は Legacy / PoC / Evidence。V2 namespace から参照する場合は `evidence` / `reusable pattern` として扱い、V2 North Star と矛盾する箇所では Legacy を V2 の正本にしない。
