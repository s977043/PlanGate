# TASK-1682 Handoff

- issued_at_commit: `b5b4e5ce`（下記の測定値はこの SHA 時点）
- Issue: #1682 / PR: #1690 / Mode: standard / C-3: APPROVED（2026-12-08T10:10:56Z）

## 1. 要件適合確認結果

| AC | 内容 | 判定 | 根拠 |
|---|---|---|---|
| AC-1 | コマンド 1 つで 2 シナリオが実行でき、イベント列全体と outcome が期待どおり | PASS | TA-123 TC-01/02（CI run 48103273048）、T-7 新規 clone で全行一致 |
| AC-2 | 非正式の明示と入力境界 | PASS | TC-03、TC-E04(a)〜(g) |
| AC-3 | clone に痕跡を残さない | PASS | TC-04（3 時点）、T-7 の前後 porcelain が空 |
| AC-4 | 手順書と実出力の一致、変更前・偽実装では不一致 | PASS | TC-05、RED（不在時 16 FAIL、偽実装 2 種それぞれ FAIL。`evidence/test-runs/exec-t1-t6.md`） |
| AC-5 | feedback テンプレートで §18 の 3 指標を記入でき、集計で拾える | WARN | テンプレートとラベル実在は確認済み。フォームの表示・送信・集計は merge 後の H-3（Human）で確認する |

**総合判定: 条件付き PASS**（AC-5 の送信・集計確認が merge 後に残る。settings タスクロック未 PASS＝degrade、§6）

## 2. 既知課題

- ローカルの `tests/run-tests.sh` は ta-100（`output parent path must not traverse symlinks`）で中断する。本変更と無関係と推定するが main での対照実行は未実施。CI では全件 PASS
- 既存 TA-93 が `-B` 無しで python3 を起動するため、スイート実行後に `scripts/ai-loop-v2/__pycache__/` が未追跡で残る（本 PBI の範囲外）
- TC-04 は clone 全体の前後一致を見るため、他テストが同時に書き込むと偽 FAIL になりうる（通常の逐次実行では起きない）
- #1395 で `run_spec_fixture` が移行・変更されると TA-123 が CI で落ちる（意図した検出。手順の更新は別 PR）

## 3. V2 候補

- P2: Plugin 配布（review-external.md の R-001〜R-031 の繰り延べ分と回避クラス C1〜C6・C10〜C14 が入力）
- 利用者自身のリポジトリで回せる経路（#1395 以降。Q-8）
- TA-93 の `-B` 化

## 4. 妥協点

- Plugin 配布ではなく上流 clone での試用にした（D-007。C-2 R1〜R3 が配布経路の多層で収束しなかったため）
- 試せるのは同梱 2 シナリオとその写しの変種のみ（暫定 runtime が fixture 専用。Q-8 は推奨案のまま進行）
- `--fixture` 実行時は期待値照合をせず `RESULT: SHOWN (--fixture: no expectation check)` を出す（plan に定めが無く exec で決定）

## 5. 引き継ぎ

上流 clone で `python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py` を実行すると、ai-loop v2 暫定 runtime の Verify FAIL → Repair → PASS（MERGE_READY）と NO_PROGRESS 停止（HUMAN_ESCALATED）を非正式表示つきで見られる。手順は `docs/ai/ai-loop-v2/preview-try.md`、意見は `.github/ISSUE_TEMPLATE/ai-loop-v2-preview-feedback.yml`（merge 後に有効）。残りは C-4（Human）、merge 後の H-3、C-4 直前の T-9（TA-123 番号の衝突再照合）。`approvals/c3.json` は commit していない。

## 6. テスト結果サマリ

- TA-123: standalone 22/22 PASS（主管再実行）、CI `plangate CLI tests (main)` 22/22 PASS
- PR #1690 head `b5b4e5ce` の全チェック pass（CLI tests main / ta-61、Markdown lint、shellcheck、actionlint、CodeQL、settings wiring drift ほか）
- T-7: 新規 clone（PR head）で rc=0、期待出力と全行一致、痕跡なし（`evidence/verification/t7-fresh-clone.md`）
- settings タスクロック（`bin/plangate doctor --check-settings`）: **FAIL**（worktree に `.claude/settings.json` 不在＝settings 未適用、2026-12-09 実測）。Human-owned（`sh scripts/apply-claude-settings.sh`）のため AI は解消しない。**handoff は完了扱いにしない**（degrade として記録）
