# TASK-1682 Implementation Plan

> Issue: #1682 / Parent: #1383 / 依存: #1392（Draft #1672）
> 測定基準: `origin/main` = `6378f57d`（2026-12-04）。本 plan は承認・実行許可ではない。C-3 は Human が行う。

## Goal

ai-loop v2 の P1 範囲（状態イベント型・RunEvent / RunEvidence）を、「実験的（preview）」と明示した別スキル `ai-loop-v2-preview` として Plugin に同期・配布できるようにし、その同期を fail-closed で機械検証する。

## Context

- 実行計画「2026-12-02 更新」節の P1。リリース条件は #1392 merge と本 PBI の merge
- 現行 ai-loop（`ai-loop-cycle`）は Legacy / Freeze と宣言済みで、配布物の `references/README.md` に「V2 は installed plugin へまだ同梱しない」とある

## Scope

### In Scope

1. `scripts/sync-plugin-plangate.sh` に v2 preview 同期セクションを追加
2. `.agents/skills/ai-loop-v2-preview/SKILL.md`（新規・正本）と `agents/openai.yaml`
3. 同期結果 `plugin/plangate/skills/ai-loop-v2-preview/**`
4. `plugin/plangate/README.md` の preview 節
5. `tests/extras/ta-26-plugin-sync.sh` への TC 追加
6. 可視性確認の記録（`evidence/verification/`）

### Out of Scope

- `scripts/ai-loop-v2/` の変更、#1392 / #1393 の実装
- HO パスの編集（`.github/workflows/sync-plugin-plangate.yml` の path filter 追加は Human 適用のパッチ案を提示するだけ）
- `bin/plangate` / `scripts/hooks/` の配布、tag / Release、§7 判定

## Global Constraints

- HO パス・`scripts/ai-loop-v2/` は編集しない
- 承認境界（C-3 / C-4 / HO / merge・tag・Release の名指し承認）を緩めない
- 同期は fail-closed（ソース不在・一覧の空振りを黙って通さない。#1582 / #1610 の是正方針に合わせる）

## 前提の実測検証（#786）

| 前提 | 実測 | 結果 |
|---|---|---|
| v2 は plugin に未配布 | `git ls-tree -r 6378f57d -- plugin/plangate \| grep -c ai-loop-v2` → 0 | 成立 |
| 現行 ai-loop の scripts は固定一覧で同期 | `sync-plugin-plangate.sh` の `for _f in "$AI_LOOP_SCRIPTS_DIR/arbiter.py" …` | 成立 |
| `run_evidence.py` が新旧で同名 | `scripts/ai-loop-v2/run_evidence.py` と `plugin/plangate/skills/ai-loop-cycle/scripts/run_evidence.py` | 成立（同一 dir 不可） |
| P1 の依存は閉じている | `limits` ← `run_event` ← `run_state` / `run_evidence`（`grep ^from`） | `6378f57d` 時点で成立。#1392 merge 後に再測定 |
| CI drift-check は v2 変更で起動しない | `sync-plugin-plangate.yml` の `paths` に `scripts/ai-loop-v2/**` 無し | 成立（HO） |
| テスト `test_delivery_v2.py` は P2 モジュールを import | `decision_core` / `delivery_runtime` を import | 成立 → P1 では配布しない |

## Questions / Unknowns（#786）

- U-1: #1392 merge 時点の import 集合（T-8 で再測定。増えたら Replan Trigger）
- U-2: Codex で skill 配下 `scripts/` が実行できるか（T-11 で実測）
- Human 判断事項は「Human Approval Boundary」の Q-1〜Q-4

## Approach Comparison

| 案 | 内容 | 評価 |
|---|---|---|
| A | `ai-loop-cycle/scripts/` に同居 | ✗ `run_evidence.py` が basename 衝突。Legacy/Freeze 宣言・「V2 は同梱しない」と矛盾。preview 表示が現行版に混ざる |
| B | `ai-loop-cycle/` 配下にサブディレクトリ `v2/` | △ 衝突は回避できるが、Freeze 宣言の namespace に V2 を足すことになる。skill description（モデルに見える面）で preview を区別できない |
| **C（推奨）** | 別スキル `ai-loop-v2-preview` | ○ 衝突なし。skill 名と description で preview がモデル・利用者の両方に見える。撤去も skill 単位。P2 で中身を足しても現行版に影響しない |

