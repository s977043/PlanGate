# TASK-1682 TEST CASES

## 受入基準 → テストケース マッピング

| AC | 内容 | TC |
|---|---|---|
| AC-1 | merge 後 main で sync すると v2 実行物が plugin 配下に入り drift 0 | TC-01, TC-02, TC-06, TC-07, TC-E01, TC-E02 |
| AC-2 | README と skill で preview / 実験的と明示 | TC-03, TC-04 |
| AC-3 | 導入経路ごとの試し方・成功確認・やめ方 | TC-05 |
| AC-4 | Claude Code（と Codex）でモデルから見える記録 | TC-08 |
| AC-5 | 既存 `/ai-loop-workflow`・`ai-loop-cycle` テストが変更前と同じく pass | TC-09 |

## テストケース一覧

### TC-01: 同期で P1 一覧が配置される
- 前提: 一時複製した repo（mktemp）
- 入力: `sh scripts/sync-plugin-plangate.sh`
- 期待: `plugin/plangate/skills/ai-loop-v2-preview/scripts/` に一覧の各ファイルがあり、ソースと `cmp` 一致 / 種別: 自動（ta-26）

### TC-02: 再実行で差分 0
- 入力: sync を 2 回実行
- 期待: 2 回目で `git status --porcelain plugin/plangate` が空、ログに COPY/DELETE が無い / 自動

### TC-03: SKILL.md の preview 表示
- 期待: 配布物 `SKILL.md` の frontmatter `description` が `[PREVIEW / 実験的]` で始まり、本文冒頭に「正式版ではない」「本番 Run の判定に使わない」がある / 自動（grep）

### TC-04: README の preview 表示
- 期待: `plugin/plangate/README.md` に「Preview（実験的）: ai-loop v2」節があり、Contents の skill 行に `(preview)` / 自動（grep）

### TC-05: README の導入経路別 3 項目
- 期待: preview 節の Marketplace / install.sh / Codex 各経路に「試し方」「成功の確認」「やめ方」がある / 自動（grep）+ 目視

### TC-06: 一覧外 `.py` の削除
- 入力: 配布先に `stray.py` を置いて sync
- 期待: `stray.py` が削除され、DELETE ログが出る / 自動

### TC-07: 現行 `ai-loop-cycle` に v2 が混入しない
- 期待: `plugin/plangate/skills/ai-loop-cycle/scripts/` の集合が変更前と同一、`run_evidence.py` が現行版のまま（cmp で `scripts/ai-loop/run_evidence.py` と一致）/ 自動

### TC-08: 可視性（AC-4）
- 手順: Claude Code で plugin を導入した環境で skill 一覧に `ai-loop-v2-preview` が出ること、配布物 `scripts/` で `python3 -c 'import run_event, run_evidence, run_state'`（skill dir を cwd）が成功すること。Codex でも同様（Q-2 決定 / D-003）
- 期待: 結果を `evidence/verification/` に記録 / 手動

### TC-09: 既存テスト回帰（AC-5）
- 入力: main と変更後で `sh tests/run-tests.sh`
- 期待: ai-loop（ta-54 / ta-94 など）と ta-26 既存 TC の PASS/FAIL 集合が一致 / 自動

## Edge Cases

### TC-E01: ソース不在で停止（fail-closed）
- 入力: 一時複製で `scripts/ai-loop-v2/run_evidence.py` を rename して sync
- 期待: 非ゼロ終了、stderr に不在ファイル名。配布先の既存 `run_evidence.py` は**削除されない** / 自動

### TC-E02: mass-delete guard
- 入力: ソースディレクトリごと不在
- 期待: guard が発火して非ゼロ終了、配布物を一括削除しない / 自動

### TC-E03: 変異注入（#1631）
- 入力: 同期セクションを無効化した sync で TC-01 / TC-E01 を実行
- 期待: いずれも FAIL（変更前コードで満たされる期待値でないことの確認）/ 自動（exec 中に 1 回、evidence に記録）

## 自動化可否

TC-01〜07・09・E01〜E03 は自動。TC-08 は導入環境が要るため手動。
