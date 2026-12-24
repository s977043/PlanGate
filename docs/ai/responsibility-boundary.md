# Responsibility Boundary — Prompt / Tool Policy / Hook / CLI validate

> **種別**: 設計（PBI-116 時点の境界定義）
> **効力**: 一部（層の考え方は有効。§5 の Hook 列は目標設計で、現状の既定挙動は hook ごとに warn / block が違う。現状の正本は [`hook-enforcement.md`](./hook-enforcement.md) §0.2）
> **対象読者**: 上流リポジトリの運用者
> **要約**: モデルに判断させるもの（Prompt）と runtime で止めるもの（Tool Policy / Hook / CLI）を 4 層で分ける設計。Status: v1（PBI-116-06 で初版確立、Phase 2 / PBI-116）。
> 関連: [`docs/ai/core-contract.md`](./core-contract.md) / [`docs/ai/model-profiles.md`](./model-profiles.md) / [`docs/ai/tool-policy.md`](./tool-policy.md) / [`docs/ai/hook-enforcement.md`](./hook-enforcement.md)
> Interface preflight: [`docs/working/PBI-116/interface-preflight.md`](../working/PBI-116/interface-preflight.md)

## 1. 目的

PlanGate ワークフローにおいて、**モデルに判断させるべきもの** と **runtime で決定論的にブロックすべきもの** を明確に分離する。プロンプトに不変制約を全部書き込むと再び肥大化するため、「ソフト」「ハード」の境界を 4 layer で整理する。

## 2. 4 Layer 責務マトリクス

| Layer | 強制力 | 責務 | 主な配置 |
|-------|------|------|---------|
| **Prompt** | ソフト（モデル判断）| 目的、成功条件、判断基準、不明点の扱い、報告形式 | [`core-contract.md`](./core-contract.md) / `CLAUDE.md` / `AGENTS.md` |
| **Tool Policy** | ソフト + 制限 | phase 別の利用可能ツールを限定 | [`tool-policy.md`](./tool-policy.md)（本 PBI）|
| **Hook** | **ハード（決定論ブロック）を目標とする** | 不変条件を runtime で強制する（現状は hook ごとに既定 warn / block が違い、配線された matcher 経路でのみ発火する。[`hook-enforcement.md`](./hook-enforcement.md) §0.1 / §0.2）| [`hook-enforcement.md`](./hook-enforcement.md) + `.claude/settings.json` の hooks（実装）|
| **CLI / validate** | **ハード（事後検証）** | 成果物・承認状態・plan_hash・検証証拠を検査 | `bin/plangate validate` 等（本 PBI scope 外）|

## 3. 判断基準（モデル判断 vs runtime 強制）

### Prompt（モデル判断）に置くもの

- **outcome の定義**（Goal / Success criteria）
- **判断基準** — 曖昧時の確認、不明点の扱い、停止条件
- **報告形式** — 出力の構造化方針（schema 経由可）
- **コンテキスト依存の選択肢** — 例: 複数のリファクタ候補から 1 つを選ぶ判断

### Hook（runtime 強制）に置くもの

- **不変条件** — Iron Law のうち runtime 強制可能な項目（現状 #1〜#7 相当 / Core Contract Hard constraints）
- **承認境界** — C-3 / C-4 ゲート遵守
- **scope 境界** — `allowed_files` / `forbidden_files` 違反検出
- **整合性** — `plan_hash` 改竄検知、`approvals/c3.json` の必須キー
- **検証証跡** — V-1 受入結果なし PR 禁止

### Tool Policy（ソフト + phase 制限）に置くもの

- **phase 別 allowed tools** — plan で write tool 不可、approve-wait で全 write 不可、等
- **Model Profile 接続** — `tool_policy: narrow / allowed_tools_by_phase / expanded` の射影

### CLI / validate（事後検証）に置くもの

