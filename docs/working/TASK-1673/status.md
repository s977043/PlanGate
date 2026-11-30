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

- [ ] C-3（Human）: Q-007〜Q-009 の回答、APPROVE なら `bin/plangate approve TASK-1673`
- [ ] Q-009 で R4 を選ぶ場合は approve 前に実施
- [ ] exec（T-01〜）

## Claude Code プロンプト（次回）

`docs/working/TASK-1673/INDEX.md` → `current-state.md` → `plan.md` を読み、Q-007〜Q-009 の回答を plan に反映済みか確認してから、APPROVED の c3.json があるときだけ `/ai-dev-workflow TASK-1673 exec` を開始する。
