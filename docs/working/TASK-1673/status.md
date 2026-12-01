# TASK-1673 STATUS

## モード判定

high-risk（受入基準 6 件）

## フェーズ履歴

> A〜C-2 R2 は 1 セッション内で連続実施。各行の時刻は未記録のため、完了時刻（`date` 実測 14:40）だけを記す。

| 日時 | フェーズ | 内容 |
|------|---------|------|
| 2026-11-30 14:40 | A | pbi-input.md 作成（Issue #1673 転記・AC 増減なし） |
| 2026-11-30 14:40 | B | plan / todo / test-cases / INDEX / current-state / decision-log 作成 |
| 2026-11-30 14:40 | C-1 | 初回セルフレビュー（スコープ分離方針を追記） |
| 2026-11-30 14:40 | C-2 R1 | 2 レーン（設計妥当性 / コードベース整合）。R-001〜R-018 |
| 2026-11-30 14:40 | C-2 R2 | 是正検証レーン。R-019〜R-027。新クラス 5 件で未収束 |
| 2026-11-30 14:40 | C-2 反映 | R-001〜R-027 を 1 回確定反映（R-021 は Q-005 で Human） |
| 2026-11-30 14:40 | C-1 再 | 簡易 C-1 再実行: WARN 2 / FAIL 0 |
| 2026-11-30 14:40 | C-3 待ち | Human C-3 と Q-001〜Q-006 の回答待ち |
| 2026-11-30 15:18 | C-2 R3 | Human 回答を前提に是正検証 + Q-005 除外範囲。R-028〜R-035（8 件）。新クラス 2 件で未収束 |
| 2026-11-30 15:18 | C-2 反映 | Human 回答と R-028〜R-035 を 1 回確定反映。簡易 C-1 再実行: WARN 2 / FAIL 0 |
| 2026-11-30 15:18 | C-3 待ち | Human が Q-007〜Q-009 に回答し `bin/plangate approve TASK-1673` |
| 2026-11-30 15:39 | exec | C-3 APPROVED を実測確認し exec 開始 |
| 2026-12-01 19:45 | exec | CI 失敗 3 件を是正（`d30227a5`）。Test run 46592184040 ほか 4 件 success |
| 2026-12-01 19:45 | verify（L-0 / V-1〜V-4） | V-1: 条件付き PASS（settings タスクロック degrade） |
| 2026-12-01 19:45 | PR 作成済 | handoff 発行・PR #1674 本文更新（Draft のまま） |

## CI 是正（run 46379511458 attempt 2 → `d30227a5`）

| 失敗 | 原因 | 是正 |
|------|------|------|
| ta-120 TC-15（`<mktemp>/wt-evil/x`・`<mktemp>/wt/../other/x` が rc=0） | スクリプトは仕様どおり `/tmp`・`/private/tmp` を許可ルートに含む（`scripts/check-dispatch-preflight.sh` l.212）。Linux の `mktemp -d` は `/tmp/tmp.X` を返すため、worktree ルート基準の偽装パスも `/tmp` 配下として許可された。macOS は `$TMPDIR`（`/var/folders/…`）配下のため検出できていた。スクリプトではなく fixture の前提の誤り | 2 例を `/tmp` 外の固定ルート `/nonexistent-t120/wt` で測る（rc=2 は worktree-unavailable 由来、`outside-path` の連言は維持）。対照 TC-14c を追加。TC-06 も同ルートへ |
| 「ta-62 TC-33」と指示されたもの | 実体は ta-26 の TC-33（CI ログ l.1135 は TA-26 ブロック内）。ta-120 の standalone 分岐に harness 集合 7 変数の unset が無い | ta-118 / ta-119 と同形の unset ブロックを追加 |
| ta-26 TC-13（standalone rc=1） | TC-13 の子プロセス（standalone ta-26）が同じ TC-33 で FAIL し、サマリが `0 failed` にならなかった。ta-120 起因 | 上記 unset で解消（ローカル standalone 47/0） |

前任の未 commit 差分（+26/-6）は上記の是正そのもので、期待値を緩めていない（偽装パスの `outside-path` 要求は残し、ルートだけ `/tmp` 外へ移した）ため取り込んだ。

### 計画からの変更点

- TC-15 の `<wt>-evil/x`・`<wt>/../other/x` は sandbox worktree ではなく固定の不在ルート `/nonexistent-t120/wt` 基準で測る（意味は同じ: worktree ルートの prefix 偽装・`..` すり抜け）

## ローカル実行（2026-12-01、macOS）