- **成果物形式チェック** — JSON Schema validate、Markdown lint
- **承認記録の整合性** — `approvals/c3.json` の plan_hash と現 plan.md SHA-256 一致
- **検証ログの存在** — `evidence/verification.md`、test 実行ログ

## 4. 重複時の解釈

複数 layer が同一事項に触れる場合（例: 「scope 外編集禁止」を Prompt にも Hook にも書く）:

- **Hook が最終判断**（決定論ブロック）。ただし既定で warn のみの hook（EH-1 / EH-2 / EH-6 等）は止めないため、その事項は Prompt と CLI / C-4 が担う（[`hook-enforcement.md`](./hook-enforcement.md) §0.2）
- Prompt は「Hook で block されるべき内容」を **要約して伝える**（モデルに無駄な試行をさせない）
- Tool Policy は phase 別の **事前フィルタ**（許可 tool を制限）
- CLI / validate は **事後検証** で「Hook が見逃した」場合の二重防御

## 5. プロンプトで強制 vs runtime で強制（具体例）

「Hook（目標設計）」列は PBI-116 時点の設計目標である。現状の実装は「Hook の現状」列のとおりで、
正本は [`hook-enforcement.md`](./hook-enforcement.md) §0.2。

| 制約 | プロンプト | Tool Policy | Hook（目標設計） | Hook の現状 | CLI |
|-----|----------|------------|------|------|-----|
| C-3 承認前は production code 編集禁止 | Iron Law として明示 | approve-wait phase で write 全禁止 | **runtime block** | EH-2: 既定 warn（`PLANGATE_HOOK_STRICT=1` で block）。`Edit\|Write` 経路のみ | approvals/c3.json なしなら fail |
| scope 外ファイル編集禁止 | Iron Law として明示 | allowed_files に制限 | **runtime block**（forbidden_files 検出）| EH-6: 既定 warn（STRICT で block）。`Edit\|Write` 経路のみ・子 PBI YAML がある場合のみ | diff の対象外チェック |
| 検証証拠なし PR 禁止 | Iron Law として明示 | review phase で diff/test のみ | **runtime block**（evidence なし PR）| EH-5: `bin/plangate verify` 実行時のみ・warn | evidence ディレクトリ存在チェック |
| plan_hash 改竄禁止 | Iron Law として明示 | — | **runtime block**（hash 不一致検出）| EH-3: 既定 warn（STRICT でも exit 1 で、PreToolUse では止まらない） | approvals/c3.json の plan_hash と現 plan.md SHA 比較 |
| 承認なし sub-issue 追加禁止 | Iron Law として明示 | — | **runtime block** | 未実装（該当する hook は無い） | — |
| findings/監査の事実主張は一次情報と照合（構成・件数・依存先等）| Iron Law #8 として明示 | — | —（決定論的 block 困難）| — | diff-audit #8 判定 + 事後の出典突合 |

## 6. 本 PBI のスコープ境界（PBI-116 時点の記録）

- **境界定義** ✅: 本ファイル + [`tool-policy.md`](./tool-policy.md) + [`hook-enforcement.md`](./hook-enforcement.md)
- **実装** ❌（PBI-116 時点）: 実 Hook の実装 / `.claude/settings.json` の hooks 追加 / CLI validate 拡張 はすべて **別 PBI**

その後、hook は別 PBI（#157 / #169 以降）で実装・配線された。現状は [`hook-enforcement.md`](./hook-enforcement.md) §0.1 / §0.2 を参照。

## 関連

- 親計画: [`docs/working/PBI-116/parent-plan.md`](../working/PBI-116/parent-plan.md)
- TASK: [`docs/working/TASK-0041/`](../working/TASK-0041/)
- Phase 1 成果（不変基盤）: [`core-contract.md`](./core-contract.md)
- Model Profile（接続元）: [`model-profiles.md`](./model-profiles.md)
- 同 PBI 子ドキュメント: [`tool-policy.md`](./tool-policy.md) / [`hook-enforcement.md`](./hook-enforcement.md)
