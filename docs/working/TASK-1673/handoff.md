---
task_id: TASK-1673
artifact_type: handoff
schema_version: 1
status: final
issued_at: 2026-12-01
issued_at_commit: d30227a56a849b61bc86af769500422305c15c42
author: qa-reviewer
v1_release: ""
---

# TASK-1673 Handoff

## メタ情報

```yaml
task: TASK-1673
related_issue: https://github.com/s977043/plangate/issues/1673
author: qa-reviewer
issued_at: 2026-12-01
issued_at_commit: d30227a56a849b61bc86af769500422305c15c42
v1_release: ""
```

> 本文の測定値は `d30227a5` 時点。本 handoff 自身の commit で HEAD はずれる。

## 1. 要件適合確認結果

| 受入基準 | 判定 | 根拠 / コメント |
|---------|------|---------------|
| AC-1 worktree のブランチ・tracked 変更 | PASS | TA-120 TC-01〜06（ローカル・Linux 相当・CI Test run 46592184040） |
| AC-2 同 TASK の open PR | PASS | TC-07〜12。実 API は `evidence/verification/real-run.md` |
| AC-3 委託文中の作業ディレクトリ外の絶対パス | PASS | TC-13〜19・23・24 |
| AC-4 rc（違反 1 / 検査不能 2）と集約 | PASS | TC-20・21 |
| AC-5 変異注入 | PASS | `evidence/test-runs/mutation.md` killed 12/12 |
| AC-6 dispatch-template 要素 6 | PASS | TC-22 |

**総合**: `6/6 基準 PASS`、V-1 は **条件付き PASS**
**条件**: settings タスクロック（`bin/plangate doctor --check-settings`）未検証（degrade）。worktree に `.claude/settings.json` が無く、適用は Human-owned。

## 2. 既知課題一覧

| 課題 | Severity | 状態 | V2 候補か |
|------|---------|------|---------|
| settings タスクロック未検証 | minor | open（Human 適用待ち） | No |
| C-2 R3 で §7-quater 未収束（新クラス 2 件）。R4 は回さず Q-009 で受容 | minor | accepted | Yes |
| symlink 経由・`:` `,` `;` `|` 連結パス等は検出しない（残存脅威モデル。plan.md・スクリプト冒頭に記載） | minor | accepted | Yes |
| 実 API の 200 件超・gh 認証切れ・fork PR は実走未検証 | minor | accepted | No |
| ローカル（macOS）の `sh tests/run-tests.sh` は TMPDIR symlink 起因で rc=2（Codex probe・doctor-fix TC-7）。CI では PASS。本 TASK と無関係 | info | open | No |

## 3. V2 候補

| V2 候補 | 理由 | 推定優先度 | 関連 Issue |
|--------|------|----------|-----------|
| `/usr/local/bin`・`/opt/homebrew/bin` の除外可否（Q-007） | 除外すると検出力を失うため今回は除外しない | Low | #1673 |
| 派遣経路（Agent tool 等）への preflight の自動配線 | 今回はスクリプトと template 記載まで | Medium | — |
| C-2 R4（未収束分） | Q-009 で見送り | Low | — |

## 4. 妥協点

| 選択した実装 | 諦めた代替案 | 理由 |
|------------|-----------|------|
| 字句ベースのパス検査（正規化のみ、realpath しない） | 実ファイルを解決して判定 | 委託文のパスは派遣時点で不在のことが多く、解決すると検査不能が増える |
| `/tmp`・`/private/tmp` を既定許可 | 許可しない | scratchpad・mktemp の正当な参照を偽陽性にしないため。そのため TA-120 の偽装 TC は `/tmp` 外の固定ルートで測る |
| TC-15 の worktree 偽装を固定の不在ルートで測る | sandbox worktree を `/tmp` 外に作る | `/tmp` 外の書き込み可能な場所は環境依存。不在ルートでも検査 3 は正規化済みルートで走る（TC-06 で保証） |

## 5. 引き継ぎ文書

### 概要
`scripts/check-dispatch-preflight.sh` を新設し、派遣前に worktree 状態・同 TASK の open PR・委託文中の外部絶対パスを 1 コマンドで検査する（違反 rc=1 / 検査不能 rc=2）。`docs/ai/subagent-delegation/dispatch-template.md` 要素 6 に 2 行追記。TA-120（73 件）で検証。CI は Linux の mktemp が `/tmp` 配下であることによる TC-15 の失敗と、harness 環境変数の unset 欠落（ta-26 TC-33 / TC-13）で落ちていたが `d30227a5` で是正し、全 workflow success。

### 触れないでほしいファイル
- `docs/working/TASK-1673/plan.md`: c3.json の plan_hash と一致している。編集すると承認が無効化
- `tests/extras/ta-120-dispatch-preflight.sh` 冒頭の unset ブロック: ta-26 TC-33 が包含検査する

### 次に手を入れるなら
- 偽装パスの TC を `$TMPDIR`・mktemp 基準で書かない（Linux では `/tmp` = 許可ルート）
- 期待値を緩めて OS 差を吸収しない

### 参照リンク
- Issue: https://github.com/s977043/plangate/issues/1673 / PR #1674
- status.md: `docs/working/TASK-1673/status.md`
- evidence: `docs/working/TASK-1673/evidence/`

## 6. テスト結果サマリ

| レイヤー | 件数 | PASS | FAIL / SKIP | 備考 |
|---------|------|------|-----------|------|
| TA-120（extras） | 73 | 73 | 0 | macOS・`TMPDIR=/tmp`・CI |
| TA-26 / TA-62（関連 extras） | 47 / 2 | 47 / 2 | 0 | ローカル standalone |
| 変異注入 | 12 | killed 12 | 0 | `503adeeb` 時点 |
| CI（`d30227a5`） | 4 workflow | 4 | 0 | Test 46592184040 / CI 46592184086 / CodeQL 46592184105 / Check PR Issue Link 46592184034 |

**FAIL / SKIP の詳細**: ローカル `sh tests/run-tests.sh` rc=2 は環境依存（上記既知課題）。CI では同スイートが success。

## 7. Metrics summary

該当なし