### Recommended Approach

案 C。skill 名に `preview` を含め、正式版になる時点（§7）で改名 or 統合を別 PBI で判断する。

#### Why this is the minimum sufficient design

- 同期セクションは現行 ai-loop の「固定一覧 + 一覧外削除 + mass-delete guard」をミラーし、新規の仕組みを作らない
- 追加の差分は ai-dev spec で導入済みの「ソース不在を数えて終端で非ゼロ終了」型に合わせる（#1249 MAJOR-3）

### 「実験的（preview）」の表示方法（3 層）

1. **skill 名**: `ai-loop-v2-preview`
2. **SKILL.md**: frontmatter `description` の先頭に `[PREVIEW / 実験的]`、本文冒頭に注意書き（正式版ではない／API・イベント形式は予告なく変わる／本番 Run の判定に使わない／Windows 非対応／フィードバック先 Issue）
3. **Plugin README**: 「Preview（実験的）: ai-loop v2」節。Contents 一覧の skill 行にも `(preview)` を付ける

### 配布するファイル（決めてよい部分 / merge 後に確定する部分）

| 区分 | 内容 |
|---|---|
| **今決める** | 配置先（案 C）、preview 表示、同期の方式（固定一覧・fail-closed・一覧外削除・guard）、検証方法、README の構成 |
| **今決める（暫定一覧）** | `limits.py` / `run_event.py` / `run_state.py` / `run_evidence.py`（P1 = 状態イベント型・RunEvent / RunEvidence）。テストは配布しない（`test_delivery_v2.py` が P2 モジュールに依存するため） |
| **#1392 merge 後に確定** | 一覧の最終形（import 集合の再測定）、SKILL.md の使い方例（関数名・CLI 有無）、AC-1 の実行、AC-4 の可視性確認 |

## Change Type / Verification Strategy

- 変更種別: **code**（シェルスクリプトとテスト）+ doc
- 検証は CI と同じ経路で行う: `sh tests/run-tests.sh`（ta-26 を含む）と `sh scripts/sync-plugin-plangate.sh` 実行後の `git status --porcelain plugin/plangate` が空
- 変更前のコードでも満たされる期待値は証拠にしない（#1631）。新規 TC は変異注入（一覧から 1 件消す／ソースを rename する）で FAIL することを確認する

## Files / Interfaces

| ファイル | 種別 | HO |
|---|---|---|
| `scripts/sync-plugin-plangate.sh` | 変更 | 否 |
| `.agents/skills/ai-loop-v2-preview/SKILL.md` | 新規 | 否 |
| `.agents/skills/ai-loop-v2-preview/agents/openai.yaml` | 新規 | 否 |
| `plugin/plangate/skills/ai-loop-v2-preview/**` | 生成（sync） | 否 |
| `plugin/plangate/README.md` | 変更 | 否 |
| `tests/extras/ta-26-plugin-sync.sh` | 変更 | 否 |
| `docs/ai/ai-loop/README.md`（Distribution boundary 文言） | 変更（Q-3 次第） | 否 |
| `.github/workflows/sync-plugin-plangate.yml` | **Human 適用パッチ案のみ** | **是** |

## Work Breakdown

詳細は todo.md。要約:

- 準備（merge 前に可）: T-1 同期セクション設計 / T-2 SKILL.md・openai.yaml / T-3 README preview 節 / T-4 ta-26 TC（暫定一覧で RED→GREEN）/ T-5 HO パッチ案
- merge 後: T-8 import 集合再測定と一覧確定 / T-9 sync 実行・drift 0 / T-10 既存テスト回帰 / T-11 可視性確認（Claude Code・Codex）
- 🚩 T-4 完了時、T-9 完了時にチェックポイント

## Verification Plan

| AC | 検証 |
|---|---|
| AC-1 | merge 後 main で `sh scripts/sync-plugin-plangate.sh` → `git status --porcelain plugin/plangate` 空。ta-26 の新 TC が PASS |
| AC-2 | `grep` で SKILL.md description 先頭と README 節に preview 表記（TC-03/04） |
| AC-3 | README 節に Marketplace / install.sh / Codex の各経路で「試し方・成功確認・やめ方」の 3 見出し（TC-05） |
| AC-4 | `plugin-distribution-check` スキル手順で Claude Code（と Codex）にて skill 一覧に `ai-loop-v2-preview` が出ることを記録 |
| AC-5 | 変更前後で `sh tests/run-tests.sh` の ai-loop / ta-26 関連 TC が同じ結果（main 対照） |

