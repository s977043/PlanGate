---
task_id: TASK-1722
artifact_type: handoff
schema_version: 1
status: final
issued_at: 2026-12-18
issued_at_commit: ae0c5d0f
author: qa-reviewer（exec セッションの Claude が作成）
v1_release: ""
---

# TASK-1722 Handoff — ho-paths.md に #1226 の HO 5 パターンを追加し、EH-3 正本との差を検出する

## メタ情報

```yaml
task: TASK-1722
related_issue: https://github.com/s977043/plangate/issues/1722
author: qa-reviewer
issued_at: 2026-12-18
issued_at_commit: ae0c5d0f
v1_release: ""
```

> 本文の件数・結果は `issued_at_commit` 時点の測定値。

## 1. 要件適合確認結果

| 受入基準 | 判定 | 根拠 / コメント |
|---------|------|---------------|
| AC-1 ho-paths.md に 5 パターンを HO 分類付きで追加 | PASS | 7 行追加（#1226 の 5 + Q-1 の commands/agents `**/*.md`）。TC-01〜05・TC-07 PASS（evidence/test-runs/green.log） |
| AC-2 plugin 同梱写しの同期・drift | PASS | sync 後 `git diff -- plugin/plangate/` なし（plugin.log）。上流表の無い cwd で同梱 test_arbiter.py PASS（AC-4 は skip）、`ho_paths_source` が同梱表（TC-12）。ta-30 TC-08 が harness 経由で PASS、展開表を消すと FAIL（TC-19 / ta125.log） |
| AC-3 5 パターンの escalate テスト・変更前 FAIL | PASS | TC-06（priority 1 / HUMAN_ESCALATED）。RED: 変更前の表で 18 件 FAIL、CLI は AUTO_APPROVED/exit 0 → 変更後 HUMAN_ESCALATED/exit 2（red.log / green.log）。変異 5/5（mutation.log） |
| AC-4 EH-3 正本との差の検出 | PASS | 対応表モデル（plan.md D-3）を実装。TC-09 PASS、TC-10〜10d・TC-17 の変異をすべて検出、TC-20（旧表で pair 15 組 {ii, iv-b}・depth 6 キー・他 0 件）一致。ta-125 の positive control (b)(c)(d) で FAIL、(a)(e) で PASS（ta125.log） |
| AC-5 巻き込み・回帰なし | WARN | TC-08 negative control PASS、test_arbiter.py 277 件 OK。ただしローカルの `sh tests/run-tests.sh` は本 PBI と無関係な 21 FAIL（環境依存・worktree の未追跡ファイル由来。run-tests.log に帰属）があり、S-0 比の所要比較もできなかった。最終判定は CI（下記 §6） |

**総合**: 4/5 PASS、1 WARN（AC-5 はローカル回帰を CI で確定）

## 2. 既知課題一覧

| 課題 | Severity | 状態 | V2 候補か |
|------|---------|------|---------|
| K-1: `.claude/rules/*.md`・`.github/workflows/*.yml|*.yaml` の入れ子は EH-3 では HO、arbiter では clean（`KNOWN_GAPS` で明示・是正時はテストが FAIL して組の削除を強制） | minor | accepted（Human 決定 Q-1） | Yes |
| K-2: arbiter は大文字小文字を区別（`.CODEX/hooks.json` は clean）。EH-3 は小文字化 | minor | accepted | Yes（arbiter 本体の変更が要る） |
| K-3: 改名の旧パス・symlink 実体・大小文字の別表記は arbiter では守らない（ho-paths.md に記載済み）。保証主体は EH-3 と C-4 | minor | accepted | arbiter.py docstring への記載は V2 |
| K-4: 代表パスが EH-3 パターンの範囲を網羅するかは自動検査しない（対応表は C-3 / C-4 の Human レビュー対象） | minor | accepted（Human 決定 Q-3 案 S） | No |
| R-048: AC-4 の symlink 検査は ho-paths.md 側のみ。`check-plan-hash.sh` が symlink だとリンク先を正本として照合する | minor | accepted（V-3 R2） | Yes |
| ローカル `sh tests/run-tests.sh` が macOS worktree で中断（ta-100/101 "output parent path must not traverse symlinks"）。TMPDIR 仮説は実測で否定、原因未確定 | minor | open（本 PBI 外） | 別 Issue 候補 |

