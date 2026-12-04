# TASK-1682 EXECUTION TODO

## Mode

high-risk（plan.md「Mode判定」）。実装タスクは rollback 必須。

## 🤖 Agent タスク

### 1. 準備（#1392 merge 前に実施可）

- [ ] T-1 同期セクション設計: `scripts/sync-plugin-plangate.sh` に `AI_LOOP_V2_*` 変数と固定一覧（暫定 4 ファイル）を追加。ソース不在は件数を数え終端で非ゼロ終了、一覧外 `.py` は mass-delete guard 付きで削除 — Owner: agent / depends_on: なし / rollback: `git revert` で当該 commit を戻す
- [ ] T-2 `.agents/skills/ai-loop-v2-preview/SKILL.md` と `agents/openai.yaml` を作成（preview 表示 3 層の 2 層目）— Owner: agent / depends_on: なし / rollback: ディレクトリごと revert
- [ ] T-3 `plugin/plangate/README.md` に「Preview（実験的）: ai-loop v2」節と Contents の `(preview)` 表記 — Owner: agent / depends_on: T-2 / rollback: revert
- [ ] T-4 `tests/extras/ta-26-plugin-sync.sh` に TC-01〜TC-07 を追加。先に RED（同期セクション無しで FAIL）を確認してから T-1 を入れて GREEN 🚩 — Owner: agent / depends_on: T-1 / rollback: revert
- [x] T-5 HO パッチ案（`.github/workflows/sync-plugin-plangate.yml` の paths 追加）を `docs/working/TASK-1682/ho-patch-sync-paths.md` に提示（Q-1 決定 / D-002。適用は Human）— Owner: agent / depends_on: なし / rollback: 不要（提示のみ）
- [ ] T-6 `docs/ai/ai-loop/README.md` の Distribution boundary 文言を更新（Q-3 決定 / D-004）— Owner: agent / depends_on: C-3 / rollback: revert

### 2. 実装（#1392 merge 後）

- [ ] T-8 main で P1 の import 集合を再測定し、固定一覧を確定（`grep -n '^from\|^import' scripts/ai-loop-v2/{limits,run_event,run_state,run_evidence}.py`）— Owner: agent / depends_on: #1392 merge / rollback: 一覧を暫定版に戻す
- [ ] T-9 `sh scripts/sync-plugin-plangate.sh` を実行し生成物を commit、再実行で `git status --porcelain plugin/plangate` が空 🚩 — Owner: agent / depends_on: T-8 / rollback: 生成物 commit を revert

### 3. 検証

- [ ] T-10 `sh tests/run-tests.sh` を変更前（main）と変更後で実行し、ai-loop / ta-26 関連の結果を対照（AC-5）— Owner: agent / depends_on: T-9 / rollback: 不要
- [ ] T-11 `plugin-distribution-check` 手順で Claude Code と Codex（Q-2 決定 / D-003）の skill 可視性と `scripts/` の import 実行を確認し `evidence/verification/` に記録（AC-4）— Owner: agent / depends_on: T-9 / rollback: 不要
- [ ] T-12 C-2 R1 / R2（plan.md レビューレーン計画）— Owner: agent / depends_on: C-1 / rollback: 不要

### 4. 完了

- [ ] T-13 handoff.md（6 要素）、status.md / INDEX.md 更新 — Owner: agent / depends_on: T-10, T-11

## 👤 Human タスク

- [ ] H-1 C-3（本 plan の承認。high-risk のため autonomous 不可）
- [x] H-2 Q-1〜Q-4 の回答（2026-12-04、すべて推奨どおり）
- [ ] H-3 HO パッチ（`ho-patch-sync-paths.md`）の適用
- [ ] H-4 C-4（PR レビュー・merge）
- [ ] H-5 P1 の tag / Release の名指し承認（本 PBI の範囲外。リリース時）

## ⚠️ 依存関係（Agent ↔ Human）

- T-1〜T-5 は H-1 後に着手（exec 開始は C-3 後）
- T-8 以降は #1392（Draft #1672）の merge 後
- Q-1〜Q-4 は決定済み（D-002〜D-005）
