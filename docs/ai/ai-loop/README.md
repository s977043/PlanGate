# ai-loop-workflow ドキュメントの入口

> **種別**: 規範（入口）
> **効力**: あり（ai-loop V1。plugin で配布中・freeze）
> **対象読者**: 両方
> **要約**: いま配布され実務で使える ai-loop（V1、`ai-loop-cycle` スキル）の文書の入口。適用してよい範囲は [`rollout-policy.md`](../../workflows/ai-loop/rollout-policy.md) が正本。

| 版 | 状態 | どこにあるか |
|---|---|---|
| **V1**（本ディレクトリ） | **plugin で配布中・使える**。新機能は足さない（freeze） | 本ディレクトリと `docs/workflows/ai-loop/`。plugin では `ai-loop-cycle` スキルの `references/` |
| **V2** | **上流リポジトリで開発中・plugin には未配布** | 上流の `docs/ai/ai-loop-v2/`。進捗は上流の [`ailoop-v2-delivery-critical-path-2026-10-27.md`](https://github.com/s977043/PlanGate/blob/main/docs/working/_reports/ailoop-v2-delivery-critical-path-2026-10-27.md) |

> **Freeze notice（保守者向け、2026-09-05）**: この namespace は既存 ai-loop の PoC / Legacy 正本・監査証跡として保持する。新しい ai-loop V2 の最上位判断基準は upstream repository の `docs/ai/ai-loop-v2/north-star.md` とし、V2 の新機能・新しい自律モデル・Evolution 機能は原則としてこの Legacy namespace へ追加しない。security fix / critical bug fix / migration support は例外として許可する。移行判断は `docs/ai/ai-loop-v2/phase0-migration.md` を参照する。
>
> **Distribution boundary**: `docs/ai/ai-loop-v2/**` は upstream repository の設計正本であり、installed plugin へはまだ同梱しない。plugin 利用者は、この V1 reference から V2 の挙動・契約・利用可能性を推測しない。V2 の plugin 配布・同期契約は後続 Phase で別途定義する。
>
> [ai-loop v2 の試用手順と手動適用テンプレート](https://github.com/s977043/PlanGate/blob/main/docs/ai/ai-loop-v2/preview-try.md)（上流の非正式 preview。実行は fixture 専用で、Plugin には未同梱）。
>
> Run-001 の HUMAN_ESCALATED に対する人間判断 (a) を受けて新設。
> 本ファイルは薄い入口であり、資産の再列挙・taxonomy 表の複製は行わない。

## living な文書地図はどこにあるか

**V1 ai-loop 内**の各ドキュメントの役割・語彙・第一原理の正本は
[`design-philosophy.md`](./design-philosophy.md) である。特に **§7 文書地図**が
「誰が何に答えるか」の一意なタクソノミであり、V1 資産の個別の機構・手順を探す場合は同節から辿ること。

V2 の Issue / Plan / PR では、この V1 正本を暗黙に最上位へ置かず、先に
`docs/ai/ai-loop-v2/north-star.md` を参照する。

## 時点固定のスナップショットについて（改変しない）

次の文書は**時点固定の監査証跡**であり、最新化のために書き換えない。

- [`related-specs.md`](./related-specs.md)
- [`asset-inventory.md`](./asset-inventory.md)（上流リポジトリのみ。plugin には同梱しない）
- [`phase3-impact-report.md`](./phase3-impact-report.md)（上流リポジトリのみ。plugin には同梱しない）
- [`ho-paths.md`](./ho-paths.md) の Status / 出典行にある Phase 0 時点の記述

ただし **`ho-paths.md` の「HO パス一覧」表は時点固定の対象外**である。`scripts/ai-loop/arbiter.py` が実行時にこの表を読んで touches-HO を判定する living な入力で、実際に追記されてきた（改訂は ho-paths.md の HO-contract に従い Human 適用）。

V1 ai-loop 内の役割定義は `design-philosophy.md` §7 を参照する。

## 実行系正本

V1 のワークフロー手順（flow-detect / decision-table / execution-runbook 等）の正本は、
上流リポジトリでは [`docs/workflows/ai-loop/`](../../workflows/ai-loop/)、plugin では
本ファイルと同じ `references/` 内にある（`00_concept.md` ほか）。詳細は `design-philosophy.md` §7 を参照。

これらは V2 の設計入力・fixture・Evidence として再利用できるが、V2 へ自動継承される正本ではない。

## 履歴

- 本ファイルは Run-001 の HUMAN_ESCALATED（人間へのエスカレーション）に対する人間判断 (a) を受けて新設した。
