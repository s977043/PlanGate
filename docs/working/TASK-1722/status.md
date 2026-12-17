# TASK-1722 status

## モード

high-risk

## フェーズ履歴

| 日時 | フェーズ | 内容 |
|---|---|---|
| 2026-12-16 10:00 | plan | plan 一式を作成（base 85a25c72、ブランチ fix/ho-paths-1226-patterns） |
| 2026-12-16 10:40 | C-2 | Codex で R1〜R3。R-001〜R-019 を反映、未収束 |
| 2026-12-16 10:50 | C-3 待ち | C-1 WARN（Q-1〜Q-3 が Human 判断待ち） |
| 2026-12-16 18:10 | plan | Human 決定（原文「全部推奨案で」）: Q-1 案 A / Q-2 案 A / Q-3 案 S を plan・todo・test-cases・pbi-input・INDEX に確定反映。簡易 C-1 PASS（軽微 WARN 1: K-4） |
| 2026-12-16 18:20 | C-2 | Codex で R4〜R9（対応表モデル）。新クラス数 3→2→2→1→1→0、R9 で収束。R-020〜R-041 反映 |
| 2026-12-16 18:50 | C-3 待ち | 対応表・`KNOWN_GAPS` を含めて Human の C-3 を待つ |
| 2026-12-17 09:34 | C-2 | R10（Codex クレジット切れのため Human 指示で Claude 独立サブエージェント）。R-040/R-041 の是正を arbiter で実測し有効と確認。minor 3（R-042〜R-044）反映、新クラス 0 |
| 2026-12-17 09:34 | C-3 待ち | Human の C-3 を待つ |
| 2026-12-17 14:05 | BLOCKED | exec S-0 で Replan Trigger「既存テストの FAIL（S-0 で 1 件以上）」に該当し停止。`test_arbiter.py` 247 件 OK・RED-2 は AUTO_APPROVED/exit 0（期待どおり）。`sh tests/run-tests.sh` は rc=2・27 秒で中断（evidence/test-runs/baseline.log） |
| 2026-12-17 14:15 | exec | Human 決定（AskUserQuestion「既存 FAIL として除外し続行」）: ta-10 TC-7 / ta-100 を S-0 のベースライン FAIL として記録し、S-5 は新規 FAIL 0 で判定。ta-100 中断で走らない extras は `PG_EXTRAS_EXCLUDE` で ta-100 を外した run で補う。最終判定は CI |
| 2026-12-18 07:30 | exec | S-1〜S-4b 完了（RED/GREEN/変異/plugin/positive control を evidence/test-runs/ に記録） |
| 2026-12-18 08:00 | verify（L-0 / V-1〜V-4） | S-5: ta-125・ta-30 new failures 0、全件は本 PBI 外の 21 FAIL（run-tests.log に帰属）。V-3 R1・R2 とも新クラス 0。V-1 総合: 4/5 PASS・AC-5 WARN（handoff.md §1） |
| 2026-12-18 08:05 | PR 作成済 | handoff.md 発行（issued_at_commit ae0c5d0f）。PR 作成・CI は報告で確定 |

> 10:00〜10:50 はセッション内の作業順に基づく概算。18:10 は `date` の実測、18:20 / 18:50 は作業順に基づく概算。

## 残タスク

- [x] H-1: Q-1 / Q-2 / Q-3 の決定（Human、2026-12-16）
- [x] H-2: C-3（Human。approvals/c3.json APPROVED）
- [x] exec（C-3 APPROVED 済み。S-0 の BLOCKED は Human 決定 2026-12-17 で解除）
- [ ] H-3: C-4（Human。PR レビュー・merge）
- 旧 BLOCKED の記録（解除済み）:
  - blocker: ベースラインの `sh tests/run-tests.sh` が本 PBI と無関係に FAIL（ta-10 doctor-fix TC-7 / ta-100 Codex probe candidate の 2 件。ta-100 は「output parent path must not traverse symlinks」で runner ごと rc=2 中断。HEAD と base 85a25c72 の差は docs/working/TASK-1722/ のみ。macOS の TMPDIR `/var/folders/...`（`/var` → `/private/var` の symlink）由来の環境依存と推定・未確定）
  - owner: human（進め方の判断）
  - unblock_condition: ベースライン FAIL の扱い（環境依存として除外して進める / 原因確定まで保留 等）の Human 決定

## 計画からの変更点

- `ArbitrateCharacterizationTests` の `ho_pattern_count` 固定値 14 箇所を 21→28 に更新（plan の「パース件数・docstring の件数を更新」に含まれる同種の値。plan は件数下限のみ明記していた）
- `resolve_ho_parity_sources` を「symlink 検査 → EH-3 正本が無ければ skip 値 → 表の解決」の順に変更（初版は plugin 写しで AC-4 が skip でなく FAIL した。TC-12 の期待に合わせた修正。修正後に GREEN・変異・同期を取り直し / R-030）
- S-5: ta-100 に加え同型の ta-101 も runner を中断させたため、両方を除外した run で回帰を確認（Human 決定「除外して続行」の範囲内と判断）。TMPDIR を物理パスにしても中断は解消せず（仮説を否定、原因未確定）
- S-0 比の所要比較（+60 秒）はベースラインが中断したため測定不能。除外 run の所要を記録

## 次回セッション用プロンプト

TASK-1722（Issue #1722）の続き。`docs/working/TASK-1722/INDEX.md` → `plan.md` D-3（対応表・`KNOWN_GAPS`）と `review-external.md` の「収束状況」を読む。Human の C-3（approvals/c3.json は Human が発行）後に todo T-01 から exec。C-3 前に plan を編集しない。