| コマンド | rc | 結果 |
|---------|----|------|
| `sh tests/extras/ta-120-dispatch-preflight.sh` | 0 | 73 passed / 0 failed |
| 同上を `TMPDIR=/tmp`（Linux 相当。scratchpad の wrapper） | 0 | 73 passed / 0 failed |
| `sh tests/extras/ta-26-plugin-sync.sh` | 0 | 47 passed / 0 failed |
| `sh tests/extras/ta-62-t26-recurse-env-guard.sh` | 0 | 2 passed / 0 failed |
| `sh tests/run-tests.sh` | 2 | ローカル環境依存: Codex probe candidate が TMPDIR の symlink を拒否（`output parent path must not traverse symlinks`）、doctor-fix TC-7。いずれも CI（Linux）では PASS。ta-120 / ta-26 / ta-62 は個別実行で代替 |

## V-1 受け入れ検査（test-cases.md 全件突合）

| AC | TC | 判定 | 根拠 |
|----|----|------|------|
| AC-1 | TC-01〜TC-06（+02b / 06b） | PASS | TA-120 73/0（ローカル・Linux 相当・CI run 46592184040） |
| AC-2 | TC-07〜TC-12（+08b / 09a〜c / 11a0〜e） | PASS | 同上 |
| AC-3 | TC-13〜TC-19・TC-23・TC-24（+14b / 14c / 19b） | PASS | 同上。TC-15 は上記の変更点あり |
| AC-4 | TC-20・TC-21 | PASS | 同上 |
| AC-5 | M1〜M12 | PASS | `evidence/test-runs/mutation.md`（killed 12/12、`503adeeb` 時点。本是正は test 側のみでスクリプト不変） |
| AC-6 | TC-22 | PASS | 同上 |

**総合: 条件付き PASS** — settings タスクロック（`bin/plangate doctor --check-settings`）は未検証（degrade）。worktree に `.claude/settings.json` が無く PASS にできない。適用は Human-owned のため実行・適用していない。

## C-3 Gate: APPROVED

- `approvals/c3.json`: `c3_status=APPROVED`・`approved_at=2026-11-30T06:37:33Z`・`plan_hash=sha256:c98b435978cb5212c785e992bb75be8c93a98d78dc4cc6e422b5d01cc728f327`
- 実測: `shasum -a 256 docs/working/TASK-1673/plan.md` = `c98b4359…f327`（一致。2026-11-30 15:39）
- 実測（T-02）: `PLANGATE_HOOK_TASK=TASK-1673`・HEAD `a356996b`（origin/main `2ac20bc5` から +2 / -0）
- 固定範囲（T-01）: `scripts/check-dispatch-preflight.sh`・`tests/extras/ta-120-dispatch-preflight.sh`・`docs/ai/subagent-delegation/dispatch-template.md`（2 行追記）・`docs/working/TASK-1673/**`

## Human 回答（2026-11-30、チャットで回答。verbatim）

- Q-001〜Q-004: 「推奨どおり」
- Q-005: 「コマンドパスも除外」（/dev/null・/dev/std{in,out,err} に加え、/bin・/usr/bin などの実行ファイルのパスも既定で除外する。除外の範囲は R3 で検討し、AC-3 の解釈として plan と C-3 記録に書く。範囲が広すぎて AC-3 の検出力を失う箇所があれば Q として残す）
- Q-006: 「approve 前に R3」
- Q-007〜Q-009: 推奨どおり（2026-11-30 チャットで回答）

## AC-3 の解釈（Q-005 / C-3 記録）

正規化後のパスが次に一致すれば `outside-path` にしない: `/dev/{null,stdin,stdout,stderr,tty,zero,random,urandom}`（完全一致）、`/dev/fd/<数字>`、`/bin` `/sbin` `/usr/bin` `/usr/sbin` の直下 1 セグメント。`/usr/local/bin`・`/opt/homebrew/bin` はユーザー書き込み可能で検出力を失うため除外せず Q-007 に残す。詳細は plan.md 検査 3。

## C-2 R3 結果

8 件（major 4 / minor 3 / info 1）、新クラス 2 件（R-029・R-031）。§7-quater 未収束。R4 は回さず Q-009 に残す。残存脅威モデルは plan.md に記載。

## 残タスク

- [x] C-3 APPROVED
- [x] exec・CI 緑（`d30227a5`）
- [x] V-1（条件付き PASS）・handoff 発行
- [ ] settings タスクロック: Human が settings を適用し `bin/plangate doctor --check-settings` PASS（Human-owned）
- [ ] C-4（Human）: PR #1674 の Ready 化・レビュー・merge

## Claude Code プロンプト（次回）

`docs/working/TASK-1673/handoff.md` を読み、C-4 の指摘があれば exec から対応する。merge・Ready 化・c3.json 変更はしない。
