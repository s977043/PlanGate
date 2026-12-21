---
task_id: TASK-1722
artifact_type: pbi-input
schema_version: 1
status: draft
related_issue: https://github.com/s977043/plangate/issues/1722
created_by: AI（Issue #1722 本文と 85a25c72 の実測から作成）
---

# TASK-1722 PBI INPUT PACKAGE

## Context / Why

ai-loop の arbiter（`scripts/ai-loop/arbiter.py`）は `docs/ai/ai-loop/ho-paths.md` の「HO パス一覧」表を実行時に読み、変更対象が HO パスに触れれば boundary=touches-HO として必ず human escalate する。#1226 で EH-3（`scripts/hooks/check-plan-hash.sh`）の Hardening Override 対象に次の 5 パターンを加えたが、ho-paths.md へ転記されていない。

- `.codex/hooks.json` / `.cursor/hooks.json`
- `.codex/hooks/*.sh` / `.cursor/hooks/*.sh`
- `scripts/check-approval-token-write.sh`（EH-13 本体）

このため Codex / Cursor の hook 配線と承認トークン書き込み検査の本体を変える差分が、他の条件がそろえば Human を通らず `AUTO_APPROVED` になる。Plugin 同梱の写し（`plugin/plangate/skills/ai-loop-cycle/references/ho-paths.md`）を使う導入先も同じ。

実測（2026-12-16、85a25c72、上流 `docs/ai/ai-loop/ho-paths.md` をパース: 21 パターン）: `.codex/hooks/eh-bridge.sh` / `scripts/check-approval-token-write.sh` の `boundary_check` はいずれも `clean`。

## What

### In scope

- ho-paths.md の HO パス一覧への 5 パターン追加（分類付き）
- `.claude/commands/**/*.md`・`.claude/agents/**/*.md` の 2 行追加（EH-3 との深さの差の是正）
- Plugin 同梱の写しの同期（sync スクリプト経由）
- `tests/extras/ta-125-ho-paths-parity.sh` の新規追加と `ta-30` TC-08 の修正（AC-4 を CI で回帰を止める層にする）
- arbiter のテスト追加（5 パターン × touches-HO、arbitrate の HUMAN_ESCALATED）
- EH-3 正本と ho-paths.md の差を検出するテスト（AC-4 の判断結果。plan.md D-3）

### Out of scope

- HO パス（`scripts/hooks/`・`.claude/`・`.github/workflows/` 等）自体の変更
- arbiter 本体のロジック変更（大文字小文字・既存行の深さの意味論）

## 受入基準

- AC-1: `docs/ai/ai-loop/ho-paths.md` の表に 5 パターンを HO 分類付きで追加する
- AC-2: Plugin 同梱の `references/ho-paths.md` を `scripts/sync-plugin-plangate.sh` で同期し、drift check が通る
- AC-3: 5 パターンそれぞれについて arbiter が `HUMAN_ESCALATED`（touches-HO）を返すテストを追加する。変更前の ho-paths.md ではテストが FAIL する
- AC-4: `check-plan-hash.sh` の HO 対象と `ho-paths.md` の表の差を検出する仕組みの要否を判断し、入れる場合は実装、入れない場合は理由を残す（判断: 入れる。方式は「EH-3 パターン → ho-paths.md パターン + 代表パス」の対応表で照合する。CI では ta-125 で実行し skip を FAIL とする。plan.md D-3 / Human 決定 2026-12-16）
- AC-5: 追加パターンが本来 clean であるべきパスを巻き込まない（negative control）。既存の arbiter テストが回帰しない

## Notes from Refinement

- Issue 本文の AC-1〜AC-4 を採用し、AC-5（巻き込み・回帰）を追加した
- Human 決定（2026-12-16、「全部推奨案で」）: `.claude/commands/`・`.claude/agents/` に `**/*.md` 行を追加 / `.claude/rules/`・`.github/workflows/` の入れ子は V2 / ta-125 追加と ta-30 TC-08 の修正 / AC-4 は対応表方式
- ho-paths.md 自身が HO-contract のため、この変更を含む run は ai-loop では escalate される（想定どおり）

## Estimation Evidence

- Risks: パターン記法の意味論の差（arbiter の `*` は 1 セグメント、EH-3 の `case` の `*` は `/` をまたぐ）。plan.md D-2
- Unknowns: 上流の `test_arbiter.py` が CI で直接実行されない（plan.md Q-2 → ta-125 で解消する計画）
- Assumptions: sync スクリプトと drift-check job は現行どおり動く