**Critical 課題の対応**: なし

## 3. V2 候補

| V2 候補 | 理由 | 推定優先度 | 関連 Issue |
|--------|------|----------|-----------|
| rules / workflows の入れ子を ho-paths.md に揃え `KNOWN_GAPS` を空にする | Q-1 で V2 に送った | Medium | #1722 |
| arbiter の大文字小文字無視（K-2）と混在ケースの RED テスト | arbiter 本体の変更が要る（Out of Scope） | Medium | — |
| arbiter.py docstring に残存脅威（K-3）を記載 | Out of Scope | Low | — |
| `.codex/config.toml` の HO 要否の判断（R-047） | #1226 の範囲判断 | Low | #1226 |
| ローカル run-tests 中断（ta-100/101）の原因究明 | 本 PBI と無関係 | Low | — |

## 4. 妥協点

| 選択した実装 | 諦めた代替案 | 理由 |
|------------|-----------|------|
| 対応表モデル（EH-3 キー → ho-paths.md パターン + 代表パス） | EH-3 のシェルパターンを合成パスに展開して arbiter に通す | C-2 R1〜R3 で毎回新しい失敗クラスが出た。Human 決定（Q-3 案 S） |
| 検出ロジックを test_arbiter.py に置く | arbiter 本体に組み込む | arbiter 本体は Out of Scope |
| ta-125 で上流の AC-4 を 1 件だけ実行し skip を FAIL | test.yml の変更 | workflow は HO。extras は自動収集される |
| ArbitrateCharacterizationTests の `ho_pattern_count` を 21→28 に更新 | — | 実際の表を読む固定値テストのため。計画からの変更点として status.md に記録 |

## 5. 引き継ぎ文書

### 概要

arbiter（ai-loop）が `.codex/hooks/eh-bridge.sh` などの #1226 の HO パスを AUTO_APPROVED にしていた取りこぼしを、`docs/ai/ai-loop/ho-paths.md` に 7 行を足して塞いだ。あわせて EH-3 正本（`check-plan-hash.sh` の `_override=0` 直後の case）と ho-paths.md の対応を `test_arbiter.py` の対応表で照合し、ta-125 で CI に載せた。次に EH-3 の HO 対象を増やすと、対応表に無いキーとして ta-125 が FAIL する。

### 触れないでほしいファイル

- `scripts/ai-loop/test_arbiter.py` の `EH3_TO_HO_PATHS` / `KNOWN_GAPS`: 変更は C-3 / C-4 の Human レビュー対象（テストは自身の書き換えを防げない）
- `plugin/plangate/skills/ai-loop-cycle/` 配下: sync 生成物。手編集しない

### 次に手を入れるなら

- EH-3 に HO パターンを足すときは、同じ PR で ho-paths.md と `EH3_TO_HO_PATHS` を更新する（ta-125 が強制する）
- `KNOWN_GAPS` の組を消すのは、該当パスが arbiter で HO になったとき（テストが FAIL して知らせる）

### 参照リンク

- Issue: https://github.com/s977043/plangate/issues/1722
- plan.md / status.md / review-external.md（同ディレクトリ）

## 6. テスト結果サマリ

| レイヤー | 件数 | PASS | FAIL / SKIP | 根拠 |
|---------|------|------|-----------|------|
| Unit（test_arbiter.py 上流） | 277 | 277 | 0 | green.log |
| Unit（同梱写し・上流表なし cwd） | 277 | 276 | SKIP 1（AC-4、想定どおり） | plugin.log |
| 変異（TC-15 5/5・TC-17・TC-10 系 19 件） | — | 全検出 | 0 | mutation.log |
| Extras（ta-125 / ta-30） | 2 本 | 2 | 0 | run-tests.log / ta125.log |
| ローカル全件（ta-100/101 除外） | 1848 | 1827 | FAIL 21（本 PBI 外・帰属は run-tests.log） | run-tests.log |
| CI | 発行時点で未実行 | — | — | PR の checks（結果は status.md と PR に記録） |

**V-3**: 2 ラウンド（Codex 不可・Claude 独立サブエージェントで代替）。R1 新クラス 0（info 3）、R2 新クラス 0（minor 1・info 2）。review-external.md「V-3」節
