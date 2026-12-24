# Phase Contract: approve-wait

> **種別**: 規範
> **効力**: 一部（EH-2 の機械強制は Edit / Write のみ・既定は警告。それ以外は規範）
> **対象読者**: 上流リポジトリの運用者
> **要約**: C-3 の人間判断を待つ段の契約。AI は書き込みをしない。execute へ進めるのは APPROVED のみ。
>
> [`prompt-assembly.md`](../prompt-assembly.md) の phase_contract / 7 phase の 1 つ
> **AI 出力なし** — ユーザー承認待ち phase

## Goal

C-3 / Parent C-3 / Child C-3 ゲートの **人間判断を待つ**。AI は本 phase で write tool を一切使わない（Bash 経由の書き込みも含む）。

## Success criteria

- `approvals/c3.json` に `c3_status: APPROVED` または `CONDITIONAL` または `REJECTED` が記録される
- `plan_hash` が記録され、後続の整合性検証に使われる
- **execute へ進めるのは APPROVED のみ**。CONDITIONAL は指摘の反映 → 簡易 C-1 → 人間が APPROVED の c3.json を発行してから進む（[`.claude/rules/working-context.md`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/working-context.md) C-3 ゲート節）

C-3 Autonomous APPROVE（ユーザーが自律実行を明示したとき）の判定条件と `status.md` への記録は [`.claude/rules/working-context.md`](https://github.com/s977043/PlanGate/blob/main/.claude/rules/working-context.md) の同名節に従う。

## Stop rules

- AI が誤って Edit / Write を起動 → Hook EH-2 が検知する。既定は警告のみで、block するのは `PLANGATE_HOOK_STRICT=1` のとき。production code の編集を対象 TASK に結び付けるには `PLANGATE_HOOK_TASK` の指定が要る（[`hook-enforcement.md`](../hook-enforcement.md) EH-2）
- Bash 経由の書き込み → EH-2 の対象外（matcher は `Edit|Write`）。機械強制はなく、規範として禁止
- 承認なしに次 phase へ進もうとした → 停止。`bin/plangate exec` は c3.json が APPROVED（ai-loop の c3-prime 記録は束縛検証の通過）でないと開始しない（CLI 実行時のみ）

## Output discipline

- AI 出力なし（待機状態）
- ユーザー入力（APPROVED / CONDITIONAL / REJECTED）のみ

## verbosity 不適用

Prompt Assembly の verbosity 解決では本 phase は **不適用**（[`prompt-assembly.md`](../prompt-assembly.md) § 4 schema 互換参照）。

## 関連

- [`tool-policy.md`](../tool-policy.md) — approve-wait phase で write 全禁止
- [`schemas/c3-approval.schema.json`](../../../schemas/c3-approval.schema.json)