### レビューレーン計画（#786）

本 PBI は Mode = high-risk かつ外部作用（利用者環境への配布）に触れるため、review-principles §7-quater により **C-2 は 2 ラウンド以上**:

- R1: 設計妥当性レーン（plan / todo / test-cases）+ コードベース整合レーン（sync の既存パターン・guard）
- R2: R1 の是正そのものを疑う（別経路での fail-open／是正が生んだ穴／fail-closed 化で既存同期が止まらないか）
- 収束判定は「新しい回避クラスが出なくなったか」。回避クラス台帳を review-external.md に置く
- V-3 も同じく 2 ラウンド以上

## Plan Review Readiness

### Success Criteria

AC-1〜AC-5 がすべて PASS、かつ C-2 が収束。

### Review Criteria

fail-closed 性、preview 表示の到達性（モデルと人の両方）、HO 非接触。

### Required Context

Issue #1682、実行計画 2026-12-02 節、`scripts/sync-plugin-plangate.sh`、`tests/extras/ta-26-plugin-sync.sh`、`plugin/plangate/README.md`。

### Non-goals and Scope Boundary

正式版化、§7 判定、v2 実装の変更、承認境界の変更。

## Replan Triggers

- #1392 merge 後の P1 import 集合が 4 ファイル + 標準ライブラリで閉じない（P2 モジュールを要する）
- 同期セクション追加で既存 ta-26 TC が 1 件でも FAIL し、2 回の修正で解消しない
- CI の Test job 実行時間が main 対照から 30 秒以上増える（上限 10 分に対し main で 9m54s のため）
- Codex で skill 配下 scripts が実行不能（AC-4 の Codex 部分を外すか判断が要る）
- C-2 で 3 ラウンド目にも新しい回避クラスが出る

## Stop Condition

- EH-3 等の hook に止められたとき（迂回しない）
- HO パスの編集が必要になったとき（パッチ案提示で停止）
- #1392 が merge されないまま merge 後タスクに到達したとき（BLOCKED として記録）

## Human Approval Boundary

- C-3（本 plan の承認）と C-4（PR レビュー・merge）は Human
- `.github/workflows/sync-plugin-plangate.yml` への path filter 追加は Human 適用
- P1 の tag / Release は別途名指し承認
- 判断事項:
  - **Q-1**: CI path filter に `scripts/ai-loop-v2/**` と `.agents/skills/ai-loop-v2-preview/**` を足す HO パッチを Human が適用するか（推奨: 適用。未適用でも ta-26 が Test job で drift を検出するため fail-open にはならないが、drift-check job のメッセージが出ない）
  - **Q-2**: Codex にも配布するか（推奨: する。skills/ ツリーは両マニフェスト共通で、片方だけ除外する仕組みは無い）
  - **Q-3**: `docs/ai/ai-loop/README.md` の「V2 は同梱しない」文言を「`ai-loop-v2-preview` で preview 配布」に更新するか（推奨: する。放置すると配布物同士が矛盾する）
  - **Q-4**: 配布一覧を P1 の 4 ファイルに限るか、#1392 merge 時点の v2 全体を出すか（推奨: 4 ファイル。P2 部品は #1393 merge 後の P2 で足す）

## Mode判定

**モード**: high-risk

**判定根拠**:
- 変更ファイル数: 手書き 6〜7 + 生成 6 前後 → high-risk（6-15）
- 受入基準数: 5 → standard
- 変更種別: code（同期スクリプト = 配布経路のロジック）→ high-risk
- リスク: 同期の fail-open は利用者環境の配布物を黙って欠落させる。外部作用（配布）に触れる → 高
- 承認境界: HO パスは編集しないが、HO パッチ案を伴う
- **最終判定**: high-risk（定量・定性の最大値）。autonomous APPROVE 不可、人間 C-3 必須

## C-1 Self Review Checklist

review-self.md を参照。
