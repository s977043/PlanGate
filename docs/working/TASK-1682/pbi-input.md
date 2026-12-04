# PBI INPUT PACKAGE: ai-loop v2 を preview として Plugin で配布する（#1682）

> 作成: AI（2026-12-04）。出典は Issue #1682 本文と実行計画 `docs/working/_reports/ailoop-v2-delivery-critical-path-2026-10-27.md` の「2026-12-02 更新」節。測定基準は `origin/main` = `6378f57d`。

## Context / Why

- ai-loop v2 の実装は `scripts/ai-loop-v2/` にあるが、`plugin/plangate/` には配布されていない（`git ls-tree 6378f57d -- plugin/plangate` に `ai-loop-v2` の配布物は 0 件）
- 2026-12-02 の Human 決定で、リリースを「早期 preview → フィードバック」に切り替えた。P1 は「#1391 + #1392 の状態イベント型と RunEvent / RunEvidence を実験的として Plugin に入れる」段階
- P1 のリリース条件は「#1392 の merge」と「本 PBI の merge」の 2 つ

### Bounded Discovery

| 観点 | 実測（`6378f57d`） |
|---|---|
| 同期スクリプト | `scripts/sync-plugin-plangate.sh`。ai-loop 現行版は `scripts/ai-loop/*.py` を**固定パスの一覧**で `plugin/plangate/skills/ai-loop-cycle/scripts/` へ同期し、一覧外の `.py` を削除する（mass-delete guard 付き） |
| v2 の依存 | `limits.py` ← `run_event.py` ← `run_state.py` / `run_evidence.py`。`decision_core.py` / `delivery_runtime.py` / `ratchet.py` / `scope_observer.py` は #1393 側（P2） |
| basename 衝突 | `scripts/ai-loop-v2/run_evidence.py` と `plugin/plangate/skills/ai-loop-cycle/scripts/run_evidence.py`（現行版）が**同名**。同一ディレクトリには置けない |
| 既存の配布境界宣言 | 配布物 `skills/ai-loop-cycle/references/README.md`（正本 `docs/ai/ai-loop/README.md`）が「Legacy / Freeze」「V2 は installed plugin へまだ同梱しない」と明記 |
| CI drift 検査 | `.github/workflows/sync-plugin-plangate.yml` の `paths` に `scripts/ai-loop-v2/**` が**無い**（HO パス） |
| #1392 | Draft #1672（head `be7be811`）。変更は `run_event.py` / `run_state.py` / `test_delivery_v2.py` と TASK-1392 文書 |

## What（Scope）

### In scope

- `scripts/sync-plugin-plangate.sh` に v2 preview の同期セクションを追加（fail-closed: ソース不在は停止、一覧外は guard 付き削除）
- 新しい skill `ai-loop-v2-preview` の正本 `.agents/skills/ai-loop-v2-preview/SKILL.md`（preview 表示を含む）と、その同期結果
- `plugin/plangate/README.md` に preview 節（導入経路ごとの試し方・成功確認・やめ方）
- `tests/extras/ta-26-plugin-sync.sh` への TC 追加（v2 同期の drift 0、ソース不在時の停止、一覧外削除）
- 配布の可視性確認（Claude Code / Codex）の記録

### Out of scope

- `scripts/ai-loop-v2/` の中身の変更（#1392 / #1393）
- `bin/plangate` と `scripts/hooks/` の配布
- HO パス（`.github/workflows/` など）の編集。必要なパッチは Human 適用用に提示のみ
- Delivery First Release（§7）の判定、tag / GitHub Release

## 受入基準

Issue #1682 の AC-1〜AC-5 をそのまま採用（plan.md「Acceptance Criteria」参照）。

## Notes from Refinement

- 配置は別スキル `ai-loop-v2-preview`（plan.md の Approach Comparison で決定理由を記載）
- 配布するファイル一覧の確定は #1392 merge 後

## Estimation Evidence

### Risks

- 同期の fail-open（ソース rename で配布物が黙って消える／増えない）
- CI の path filter 漏れで drift が PR で検出されない
- preview と正式版の取り違え（利用者が v2 を本番運用に使う）

### Unknowns

- #1392 merge 時点の `run_event.py` / `run_state.py` の import 集合
- Codex で skill 配下の `scripts/` を実行できるか（実測で確認）

### Assumptions

- Plugin 利用者の環境に Python 3 がある（現行 `ai-loop-cycle` と同じ前提）
- `run_state.py` が `fcntl` を使うため、Windows は preview の対象外
